"""Train / evaluate the ASL-20 head in separate invocations. See docs/project-vocabulary.md."""
import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import zipfile

import numpy as np
import torch

from recognition.stage_a import DEFAULT_RUNTIME, MAX_FRAME_LIMIT, read_lock
from recognition.unisign_adapter import load_preprocessing, preprocess_pose, require_external_runtime, sha256_file, verify_upstream
from recognition.vocabulary import BASE_FILE, BASE_SHA, FEATURE_VERSION, HEAD_FILE, WordHead, load_encoder, unit_rows
from recognition.vocabulary_data import POSE_ARCHIVE, POSE_ZIP_SHA, prepare_assets, public_cases, public_pose, read_private, write_json


def fit_head(labels, features, words, sources):
    """Class/source-balanced ridge regression in the small dual (sample) dimension."""
    ids = [label["id"] for label in labels]
    row_labels = np.array([ids.index(word) for word in words])
    groups = Counter(zip(words, sources))
    source_count = Counter(w for w, _ in groups)
    weights = np.array([1 / (groups[word, source] * source_count[word]) for word, source in zip(words, sources)])
    x = np.asarray(features, dtype=np.float64)
    if set(words) != set(ids) or not np.isfinite(x).all():
        raise ValueError("Every fitted label needs finite training features.")
    center = np.average(x, axis=0, weights=weights)
    scale = np.sqrt(np.average((x - center) ** 2, axis=0, weights=weights))
    scale = np.maximum(scale, max(np.median(scale) * .3, 1e-5))
    x = unit_rows((x - center) / scale)
    classes = np.eye(len(ids))[row_labels]
    weighted = x * np.sqrt(weights[:, None])
    ridge = .12
    coef = weighted.T @ np.linalg.solve(weighted @ weighted.T + ridge * np.eye(len(x)),
                                        np.sqrt(weights[:, None]) * classes)
    prototypes = unit_rows(classes.T @ (x * weights[:, None]))
    meta = {"feature_version": FEATURE_VERSION, "base_sha256": BASE_SHA, "labels": labels,
            "ridge": ridge, "min_margin": 0., "min_similarity": -1.}
    return WordHead(meta, *(v.astype(np.float32) for v in (center, scale, coef, prototypes)))


def scored(head, features, cases):
    logits, cosines = head.scores(features)
    labels = [x["id"] for x in head.metadata["labels"]]
    rows = []
    for case, scores, cosine in zip(cases, logits, cosines):
        rank = np.argsort(-scores, kind="stable")
        first, second = rank[:2]
        rows.append({"id": case["id"], "expected": case["word"], "predicted": labels[first],
                     "top3": [labels[i] for i in rank[:3]], "margin": float(scores[first] - scores[second]),
                     "similarity": float(cosine[first]), "code": case.get("code")})
    return rows


def summarize(rows, margin, similarity):
    accepted = [r for r in rows if r["margin"] >= margin and r["similarity"] >= similarity]
    return {"n": len(rows), "top1_correct": sum(r["expected"] == r["predicted"] for r in rows),
            "top3_correct": sum(r["expected"] in r["top3"] for r in rows),
            "accepted": len(accepted), "accepted_correct": sum(r["expected"] == r["predicted"] for r in accepted)}


def tune_rejection(positive, negative):
    # Equal weight to correctly accepted known signs and rejected OOV clips.
    best, cutoffs = None, None
    for margin in np.arange(0, .501, .025):
        for similarity in [-1.0, *np.arange(0., .851, .05)]:
            pos = summarize(positive, margin, similarity)
            neg = summarize(negative, margin, similarity)
            score = pos["accepted_correct"] / len(positive) + 1 - neg["accepted"] / len(negative)
            key = (round(score, 8), pos["accepted_correct"], -neg["accepted"], -margin, -similarity)
            if best is None or key > best:
                best, cutoffs = key, (float(margin), float(similarity))
    return cutoffs


class Features:
    def __init__(self, runtime, source, samples, archive):
        self.net = load_encoder(runtime / "vocabulary" / BASE_FILE, source)
        self.loader = load_preprocessing(source)
        self.samples, self.archive = samples, archive

    def batch(self, cases, private=False):
        out = []
        for i, case in enumerate(cases):
            if private:
                path = self.samples / "poses" / (Path(case["id"]).stem + ".npz")
                with np.load(path, allow_pickle=False) as data:
                    pose = {key: data[key] for key in ("scores", "keypoints", "timestamps_ms")}
                if len(pose["scores"]) != case["frames"]:
                    raise ValueError("Cached and source frame counts differ.")
            else:
                pose = public_pose(self.archive, case)
            if len(pose["scores"]) > MAX_FRAME_LIMIT:
                raise ValueError("Input exceeds full-frame budget.")
            parts, _ = preprocess_pose(pose, self.loader, MAX_FRAME_LIMIT, "uniform", 42)
            out.append(self.net.features(parts))
            if (i + 1) % 40 == 0 or i + 1 == len(cases):
                print("Encoded", i+1, "/", len(cases), "private" if private else "WLASL", flush=True)
        return np.stack(out)


def train(folder, labels, clips, source, extract):
    dev = [c for c in clips if c["split"] == "development"]
    public = public_cases(source, labels, "train")
    oov = public_cases(source, labels, "dev")
    write_json(folder / "split.json", {"protocol": "T01/T02 development; T03 held out in both codes",
                                       "private": clips, "public_train": public, "public_oov_dev": oov})
    x, px, ox = extract.batch(dev, True), extract.batch(public), extract.batch(oov)
    pwords = [c["word"] for c in public]
    public_only = fit_head([l for l in labels if l["id"] in pwords], px, pwords, ["WLASL"] * len(px))
    public_only.save(folder / "public-five-head.npz")

    def build(indices, use_public):
        features = x[indices]
        words = [dev[i]["word"] for i in indices]
        origins = ["self"] * len(words)
        if use_public:
            features = np.vstack([features, px])
            words.extend(pwords)
            origins.extend(["WLASL"] * len(px))
        return fit_head(labels, features, words, origins)

    candidates, cross = {}, {}
    codes = sorted({c["code"] for c in dev})
    for use_public in (False, True):
        key = "mixed" if use_public else "self"
        rows = []
        for held in codes:
            training = [i for i, c in enumerate(dev) if c["code"] != held]
            validation = [i for i, c in enumerate(dev) if c["code"] == held]
            rows.extend(scored(build(training, use_public), x[validation], [dev[i] for i in validation]))
        cross[key] = rows
        candidates[key] = summarize(rows, 0, -1)
    # Use the self-only head on a tie. T03 is never passed to build/selection/calibration.
    method = max(("self", "mixed"), key=lambda k: candidates[k]["top1_correct"])
    final = build(np.arange(len(x)), method == "mixed")
    neg = scored(final, ox, oov)
    rows = cross[method]
    margin, similarity = tune_rejection(rows, neg)
    final.metadata.update(min_margin=margin, min_similarity=similarity, method=method,
                          train_count=len(dev), public_train_count=len(public) if method == "mixed" else 0,
                          split_sha256=sha256_file(folder / "split.json"))
    final.save(folder / HEAD_FILE)
    digest = sha256_file(folder / HEAD_FILE)
    selection = {"locked_utc": datetime.now(timezone.utc).isoformat(), "method": method, "head_sha256": digest,
                 "public_five_sha256": sha256_file(folder / "public-five-head.npz"),
                 "base_sha256": BASE_SHA, "public_archive_sha256": POSE_ZIP_SHA,
                 "source_commit": read_lock()["upstream"]["commit"], "torch": str(torch.__version__),
                 "numpy": str(np.__version__), "python": sys.version.split()[0],
                 "code_sha256": {p.name: sha256_file(p) for p in Path(__file__).parent.glob("*vocabulary*.py")},
                 "split_sha256": final.metadata["split_sha256"], "development_candidates": candidates,
                 "min_margin": margin, "min_similarity": similarity, "development": summarize(rows, margin, similarity),
                 "development_by_code": {c: summarize([r for r in rows if r["code"] == c], margin, similarity) for c in codes},
                 "oov_dev": summarize(neg, margin, similarity)}
    write_json(folder / "development-predictions.json", {"known_oof": cross, "oov_dev": neg})
    write_json(folder / "locked-model.json", selection)
    print(json.dumps(selection, indent=2))


def evaluate(folder, labels, clips, source, extract):
    lock = json.loads((folder / "locked-model.json").read_text())
    split = json.loads((folder / "split.json").read_text())
    if (sha256_file(folder / HEAD_FILE) != lock["head_sha256"] or sha256_file(folder / "split.json") != lock["split_sha256"]
            or sha256_file(folder / "public-five-head.npz") != lock["public_five_sha256"] or clips != split["private"]):
        raise ValueError("The locked head or split changed; evaluation aborted.")
    head = WordHead.load(folder / HEAD_FILE)
    if labels != head.metadata["labels"]:
        raise ValueError("Label IDs or display text differ from the training record.")
    public_head = WordHead.load(folder / "public-five-head.npz")
    held = [c for c in clips if c["split"] == "holdout"]
    known_features = extract.batch(held, True)
    known = scored(head, known_features, held)
    oov_cases = public_cases(source, labels, "test")
    oov = scored(head, extract.batch(oov_cases), oov_cases)
    margin, sim = head.metadata["min_margin"], head.metadata["min_similarity"]
    words = {v["id"]: v["text"] for v in labels}
    shared = {v["id"] for v in public_head.metadata["labels"]}
    subset = [i for i, row in enumerate(held) if row["word"] in shared]
    matched = [held[i] for i in subset]
    baseline = scored(public_head, known_features[subset], matched)
    # Both heads choose among the same five labels for this diagnostic.
    logits, _ = head.scores(known_features[subset])
    valid = [i for i, label in enumerate(labels) if label["id"] in shared]
    with_self = [labels[valid[row.argmax()]]["id"] for row in logits[:, valid]]
    per_word = {w: summarize([r for r in known if r["expected"] == w], margin, sim) for w in words}
    def f1(w):
        tp = sum(r["predicted"] == r["expected"] == w for r in known)
        return 2 * tp / (sum(r["expected"] == w for r in known) + sum(r["predicted"] == w for r in known))
    result = {"model_sha256": lock["head_sha256"], "known": summarize(known, margin, sim),
              "closed_macro_f1": sum(f1(w) for w in words) / len(words),
              "per_word": per_word, "oov": summarize(oov, margin, sim),
              "public_oov_test_glosses": sorted({r["gloss"] for r in oov_cases}),
              "five_matched_labels": {"n": len(subset), "public_only_top1": summarize(baseline, 0, -1)["top1_correct"],
                  "project_head_top1": sum(w == c["word"] for w, c in zip(with_self, matched))}}
    write_json(folder / "holdout-predictions.json", {"known": known, "oov": oov, "oov_cases": oov_cases})
    with (folder / "逐段盲测.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["留出录像", "目标英文", "最可能的表达", "网页输出", "结果"])
        for row in known:
            accepted = row["margin"] >= margin and row["similarity"] >= sim
            text = words[row["predicted"]]
            writer.writerow([row["id"], words[row["expected"]], text, text if accepted else "未识别",
                             ("正确" if row["predicted"] == row["expected"] else "错误") if accepted else "拒识"])
    write_json(folder / "evaluation.json", result)
    print(json.dumps(result, indent=2))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("command", choices=["prepare", "train", "evaluate", "install", "install-release"])
    p.add_argument("--runtime", type=Path, default=DEFAULT_RUNTIME)
    p.add_argument("--include-poses", action="store_true", help="Also download the public WLASL pose archive.")
    p.add_argument("--samples", type=Path, help="Private directory with video-index.csv and poses/*.npz.")
    p.add_argument("--output", type=Path, help="New private run directory (reuse only to evaluate its locked head).")
    p.add_argument("--head", type=Path, help="Approved private head to install for the web studio.")
    p.add_argument("--sha256", help="Expected digest of this exact head, from the locked training record.")
    args = p.parse_args()
    runtime = require_external_runtime(args.runtime)
    if args.command == "install-release":
        from recognition.vocabulary_release import install
        print("Installed team vocabulary revision:", install(runtime))
        return
    if args.command == "prepare":
        prepare_assets(runtime, args.include_poses)
        return
    if args.command == "install":
        if args.head is None or args.sha256 is None:
            p.error("install requires --head and its locked --sha256")
        folder = runtime / "vocabulary"
        if sha256_file(folder / BASE_FILE) != BASE_SHA:
            raise ValueError("Prepare the official WLASL checkpoint first.")
        private_head = require_external_runtime(args.head)
        with tempfile.NamedTemporaryFile(dir=folder, delete=False) as stream:
            tmp = Path(stream.name)
        try:
            shutil.copyfile(private_head, tmp)
            if sha256_file(tmp) != args.sha256:
                raise ValueError("The project head did not match its locked SHA256.")
            WordHead.load(tmp)
            tmp.replace(folder / HEAD_FILE)
        finally:
            tmp.unlink(missing_ok=True)
        print("Installed project vocabulary. Restart the studio to load it.")
        return
    if args.samples is None or args.output is None:
        p.error("train/evaluate require --samples and --output")
    os.umask(0o077)
    samples, folder = require_external_runtime(args.samples), require_external_runtime(args.output)
    if args.command == "train":
        folder.mkdir(parents=True, mode=0o700, exist_ok=False)
    elif (folder / "evaluation.json").exists():
        p.error("This locked run already has a holdout evaluation.")
    source = verify_upstream(runtime, read_lock())
    labels, clips = read_private(samples)
    archive_path = runtime / "vocabulary" / POSE_ARCHIVE
    if sha256_file(archive_path) != POSE_ZIP_SHA:
        raise ValueError("Incorrect WLASL pose archive; run prepare --include-poses.")
    torch.set_num_threads(4)
    with zipfile.ZipFile(archive_path) as archive:
        extract = Features(runtime, source, samples, archive)
        if args.command == "train":
            train(folder, labels, clips, source, extract)
        else:
            evaluate(folder, labels, clips, source, extract)


if __name__ == "__main__":
    main()

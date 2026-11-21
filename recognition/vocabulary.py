"""Frozen Uni-Sign WLASL pose encoder and a project-trained linear classifier."""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import sys

import numpy as np
import torch
from torch import nn

from recognition.unisign_adapter import sha256_file


BASE_FILE = "wlasl_pose_only_islr.pth"
BASE_SHA = "a63ef25c0c36d61db96ae145bc49ff2b3d6d4f3f6970b551e4fc35fad12fda3b"
POSE_ZIP_SHA = "fccd746898bb3264892ebf0deb40b4fc846d5aca723e3408899841be8eda2044"
FEATURE_VERSION = "wlasl-pose-proj-temporal-v1"
FEATURE_SIZE = 4 * 768
HEAD_FILE = "asl20-head.npz"


class WordEncoder(nn.Module):
    """Pose-only path through pose_proj, before the text prefix in upstream models.py."""
    modes = ("body", "left", "right", "face_all")

    def __init__(self, graph, chain):
        super().__init__()
        self.proj_linear = nn.ModuleDict()
        self.gcn_modules = nn.ModuleDict()
        self.fusion_gcn_modules = nn.ModuleDict()
        for part in self.modes:
            adjacency = torch.tensor(graph(layout=part, strategy="distance", max_hop=1).A,
                                     dtype=torch.float32)
            kernels = adjacency.size(0)
            self.proj_linear[part] = nn.Linear(3, 64)
            self.gcn_modules[part], channels = chain(64, "spatial", (1, kernels), adjacency.clone(), True)
            self.fusion_gcn_modules[part], _ = chain(channels, "temporal", (5, kernels), adjacency, True)
        for modules in (self.gcn_modules, self.fusion_gcn_modules, self.proj_linear):
            modules["left"] = modules["right"]
        self.part_para = nn.Parameter(torch.zeros(1024))
        self.pose_proj = nn.Linear(1024, 768)

    def forward(self, parts):
        streams = []
        anchor = {"left": -2, "right": -1, "face_all": 0}
        for part in self.modes:
            projected = self.proj_linear[part](parts[part]).permute(0, 3, 1, 2)
            spatial = self.gcn_modules[part](projected)
            if part == "body":
                body = spatial
            else:
                spatial = spatial + body[..., anchor[part]].unsqueeze(-1)
            temporal = self.fusion_gcn_modules[part](spatial)
            streams.append(temporal.mean(-1).transpose(1, 2))
        return self.pose_proj(torch.cat(streams, dim=-1) + self.part_para)

    @torch.inference_mode()
    def features(self, inputs):
        device = self.part_para.device
        parts = {name: inputs[name].to(device=device, dtype=torch.float32) for name in self.modes}
        sequence = self(parts)[0].cpu().numpy()
        # Preserve order as well as short-lived activations over the complete clip.
        half = max(1, len(sequence) // 2)
        pooled = [sequence.mean(0), np.quantile(sequence, .85, axis=0),
                  sequence[:half].mean(0), sequence[len(sequence)//2:].mean(0)]
        return np.concatenate(pooled).astype(np.float32)


def load_encoder(path: Path, source: Path, device="cpu"):
    if sha256_file(path) != BASE_SHA:
        raise ValueError("WLASL checkpoint does not match the published SHA256.")
    sys.path.insert(0, str(source))
    try:
        from stgcn_layers import Graph, get_stgcn_chain
    finally:
        sys.path.pop(0)
    module = WordEncoder(Graph, get_stgcn_chain)
    with torch.serialization.safe_globals([argparse.Namespace]):
        state = torch.load(path, mmap=True, map_location="cpu", weights_only=True)["model"]
    visual = {k: v for k, v in state.items() if not k.startswith("mt5_model.")}
    module.load_state_dict(visual, strict=True)
    return module.to(device).requires_grad_(False).eval()


def unit_rows(x):
    return x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-8)


@dataclass
class WordHead:
    metadata: dict
    center: np.ndarray
    scale: np.ndarray
    coef: np.ndarray
    prototypes: np.ndarray

    def scores(self, features):
        x = unit_rows((np.atleast_2d(features) - self.center) / self.scale)
        return x @ self.coef, x @ self.prototypes.T

    def predict(self, features):
        logits, cosine = self.scores(features)
        ranking = np.argsort(-logits, axis=1, kind="stable")[0]
        first, second = ranking[:2]
        margin = float(logits[0, first] - logits[0, second])
        similarity = float(cosine[0, first])
        accepted = margin >= self.metadata["min_margin"] and similarity >= self.metadata["min_similarity"]
        label = self.metadata["labels"][first]
        return {"decision": "recognized" if accepted else "unknown",
                "label_id": label["id"] if accepted else None,
                "text": label["text"] if accepted else "",
                "margin": margin, "similarity": similarity}

    def save(self, path):
        # Install by atomic rename so the web worker can never load a partial file.
        import tempfile
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
            tmp = Path(stream.name)
            try:
                np.savez_compressed(stream, metadata=np.asarray(json.dumps(self.metadata)),
                                    center=self.center, scale=self.scale, coef=self.coef,
                                    prototypes=self.prototypes)
                stream.close()
                tmp.replace(path)
            finally:
                tmp.unlink(missing_ok=True)

    @classmethod
    def load(cls, path):
        with np.load(path, allow_pickle=False) as data:
            head = cls(json.loads(data["metadata"].item()), *(data[k] for k in
                       ("center", "scale", "coef", "prototypes")))
        meta = head.metadata
        labels = meta["labels"]
        if (meta["feature_version"] != FEATURE_VERSION or meta["base_sha256"] != BASE_SHA
                or len(labels) < 2 or len({item["id"] for item in labels}) != len(labels)
                or not all(isinstance(item["text"], str) and item["text"].strip() for item in labels)):
            raise ValueError("Incompatible project vocabulary head or labels.")
        expected = [(FEATURE_SIZE,), (FEATURE_SIZE,), (FEATURE_SIZE, len(labels)), (len(labels), FEATURE_SIZE)]
        arrays = [head.center, head.scale, head.coef, head.prototypes]
        if (any(v.shape != s or not np.isfinite(v).all() for v, s in zip(arrays, expected))
                or np.any(head.scale <= 0) or not np.isfinite([meta["min_margin"], meta["min_similarity"]]).all()):
            raise ValueError("Invalid project vocabulary weights or thresholds.")
        return head

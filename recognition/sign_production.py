"""Build a short, silent ASL avatar clip from an external pose dictionary."""
from importlib.util import find_spec
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from recognition.english_grammar import (
    SUBJECT_COPULAS, load_english_tagger, rewrite_statement, rewrite_wh_question, tagger_path,
)

WORD = re.compile(r"[^\W_]+(?:'[^\W_]+)*")
POSE_NAME = re.compile(r"[a-z0-9]+(?:[ '’-][a-z0-9]+)*")
COMPACT_COPULAS = {
    subject + copula: (subject, copula)
    for subject, copulas in SUBJECT_COPULAS.items() for copula in copulas
}
# Match whole tokens only. Targets use existing motion labels or sign sequences.
ABBREVIATIONS = {
    "thx": "thank you", "tks": "thank you", "ty": "thank you", "thanks": "thank you",
    "pls": "please", "plz": "please", "sry": "sorry",
    "bday": "birthday", "hbd": "happy birthday",
    "hw": "homework", "hmwk": "homework", "appt": "appointment",
    "dr": "doctor", "doc": "doctor", "prof": "professor",
    "msg": "message", "txt": "text", "info": "information", "pic": "picture",
    "bc": "because", "bcs": "because", "cuz": "because",
    "rn": "right now", "np": "no problem", "yw": "you welcome",
    "idk": "i not know", "idc": "i not care", "nvm": "never mind",
    "brb": "i right back", "gtg": "i have to go", "g2g": "i have to go",
    "omw": "on my way", "fyi": "for your information",
}
PUNCTUATION = str.maketrans("‘’＇。！？．，；：…", "'''.!?.,;:.")
FPS = 30
TRANSITION_FRAMES = 10
MAX_SIGNS = 16
MAX_FRAMES = 18 * FPS
BUNDLED_POSE_DIRECTORY = Path(__file__).resolve().parent / "avatar_poses"
LOCAL_POSE_DIRECTORY = Path(__file__).resolve().parents[1] / "outputs" / "local-asl-poses"


def pose_directory(runtime):
    configured = os.environ.get("SIGNBRIDGE_POSES")
    if configured:
        return Path(configured).expanduser()
    installed = runtime / "sign-production" / "Pose"
    if installed.is_dir():
        return installed
    return Path.home() / "Downloads" / "SignBridge-main" / "Pose"


def compact_dictionary(dictionary):
    """Index joined spellings, omitting collisions that cannot be resolved."""
    spellings = {}
    for label in dictionary:
        words = tuple(label.split())
        joined = "".join(words)
        if len(joined) < 2:
            continue
        if joined not in spellings:
            spellings[joined] = words
        elif spellings[joined] != words:
            spellings[joined] = None
    return spellings


def expand_word(word, dictionary, spellings, max_length, tag):
    if word in dictionary:
        return (word,)
    if word in spellings:
        return spellings[word] or (word,)
    if word in ABBREVIATIONS:
        return ABBREVIATIONS[word].split()
    for prefix, head in COMPACT_COPULAS.items():
        tail = word.removeprefix(prefix)
        if tail == word or len(tail) < 2 or not tail.isascii() or not tail.isalpha():
            continue
        candidates = [(*head, tail)]
        for article in ("an", "a"):
            noun = tail.removeprefix(article)
            if noun != tail and noun in dictionary:
                candidates.append((*head, article, noun))
        for tokens in reversed(candidates):
            if rewrite_statement(list(tokens), dictionary, tag) != list(tokens):
                return tokens

    # Prefer the fewest dictionary entries. If two best splits disagree, keep
    # the original input so the existing missing-motion message names it.
    best = {len(word): (0, ())}
    for start in range(len(word) - 2, -1, -1):
        for end in range(start + 2, min(len(word), start + max_length) + 1):
            prefix = spellings.get(word[start:end])
            tail = best.get(end)
            if not prefix or tail is None:
                continue
            count, suffix = tail
            candidate = prefix + suffix if suffix is not None else None
            current = best.get(start)
            if current is None or count + 1 < current[0]:
                best[start] = (count + 1, candidate)
            elif count + 1 == current[0] and candidate != current[1]:
                best[start] = (count + 1, None)
    return best.get(0, (0, None))[1] or (word,)


def expand_clause(clause, dictionary, spellings, max_length, tag):
    words = WORD.findall(clause)
    if " ".join(words) in dictionary:
        return words
    return [
        part for word in words
        for part in expand_word(word, dictionary, spellings, max_length, tag)
    ]


def production_words(text, dictionary, tag):
    """Normalize punctuation, recover joined words and map supported clauses."""
    spellings = compact_dictionary(dictionary)
    max_length = max(map(len, spellings), default=0)
    sentences = re.split(r"([.!?\n]+)", text.lower().translate(PUNCTUATION))
    for index in range(0, len(sentences), 2):
        clauses = [
            expand_clause(clause, dictionary, spellings, max_length, tag)
            for clause in re.split(r"[,;:]+", sentences[index])
        ]
        terminator = sentences[index + 1] if index + 1 < len(sentences) else ""
        words = [word for clause in clauses for word in clause]
        question = rewrite_wh_question(words, dictionary, tag)
        if question != words:
            yield question
            continue
        if "?" in terminator:
            yield from (rewrite_wh_question(clause, dictionary, tag) for clause in clauses)
            continue
        # A pause inside a single copula clause should not stop its rewrite.
        rewritten = rewrite_statement(words, dictionary, tag)
        if rewritten != words:
            yield rewritten
        else:
            for clause in clauses:
                question = rewrite_wh_question(clause, dictionary, tag)
                yield question if question != clause else rewrite_statement(clause, dictionary, tag)


def gloss_sequence(text, dictionary, tag=None):
    labels, missing = [], []
    longest = max((len(label.split()) for label in dictionary), default=0)
    for words in production_words(text, dictionary, tag):
        start = 0
        while start < len(words):
            for end in range(min(start + longest, len(words)), start, -1):
                label = " ".join(words[start:end])
                if label in dictionary:
                    labels.append(label)
                    start = end
                    break
            else:
                missing.append(words[start])
                start += 1
    if missing:
        raise ValueError("No ASL motion found for: " + ", ".join(dict.fromkeys(missing)) + ". Try a shorter phrase.")
    if not labels:
        raise ValueError("Enter a short English phrase, such as “Thank you”.")
    if len(labels) > MAX_SIGNS:
        raise ValueError(f"Use at most {MAX_SIGNS} signs at a time.")
    return labels


class SignProduction:
    def __init__(self, runtime):
        runtime = Path(runtime)
        self.english_tagger_path = tagger_path(runtime)
        self.dictionary = {}
        for folder in (pose_directory(runtime), BUNDLED_POSE_DIRECTORY, LOCAL_POSE_DIRECTORY):
            for path in sorted(folder.glob("*.json")):
                label = path.stem.lower()
                if POSE_NAME.fullmatch(label) and path.is_file():
                    self.dictionary.setdefault(label, path)

    @property
    def available(self):
        return (bool(self.dictionary) and self.english_tagger_path.is_file()
                and all(find_spec(name) for name in ("cv2", "numpy", "imageio_ffmpeg", "nltk")))

    def render(self, text):
        tag = load_english_tagger(self.english_tagger_path)
        labels = gloss_sequence(text, self.dictionary, tag)

        import imageio_ffmpeg
        import numpy as np
        from recognition.vendor.andrea_signbridge.animation import HumanoidRenderer, PoseLoader

        loader = PoseLoader(source_fps=FPS, target_fps=FPS)
        renderer = HumanoidRenderer()
        segments = []
        total_frames = TRANSITION_FRAMES * (len(labels) - 1)
        for label in labels:
            matrix, joints = loader.load_sequence(str(self.dictionary[label]))
            if matrix is None:
                raise RuntimeError("A matching pose file contains no usable motion.")
            total_frames += len(matrix)
            if total_frames > MAX_FRAMES:
                raise ValueError("The animation exceeds 18 seconds. Try a shorter phrase.")
            segments.append((label, matrix, joints))

        with TemporaryDirectory(prefix="signbridge-avatar-") as directory:
            output = Path(directory) / "asl.mp4"
            command = [
                imageio_ffmpeg.get_ffmpeg_exe(), "-nostdin", "-loglevel", "error",
                "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{renderer.w}x{renderer.h}",
                "-r", str(FPS), "-i", "pipe:0", "-an", "-c:v", "libx264", "-threads", "2",
                "-preset", "veryfast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(output),
            ]
            with subprocess.Popen(command, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL) as encoder:
                try:
                    previous = None
                    for label, matrix, joints in segments:
                        if previous is not None:
                            for alpha in np.linspace(0, 1, TRANSITION_FRAMES + 2)[1:-1]:
                                between = previous * (1 - alpha) + matrix[0] * alpha
                                self._write_frame(encoder.stdin, renderer, joints, between, "...")
                        for frame in matrix:
                            self._write_frame(encoder.stdin, renderer, joints, frame, label)
                        previous = matrix[-1]
                    encoder.stdin.close()
                    if encoder.wait(timeout=15):
                        raise RuntimeError("The MP4 encoder failed.")
                finally:
                    if encoder.poll() is None:
                        encoder.kill()
            return output.read_bytes()

    @staticmethod
    def _write_frame(stream, renderer, joints, matrix, label):
        canvas = renderer.create_canvas()
        renderer.draw_frame(canvas, dict(zip(joints, matrix)), pose_name=label)
        stream.write(canvas.tobytes())

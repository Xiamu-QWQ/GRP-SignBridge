"""Build a short, silent ASL avatar clip from an external pose dictionary."""
from importlib.util import find_spec
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

WORD = re.compile(r"[^\W_]+(?:'[^\W_]+)*")
POSE_NAME = re.compile(r"[a-z0-9]+(?:[ '’-][a-z0-9]+)*")
COPULA_CLAUSE = re.compile(r"(i|you|he|she|it|we|they)(\s+(?:am|is|are)|'m|'s|'re)\s+(an?\s+)?([a-z]+)")
SUBJECT_COPULAS = {
    "i": {"am", "'m"},
    "you": {"are", "'re"},
    "he": {"is", "'s"},
    "she": {"is", "'s"},
    "it": {"is", "'s"},
    "we": {"are", "'re"},
    "they": {"are", "'re"},
}
STATES = {
    "afraid", "angry", "busy", "cold", "fine", "happy", "hot", "hungry",
    "okay", "ready", "sad", "sick", "sorry", "thirsty", "tired",
}
ROLES = {"child", "doctor", "engineer", "friend", "nurse", "parent", "student", "teacher", "worker"}
PUNCTUATION = str.maketrans("‘’＇。！？．，；：…", "'''.!?.,;:.")
FPS = 30
TRANSITION_FRAMES = 10
MAX_SIGNS = 16
MAX_FRAMES = 18 * FPS


def pose_directory(runtime):
    configured = os.environ.get("SIGNBRIDGE_POSES")
    if configured:
        return Path(configured).expanduser()
    installed = runtime / "sign-production" / "Pose"
    if installed.is_dir():
        return installed
    return Path.home() / "Downloads" / "SignBridge-main" / "Pose"


def compact_copulas():
    predicates = [(state,) for state in STATES]
    predicates.extend(("an" if role[0] in "aeiou" else "a", role) for role in ROLES)
    forms = {}
    for subject, copulas in SUBJECT_COPULAS.items():
        for copula in copulas:
            head = (subject + copula,) if copula.startswith("'") else (subject, copula)
            for predicate in predicates:
                words = head + predicate
                forms["".join(words)] = words
    return forms


COMPACT_COPULAS = compact_copulas()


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


def expand_word(word, dictionary, spellings, max_length):
    if word in dictionary:
        return (word,)
    if word in COMPACT_COPULAS:
        return COMPACT_COPULAS[word]
    if word in spellings:
        return spellings[word] or (word,)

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


def rewrite_copula(words, dictionary):
    sentence = " ".join(words)
    if sentence not in dictionary:
        match = COPULA_CLAUSE.fullmatch(sentence)
        if match:
            subject, copula, article, predicate = match.groups()
            if copula.strip() in SUBJECT_COPULAS[subject] and predicate in (ROLES if article else STATES):
                return [subject, predicate]
    return words


def production_words(text, dictionary):
    """Normalize punctuation, recover joined words and map supported clauses."""
    spellings = compact_dictionary(dictionary)
    max_length = max(map(len, spellings), default=0)
    sentences = re.split(r"([.!?\n]+)", text.lower().translate(PUNCTUATION))
    for index in range(0, len(sentences), 2):
        clauses = [
            [part for word in WORD.findall(clause) for part in expand_word(word, dictionary, spellings, max_length)]
            for clause in re.split(r"[,;:]+", sentences[index])
        ]
        terminator = sentences[index + 1] if index + 1 < len(sentences) else ""
        if "?" in terminator:
            yield from clauses
            continue
        # A pause inside a single copula clause should not stop its rewrite.
        words = [word for clause in clauses for word in clause]
        rewritten = rewrite_copula(words, dictionary)
        if rewritten != words:
            yield rewritten
        else:
            yield from (rewrite_copula(clause, dictionary) for clause in clauses)


def gloss_sequence(text, dictionary):
    labels, missing = [], []
    longest = max((len(label.split()) for label in dictionary), default=0)
    for words in production_words(text, dictionary):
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
        folder = pose_directory(Path(runtime))
        self.dictionary = {
            path.stem.lower(): path
            for path in sorted(folder.glob("*.json"))
            if POSE_NAME.fullmatch(path.stem.lower()) and path.is_file()
        }

    @property
    def available(self):
        return bool(self.dictionary) and all(find_spec(name) for name in ("cv2", "numpy", "imageio_ffmpeg"))

    def render(self, text):
        labels = gloss_sequence(text, self.dictionary)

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

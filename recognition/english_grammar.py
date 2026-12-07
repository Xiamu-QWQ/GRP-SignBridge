"""Rewrite supported English clause patterns before matching ASL motions."""
from functools import lru_cache
from hashlib import file_digest
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile


SUBJECT_COPULAS = {
    "i": {"am", "'m"},
    "you": {"are", "'re"},
    "he": {"is", "'s"},
    "she": {"is", "'s"},
    "it": {"is", "'s"},
    "we": {"are", "'re"},
    "they": {"are", "'re"},
}
COPULA_FORMS = set().union(*SUBJECT_COPULAS.values())
NEGATION = {"not", "no", "never", "neither", "nor"}
NEGATIVE_CONTRACTIONS = {"don't": "do", "doesn't": "does", "isn't": "is", "aren't": "are"}
WH_WORDS = {"who", "what", "where", "when", "why", "how"}
ADJECTIVES = {"JJ", "JJR", "JJS"}
NOUNS = {"NN", "NNS", "NNP", "NNPS"}
DETERMINERS = {"DT", "PRP$"}
TAGGER = "averaged_perceptron_tagger_eng"
TAGGER_SHA256 = "6025f530624335c67d6547d44757b357b4e79bae030a0383e9887a92c1718f0b"
TAGGER_URL = f"https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/taggers/{TAGGER}.zip"


def tagger_path(runtime):
    return runtime / "sign-production" / f"{TAGGER}.zip"


def install_english_tagger(runtime):
    target = tagger_path(runtime)
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.is_file():
        with target.open("rb") as stream:
            if file_digest(stream, "sha256").hexdigest() == TAGGER_SHA256:
                return target
    with TemporaryDirectory(dir=target.parent) as staging:
        archive = Path(staging) / target.name
        subprocess.run([
            "curl", "--fail", "--silent", "--show-error", "--location",
            "--proto", "=https", "--connect-timeout", "15", "--max-time", "90",
            "--max-filesize", "1600000", "--output", archive, TAGGER_URL,
        ], check=True)
        with archive.open("rb") as stream:
            if file_digest(stream, "sha256").hexdigest() != TAGGER_SHA256:
                raise ValueError("English POS model checksum mismatch.")
        archive.replace(target)
    return target


@lru_cache(maxsize=2)
def load_english_tagger(path):
    from nltk.tag.perceptron import PerceptronTagger

    with ZipFile(path) as archive:
        model = [json.loads(archive.read(f"{TAGGER}/{TAGGER}.{part}.json"))
                 for part in ("weights", "tagdict", "classes")]
    return PerceptronTagger.decode_json_obj(model).tag


def noun_phrase(tags):
    """A simple noun phrase with optional determiner and adjective modifiers."""
    if tags and tags[0] in DETERMINERS:
        tags = tags[1:]
    return bool(tags) and tags[-1] in NOUNS and all(tag in ADJECTIVES | NOUNS for tag in tags[:-1])


def adjective_phrase(words, tags, tag):
    if not tags or any(part != "RB" for part in tags[:-1]):
        return False
    if tags[-1] in ADJECTIVES:
        return True
    # A participial complement can express a state or a passive action.
    # A linking verb or a degree modifier can expose an adjectival reading.
    if tags[-1] == "VBN":
        word = words[-1]
        return (tag(["I", "feel", word, "."])[2][1] in ADJECTIVES
                or tag(["I", "am", "too", word, "."])[3][1] in ADJECTIVES)
    if tags == ["RB"]:
        # Some predicative adjectives (e.g. "okay") are tagged adverbially.
        return tag(["a", words[-1], "person", "."])[1][1] in ADJECTIVES
    return False


def word_tags(words, tag):
    tokens = ["I" if token == "i" else token for token in words]
    return [classification for _, classification in tag(tokens + ["."])][:-1]


def agrees(subject, tags, form, singular, plural):
    if len(subject) == 1 and subject[0] in SUBJECT_COPULAS:
        if singular == "is":
            return form in SUBJECT_COPULAS[subject[0]]
        return form == (singular if subject[0] in {"he", "she", "it"} else plural)
    if not noun_phrase(tags):
        return False
    expected = plural if tags[-1] in {"NNS", "NNPS"} else singular
    contracted = {"is": "'s", "are": "'re"}.get(expected)
    return form == expected or form == contracted


def rewrite_statement(words, dictionary, tag):
    if tag is None or " ".join(words) in dictionary:
        return words

    tokens = []
    for word in words:
        if word in NEGATIVE_CONTRACTIONS:
            tokens.extend((NEGATIVE_CONTRACTIONS[word], "not"))
        else:
            tokens.append(word)
    if NEGATION.intersection(tokens) - {"not"} or tokens.count("not") > 1:
        return words
    if not COPULA_FORMS.intersection(tokens):
        for index, word in enumerate(tokens[:-1]):
            if word.endswith(("'m", "'s", "'re")):
                root, suffix = word.rsplit("'", 1)
                tokens[index:index + 1] = [root, "'" + suffix]
                break

    index = next((index for index, word in enumerate(tokens)
                  if word in COPULA_FORMS | {"do", "does"}), 0)
    if index == 0 or index == len(tokens) - 1:
        return words
    subject = [word.lower() for word in tokens[:index]]
    form = tokens[index]
    predicate = tokens[index + 1:]
    negative = predicate[:1] == ["not"]
    if ("not" in tokens) != negative:
        return words
    if negative:
        predicate = predicate[1:]
    if not predicate:
        return words

    if form in {"do", "does"}:
        tags = word_tags(tokens, tag)
        subject_tags = tags[:index]
        if not negative or not agrees(subject, subject_tags, form, "does", "do"):
            return words
        first_tag = tags[index + 2]
        if first_tag != "VB" and (
            first_tag not in {"IN", "VBP"} or word_tags(["you", "can", *predicate], tag)[2] != "VB"
        ):
            return words
        return [*subject, "not", *predicate]

    if COPULA_FORMS.intersection(predicate):
        return words
    tags = word_tags([*subject, form, *predicate], tag)
    subject_tags, predicate_tags = tags[:index], tags[index + 1:]
    if not agrees(subject, subject_tags, form, "is", "are"):
        return words

    prefix = [*subject, "not"] if negative else subject
    if adjective_phrase(predicate, predicate_tags, tag):
        if predicate[-1] == "okay" and "okay" not in dictionary and "ok" in dictionary:
            predicate[-1] = "ok"
        return prefix + predicate
    if predicate_tags[0] in DETERMINERS and noun_phrase(predicate_tags):
        return prefix + (predicate[1:] if predicate[0] in {"a", "an"} else predicate)
    return words


def rewrite_wh_question(words, dictionary, tag):
    """Preserve the question word in supported inverted copular questions."""
    if (tag is None or len(words) < 3 or words[0] not in WH_WORDS
            or words[1] not in {"am", "is", "are"} or " ".join(words) in dictionary):
        return words

    question, form, *rest = words
    # In “where is the bathroom”, the noun phrase is the whole subject.
    if agrees(rest, word_tags(rest, tag), form, "is", "are"):
        return [*(rest[1:] if rest[0] in {"a", "an", "the"} else rest), question]

    # In “why are you late”, the subject precedes a separate complement.
    for boundary in range(1, len(rest)):
        candidate = [*rest[:boundary], form, *rest[boundary:]]
        simplified = rewrite_statement(candidate, dictionary, tag)
        if simplified != candidate:
            return [*simplified, question]
    return words

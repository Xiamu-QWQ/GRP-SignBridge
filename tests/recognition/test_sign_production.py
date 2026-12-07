import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from recognition.sign_production import SignProduction, gloss_sequence as match_glosses, production_words


def example_tags(tokens):
    """Provide predictable Penn tags to test the grammar apart from the model."""
    tags = dict.fromkeys(
        ("happy", "fine", "ok", "ready", "hungry", "calm", "comfortable", "proud"), "JJ"
    )
    tags.update({
        "a": "DT", "an": "DT", "my": "PRP$", "very": "RB", "okay": "RB",
        "running": "VBG", "loved": "VBN", "bored": "VBN", "tired": "VBN", "right": "RB",
        "the": "DT", "your": "PRP$", "understand": "VB", "want": "VB", "like": "IN",
    })
    if "feel" in tokens:
        tags["tired"] = "JJ"
    if "too" in tokens:
        tags["bored"] = "JJ"
    if "can" in tokens:
        tags["like"] = "VB"
    if tokens[:1] == ["a"]:
        tags["okay"] = "JJ"
    return [(token, tags.get(token, "NN")) for token in tokens]


def gloss_sequence(text, dictionary):
    return match_glosses(text, dictionary, example_tags)


class SignProductionGrammarTests(unittest.TestCase):
    dictionary = {
        "i", "you", "we", "she", "happy", "fine", "ok", "ready", "student", "tired",
        "hello", "please", "repeat", "thank you", "right", "not", "running",
    }

    def test_local_poses_fill_in_missing_labels_without_replacing_base_motions(self):
        with TemporaryDirectory() as work:
            root = Path(work)
            base, bundled, local = root / "base", root / "bundled", root / "local"
            base.mkdir()
            bundled.mkdir()
            local.mkdir()
            for path in (base / "happy.json", bundled / "hungry.json", local / "happy.json",
                         local / "hungry.json", local / "goodbye.json"):
                path.write_text("{}", encoding="utf-8")
            with (
                patch("recognition.sign_production.pose_directory", return_value=base),
                patch("recognition.sign_production.BUNDLED_POSE_DIRECTORY", bundled),
                patch("recognition.sign_production.LOCAL_POSE_DIRECTORY", local),
            ):
                service = SignProduction(root)
            self.assertEqual(service.dictionary, {
                "happy": base / "happy.json",
                "hungry": bundled / "hungry.json",
                "goodbye": local / "goodbye.json",
            })

    def test_affirmative_copula_and_contractions(self):
        cases = {
            "I am happy.": ["i", "happy"],
            "i am ok": ["i", "ok"],
            "I’m OK!": ["i", "ok"],
            "I’m fine!": ["i", "fine"],
            "We’re ready.": ["we", "ready"],
            "She's a student.": ["she", "student"],
            "Thank you! I am tired.": ["thank you", "i", "tired"],
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(gloss_sequence(text, self.dictionary), expected)

    def test_full_phrase_motion_takes_priority(self):
        dictionary = self.dictionary | {"i am happy"}
        self.assertEqual(gloss_sequence("I am happy", dictionary), ["i am happy"])

    def test_uses_contextual_word_classes_for_new_complements(self):
        dictionary = self.dictionary | {"am", "calm", "pilot", "artist", "my", "dog", "very", "comfortable"}
        cases = {
            "I am calm": ["i", "calm"],
            "I am okay": ["i", "ok"],
            "I am a pilot": ["i", "pilot"],
            "I am very comfortable": ["i", "very", "comfortable"],
            "My dog is calm": ["my", "dog", "calm"],
            "iamanartist!": ["i", "artist"],
            "iamcalm!": ["i", "calm"],
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(gloss_sequence(text, dictionary), expected)

    def test_unmatched_sentence_patterns_keep_the_verb(self):
        cases = {
            "I am running": ["i", "am", "running"],
            "I am loved": ["i", "am", "loved"],
            "I am not running": ["i", "am", "not", "running"],
            "Are you calm": ["are", "you", "calm"],
            "You are calm?": ["you", "are", "calm"],
            "I are calm": ["i", "are", "calm"],
            "I am work": ["i", "am", "work"],
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                clauses = list(filter(None, production_words(text, self.dictionary, example_tags)))
                self.assertEqual(clauses, [expected])

    def test_unsupported_grammar_is_not_simplified(self):
        for text in ("Are you happy?", "I am happy, right?", "I'm running.", "I are happy."):
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    gloss_sequence(text, self.dictionary)

    def test_missing_state_reports_the_missing_motion(self):
        with self.assertRaisesRegex(ValueError, "No ASL motion found for: hungry"):
            gloss_sequence("I am hungry", self.dictionary)

    def test_joined_words_prefer_full_phrase_tracks(self):
        for text in ("Thank you", "thankyou", "THANKYOU！", "thank-you"):
            with self.subTest(text=text):
                self.assertEqual(gloss_sequence(text, self.dictionary), ["thank you"])
        self.assertEqual(gloss_sequence("hellothankyou", self.dictionary), ["hello", "thank you"])
        self.assertEqual(gloss_sequence("pleaserepeat", self.dictionary), ["please", "repeat"])

    def test_abbreviations_use_existing_motions(self):
        dictionary = self.dictionary | {"sorry", "know", "birthday", "message", "me"}
        cases = {
            "THX！": ["thank you"],
            "plz repeat": ["please", "repeat"],
            "Sry, IDK.": ["sorry", "i", "not", "know"],
            "HBD!": ["happy", "birthday"],
            "Msg me": ["message", "me"],
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(gloss_sequence(text, dictionary), expected)

    def test_abbreviations_do_not_override_exact_motions_or_substrings(self):
        dictionary = self.dictionary | {"ty", "thx a lot"}
        self.assertEqual(gloss_sequence("TY", dictionary), ["ty"])
        self.assertEqual(gloss_sequence("thx a lot", dictionary), ["thx a lot"])
        with self.assertRaisesRegex(ValueError, "nthx"):
            gloss_sequence("nthx", dictionary)

    def test_ambiguous_joined_words_are_reported(self):
        dictionary = {"ab", "abc", "cde", "de"}
        with self.assertRaisesRegex(ValueError, "No ASL motion found for: abcde"):
            gloss_sequence("abcde", dictionary)
        self.assertEqual(gloss_sequence("abcde", dictionary | {"abcde"}), ["abcde"])

    def test_punctuation_and_joined_words_with_copulas(self):
        cases = {
            "iamhappy!": ["i", "happy"],
            "iamok!": ["i", "ok"],
            "“I’m fine！”": ["i", "fine"],
            "I am，happy。": ["i", "happy"],
            "I am happy, thankyou!": ["i", "happy", "thank you"],
            "Hello；I am a student。": ["hello", "i", "student"],
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(gloss_sequence(text, self.dictionary), expected)

    def test_punctuation_does_not_turn_questions_or_negation_into_affirmations(self):
        for text in ("I am happy，right？", "iamhappy？"):
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    gloss_sequence(text, self.dictionary)

    def test_participial_adjective_uses_context(self):
        self.assertEqual(gloss_sequence("I am bored.", self.dictionary | {"bored"}), ["i", "bored"])

    def test_negative_rewrite_keeps_not(self):
        dictionary = self.dictionary | {"understand", "want", "help", "like"}
        cases = {
            "I am，not happy。": ["i", "not", "happy"],
            "I’m not happy": ["i", "not", "happy"],
            "You aren’t ready": ["you", "not", "ready"],
            "I don’t understand": ["i", "not", "understand"],
            "I do not want help": ["i", "not", "want", "help"],
            "She doesn’t like you": ["she", "not", "like", "you"],
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(gloss_sequence(text, dictionary), expected)

    def test_wh_copula_retains_question_word(self):
        dictionary = self.dictionary | {"how", "where", "what", "bathroom", "your", "name"}
        cases = {
            "How are you?": ["you", "how"],
            "Where is the bathroom?": ["bathroom", "where"],
            "What is your name": ["your", "name", "what"],
            "Hello, how are you?": ["hello", "you", "how"],
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(gloss_sequence(text, dictionary), expected)
        self.assertEqual(
            gloss_sequence("How are you?", dictionary | {"how are you"}),
            ["how are you"],
        )

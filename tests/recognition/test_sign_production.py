import unittest

from recognition.sign_production import gloss_sequence


class SignProductionGrammarTests(unittest.TestCase):
    dictionary = {
        "i", "you", "we", "she", "happy", "fine", "ready", "student", "tired",
        "hello", "please", "repeat", "thank you", "right", "not", "running",
    }

    def test_affirmative_copula_and_contractions(self):
        cases = {
            "I am happy.": ["i", "happy"],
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

    def test_unsupported_grammar_is_not_simplified(self):
        for text in ("I am not happy.", "Are you happy?", "I am happy, right?", "I'm running.", "I are happy."):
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

    def test_ambiguous_joined_words_are_reported(self):
        dictionary = {"ab", "abc", "cde", "de"}
        with self.assertRaisesRegex(ValueError, "No ASL motion found for: abcde"):
            gloss_sequence("abcde", dictionary)
        self.assertEqual(gloss_sequence("abcde", dictionary | {"abcde"}), ["abcde"])

    def test_punctuation_and_joined_words_with_copulas(self):
        cases = {
            "iamhappy!": ["i", "happy"],
            "“I’m fine！”": ["i", "fine"],
            "I am，happy。": ["i", "happy"],
            "I am happy, thankyou!": ["i", "happy", "thank you"],
            "Hello；I am a student。": ["hello", "i", "student"],
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(gloss_sequence(text, self.dictionary), expected)

    def test_punctuation_does_not_turn_questions_or_negation_into_affirmations(self):
        for text in ("I am happy，right？", "iamhappy？", "I am，not happy。"):
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    gloss_sequence(text, self.dictionary)

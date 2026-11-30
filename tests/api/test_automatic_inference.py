"""Exercise routing at the shared extraction boundary with labelled test doubles."""
import unittest
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import Mock, patch, sentinel

from recognition.service import ASLEngine
from recognition.unisign_adapter import InferenceCancelled


class AutomaticInferenceTests(unittest.TestCase):
    def setUp(self):
        self.engine = ASLEngine()
        self.engine.loader, self.engine.pose = sentinel.loader, sentinel.pose
        self.engine.device, self.engine.dtype, self.engine.model = "cpu", sentinel.dtype, sentinel.model
        self.engine.lock = {"checkpoint": {"sha256": "sentence-weight"}}
        self.engine.vocabulary_status = {"available": True, "revision": "word-weight"}
        self.engine.word_head, self.engine.word_encoder = Mock(), Mock()
        self.engine.word_head.predict.return_value = {
            "decision": "recognized", "label_id": "test-id", "text": "Hello",
            "margin": .30, "similarity": .49,
        }
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        quality = {"frames": 3, "missing_person_frames": 0, "multiple_person_frames": 0, "mean_hand_score": .8}
        self.extract = self.stack.enter_context(patch("recognition.service.extract_pose",
            return_value=({"scores": [1, 1, 1]}, quality)))
        self.prepare = self.stack.enter_context(patch("recognition.service.preprocess_pose",
            return_value=(sentinel.parts, {"selected_frames": 3})))
        self.translate = self.stack.enter_context(patch("recognition.service.translate",
            return_value=("Hello, my name is Alex.", [1, 2, 3])))
        self.progress = Mock()

    def infer(self, mode="auto", cancelled=lambda: False):
        return self.engine.infer(Path("clip.video"), self.progress, cancelled, mode)

    def test_clear_expression_completes_without_running_the_sentence_decoder(self):
        result = self.infer()
        self.assertEqual((result["decision"], result["text"], result["model_revision"]),
                         ("recognized", "Hello", "word-weight"))
        self.translate.assert_not_called()

    def test_uncertain_match_falls_back_with_exactly_the_same_preprocessed_frames(self):
        self.engine.word_head.predict.return_value.update(margin=.04, similarity=.45)
        result = self.infer()
        self.assertEqual((result["decision"], result["text"], result["label_id"]),
                         ("translated", "Hello, my name is Alex.", None))
        self.extract.assert_called_once()
        self.prepare.assert_called_once()
        self.engine.word_encoder.features.assert_called_once_with(sentinel.parts)
        self.assertIs(self.translate.call_args.args[3], sentinel.parts)
        self.assertEqual([call.args[0] for call in self.progress.call_args_list],
                         ["extracting", "recognizing", "translating"])

    def test_rejected_word_cannot_win_on_a_large_margin_alone(self):
        self.engine.word_head.predict.return_value.update(decision="unknown", margin=.8, similarity=.1)
        self.assertEqual(self.infer()["decision"], "translated")

    def test_missing_optional_weights_and_explicit_sentence_use_the_sentence_decoder(self):
        self.assertEqual(self.infer("sentence")["text"], "Hello, my name is Alex.")
        self.engine.vocabulary_status["available"] = False
        self.assertEqual(self.infer()["text"], "Hello, my name is Alex.")
        self.engine.word_encoder.features.assert_not_called()

    def test_cancel_between_models_does_not_start_generation(self):
        cancel = Mock(return_value=False)
        def word_prediction(_features):
            cancel.return_value = True
            return {"decision": "unknown"}
        self.engine.word_head.predict.side_effect = word_prediction
        with self.assertRaises(InferenceCancelled):
            self.infer(cancelled=cancel)
        self.translate.assert_not_called()

"""Stored decision semantics and numerical equivalence to the pinned visual encoder."""
from importlib.util import find_spec
from pathlib import Path
import tempfile
import unittest

from recognition.stage_a import DEFAULT_RUNTIME


@unittest.skipUnless(find_spec("torch") and find_spec("numpy"), "use the recognition environment")
class VocabularyTests(unittest.TestCase):
    def test_saved_decision_rejects_an_ambiguous_clip_without_echoing_a_class(self):
        import numpy as np
        from recognition.train_vocabulary import fit_head
        from recognition.vocabulary import FEATURE_SIZE, WordHead
        x = np.tile(np.array([-1., -.8, .8, 1.])[:, None], (1, FEATURE_SIZE))
        labels = [{"id": "A", "text": "first expression"}, {"id": "B", "text": "second expression"}]
        head = fit_head(labels, x, ["A", "A", "B", "B"], ["self"] * 4)
        head.metadata.update(min_margin=.1, min_similarity=.3)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "head.npz"
            head.save(path)
            loaded = WordHead.load(path)
        self.assertEqual(loaded.predict(x[-1])["text"], "second expression")
        unknown = loaded.predict(loaded.center)
        self.assertEqual((unknown["decision"], unknown["label_id"], unknown["text"]), ("unknown", None, ""))

    @unittest.skipUnless((DEFAULT_RUNTIME / "vocabulary/wlasl_pose_only_islr.pth").is_file() and
                         (DEFAULT_RUNTIME / "vocabulary/wlasl_pose_format.zip").is_file(), "optional WLASL assets")
    def test_visual_features_match_author_forward_before_text_decoding(self):
        import argparse
        import sys
        from unittest.mock import patch
        import zipfile
        import torch
        from recognition.stage_a import read_lock
        from recognition.unisign_adapter import load_preprocessing, preprocess_pose, verify_upstream
        from recognition.vocabulary import BASE_FILE, load_encoder
        from recognition.vocabulary_data import POSE_ARCHIVE, public_cases, public_pose
        torch.set_num_threads(2)
        source = verify_upstream(DEFAULT_RUNTIME, read_lock())
        folder = DEFAULT_RUNTIME / "vocabulary"
        net = load_encoder(folder / BASE_FILE, source)
        case = public_cases(source, [{"id": "word", "text": "Hello"}], "train")[0]
        with zipfile.ZipFile(folder / POSE_ARCHIVE) as z:
            parts, _ = preprocess_pose(public_pose(z, case), load_preprocessing(source), 1024, "uniform", 42)
        with patch.object(sys, "path", [str(source), *sys.path]):
            import models as upstream
        # Stop at the exact shared boundary; neither the tokenizer nor mT5 is used.
        with patch.object(upstream.MT5ForConditionalGeneration, "from_pretrained", return_value=torch.nn.Identity()), \
             patch.object(upstream.T5Tokenizer, "from_pretrained", return_value=None):
            official = upstream.Uni_Sign(argparse.Namespace(rgb_support=False, dataset="WLASL", hidden_dim=256)).eval()
        official.load_state_dict(net.state_dict(), strict=True)
        captured = []
        class ReachedProjection(Exception):
            pass
        def capture(module, args, out):
            captured.append(out.detach())
            raise ReachedProjection
        official.pose_proj.register_forward_hook(capture)
        with torch.inference_mode():
            with self.assertRaises(ReachedProjection):
                official(parts, {"gt_sentence": [""]})
            torch.testing.assert_close(net(parts), captured[0], rtol=0, atol=0)

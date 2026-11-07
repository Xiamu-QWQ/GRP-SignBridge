"""Real FFmpeg crop check: color intervals reveal incorrect seeking or silent truncation."""
from pathlib import Path
import subprocess
import tempfile
import unittest

from api.video import prepare_clip


class TrimTests(unittest.TestCase):
    def test_selected_interval_matches_real_frames(self):
        import cv2
        import imageio_ffmpeg
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'colors.mp4'
            target = Path(directory) / 'trim.mp4'
            subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-loglevel', 'error',
                '-f', 'lavfi', '-i', 'color=red:s=160x120:r=10:d=1',
                '-f', 'lavfi', '-i', 'color=blue:s=160x120:r=10:d=1',
                '-filter_complex', '[0:v][1:v]concat=n=2:v=1:a=0[out]', '-map', '[out]',
                '-c:v', 'libx264', '-y', str(source)], check=True)
            info = prepare_clip(source, target, start_ms=1100, end_ms=1900)
            self.assertEqual(info['frames'], 8)
            cap = cv2.VideoCapture(str(target))
            try:
                count = 0
                while True:
                    ok, frame = cap.read()
                    if not ok:
                        break
                    blue, _, red = frame.mean(axis=(0, 1))
                    self.assertGreater(blue, 200)
                    self.assertLess(red, 30)
                    count += 1
                self.assertEqual(count, 8)
            finally:
                cap.release()
            with self.assertRaisesRegex(ValueError, 'beyond|no decodable'):
                prepare_clip(source, target, start_ms=1900, end_ms=2900)

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class ReelTest(unittest.TestCase):
    def test_reel(self):
        with tempfile.TemporaryDirectory(prefix="test clips ") as folder:
            a, b, out = [Path(folder) / name for name in ("a.mp4", "b.mp4", "out.mp4")]
            ff = ["ffmpeg", "-v", "error", "-f", "lavfi", "-i"]
            subprocess.check_call(ff + ["color=red:s=320x180:d=1", a])
            subprocess.check_call(ff + ["color=blue:s=180x320:d=1", "-f", "lavfi",
                                        "-i", "sine=duration=1", b])
            cmd = [sys.executable, str(Path(__file__).with_name("agent.py")), "render", a, b, "-o", out]
            subprocess.check_call(cmd)
            data = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams",
                                                       "-show_format", "-of", "json", out]))
            video, audio = data["streams"]
            self.assertEqual((video["width"], video["height"], video["codec_name"],
                              audio["codec_name"]), (1080, 1920, "h264", "aac"))
            self.assertAlmostEqual(float(data["format"]["duration"]), 2, delta=0.2)
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)

import json
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path


CLI = Path(__file__).resolve().parents[1] / "frameguide.py"
NS = "{http://www.w3.org/2000/svg}"


class FrameGuide(unittest.TestCase):
    def cli(self, *args):
        return subprocess.run([sys.executable, str(CLI), *args], capture_output=True, text=True)

    def test_uhd_insets(self):
        p = self.cli("--size", "3840x2160", "--json")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(json.loads(p.stdout)["safe_area"],
                         {"x": 192, "y": 108, "width": 3456, "height": 1944})

    def test_vertical_and_fractional_insets_round_inward(self):
        p = self.cli("--size", "1081x1921", "--inset-x", "0.1", "--inset-y", "12.5", "--json")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(json.loads(p.stdout)["safe_area"],
                         {"x": 2, "y": 241, "width": 1077, "height": 1439})

    def test_led_dimensions_and_guides(self):
        p = self.cli("--size", "2280x1080", "--thirds", "--center", "--color", "#E6B14C")
        self.assertEqual(p.returncode, 0, p.stderr)
        root = ET.fromstring(p.stdout)
        self.assertEqual(root.get("viewBox"), "0 0 2280 1080")
        group = root.find(NS + "g")
        self.assertEqual(group.get("fill"), "none")
        self.assertEqual(group.get("stroke"), "#E6B14C")
        self.assertEqual(len(group.findall(NS + "rect")), 1)
        self.assertEqual(len(group.findall(NS + "line")), 6)
        self.assertEqual(group.findall(NS + "line")[-1].get("x1"), "1140")

    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "guide.svg"
            args = ["--size", "1920x1080", "--output", str(path)]
            self.assertEqual(self.cli(*args).returncode, 0)
            original = path.read_bytes()
            self.assertEqual(self.cli(*args, "--center").returncode, 1)
            self.assertEqual(path.read_bytes(), original)

    def test_reject_invalid_input(self):
        for args in (("--size", "0x1080"), ("--size", "10x10", "--color", "red"),
                     ("--size", "10x10", "--inset-x", "50")):
            with self.subTest(args=args):
                self.assertEqual(self.cli(*args).returncode, 2)

    def test_insets_must_leave_pixels(self):
        self.assertEqual(self.cli("--size", "2x2").returncode, 1)
        self.assertEqual(self.cli("--size", "2x2", "--inset-x", "0", "--inset-y", "0").returncode, 0)


if __name__ == "__main__":
    unittest.main()

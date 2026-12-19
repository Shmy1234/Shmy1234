"""Check README images, motion fallbacks and generated banner consistency."""
import re
import unittest
from pathlib import Path
from xml.etree import ElementTree

from banner import build

ROOT = Path(__file__).resolve().parent


class ProfileTests(unittest.TestCase):
    def test_images(self):
        readme = (ROOT / "README.md").read_text(encoding="utf8")
        images = set(re.findall(r'(?:src|srcset)="\./([^"]+)"', readme))
        self.assertEqual(images, {f.name for f in ROOT.glob("*.svg")})
        for name in images:
            with self.subTest(name=name):
                svg = ElementTree.parse(ROOT / name)
                if "-still" in name:
                    original = ElementTree.parse(ROOT / name.replace("-still", ""))
                    self.assertEqual(svg.getroot().get("viewBox"), original.getroot().get("viewBox"))
                    for element in svg.iter():
                        self.assertFalse(element.tag.split("}")[-1].startswith("animate"))

    def test_banners(self):
        for mobile in (False, True):
            for motion in (False, True):
                name = "banner" + ("-mobile" if mobile else "") + ("" if motion else "-still")
                with self.subTest(name=name):
                    image = (ROOT / (name + ".svg")).read_text(encoding="utf8")
                    self.assertEqual(image, "\n".join(build(mobile, motion)) + "\n")
                    self.assertEqual("<animate " in image, motion)


if __name__ == "__main__":
    unittest.main()

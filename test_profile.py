"""Profile checks use only the standard library."""
import re
import unittest
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).parent
README = (ROOT / "README.md").read_text(encoding="utf8")


class ProfileTests(unittest.TestCase):
    def test_assets(self):
        refs = set(re.findall(r'(?:src|srcset)="\./art/([^"]+)"', README))
        self.assertEqual(refs, {p.name for p in (ROOT / "art").glob("*.svg")})
        for name in refs:
            with self.subTest(name=name):
                svg = ElementTree.parse(ROOT / "art" / name)
                ids = {e.get("id") for e in svg.iter()}
                for e in svg.iter():
                    href = e.get("{http://www.w3.org/1999/xlink}href")
                    if href:
                        self.assertIn(href.removeprefix("#"), ids)
                animated = any(e.tag.split("}")[-1].startswith("animate") for e in svg.iter())
                self.assertEqual(animated, name in ("moon.svg", "moon-phone.svg"))

    def test_project_links(self):
        projects = re.findall(r'<a href="https://github.com/Shmy1234/([\w-]+)">', README)
        self.assertEqual(len(projects), 6)
        self.assertEqual(len(set(projects)), 6)
        self.assertEqual(projects[0], "SEC-Document-Copilot")
        for project in projects:
            for suffix in ("", "-phone"):
                self.assertIn(f"./art/{project}{suffix}.svg", README)

    def test_intro(self):
        self.assertIn('alt="Sahil |', README)
        self.assertNotIn("regonda", re.sub(r'href="[^"]*"', "", README).lower())
        self.assertEqual(README.count("prefers-reduced-motion"), 2)


if __name__ == "__main__":
    unittest.main()

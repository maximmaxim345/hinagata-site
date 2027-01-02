"""Check which files and links go into the public site."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class AssemblyTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.out = self.root / "_site"
        self.site = self.root / "source/site"
        for path in ("fonts", "scenes", "media"):
            (self.site / path).mkdir(parents=True)
        for file in (
            "style.css", "logo.svg", "main.js", "lamp.js", "render.js", "photos.js",
            "assemble.sh", "pack-lamp.mjs", "media/lamp.bin.gz", "scenes/model.js",
            "fonts/FiraSans-LICENSE.txt", "robots.txt", "CNAME",
            "../crates/cadara/favicon.svg", "../crates/icara/marks/hinagata.svg",
        ):
            target = self.site / file
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(file)
        self.home = self.site / "index.html"
        self.home.write_text(
            '<link href="app/favicon.svg"><a href="app/">Open</a>'
            '<a href="app/?open=lamp">Lamp</a>'
            '<footer><a href="https://github.com/maximmaxim345/cadara/issues">Issues</a>'
            '<a href="privacy/">Privacy</a>'
            '<a href="impressum/">Impressum</a></footer>'
        )

    def build(self, expected_error=None):
        script = Path(__file__).resolve().parents[1] / "assemble.py"
        run = subprocess.run(
            [sys.executable, "-I", script, self.root / "source", self.out],
            capture_output=True, text=True,
        )
        if expected_error:
            self.assertNotEqual(run.returncode, 0)
            self.assertIn(expected_error, run.stderr)
        else:
            self.assertEqual(run.returncode, 0, run.stderr)

    def test_links_and_files(self):
        (self.root / "source/target").symlink_to(self.root)
        self.build()
        html = (self.out / "index.html").read_text()
        self.assertIn('href="https://cad.hinagata.app/"', html)
        self.assertIn('href="https://cad.hinagata.app/?open=lamp"', html)
        self.assertIn('href="https://github.com/maximmaxim345/hinagata/issues"', html)
        self.assertIn('href="favicon.svg"', html)
        for file in ("mark.svg", "favicon.svg", "fonts/FiraSans-LICENSE.txt",
                     "scenes/model.js", "media/lamp.bin.gz"):
            self.assertTrue((self.out / file).is_file())
        for file in ("assemble.sh", "pack-lamp.mjs", "CNAME", "robots.txt", "app"):
            self.assertFalse((self.out / file).exists())

    def test_version_styles_and_the_whole_module_graph(self):
        self.home.write_text(
            '<link href="style.css"><script>import("./main.js");'
            'const preload = ["lamp.js", `scenes/${name}.js`];</script>'
            '<a href="https://example.org/sample.js">External</a><script src="//cdn.example.org/x.js"></script>'
            + self.home.read_text()
        )
        (self.site / "main.js").write_text('import "./scenes/model.js";')
        (self.site / "scenes/model.js").write_text('import "../lamp.js";')
        self.build()
        ci = Path(__file__).resolve().parents[1]
        subprocess.run([sys.executable, "-I", ci / "impressum.py", self.out, "--preview"],
                       check=True)
        subprocess.run([sys.executable, "-I", ci / "version_assets.py", self.out, "123-2"],
                       check=True)
        html = (self.out / "index.html").read_text()
        for url in ("style.css", "./main.js", "lamp.js", "scenes/${name}.js"):
            self.assertIn(url + "?v=123-2", html)
        self.assertIn('href="https://example.org/sample.js"', html)
        self.assertIn('src="//cdn.example.org/x.js"', html)
        self.assertIn('"./scenes/model.js?v=123-2"', (self.out / "main.js").read_text())
        self.assertIn('"../lamp.js?v=123-2"', (self.out / "scenes/model.js").read_text())
        for page in ("privacy", "datenschutz", "impressum"):
            body = (self.out / page / "index.html").read_text()
            self.assertIn('../style.css?v=123-2', body)
            if page != "impressum":
                self.assertIn('../privacy.css?v=123-2', body)

    def test_privacy_pages(self):
        self.build()
        self.assertTrue((self.out / "privacy.css").is_file())
        for page, lang, other in (("privacy", "en", "datenschutz"), ("datenschutz", "de", "privacy")):
            with self.subTest(page=page):
                html = (self.out / page / "index.html").read_text(encoding="utf-8")
                self.assertIn(f'<html lang="{lang}">', html)
                self.assertIn('<meta name="robots" content="noindex, nosnippet" />', html)
                for link in ("../impressum/", f"../{other}/", "../style.css", "../privacy.css"):
                    self.assertIn(f'href="{link}"', html)
                self.assertNotIn("<script", html)
                self.assertNotIn("mailto:", html)
                self.assertNotIn("@", html)

    def test_missing_privacy_link(self):
        self.home.write_text(self.home.read_text().replace("privacy/", ""))
        self.build("privacy link must be in the footer")

    def test_missing_notice_link(self):
        self.home.write_text(self.home.read_text().replace("impressum/", ""))
        self.build("footer")

    def test_link_outside_site(self):
        (self.site / "media/other").symlink_to(self.root)
        self.build("symbolic links")

    def test_redirected_parent(self):
        crates = self.root / "source/crates"
        crates.rename(self.root / "other")
        crates.symlink_to(self.root / "other")
        self.build("symbolic links")

    def test_missing_brand(self):
        (self.site / "../crates/icara/marks/hinagata.svg").unlink()
        self.build("both marks")

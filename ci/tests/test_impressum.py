"""Exercise the same preview and production commands as site assembly and Pages."""

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "impressum.py"
CONTACT = {
    "IMPRESSUM_NAME": "Test & <Firma> $address",
    "IMPRESSUM_ADDRESS": "Teststraße 1\n00000 Teststadt",
    "IMPRESSUM_EMAIL": "test+mail@example.invalid",
}
MARKER = "Vorschau mit Beispieldaten"


class ImpressumTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.page = self.root / "impressum/index.html"

    def render(self, env, *args, error=None):
        result = subprocess.run(
            [sys.executable, SCRIPT, self.root, *args],
            env=env,
            capture_output=True,
            encoding="utf-8",
        )
        self.assertEqual(result.stdout, "")
        if error:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(error, result.stderr)
            for value in env.values():
                for line in value.splitlines():
                    if line.strip():
                        self.assertNotIn(line, result.stderr)
            self.assertFalse(self.page.exists())
            return
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        html = self.page.read_text(encoding="utf-8")
        self.assertIn('<meta name="robots" content="noindex, nosnippet" />', html)
        return html

    def test_notice_links_to_the_standalone_site(self):
        for html in (self.render({}, "--preview"), self.render(CONTACT)):
            self.assertCountEqual(
                re.findall(r'(?:href|src)="([^"]*)"', html),
                ["../", "../mark.svg", "../favicon.svg", "../style.css",
                 "../datenschutz/", "../privacy/"],
            )

    def test_preview_ignores_environment_and_is_replaced(self):
        preview = self.render({}, "--preview")
        self.assertIn(MARKER, preview)
        self.assertIn("kontakt@beispiel.invalid", preview)
        self.assertEqual(preview, self.render(dict(CONTACT, IMPRESSUM_DETAILS="Test"), "--preview"))
        html = self.render(CONTACT)
        self.assertNotIn(MARKER, html)
        self.assertNotIn("kontakt@beispiel.invalid", html)
        self.assertIn("Test &amp; &lt;Firma&gt; $address", html)
        self.assertIn(CONTACT["IMPRESSUM_ADDRESS"], html)
        self.assertIn(CONTACT["IMPRESSUM_EMAIL"], html)
        self.assertNotIn("mailto:", html)

    def test_optional_details_are_plain_text(self):
        html = self.render(dict(CONTACT, IMPRESSUM_DETAILS='</p><script>\n"Text" & $email'))
        self.assertIn("&lt;/p&gt;&lt;script&gt;\n&quot;Text&quot; &amp; $email", html)

    def test_missing_or_blank_required_secret_removes_preview(self):
        for key in CONTACT:
            for value in (None, "", " \n\t "):
                with self.subTest(key=key, value=value):
                    env = CONTACT.copy()
                    if value is None:
                        del env[key]
                    else:
                        env[key] = value
                    self.render({}, "--preview")
                    self.render(env, error=key)

    def test_sample_values_are_rejected_regardless_of_case_and_whitespace(self):
        for key, value in (
            ("IMPRESSUM_NAME", "ERIKA  Musterfrau"),
            ("IMPRESSUM_ADDRESS", "Beispielweg 1\r\n00000 Musterstadt\r\nDeutschland"),
            ("IMPRESSUM_EMAIL", "kontakt@BEISPIEL.INVALID"),
        ):
            with self.subTest(key=key):
                self.render({**CONTACT, key: value}, error=key)

    def test_preview_marker_cannot_reach_production(self):
        self.render(dict(CONTACT, IMPRESSUM_DETAILS=MARKER), error="preview status")

    def test_bad_email_prints_only_the_setting_name(self):
        for email in (
            "missing-at",
            "two@@example.invalid",
            "test@example.invalid\nmore",
            "kontakt@beispiel.invalid",
        ):
            with self.subTest(email=email):
                self.render(dict(CONTACT, IMPRESSUM_EMAIL=email), error="IMPRESSUM_EMAIL")


if __name__ == "__main__":
    unittest.main()

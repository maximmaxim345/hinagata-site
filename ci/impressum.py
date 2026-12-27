"""Write the public Impressum for Pages, or a fictional example for local builds."""

import argparse
import os
import re
from html import escape
from pathlib import Path
from string import Template

PREVIEW = "Vorschau mit Beispieldaten"
EXAMPLE = {
    "name": "Erika Musterfrau",
    "address": "Beispielweg 1\n00000 Musterstadt\nDeutschland",
    "email": "kontakt@beispiel.invalid",
    "details": "",
}


def matches_example(key, value):
    return value.casefold().split() == EXAMPLE[key].casefold().split()


def public_fields():
    fields = {key: os.environ.get(f"IMPRESSUM_{key.upper()}", "").strip() for key in EXAMPLE}
    for key in ("name", "address", "email"):
        if not fields[key] or matches_example(key, fields[key]):
            raise SystemExit(f"Set IMPRESSUM_{key.upper()} before deploying the site.")
    if not re.fullmatch(r"[^\s@<>]+@[^\s@<>.]+(?:\.[^\s@<>.]+)+", fields["email"]):
        raise SystemExit("IMPRESSUM_EMAIL must contain one email address.")
    return fields


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--preview", action="store_true", help="Use only fictional data.")
    args = parser.parse_args()

    directory = args.root / "impressum"
    if directory.is_symlink():
        raise SystemExit("The Impressum folder must not be a symbolic link.")
    directory.mkdir(parents=True, exist_ok=True)
    page = directory / "index.html"
    # Discard the preview before validating the deployment, even if a secret is missing.
    page.unlink(missing_ok=True)

    fields = EXAMPLE if args.preview else public_fields()
    source = Path(__file__).with_suffix(".html").read_text(encoding="utf-8")
    template = Template(source)
    html = template.substitute(
        preview=PREVIEW if args.preview else "",
        **{key: escape(value) for key, value in fields.items()},
    )
    if '<meta name="robots" content="noindex, nosnippet" />' not in html:
        raise SystemExit("Missing robots directive in the Impressum.")
    if (PREVIEW in html) != args.preview:
        raise SystemExit("Unexpected Impressum preview status.")

    with page.open("x", encoding="utf-8") as output:
        output.write(html)


if __name__ == "__main__":
    main()

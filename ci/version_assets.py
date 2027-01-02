"""Give the generated pages and their local modules a shared asset version."""

import argparse
import re
from pathlib import Path

# A query on main.js does not carry over to its imports. Match the site's
# quoted relative paths, including the scene preload template in index.html.
ASSET = re.compile(r"""(?P<quote>["'`])(?P<path>(?!/)[\w./${}-]+\.(?:css|js))(?P=quote)""")


def version_assets(root, version):
    if not re.fullmatch(r"[0-9]+-[0-9]+", version):
        raise ValueError("Expected the workflow run ID and attempt.")
    for pattern in ("**/index.html", "**/*.js"):
        for file in root.glob(pattern):
            source = file.read_text(encoding="utf-8")
            updated = ASSET.sub(rf"\g<quote>\g<path>?v={version}\g<quote>", source)
            if updated != source:
                file.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("version")
    args = parser.parse_args()
    version_assets(args.root, args.version)

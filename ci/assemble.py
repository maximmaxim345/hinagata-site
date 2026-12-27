"""Assemble the standalone website from the selected Hinagata source tree."""

import argparse
import shutil
from pathlib import Path


def assemble(source, output):
    site = source / "site"
    mark = source / "crates/icara/marks/hinagata.svg"
    icon = source / "crates/cadara/favicon.svg"
    for asset in (site, mark, icon):
        if asset.resolve() != source.resolve() / asset.relative_to(source):
            raise ValueError("Website assets must not use symbolic links.")
    if not site.is_dir() or not icon.is_file() or not mark.is_file():
        raise ValueError("Choose a Hinagata revision with the website and both marks.")
    if any(p.is_symlink() for p in site.rglob("*")):
        raise ValueError("The website checkout must not contain symbolic links.")

    html = (site / "index.html").read_text(encoding="utf-8")
    html = html.replace('href="app/favicon.svg"', 'href="favicon.svg"')
    html = html.replace('href="app/', 'href="https://cad.hinagata.app/')
    html = html.replace("github.com/maximmaxim345/cadara", "github.com/maximmaxim345/hinagata")
    body, _, footer = html.partition("<footer>")
    for page in ("privacy", "impressum"):
        link = f'href="{page}/"'
        if link not in footer or link in body:
            raise ValueError(f"The {page} link must be in the footer.")
    for url in ("favicon.svg", "https://cad.hinagata.app/", "https://cad.hinagata.app/?open=lamp"):
        if f'href="{url}"' not in html:
            raise ValueError(f"Missing website link to {url}.")

    output.mkdir()
    (output / "index.html").write_text(html, encoding="utf-8")
    pages = Path(__file__).parent
    shutil.copyfile(pages / "privacy.css", output / "privacy.css")
    for page in ("datenschutz", "privacy"):
        (output / page).mkdir()
        shutil.copyfile(pages / f"{page}.html", output / page / "index.html")
    shutil.copyfile(mark, output / "mark.svg")
    shutil.copyfile(icon, output / "favicon.svg")
    for folder in ("fonts", "media", "scenes"):
        shutil.copytree(site / folder, output / folder)
    for name in ("style.css", "logo.svg", "main.js", "lamp.js", "render.js", "photos.js"):
        shutil.copyfile(site / name, output / name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    assemble(args.source, args.output)

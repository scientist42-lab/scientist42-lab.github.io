#!/usr/bin/env python3
"""Zero-dependency integrity verifier for scientist42-lab.github.io."""
from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SITE_ORIGIN = "https://scientist42-lab.github.io"


class PageAuditParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.links: list[str] = []
        self.json_ld_blocks: list[str] = []
        self._in_json_ld = False
        self._buf: list[str] = []
        self.has_title = False
        self.has_h1 = False
        self.canonical: str | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        if tag == "title":
            self.has_title = True
        elif tag == "h1":
            self.has_h1 = True
        elif tag == "script" and attr_map.get("type") == "application/ld+json":
            self._in_json_ld = True
            self._buf = []
        elif tag == "link" and attr_map.get("rel") == "canonical":
            self.canonical = attr_map.get("href")

        for attr in ("href", "src"):
            val = attr_map.get(attr)
            if val:
                self.links.append(val)

    def handle_data(self, data: str) -> None:
        if self._in_json_ld:
            self._buf.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "script" and self._in_json_ld:
            self.json_ld_blocks.append("".join(self._buf))
            self._in_json_ld = False
            self._buf = []


def resolve_local_path(url_path: str) -> Path:
    clean = url_path.split("#", 1)[0].split("?", 1)[0]
    rel = clean.lstrip("/")
    target = ROOT / rel
    if target.is_dir():
        return target / "index.html"
    return target


def main() -> int:
    errors: list[str] = []
    html_files = sorted(
        p for p in ROOT.rglob("*.html")
        if ".git" not in p.parts and not p.name.startswith("google")
    )
    if not html_files:
        errors.append("No HTML files found.")

    rooflab_jsonld_version: str | None = None
    public_routes: set[str] = set()

    for page in html_files:
        rel = page.relative_to(ROOT).as_posix()
        text = page.read_text(encoding="utf-8")
        parser = PageAuditParser()
        parser.feed(text)
        parser.close()

        if not parser.has_title:
            errors.append(f"{rel}: missing <title>")
        if not parser.has_h1:
            errors.append(f"{rel}: missing <h1>")

        for idx, block in enumerate(parser.json_ld_blocks, start=1):
            try:
                data = json.loads(block)
            except json.JSONDecodeError as exc:
                errors.append(f"{rel}: invalid JSON-LD block #{idx}: {exc}")
                continue
            if rel == "rooflab/index.html":
                for node in data.get("@graph", []):
                    if node.get("@type") == "SoftwareApplication":
                        rooflab_jsonld_version = node.get("softwareVersion")

        for link in parser.links:
            if link.startswith("/") and not link.startswith("//"):
                target = resolve_local_path(link)
                if not target.exists():
                    errors.append(f"{rel}: broken internal target {link} -> {target.relative_to(ROOT)}")

        if page.name == "index.html":
            route = "/" if rel == "index.html" else "/" + rel[: -len("index.html")]
            public_routes.add(route)
            expected_canonical = SITE_ORIGIN + route
            if parser.canonical != expected_canonical:
                errors.append(
                    f"{rel}: canonical mismatch ({parser.canonical!r} != {expected_canonical!r})"
                )

    # Sitemap XML & route parity
    sitemap_path = ROOT / "sitemap.xml"
    if not sitemap_path.exists():
        errors.append("Missing sitemap.xml")
    else:
        try:
            tree = ET.parse(sitemap_path)
            ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
            locs = [el.text.strip() for el in tree.findall(".//sm:loc", ns) if el.text]
            sitemap_routes: set[str] = set()
            for loc in locs:
                if not loc.startswith(SITE_ORIGIN):
                    errors.append(f"sitemap.xml: unexpected origin in {loc}")
                    continue
                route = loc[len(SITE_ORIGIN) :] or "/"
                sitemap_routes.add(route)
                if not resolve_local_path(route).exists():
                    errors.append(f"sitemap.xml: missing file for {loc}")
            missing_in_sitemap = sorted(public_routes - sitemap_routes)
            if missing_in_sitemap:
                errors.append(f"sitemap.xml missing public routes: {missing_in_sitemap}")
        except ET.ParseError as exc:
            errors.append(f"sitemap.xml: XML parse error: {exc}")

    # SVG badge & README relative link check
    readme = ROOT / "README.md"
    if readme.exists():
        readme_text = readme.read_text(encoding="utf-8")
        for match in re.finditer(r"!\[[^\]]*\]\(([^)]+)\)", readme_text):
            img_ref = match.group(1)
            if img_ref.startswith(("http://", "https://")):
                continue
            img_path = ROOT / img_ref
            if not img_path.exists():
                errors.append(f"README.md: missing image {img_ref}")
            elif img_path.suffix == ".svg":
                try:
                    ET.parse(img_path)
                except ET.ParseError as exc:
                    errors.append(f"{img_ref}: invalid SVG XML: {exc}")

    # Version sync across index.html, rooflab/index.html, and README.md
    if not rooflab_jsonld_version:
        errors.append("rooflab/index.html: missing SoftwareApplication softwareVersion in JSON-LD")
    else:
        ver_tag = f"v{rooflab_jsonld_version}"
        for fname in ("index.html", "rooflab/index.html", "README.md"):
            content = (ROOT / fname).read_text(encoding="utf-8")
            if ver_tag not in content:
                errors.append(f"{fname}: does not mention current rooflab version {ver_tag}")

    # Host-path / privacy hygiene check
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file() or ".git" in p.parts:
            continue
        if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp", ".ico"}:
            continue
        if p.resolve() == Path(__file__).resolve():
            continue
        txt = p.read_text(encoding="utf-8", errors="replace")
        if "/home/" in txt or "/Users/" in txt:
            errors.append(f"{p.relative_to(ROOT)}: contains local host home path")

    if errors:
        print("SITE VERIFICATION FAILED:")
        for err in errors:
            print(f"  - {err}")
        return 1

    print(
        f"SITE VERIFICATION PASSED: {len(html_files)} HTML pages, "
        f"{len(public_routes)} sitemap routes, rooflab {rooflab_jsonld_version}, 0 errors."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

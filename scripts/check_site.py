#!/usr/bin/env python3
"""Dependency-free checks for the TOEFL by Cartoon static site."""
from pathlib import Path
from urllib.parse import urlsplit
import posixpath
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
HTML = sorted(p for p in ROOT.rglob("*.html")
              if ".git" not in p.parts and p.name != "404.html"
              and not p.name.startswith("google"))
ROUTES = {"/": "index.html"}
for page in HTML:
    rel = page.relative_to(ROOT).as_posix()
    if rel != "index.html":
        route = "/" + rel[:-5]
        ROUTES[route] = rel
STATIC = {"/" + p.relative_to(ROOT).as_posix()
          for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts}

errors = []

def resolve_local(source: Path, raw: str):
    parsed = urlsplit(raw)
    target = parsed.path
    if not target:
        return True
    if target.startswith("/"):
        route = posixpath.normpath(target)
    else:
        route = posixpath.normpath(posixpath.join(
            "/" + source.parent.relative_to(ROOT).as_posix(), target))
        if route == "/.":
            route = "/"
    if route in ROUTES or route in STATIC:
        return True
    if route.endswith("/"):
        return route + "index.html" in STATIC
    if route + ".html" in STATIC:
        return True
    if route == "/index" and "/index.html" in STATIC:
        return True
    return False

for page in HTML:
    text = page.read_text(encoding="utf-8")
    canonicals = re.findall(r'<link\b[^>]*rel=["\']canonical["\'][^>]*>', text, re.I)
    if len(canonicals) != 1:
        errors.append(f"{page.relative_to(ROOT)}: expected exactly one canonical tag, found {len(canonicals)}")
    for match in re.finditer(r'\b(?:href|src)=["\']([^"\']+)["\']', text, re.I):
        url = match.group(1)
        if re.match(r"^(?:[a-z][a-z0-9+.-]*:|//|#)", url, re.I):
            continue
        if not resolve_local(page, url):
            errors.append(f"{page.relative_to(ROOT)}: unresolved local URL {url}")

sitemap = ROOT / "sitemap.xml"
try:
    root = ET.parse(sitemap).getroot()
    locs = {node.text.strip() for node in root.iter()
            if node.tag.endswith("loc") and node.text}
    expected = {"https://toefl-by-cartoon.pages.dev" + route
                for route in ROUTES}
    if locs != expected:
        missing = sorted(expected - locs)
        extra = sorted(locs - expected)
        if missing:
            errors.append("sitemap missing routes: " + ", ".join(missing))
        if extra:
            errors.append("sitemap has unknown routes: " + ", ".join(extra))
except Exception as exc:
    errors.append(f"sitemap.xml: could not parse ({exc})")

if errors:
    print("Site checks failed:")
    print("\n".join("- " + item for item in errors))
    sys.exit(1)

print(f"Site checks passed: {len(HTML)} indexable HTML pages, canonical tags, local links and sitemap routes.")

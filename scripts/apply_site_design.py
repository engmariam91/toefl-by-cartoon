#!/usr/bin/env python3
"""Apply the shared responsive typography and visual foundation to every site page."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP = {"google782757558dfc1d8b.html", "googledcb72f0d1488ee5d.html"}
MARKER = 'href="/assets/site-design.css"'
INCLUDES = """<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&family=Inter:wght@400;500;600;700;800;900&display=optional" rel="stylesheet" media="print" onload="this.media='all'">
<noscript><link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&family=Inter:wght@400;500;600;700;800;900&display=optional" rel="stylesheet"></noscript>
<link rel="stylesheet" href="/assets/site-design.css">"""

def main():
    changed = 0
    for page in sorted(ROOT.rglob("*.html")):
        if ".git" in page.parts or page.name in SKIP:
            continue
        source = page.read_text(encoding="utf-8")
        if MARKER in source:
            continue
        if "</head>" not in source.lower():
            continue
        pos = source.lower().rfind("</head>")
        source = source[:pos] + INCLUDES + "\n" + source[pos:]
        if page.name == "index.html" and page.parent == ROOT:
            source = source.replace("<body>", '<body class="site-home">', 1)
        page.write_text(source, encoding="utf-8")
        changed += 1
    print(f"Shared design system linked on {changed} site pages.")

if __name__ == "__main__":
    main()

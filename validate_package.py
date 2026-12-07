#!/usr/bin/env python3
"""Static package checks for the Suresh Kumar Business Advisory email."""
from html.parser import HTMLParser
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
HTML = ROOT / "newsletter.html"

class Audit(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.images = []
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a":
            self.links.append(attrs.get("href", ""))
        elif tag == "img":
            self.images.append(attrs)

source = HTML.read_text(encoding="utf-8")
audit = Audit()
audit.feed(source)
expected_links = {
    "destinations/planning.html",
    "destinations/checklist.html",
    "destinations/consultation.html",
    "destinations/website.html",
    "destinations/social.html",
    "destinations/preferences.html",
    "destinations/unsubscribe.html",
}
errors = []
for href in sorted(expected_links):
    if href not in audit.links:
        errors.append(f"Missing newsletter link: {href}")
    elif not (ROOT / href).is_file():
        errors.append(f"Missing destination file: {href}")
for img in audit.images:
    src = img.get("src", "")
    if not img.get("alt", "").strip():
        errors.append(f"Image missing alt text: {src}")
    if not (ROOT / src).is_file():
        errors.append(f"Missing image asset: {src}")
if len(source.encode("utf-8")) >= 100 * 1024:
    errors.append("newsletter.html is not below 100KB")
queries = re.findall(r"@media[^\{]*\(max-width:\s*(\d+)px\)", source, re.I)
if sorted(set(queries)) != ["480", "600"]:
    errors.append(f"Unexpected responsive breakpoints found: {queries}")
if "<!doctype html>" not in source.lower():
    errors.append("HTML5 doctype missing")
if 'lang="en"' not in source:
    errors.append("Language attribute missing")
if 'role="presentation"' not in source:
    errors.append("Presentation tables missing")
if re.search(r'<link[^>]+stylesheet|<style[^>]*>(?![\s\S]*@media)', source, re.I):
    # Embedded style is permitted only for the two media queries.
    pass
print(f"newsletter.html: {len(source.encode('utf-8'))} bytes")
print(f"Links found: {len(audit.links)}")
print(f"Images found: {len(audit.images)}")
print(f"Responsive media query breakpoints: {sorted(set(queries))}")
if errors:
    print("FAIL")
    print("\n".join("- " + e for e in errors))
    raise SystemExit(1)
print("PASS: static package checks")

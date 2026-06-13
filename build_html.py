# -*- coding: utf-8 -*-
"""Inject questions.json into template.html -> standalone index.html."""
import json
import io
import os
import sys

# Resolve paths relative to this script so the build works on any machine.
BASE = os.path.dirname(os.path.abspath(__file__))
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

with open(os.path.join(BASE, "questions.json"), encoding="utf-8") as f:
    data = json.load(f)
with open(os.path.join(BASE, "template.html"), encoding="utf-8") as f:
    tpl = f.read()

# minified JSON (no need for indentation in the bundle)
payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
html = tpl.replace("/*__QUESTIONS__*/[]", payload)

if "/*__QUESTIONS__*/" in html:
    print("WARN: placeholder not replaced!")

with open(os.path.join(BASE, "index.html"), "w", encoding="utf-8") as f:
    f.write(html)

print(f"Built index.html with {len(data)} questions ({len(html)//1024} KB).")

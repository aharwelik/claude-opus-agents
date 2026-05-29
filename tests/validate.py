#!/usr/bin/env python3
"""Validate every agent definition: well-formed frontmatter, required keys,
name matches filename, non-trivial system prompt. No external deps."""
import os, sys, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AGENTS = sorted(glob.glob(os.path.join(ROOT, "agents", "*.md")))
REQUIRED = ("name", "description")

def parse_frontmatter(text):
    if not text.startswith("---"):
        return None, None
    end = text.find("\n---", 3)
    if end == -1:
        return None, None
    block = text[3:end].strip("\n")
    body = text[end + 4:]
    meta = {}
    for line in block.splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta, body

def main():
    if not AGENTS:
        print("FAIL: no agent files found"); return 1
    names, failures = set(), 0
    for path in AGENTS:
        base = os.path.splitext(os.path.basename(path))[0]
        with open(path, encoding="utf-8") as f:
            text = f.read()
        meta, body = parse_frontmatter(text)
        if meta is None:
            print(f"  FAIL  {base}: missing/!closed frontmatter"); failures += 1; continue
        miss = [k for k in REQUIRED if k not in meta or not meta[k]]
        if miss:
            print(f"  FAIL  {base}: missing keys {miss}"); failures += 1; continue
        if meta["name"] != base:
            print(f"  FAIL  {base}: name '{meta['name']}' != filename"); failures += 1; continue
        if meta["name"] in names:
            print(f"  FAIL  {base}: duplicate name"); failures += 1; continue
        if len((body or "").strip()) < 200:
            print(f"  FAIL  {base}: system prompt too short"); failures += 1; continue
        names.add(meta["name"])
        print(f"  PASS  {base}  ({len(meta['description'])} char desc, {len(body.strip())} char prompt)")
    print(f"\nResult: {len(AGENTS)-failures} passed, {failures} failed  ({len(AGENTS)} agents)")
    return 1 if failures else 0

if __name__ == "__main__":
    sys.exit(main())

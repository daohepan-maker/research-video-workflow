#!/usr/bin/env python3
import argparse
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path


def get_json(url):
    request = urllib.request.Request(url, headers={"User-Agent": "research-video-workflow/1.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def main():
    parser = argparse.ArgumentParser(description="Download CC0 audio from Openverse with source records")
    parser.add_argument("queries", help="Comma-separated searches, e.g. cinematic impact,riser,whoosh")
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--limit", type=int, default=5)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    records = []
    errors = []
    for index, query in enumerate((q.strip() for q in args.queries.split(",") if q.strip()), 1):
        url = "https://api.openverse.org/v1/audio/?" + urllib.parse.urlencode({"q": query, "page_size": 10, "license": "cc0"})
        try:
            data = get_json(url)
        except Exception as exc:
            errors.append({"query": query, "error": str(exc)})
            print(f"Openverse query failed: {query}: {exc}")
            continue
        item = next((r for r in data.get("results", []) if r.get("license") == "cc0" and r.get("url")), None)
        if not item:
            print(f"No CC0 result: {query}")
            continue
        ext = Path(urllib.parse.urlparse(item["url"]).path).suffix or ".mp3"
        filename = f"{index:02d}_{re.sub(r'[^a-zA-Z0-9_-]+', '_', query)[:40]}{ext}"
        destination = args.out / filename
        try:
            urllib.request.urlretrieve(item["url"], destination)
        except Exception as exc:
            errors.append({"query": query, "error": str(exc)})
            print(f"Openverse download failed: {query}: {exc}")
            continue
        records.append({"file": filename, "query": query, "title": item.get("title"), "creator": item.get("creator"), "license": item.get("license"), "license_version": item.get("license_version"), "openverse": item.get("foreign_landing_url"), "download": item["url"]})
        print(f"{filename} <- {item.get('title')} / {item.get('creator')}")
    (args.out / "sources.json").write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = ["# Openverse sources", ""]
    for r in records:
        lines += [f'## {r["file"]}', f'- Query: {r["query"]}', f'- Title / creator: {r["title"]} / {r["creator"]}', f'- License: {str(r["license"]).upper()} {r["license_version"]}', f'- Source: {r["openverse"]}', f'- Download: {r["download"]}', ""]
    (args.out / "sources.md").write_text("\n".join(lines), encoding="utf-8")
    (args.out / "errors.json").write_text(json.dumps(errors, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()

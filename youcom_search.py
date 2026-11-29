#!/usr/bin/env python3
"""You.com Web Search API CLI.

Key is read from ~/.config/youcom/env (YOUCOM_API_KEY=...). Never pass the key
as an argument. Usage:
  youcom_search.py "query one" ["query two" ...] [--count 5]
Prints compact results per query: title / url / description / snippets.
Cost: $5 per 1,000 calls against the account's gifted credit.
"""
import json
import os
import sys
import urllib.parse
import urllib.request

ENV_PATH = os.path.expanduser("~/.config/youcom/env")
API = "https://api.you.com/v1/search"


def load_key():
    with open(ENV_PATH) as f:
        for line in f:
            if line.startswith("YOUCOM_API_KEY="):
                return line.strip().split("=", 1)[1]
    raise SystemExit(f"YOUCOM_API_KEY not found in {ENV_PATH}")


def search(query, count, key):
    qs = urllib.parse.urlencode({"query": query, "count": count})
    req = urllib.request.Request(
        f"{API}?{qs}",
        headers={"X-API-Key": key, "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def fmt(data, query):
    out = [f"## 检索：{query}"]
    res = data.get("results", {})
    for kind in ("web", "news"):
        for item in res.get(kind, []) or []:
            title = item.get("title", "").strip()
            url = item.get("url", "")
            desc = (item.get("description") or "").strip()
            snips = " ".join(s.strip() for s in (item.get("snippets") or []) if s)
            out.append(f"- [{kind}] {title}\n  {url}")
            if desc:
                out.append(f"  {desc}")
            if snips:
                out.append(f"  片段：{snips[:600]}")
    return "\n".join(out)


def main():
    args = sys.argv[1:]
    count = 5
    if "--count" in args:
        i = args.index("--count")
        count = int(args[i + 1])
        del args[i:i + 2]
    if not args:
        raise SystemExit(__doc__)
    key = load_key()
    blocks = []
    for q in args:
        try:
            blocks.append(fmt(search(q, count, key), q))
        except Exception as e:
            blocks.append(f"## 检索：{q}\n- 检索失败：{e}")
    print("\n\n".join(blocks))


if __name__ == "__main__":
    main()

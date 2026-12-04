"""
Starts the Wolf Jansen LinkedIn bot on GitHub Actions.

GitHub's own scheduler drops most of the bot's hourly runs (2 of 48 in the
week of 30 Nov 2026), so Railway runs this as a cron job on Thursday
mornings and asks GitHub to start the workflow directly. Dispatched runs skip
run_guard's day and window checks but keep its once-a-day check, so the
second (backup) start each Thursday stands down if the first one posted.

Needs one Railway variable: GITHUB_DISPATCH_TOKEN, a fine-grained token with
Actions read and write on danwolfjansen/wj-news-bot.
"""
import json
import os
import sys
import urllib.error
import urllib.request

URL = ("https://api.github.com/repos/danwolfjansen/wj-news-bot/"
       "actions/workflows/linkedin-bot.yml/dispatches")


def main() -> int:
    token = os.getenv("GITHUB_DISPATCH_TOKEN", "").strip()
    if not token:
        print("GITHUB_DISPATCH_TOKEN is not set", file=sys.stderr)
        return 1
    req = urllib.request.Request(
        URL,
        data=json.dumps({"ref": "main"}).encode(),
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "wj-railway-trigger",
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            print(f"Dispatched LinkedIn bot (HTTP {r.status})")
            return 0
    except urllib.error.HTTPError as e:
        print(f"GitHub refused the dispatch: HTTP {e.code} {e.read()[:300]!r}",
              file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Dispatch failed: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

"""Fail-closed current-head gate for the authenticated Codex review summary."""
from __future__ import annotations

import json
import os
import re
import subprocess

BOT = "chatgpt-codex-connector[bot]"
CHECK_NAME = "Codex review gate"
STATE = re.compile(r"<!-- codex-review-state:v1 (\{[^\n]*\}) -->")


def cleared(comments: list[dict], head: str) -> bool:
    candidates = [
        c for c in comments
        if c.get("user", {}).get("login") == BOT
        and c.get("user", {}).get("type") == "Bot"
        and "<!-- codex-pull-request-review-summary -->" in (c.get("body") or "")
    ]
    if not candidates:
        return False
    latest = max(candidates, key=lambda c: (c.get("updated_at", ""), c.get("id", 0)))
    match = STATE.search(latest["body"])
    if not match:
        return False
    try:
        state = json.loads(match.group(1))["code_review"]
        return (
            state["commit_sha"] == head
            and state["status"] == "completed"
            and state["has_unresolved_findings"] is False
        )
    except (ValueError, TypeError, KeyError):
        return False


def api(path, *args):
    raw = subprocess.check_output(["gh", "api", path, *args], text=True, encoding="utf-8")
    return json.loads(raw)


def main():
    repo = os.environ["REPO"]
    number = int(os.environ["PR_NUMBER"])
    pr = api(f"repos/{repo}/pulls/{number}")
    if pr["state"] != "open" or pr["base"]["ref"] != "master":
        return
    head = pr["head"]["sha"]
    pages = api(f"repos/{repo}/issues/{number}/comments?per_page=100", "--paginate", "--slurp")
    comments = [c for page in pages for c in page]
    ok = cleared(comments, head)
    # Never give a green check to a different commit after a concurrent push.
    if api(f"repos/{repo}/pulls/{number}")["head"]["sha"] != head:
        return
    checks = api(f"repos/{repo}/commits/{head}/check-runs?check_name=Codex%20review%20gate&per_page=100")
    own = [c for c in checks["check_runs"] if c["name"] == CHECK_NAME and c.get("app", {}).get("slug") == "github-actions"]
    payload = [
        "-f", "name=" + CHECK_NAME,
        "-f", "status=completed",
        "-f", "conclusion=" + ("success" if ok else "action_required"),
        "-f", "output[title]=" + ("Codex cleared the current head" if ok else "Current head needs a completed Codex review"),
        "-f", "output[summary]=" + ("No unresolved findings." if ok else "Comment @codex review and repeat after fixes; wait for the authenticated current-head summary."),
    ]
    if own:
        latest = max(own, key=lambda c: c["id"])
        api(f"repos/{repo}/check-runs/{latest['id']}", "--method", "PATCH", *payload)
    else:
        api(f"repos/{repo}/check-runs", "--method", "POST", "-f", "head_sha=" + head, *payload)
    print(f"{CHECK_NAME}: {'clear' if ok else 'waiting for review'} ({head})")


if __name__ == "__main__":
    main()

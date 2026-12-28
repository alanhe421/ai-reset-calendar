"""Pull confirmed reset times into resets.csv, then regenerate the calendars.

Only GPT (Codex) has a source today. To add another provider, write a function
returning rows like fetch_gpt() and register it in SOURCES.
"""
import csv
import json
import urllib.parse
import urllib.request
from datetime import datetime, timezone

import generate

API = "https://codex-resets.com/api/v1"
MAX_REMOVED = 3  # more confirmed rows vanishing at once looks like an upstream fault


def get(path, **params):
    url = f"{API}/{path}" + (f"?{urllib.parse.urlencode(params)}" if params else "")
    request = urllib.request.Request(url, headers={"User-Agent": "ai-reset-calendar"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def gpt_row(item, status, time):
    stamp = datetime.fromisoformat(time.replace("Z", "+00:00")).astimezone(timezone.utc)
    return {"provider": "gpt", "id": item["id"], "status": status, "type": item["reset_type"],
            "time": f"{stamp:%Y-%m-%dT%H:%M:%SZ}", "source": item["source"].get("url", "")}


def fetch_gpt():
    rows, params = [], {"limit": 100}
    while True:
        page = get("resets", **params)
        rows += [gpt_row(item, "confirmed", item["announced_at"]) for item in page["data"]]
        if not page["pagination"]["has_more"]:
            break
        params["cursor"] = page["pagination"]["next_cursor"]
    scheduled = get("status")["data"]["scheduled_reset"]
    # Without an exact time there is nothing certain to put on a calendar.
    if scheduled and scheduled["scheduled_for"] and scheduled["id"] not in {r["id"] for r in rows}:
        rows.append(gpt_row(scheduled, "scheduled", scheduled["scheduled_for"]))
    return rows


SOURCES = {"gpt": fetch_gpt}


def merge(old, fetched, now):
    """Replace the rows of each fetched provider, keeping revisions of unchanged rows."""
    previous = {(r["provider"], r["id"]): r for r in old}
    result = [r for r in old if r["provider"] not in fetched]
    for provider, rows in fetched.items():
        kept = {r["id"] for r in rows}
        removed = [r for r in old if r["provider"] == provider
                   and r["status"] == "confirmed" and r["id"] not in kept]
        if not rows or len(removed) > MAX_REMOVED:
            raise SystemExit(f"{provider}: {len(rows)} rows fetched, {len(removed)} confirmed rows missing; not updating")
        for row in rows:
            before = previous.get((provider, row["id"]))
            same = before and all(before[k] == v for k, v in row.items())
            result.append({**row, "revision": before["revision"] if same else now})
    return sorted(result, key=lambda r: (r["time"], r["provider"], r["id"]))


def main():
    old = generate.load()
    now = f"{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}"
    rows = merge(old, {name: fetch() for name, fetch in SOURCES.items()}, now)
    with generate.DATA.open("w", newline="") as target:
        writer = csv.DictWriter(target, generate.FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    generate.main()
    before = {(r["provider"], r["id"]): r for r in old}
    after = {(r["provider"], r["id"]): r for r in rows}
    for key in sorted(before.keys() | after.keys()):
        if key not in after:
            print("removed", *key)
        elif before.get(key) != after[key]:
            row = after[key]
            print("changed" if key in before else "added", *key, row["status"], row["type"], row["time"])
    print(f"{len(rows)} resets")


if __name__ == "__main__":
    main()

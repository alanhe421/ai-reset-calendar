"""Build zh-CN.ics and en.ics from resets.csv."""
import csv
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "resets.csv"
FIELDS = ["provider", "id", "status", "type", "time", "source", "revision"]
PROVIDERS = {"gpt": "GPT (Codex)", "claude": "Claude", "gemini": "Gemini"}
TEXT = {
    "en": {
        "name": "AI Usage Limit Resets",
        ("confirmed", "regular"): "usage limits reset",
        ("confirmed", "banked"): "banked reset granted",
        ("scheduled", "regular"): "scheduled usage limit reset",
        ("scheduled", "banked"): "scheduled banked reset",
        "regular": "Limits are replenished automatically.",
        "banked": "A saved reset credit; redeem it manually before it expires.",
        "scheduled": "Announced, not yet confirmed.",
        "source": "Source: ",
    },
    "zh-CN": {
        "name": "AI 额度重置日历",
        ("confirmed", "regular"): "额度重置",
        ("confirmed", "banked"): "发放重置券",
        ("scheduled", "regular"): "预告额度重置",
        ("scheduled", "banked"): "预告发放重置券",
        "regular": "额度自动恢复。",
        "banked": "可存放的重置次数，需在过期前手动使用。",
        "scheduled": "已公布时间，尚未确认执行。",
        "source": "来源：",
    },
}


def load():
    if not DATA.exists():
        return []
    with DATA.open(newline="") as source:
        return list(csv.DictReader(source))


def escape(text):
    return text.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def fold(line):
    """RFC 5545: at most 75 octets per line, never splitting a character."""
    parts, current = [], ""
    for char in line:
        if len((current + char).encode()) > 75:
            parts.append(current)
            current = " "
        current += char
    return "\r\n".join(parts + [current])


def render(rows, lang):
    text = TEXT[lang]
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//alanhe421//AI Reset Calendar//EN",
             "CALSCALE:GREGORIAN", f"X-WR-CALNAME:{text['name']}",
             "REFRESH-INTERVAL;VALUE=DURATION:PT4H", "X-PUBLISHED-TTL:PT4H"]
    for row in rows:
        start = datetime.strptime(row["time"], "%Y-%m-%dT%H:%M:%SZ")
        details = [text[row["type"]]]
        if row["status"] == "scheduled":
            details.insert(0, text["scheduled"])
        if row["source"]:
            details.append(text["source"] + row["source"])
        title = f"{PROVIDERS[row['provider']]} {text[row['status'], row['type']]}"
        lines += ["BEGIN:VEVENT", f"UID:{row['provider']}-{row['id']}-{lang}@ai-reset-calendar.alanhe421",
                  f"DTSTAMP:{row['revision']}", f"DTSTART:{start:%Y%m%dT%H%M%SZ}",
                  f"DTEND:{start + timedelta(minutes=30):%Y%m%dT%H%M%SZ}",
                  f"SUMMARY;LANGUAGE={lang}:{escape(title)}",
                  f"DESCRIPTION;LANGUAGE={lang}:{escape(chr(10).join(details))}",
                  "STATUS:" + ("TENTATIVE" if row["status"] == "scheduled" else "CONFIRMED"),
                  "TRANSP:TRANSPARENT", "END:VEVENT"]
    lines.append("END:VCALENDAR")
    return ("\r\n".join(map(fold, lines)) + "\r\n").encode()


def main():
    rows = load()
    for lang in TEXT:
        (ROOT / f"{lang}.ics").write_bytes(render(rows, lang))


if __name__ == "__main__":
    main()

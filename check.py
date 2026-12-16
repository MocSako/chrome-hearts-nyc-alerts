#!/usr/bin/env python3
"""Alert when Chrome Hearts NYC (West Village) has an open Personal Shopping slot.

Polls Waitwhile's public availability endpoint. Alerts once per newly seen slot.
Optional phone push: set NTFY_TOPIC in config.env (install the free ntfy app and
subscribe to the same topic).
Optional email: set GMAIL_ADDRESS and GMAIL_APP_PASSWORD in config.env.
"""
import json
import smtplib
from email.message import EmailMessage
import sys
import subprocess
import urllib.parse
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOG = HERE / "check.log"
STATE = HERE / "seen.json"
BOOK_URL = "https://waitwhile.com/locations/chromehearts/services?registration=booking"
API = "https://api.waitwhile.com/v2/public/visits/chromehearts/first-available-slots"
SERVICE_ID = "WHmjBONC1Mcf8VSqjWar"  # Personal Shopping


def load_config():
    cfg = {}
    f = HERE / "config.env"
    if f.exists():
        for line in f.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                cfg[k.strip()] = v.strip().strip('"')
    return cfg


def log(msg):
    with LOG.open("a") as fh:
        fh.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} {msg}\n")


def fetch_slots():
    now = datetime.now()
    params = {
        "fromDate": now.strftime("%Y-%m-%dT%H:%M"),
        "toDate": (now + timedelta(days=365)).strftime("%Y-%m-%dT00:00"),
        "maxNumSlots": "10",
        "serviceDuration": "1800",
        "partySize": "1",
        "serviceIds": SERVICE_ID,
    }
    req = urllib.request.Request(
        f"{API}?{urllib.parse.urlencode(params)}",
        headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def slot_key(s):
    if isinstance(s, dict):
        return s.get("time") or s.get("date") or s.get("startTime") or json.dumps(s, sort_keys=True)
    return str(s)


def notify(title, body, cfg):
    script = f'display notification {json.dumps(body)} with title {json.dumps(title)} sound name "Glass"'
    subprocess.run(["osascript", "-e", script], check=False)
    subprocess.run(["open", BOOK_URL], check=False)
    topic = cfg.get("NTFY_TOPIC")
    if topic:
        req = urllib.request.Request(
            f"https://ntfy.sh/{topic}",
            data=body.encode(),
            headers={"Title": title, "Priority": "urgent", "Click": BOOK_URL, "Tags": "rotating_light"},
        )
        try:
            urllib.request.urlopen(req, timeout=15)
        except Exception as e:
            log(f"ntfy failed: {e}")
    send_email(title, body, cfg)


def send_email(title, body, cfg):
    user = cfg.get("GMAIL_ADDRESS")
    pw = cfg.get("GMAIL_APP_PASSWORD", "").replace(" ", "")
    if not (user and pw):
        return
    msg = EmailMessage()
    msg["Subject"] = title
    msg["From"] = user
    msg["To"] = cfg.get("EMAIL_TO") or user
    msg.set_content(f"{body}\n\nBook here: {BOOK_URL}\n")
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=20) as smtp:
            smtp.login(user, pw)
            smtp.send_message(msg)
    except Exception as e:
        log(f"email failed: {e}")


def main():
    cfg = load_config()
    if "--test" in sys.argv:
        notify("Chrome Hearts NYC (test)", "Test alert. If you see this, alerts work.", cfg)
        return
    try:
        slots = fetch_slots()
    except Exception as e:
        log(f"fetch error: {e}")
        return
    if not isinstance(slots, list):
        log(f"unexpected response: {str(slots)[:200]}")
        return
    seen = set(json.loads(STATE.read_text())) if STATE.exists() else set()
    keys = [slot_key(s) for s in slots]
    new = [k for k in keys if k not in seen]
    if new:
        body = "Open slot(s): " + ", ".join(new[:3]) + ". Book now!"
        notify("Chrome Hearts NYC appointment open", body, cfg)
        log(f"ALERT {new}")
    else:
        log(f"ok, {len(slots)} slot(s), nothing new")
    STATE.write_text(json.dumps(sorted(seen | set(keys))[-500:]))


if __name__ == "__main__":
    main()

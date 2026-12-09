#!/usr/bin/env python3
"""Alert when Chrome Hearts NYC (West Village) has an open Personal Shopping slot."""
import json
import urllib.parse
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOG = HERE / "check.log"
BOOK_URL = "https://waitwhile.com/locations/chromehearts/services?registration=booking"
API = "https://api.waitwhile.com/v2/public/visits/chromehearts/first-available-slots"
SERVICE_ID = "WHmjBONC1Mcf8VSqjWar"  # Personal Shopping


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


def main():
    try:
        slots = fetch_slots()
    except Exception as e:
        log(f"fetch error: {e}")
        return
    if not isinstance(slots, list):
        log(f"unexpected response: {str(slots)[:200]}")
        return
    log(f"{len(slots)} open slot(s)")


if __name__ == "__main__":
    main()

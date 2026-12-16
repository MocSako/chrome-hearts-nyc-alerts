# chrome-hearts-alert

Get a notification when an appointment opens up at the Chrome Hearts store in New York (West Village).

It watches the store's public Waitwhile booking feed for **Personal Shopping** slots
(party of 1) and alerts you the moment one opens. It never books for you.

## Setup (macOS)

```sh
git clone https://github.com/MocSako/chrome-hearts-alert.git
cd chrome-hearts-alert
./install.sh
python3 check.py --test   # should show a notification
```

If no notification appears, allow notifications for Script Editor in
System Settings > Notifications.

## Phone alerts

1. Install the free [ntfy](https://ntfy.sh) app.
2. Subscribe to a topic name that is hard to guess.
3. Put the same name after `NTFY_TOPIC=` in `config.env`.

## Email alerts

1. Turn on 2-Step Verification for your Google account.
2. Create an app password at https://myaccount.google.com/apppasswords.
3. In `config.env`, set `GMAIL_ADDRESS` to your Gmail address and
   `GMAIL_APP_PASSWORD` to the app password. Optionally set `EMAIL_TO`
   to send alerts somewhere else.
4. Run `python3 check.py --test` and check your inbox.

`config.env` is git-ignored, so your password never gets committed.

## Notes

- Runs only while your Mac is awake.
- Each slot alerts once; state lives in `seen.json`.
- To watch a different service, change `SERVICE_ID` in `check.py`.
- Stop it any time with `./uninstall.sh`.

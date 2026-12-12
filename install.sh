#!/bin/sh
# Install the launchd job so the check runs every 2 minutes in the background.
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
PLIST="$HOME/Library/LaunchAgents/com.user.chromehearts-alert.plist"
[ -f "$DIR/config.env" ] || cp "$DIR/config.example.env" "$DIR/config.env"
sed "s#__DIR__#$DIR#g" "$DIR/launchd/com.user.chromehearts-alert.plist" > "$PLIST"
launchctl unload "$PLIST" 2>/dev/null || true
launchctl load "$PLIST"
echo "Installed. Checking every 2 minutes. Log: $DIR/check.log"

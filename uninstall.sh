#!/bin/sh
# Stop and remove the background job.
PLIST="$HOME/Library/LaunchAgents/com.user.chromehearts-alert.plist"
launchctl unload "$PLIST" 2>/dev/null || true
rm -f "$PLIST"
echo "Uninstalled."

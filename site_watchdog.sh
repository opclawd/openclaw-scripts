#!/bin/bash

# Site Watchdog Script
# Checks if https://example.com is up and running

URL="https://example.com"
STATUS_CODE=$(curl -s -o /dev/null -w "%{http_code}" "$URL")

# Ensure alerts directory exists
mkdir -p alerts

if [ "$STATUS_CODE" -eq 200 ]; then
    echo "✓ Site is UP (HTTP $STATUS_CODE)"
    # Reset fail count if site is back up
    if [ -f alerts/fail_count.txt ]; then
        rm alerts/fail_count.txt
        echo "Fail count reset."
    fi
else
    echo "✗ Site is DOWN (HTTP $STATUS_CODE)"
    
    # Increment fail count
    if [ -f alerts/fail_count.txt ]; then
        FAIL_COUNT=$(cat alerts/fail_count.txt)
        FAIL_COUNT=$((FAIL_COUNT + 1))
    else
        FAIL_COUNT=1
    fi
    
    echo "$FAIL_COUNT" > alerts/fail_count.txt
    echo "Fail count: $FAIL_COUNT"
    
    # If 3 or more failures, create site_down alert
    if [ "$FAIL_COUNT" -ge 3 ]; then
        echo "ALERT: Site has been down for $FAIL_COUNT consecutive checks." > alerts/site_down.txt
        echo "$(date): Site DOWN - HTTP $STATUS_CODE" >> alerts/site_down.txt
        echo "Created alerts/site_down.txt"
    fi
fi

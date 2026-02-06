#!/bin/bash

# Price Monitor Script
# Fetches book data from books.toscrape.com and logs it

URL="https://books.toscrape.com/"
LOG_FILE="logs/price_history.csv"

# Create logs directory if it doesn't exist
mkdir -p logs

# Create CSV header if file doesn't exist
if [ ! -f "$LOG_FILE" ]; then
    echo "timestamp,title,price" > "$LOG_FILE"
fi

# Fetch the page
HTML=$(curl -s "$URL")

# Extract title of first book (from the first <h3><a> with title attribute)
TITLE=$(echo "$HTML" | grep -oP '<h3>.*?</h3>' | head -1 | grep -oP 'title="[^"]+"' | cut -d'"' -f2 | sed 's/,/ /g')

# Extract price of first book (from the first <p class="price_color">)
PRICE=$(echo "$HTML" | grep -oP '<p class="price_color">[^<]+</p>' | head -1 | grep -oP '>[^<]+<' | tr -d '<>' | sed 's/£//g')

# Get timestamp
TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S')

# Append to CSV
echo "$TIMESTAMP,$TITLE,$PRICE" >> "$LOG_FILE"

# Output result
echo "Logged: $TIMESTAMP | $TITLE | £$PRICE"

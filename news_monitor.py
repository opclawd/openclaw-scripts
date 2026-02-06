#!/usr/bin/env python3
"""
News Monitor - Hacker News AI Filter
Fetches HN frontpage RSS and filters for AI-related news
"""

import urllib.request
import xml.etree.ElementTree as ET
import json
import re
from datetime import datetime

# Config
RSS_URL = "https://hnrss.org/frontpage"
OUTPUT_FILE = "exports/ai_news.json"
# Keywords to filter by (case insensitive)
KEYWORDS = ["AI", "OpenAI", "GPT", "LLM", "Claude"]

def fetch_rss(url):
    """Fetch RSS feed from URL"""
    headers = {
        'User-Agent': 'Mozilla/5.0 (compatible; NewsBot/1.0)'
    }
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as response:
        return response.read()

def parse_rss(xml_data):
    """Parse RSS XML and extract items"""
    root = ET.fromstring(xml_data)
    
    # Handle RSS 2.0 namespace
    ns = {'': root.tag.split('}')[0].strip('{') if '}' in root.tag else ''}
    
    items = []
    # Find all item elements
    for item in root.iter('item'):
        entry = {}
        for child in item:
            tag = child.tag.split('}')[-1] if '}' in child.tag else child.tag
            entry[tag] = child.text or ''
        items.append(entry)
    
    return items

def matches_keywords(title, keywords):
    """Check if title matches any keyword (case insensitive)"""
    if not title:
        return False
    title_lower = title.lower()
    for kw in keywords:
        if kw.lower() in title_lower:
            return True
    return False

def filter_ai_news(items, keywords):
    """Filter items by AI keywords in title"""
    filtered = []
    for item in items:
        title = item.get('title', '')
        if matches_keywords(title, keywords):
            filtered.append({
                'title': title,
                'link': item.get('link', ''),
                'pubDate': item.get('pubDate', ''),
                'description': item.get('description', '')[:200] + '...' if len(item.get('description', '')) > 200 else item.get('description', '')
            })
    return filtered

def main():
    print("📰 Fetching Hacker News RSS...")
    xml_data = fetch_rss(RSS_URL)
    
    print("🔍 Parsing XML...")
    items = parse_rss(xml_data)
    print(f"   Found {len(items)} total items")
    
    print(f"🤖 Filtering for AI keywords: {KEYWORDS}")
    ai_news = filter_ai_news(items, KEYWORDS)
    print(f"   Found {len(ai_news)} AI-related items")
    
    # Build output structure
    output = {
        'metadata': {
            'source': RSS_URL,
            'fetched_at': datetime.now().isoformat(),
            'total_items': len(items),
            'filtered_items': len(ai_news),
            'keywords': KEYWORDS
        },
        'items': ai_news
    }
    
    # Save to JSON
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Saved to {OUTPUT_FILE}")
    print(f"\n📊 Summary:")
    print(f"   Total items scanned: {len(items)}")
    print(f"   AI-related items: {len(ai_news)}")
    
    # Show titles
    if ai_news:
        print(f"\n📝 AI News Titles:")
        for i, item in enumerate(ai_news[:10], 1):
            print(f"   {i}. {item['title'][:70]}...")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Tech Digest Generator
Lee RSS de Hacker News y Lobste.rs, genera reporte HTML con dark theme.
"""

import urllib.request
import xml.etree.ElementTree as ET
from html import escape
from datetime import datetime

# Configuración
FEEDS = {
    "Hacker News": "https://hnrss.org/frontpage",
    "Lobste.rs": "https://lobste.rs/rss"
}

OUTPUT_FILE = "reports/tech_digest.html"

def fetch_rss(url):
    """Obtiene y parsea RSS feed."""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.0'
        }
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=15) as response:
            data = response.read()
            root = ET.fromstring(data)
            return root
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return None

def parse_items(root, source_name, max_items=10):
    """Extrae items del RSS."""
    items = []
    if root is None:
        return items
    
    # Buscar channel/items (RSS 2.0)
    channel = root.find('channel')
    if channel is not None:
        for item in channel.findall('item')[:max_items]:
            title = item.find('title')
            link = item.find('link')
            pub_date = item.find('pubDate')
            
            items.append({
                'title': title.text if title is not None else 'Sin título',
                'link': link.text if link is not None else '#',
                'date': pub_date.text if pub_date is not None else 'Fecha desconocida',
                'source': source_name
            })
    else:
        # Atom feed fallback
        ns = {'atom': 'http://www.w3.org/2005/Atom'}
        for entry in root.findall('atom:entry', ns)[:max_items]:
            title = entry.find('atom:title', ns)
            link = entry.find('atom:link', ns)
            updated = entry.find('atom:updated', ns)
            
            link_href = link.get('href') if link is not None else '#'
            
            items.append({
                'title': title.text if title is not None else 'Sin título',
                'link': link_href,
                'date': updated.text if updated is not None else 'Fecha desconocida',
                'source': source_name
            })
    
    return items

def generate_html(all_items):
    """Genera el HTML del reporte."""
    
    hn_items = [i for i in all_items if i['source'] == 'Hacker News']
    lobsters_items = [i for i in all_items if i['source'] == 'Lobste.rs']
    
    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Tech Digest - RSS Aggregator</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css">
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            background: #0a0a0f;
            color: #e0e0e0;
            min-height: 100vh;
            line-height: 1.6;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            padding: 2rem;
        }}
        header {{
            text-align: center;
            padding: 3rem 0;
            border-bottom: 2px solid #ff6b35;
            margin-bottom: 2rem;
        }}
        header h1 {{
            font-size: 2.5rem;
            color: #ff6b35;
            margin-bottom: 0.5rem;
        }}
        header p {{
            color: #888;
            font-size: 1.1rem;
        }}
        .timestamp {{
            color: #f7931e;
            font-size: 0.9rem;
            margin-top: 1rem;
        }}
        .sources-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(500px, 1fr));
            gap: 2rem;
        }}
        @media (max-width: 600px) {{
            .sources-grid {{
                grid-template-columns: 1fr;
            }}
        }}
        .source-card {{
            background: #14141f;
            border-radius: 12px;
            padding: 1.5rem;
            border: 1px solid #1f1f2e;
        }}
        .source-header {{
            display: flex;
            align-items: center;
            gap: 0.75rem;
            margin-bottom: 1.5rem;
            padding-bottom: 1rem;
            border-bottom: 1px solid #1f1f2e;
        }}
        .source-header i {{
            font-size: 1.5rem;
            color: #ff6b35;
        }}
        .source-header h2 {{
            color: #fff;
            font-size: 1.3rem;
        }}
        .article-list {{
            list-style: none;
        }}
        .article-item {{
            padding: 1rem;
            margin-bottom: 0.75rem;
            background: #1a1a2e;
            border-radius: 8px;
            border-left: 3px solid #ff6b35;
            transition: transform 0.2s, background 0.2s;
        }}
        .article-item:hover {{
            transform: translateX(5px);
            background: #252538;
        }}
        .article-title {{
            font-size: 1rem;
            margin-bottom: 0.5rem;
        }}
        .article-title a {{
            color: #e0e0e0;
            text-decoration: none;
            transition: color 0.2s;
        }}
        .article-title a:hover {{
            color: #ff6b35;
        }}
        .article-meta {{
            display: flex;
            gap: 1rem;
            font-size: 0.8rem;
            color: #888;
        }}
        .article-meta i {{
            color: #f7931e;
        }}
        footer {{
            text-align: center;
            padding: 2rem;
            margin-top: 3rem;
            color: #666;
            border-top: 1px solid #1f1f2e;
        }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1><i class="fas fa-rss"></i> Tech Digest</h1>
            <p>Agregador de noticias tech desde Hacker News y Lobste.rs</p>
            <div class="timestamp">
                <i class="fas fa-clock"></i> Generado: {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}
            </div>
        </header>
        
        <div class="sources-grid">
            <div class="source-card">
                <div class="source-header">
                    <i class="fab fa-hacker-news"></i>
                    <h2>Hacker News</h2>
                </div>
                <ul class="article-list">
"""
    
    for item in hn_items:
        html += f"""
                    <li class="article-item">
                        <div class="article-title">
                            <a href="{escape(item['link'])}" target="_blank" rel="noopener">
                                {escape(item['title'])}
                            </a>
                        </div>
                        <div class="article-meta">
                            <span><i class="fas fa-calendar"></i> {escape(item['date'][:25])}</span>
                        </div>
                    </li>
"""
    
    html += """
                </ul>
            </div>
            
            <div class="source-card">
                <div class="source-header">
                    <i class="fas fa-lobster"></i>
                    <h2>Lobste.rs</h2>
                </div>
                <ul class="article-list">
"""
    
    for item in lobsters_items:
        html += f"""
                    <li class="article-item">
                        <div class="article-title">
                            <a href="{escape(item['link'])}" target="_blank" rel="noopener">
                                {escape(item['title'])}
                            </a>
                        </div>
                        <div class="article-meta">
                            <span><i class="fas fa-calendar"></i> {escape(item['date'][:25])}</span>
                        </div>
                    </li>
"""
    
    html += """
                </ul>
            </div>
        </div>
        
        <footer>
            <p>Tech Digest <i class="fas fa-code"></i> Generado automáticamente</p>
        </footer>
    </div>
</body>
</html>
"""
    
    return html

def main():
    print("🚀 Iniciando Tech Digest Generator...")
    
    all_items = []
    
    for source_name, url in FEEDS.items():
        print(f"📡 Fetching {source_name}...")
        root = fetch_rss(url)
        items = parse_items(root, source_name, max_items=10)
        all_items.extend(items)
        print(f"   ✓ {len(items)} artículos obtenidos")
    
    print(f"\n📊 Total de artículos: {len(all_items)}")
    
    # Generar HTML
    html_content = generate_html(all_items)
    
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"\n✅ Reporte generado: {OUTPUT_FILE}")
    
    return all_items

if __name__ == "__main__":
    main()

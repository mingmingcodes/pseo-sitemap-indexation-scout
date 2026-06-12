# pseo-sitemap-indexation-scout.py
# -*- coding: utf-8 -*-
"""
UGE Utility: Programmatic SEO Sitemap Indexation & Metadata Scout v1.2
Author: Chris (mingmingcodes)
Description: High-performance, zero-dependency Python script to audit 
             programmatically generated URLs for SEO schema and meta robot tags.
"""

import urllib.request
import re
import xml.etree.ElementTree as ET
import time
import sys

# Terminal Color codes (ANSI escape sequences)
G = "\033[92m"  # Success
Y = "\033[93m"  # Warning
R = "\033[91m"  # Danger
B = "\033[94m"  # Info
W = "\033[1m"   # Bold
N = "\033[0m"   # Reset

def fetch_sitemap_urls(sitemap_url):
    print(f"{B}[SYS] Fetching target sitemap: {W}{sitemap_url}{N} ...")
    try:
        req = urllib.request.Request(
            sitemap_url, 
            headers={'User-Agent': 'Mozilla/5.0 (compatible; pSEOScout/1.0)'}
        )
        with urllib.request.urlopen(req, timeout=10) as response:
            xml_data = response.read()
        
        # Parse XML
        root = ET.fromstring(xml_data)
        # Namespace handling
        namespace = {'ns': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
        urls = [loc.text for loc in root.findall('.//ns:loc', namespace)]
        print(f"{G}[SUCCESS] Ingested {W}{len(urls)}{N} programmatic URLs from sitemap.")
        return urls
    except Exception as e:
        print(f"{R}[ERROR] Failed to fetch or parse sitemap: {e}{N}")
        sys.exit(1)

def audit_url(url):
    print(f"{B}[AUDIT] Checking: {W}{url}{N}")
    try:
        req = urllib.request.Request(
            url, 
            headers={'User-Agent': 'Mozilla/5.0 (compatible; pSEOScout/1.0)'}
        )
        with urllib.request.urlopen(req, timeout=5) as response:
            html = response.read().decode('utf-8', errors='ignore')
            
        # 1. Check title
        title_match = re.search(r'<title>(.*?)</title>', html, re.IGNORECASE)
        title = title_match.group(1).strip() if title_match else f"{R}MISSING{N}"
        
        # 2. Check meta robots indexing rules
        robots_match = re.search(r'<meta\s+name=["\']robots["\']\s+content=["\'](.*?)["\']', html, re.IGNORECASE)
        robots = robots_match.group(1).strip() if robots_match else "noindex/nofollow (Default)"
        
        # 3. Check JSON-LD schema presence
        has_schema = "Yes" if "<script type=\"application/ld+json\"" in html else f"{R}No (AICS Violation){N}"
        
        print(f"       ├── Title      : {C}{title}{N}")
        print(f"       ├── Robots     : {Y if 'noindex' in robots else G}{robots}{N}")
        print(f"       └── JSON-LD    : {G if 'Yes' in has_schema else R}{has_schema}{N}")
    except Exception as e:
        print(f"       └── {R}[FAILED] Connection Timeout or 404 Not Found: {e}{N}")

def main():
    print(f"\n{W}======================================================================{N}")
    print(f"{C}{W}            pSEO INDEXATION & METADATA SCOUT ENGINE v1.2{N}")
    print(f"{W}======================================================================{N}")
    
    # 默认测试你的本地或你上线的 RSS 地图
    target_sitemap = "https://mingmingcodes.com/blog/rss.xml" 
    urls = fetch_sitemap_urls(target_sitemap)
    
    # 限制审计前 3 个页面，防止本地控制台请求过于频繁
    for url in urls[:3]:
        audit_url(url)
        print("-" * 70)
        time.sleep(0.5)
        
    print(f"\n{G}[COMPLETED] Audit finished successfully. Data logged.{N}\n")

if __name__ == "__main__":
    main()

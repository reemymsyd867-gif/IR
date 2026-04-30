import requests
from bs4 import BeautifulSoup
import sqlite3
import time
from urllib.parse import urljoin, urlparse
from collections import deque
import re

# ========== Database setup ==========
DB_NAME = 'wiki_pages.db'
conn = sqlite3.connect(DB_NAME)
c = conn.cursor()

# Table for pages (corrected: comma after AUTOINCREMENT)
c.execute('''
    CREATE TABLE IF NOT EXISTS pages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        url TEXT UNIQUE,
        html_content TEXT,
        clean_text TEXT,
        lang TEXT,
        crawled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
''')

# Tables for crawler state (resume after disconnection)
c.execute('''
    CREATE TABLE IF NOT EXISTS crawler_state (
        key TEXT PRIMARY KEY,
        value TEXT
    )
''')

c.execute('''
    CREATE TABLE IF NOT EXISTS queue (
        url TEXT PRIMARY KEY
    )
''')
conn.commit()

# ========== Helper functions ==========
def is_english_page(soup):
    html_tag = soup.find('html')
    if html_tag and html_tag.get('lang'):
        return html_tag.get('lang').startswith('en')
    return True  # Assume English for en.wikipedia.org

def is_article_url(url):
    """Keep only real Wikipedia articles, not special/edit/talk pages"""
    parsed = urlparse(url)
    if parsed.netloc != 'en.wikipedia.org':
        return False
    # Exclude special pages
    if re.search(r'/(Special:|Talk:|User:|Wikipedia:|File:|MediaWiki:|Template:|Help:|Category:|Portal:|Book:|Draft:|TimedText:|Module:|Main_Page\?|action=edit|#)', parsed.path):
        return False
    return parsed.path.startswith('/wiki/')

def extract_links(soup, base_url):
    links = []
    for a in soup.find_all('a', href=True):
        full_url = urljoin(base_url, a['href'])
        if 'en.wikipedia.org' in urlparse(full_url).netloc:
            if not full_url.endswith(('.pdf', '.jpg', '.png', '.mp4', '.xml', '.ogg')):
                if is_article_url(full_url):
                    links.append(full_url)
    return links

def save_page(url, html, clean_text, lang):
    try:
        c.execute('''
            INSERT OR IGNORE INTO pages (url, html_content, clean_text, lang)
            VALUES (?, ?, ?, ?)
        ''', (url, html, clean_text, lang))
        conn.commit()
        return True
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        return False

def save_queue(queue):
    c.execute('DELETE FROM queue')
    for url in queue:
        c.execute('INSERT OR IGNORE INTO queue (url) VALUES (?)', (url,))
    conn.commit()

def load_queue():
    c.execute('SELECT url FROM queue')
    rows = c.fetchall()
    return deque([row[0] for row in rows])

def save_visited(visited):
    c.execute('REPLACE INTO crawler_state (key, value) VALUES (?, ?)', ('visited', ','.join(visited)))
    conn.commit()

def load_visited():
    c.execute('SELECT value FROM crawler_state WHERE key = "visited"')
    row = c.fetchone()
    return set(row[0].split(',')) if row else set()

# ========== Main crawler for Wikipedia ==========
def crawl_wiki(max_pages=3000):
    start_url = "https://en.wikipedia.org/wiki/Main_Page"
    
    # Load previous state if exists
    queue = load_queue()
    visited = load_visited()
    if not queue:
        queue = deque([start_url])
        visited = set()
    
    # Count already saved pages
    c.execute("SELECT COUNT(*) FROM pages")
    count = c.fetchone()[0]
    print(f"Resuming crawl. Already saved: {count} pages. Target: {max_pages}")
    
    while queue and count < max_pages:
        url = queue.popleft()
        if url in visited:
            continue
        visited.add(url)
        
        try:
            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
            response = requests.get(url, headers=headers, timeout=15)
            if response.status_code != 200:
                print(f"[SKIP] {url} - status {response.status_code}")
                continue
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            if not is_english_page(soup):
                continue
            
            clean_text = soup.get_text(separator=' ', strip=True)
            
            if save_page(url, response.text, clean_text, 'en'):
                count += 1
                print(f"[SAVED] {count}/{max_pages}: {url}")
            
            new_links = extract_links(soup, url)
            for link in new_links:
                if link not in visited and link not in queue:
                    queue.append(link)
            
            # Save progress every 10 pages
            if count % 10 == 0:
                save_queue(queue)
                save_visited(visited)
                conn.commit()
            
            time.sleep(0.5)  # Polite crawling
            
        except requests.exceptions.RequestException as e:
            print(f"[ERROR] {url}: {e}")
        except Exception as e:
            print(f"[ERROR] Unexpected: {e}")
    
    # Final save
    save_queue(queue)
    save_visited(visited)
    conn.commit()
    print(f"\n[DONE] Crawling finished. Saved {count} pages.")
    conn.close()

# ========== Run ==========
if __name__ == "__main__":
    crawl_wiki(max_pages=3000)
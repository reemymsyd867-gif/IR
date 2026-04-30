import os
import re
import json
import sqlite3
from bs4 import BeautifulSoup
from nltk.stem import PorterStemmer
import nltk

nltk.download('punkt')

DB_PATH = "C:/IR_PROJECT/wiki_pages/wiki_pages.db"
STOPWORDS_FILE = "stopwords.txt"
OUTPUT_INDEX = "inverted_index.json"

def load_stopwords():
    if not os.path.exists(STOPWORDS_FILE):
        return set()
    with open(STOPWORDS_FILE, 'r', encoding='utf-8') as f:
        return set(f.read().splitlines())

def clean_text(text, stopwords, stemmer):
    if not text: return []
    text = BeautifulSoup(text, 'html.parser').get_text()
    text = text.lower()
    text = re.sub(r'[^\w\s]', ' ', text)
    words = text.split()
    words = [w for w in words if w not in stopwords and len(w) > 1]
    words = [stemmer.stem(w) for w in words]
    return words

def build_index():
    stopwords = load_stopwords()
    stemmer = PorterStemmer()
    inverted_index = {}
    
    if not os.path.exists(DB_PATH):
        print("Error: DB not found")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        # Note: Added LIMIT 500 to test first. Remove 'LIMIT 500' to index everything.
        cursor.execute("SELECT url, html_content FROM pages LIMIT 500")
        rows = cursor.fetchall()
        
        for i, row in enumerate(rows):
            doc_id = row[0]
            content = row[1]
            
            if i % 50 == 0:
                print(f"Processing: {i}/{len(rows)}")
            
            tokens = clean_text(content, stopwords, stemmer)
            
            for pos, token in enumerate(tokens):
                if token not in inverted_index:
                    inverted_index[token] = []
                
                found = False
                for entry in inverted_index[token]:
                    if entry['doc_id'] == doc_id:
                        entry['frequency'] += 1
                        entry['positions'].append(pos)
                        found = True
                        break
                
                if not found:
                    inverted_index[token].append({
                        'doc_id': doc_id,
                        'frequency': 1,
                        'positions': [pos]
                    })

    except Exception as e:
        print(f"Error: {e}")
    finally:
        conn.close()
    
    with open(OUTPUT_INDEX, 'w', encoding='utf-8') as f:
        json.dump(inverted_index, f, indent=2)
    
    print("Process Completed. Check inverted_index.json")

if __name__ == "__main__":
    build_index()
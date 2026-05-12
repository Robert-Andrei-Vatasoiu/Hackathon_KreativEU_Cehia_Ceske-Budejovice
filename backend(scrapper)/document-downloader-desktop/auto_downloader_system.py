import os
import re
import sys
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
from datetime import datetime

def extract_date_from_html(soup):
    """Extrage data din HTML"""
    date_elem = soup.find('p', class_='date-label') or soup.find('p', class_='mobile-date-label')
    
    if date_elem:
        date_text = date_elem.get_text().strip()
        match = re.search(r'(\d{2})\.(\d{2})\.(\d{4})', date_text)
        if match:
            day, month, year = match.groups()
            return f"{day}.{month}.{year}"
    
    date_match = re.search(r'(\d{2})\.(\d{2})\.(\d{4})', str(soup))
    if date_match:
        return date_match.group(0)
    
    return datetime.now().strftime("%d.%m.%Y")

def extract_text_content(soup):
    """Extrage textul principal"""
    # Prioritate: tx-dlf-fulltextselection (Deutsche Digitale Bibliothek)
    fulltext_div = soup.find('div', id='tx-dlf-fulltextselection')
    if fulltext_div:
        text = fulltext_div.get_text(separator='\n', strip=True)
        text = re.sub(r'\n\s*\n', '\n\n', text)
        return text
    
    # Alte containere
    text_containers = [
        soup.find('div', class_='text-content'),
        soup.find('div', class_='article-text'),
        soup.find('div', class_='content-text'),
        soup.find('article'),
        soup.find('main')
    ]
    
    for container in text_containers:
        if container:
            text = container.get_text(separator='\n', strip=True)
            text = re.sub(r'\n\s*\n', '\n\n', text)
            return text
    
    body = soup.find('body')
    if body:
        return body.get_text(separator='\n', strip=True)
    
    return ""

def download_document(url):
    """Descarcă automat documentul de la URL"""
    
    print(f"📥 Procesez: {url}")
    
    try:
        # Setup Chrome headless
        chrome_options = Options()
        chrome_options.add_argument('--headless')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--no-sandbox')
        
        driver = webdriver.Chrome(options=chrome_options)
        driver.get(url)
        
        # Așteaptă încărcarea div-ului cu textul
        print(f"   ⏳ Aștept încărcarea textului...")
        time.sleep(5)  # Așteaptă JavaScript
        
        # Ia HTML-ul după ce s-a încărcat JavaScript
        page_source = driver.page_source
        driver.quit()
        
        soup = BeautifulSoup(page_source, 'html.parser')
        
        # Extrage data
        date = extract_date_from_html(soup)
        
        # Extrage textul
        text = extract_text_content(soup)
        
        if not text:
            print(f"   ❌ Nu am găsit text")
            return False
        
        # Salvează
        download_path = os.path.join(os.path.expanduser("~"), "Downloads", "Documente_Auto")
        if not os.path.exists(download_path):
            os.makedirs(download_path)
        
        filename = f"{date.replace('.', '-')}.txt"
        filepath = os.path.join(download_path, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(f"URL: {url}\n")
            f.write(f"Data: {date}\n")
            f.write(f"Extras: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}\n")
            f.write("=" * 70 + "\n\n")
            f.write(text)
        
        print(f"   ✅ Salvat: {filename} ({len(text)} caractere)")
        return True
        
    except Exception as e:
        print(f"   ❌ Eroare: {str(e)[:50]}")
        return False

def main():
    print("=" * 70)
    print("SISTEM AUTOMAT DE DESCĂRCARE DOCUMENTE")
    print("=" * 70)
    print("\nIntrodu linkuri (câte unul pe linie, Enter gol pentru a începe):\n")
    
    urls = []
    while True:
        url = input("> ").strip()
        if not url:
            break
        urls.append(url)
    
    if not urls:
        print("\n❌ Niciun link introdus!")
        return
    
    print(f"\n{'=' * 70}")
    print(f"📥 Încep descărcarea a {len(urls)} documente...\n")
    
    success = 0
    failed = 0
    
    for i, url in enumerate(urls, 1):
        print(f"[{i}/{len(urls)}]", end=" ")
        if download_document(url):
            success += 1
        else:
            failed += 1
        print()
    
    download_path = os.path.join(os.path.expanduser("~"), "Downloads", "Documente_Auto")
    
    print(f"{'=' * 70}")
    print(f"🎉 GATA!")
    print(f"✅ Descărcate: {success}")
    print(f"❌ Eșuate: {failed}")
    print(f"📁 Locație: {download_path}")
    print(f"{'=' * 70}\n")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        # Mod automat cu parametri
        for url in sys.argv[1:]:
            download_document(url)
    else:
        # Mod interactiv
        main()
        input("Apasă Enter pentru a închide...")

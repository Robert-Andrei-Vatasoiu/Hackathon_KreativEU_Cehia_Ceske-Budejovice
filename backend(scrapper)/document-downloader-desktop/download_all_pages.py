import os
import re
import sys
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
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
    """Extrage textul din tx-dlf-fulltextselection"""
    fulltext_div = soup.find('div', id='tx-dlf-fulltextselection')
    if fulltext_div:
        text = fulltext_div.get_text(separator='\n', strip=True)
        text = re.sub(r'\n\s*\n', '\n\n', text)
        return text
    return ""

def get_total_pages(soup):
    """Detectează numărul total de pagini"""
    # Caută în tx-dlf-pagegrid-pagination (Deutsche Digitale Bibliothek)
    pagination_elements = soup.find_all(class_='tx-dlf-pagegrid-pagination')
    
    if pagination_elements:
        max_page = len(pagination_elements)
        return max_page
    
    # Fallback: caută în linkuri
    pagination = soup.find_all('a', href=True)
    max_page = 1
    
    for link in pagination:
        href = link.get('href', '')
        match = re.search(r'issuepage=(\d+)', href)
        if match:
            page_num = int(match.group(1))
            if page_num > max_page:
                max_page = page_num
    
    return max_page

def download_all_pages(base_url):
    """Descarcă automat toate paginile dintr-un document"""
    
    print("=" * 70)
    print("DESCĂRCARE AUTOMATĂ - TOATE PAGINILE")
    print("=" * 70)
    print(f"\n🌐 URL: {base_url}\n")
    
    # Setup Chrome
    chrome_options = Options()
    chrome_options.add_argument('--headless')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--no-sandbox')
    
    driver = webdriver.Chrome(options=chrome_options)
    
    try:
        # Accesează prima pagină pentru a detecta numărul total
        driver.get(base_url)
        time.sleep(5)
        
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        
        # Extrage data
        date = extract_date_from_html(soup)
        print(f"📅 Data: {date}")
        
        # Detectează numărul de pagini
        total_pages = get_total_pages(soup)
        print(f"📄 Pagini detectate: {total_pages}\n")
        
        # Creează folder pentru salvare
        download_path = os.path.join(os.path.expanduser("~"), "Downloads", "Documente_Auto")
        if not os.path.exists(download_path):
            os.makedirs(download_path)
        
        # Lista pentru a stoca textul tuturor paginilor
        all_pages_text = []
        
        # Descarcă fiecare pagină
        for page_num in range(1, total_pages + 1):
            print(f"[{page_num}/{total_pages}] Pagina {page_num}...", end=" ")
            
            # Construiește URL-ul paginii
            if '?' in base_url:
                page_url = re.sub(r'issuepage=\d+', f'issuepage={page_num}', base_url)
                if 'issuepage=' not in page_url:
                    page_url += f'&issuepage={page_num}'
            else:
                page_url = f"{base_url}?issuepage={page_num}"
            
            # Accesează pagina
            driver.get(page_url)
            time.sleep(5)
            
            # Extrage textul
            soup = BeautifulSoup(driver.page_source, 'html.parser')
            text = extract_text_content(soup)
            
            if not text:
                print("❌ Nu am găsit text")
                continue
            
            # Adaugă textul la lista completă
            all_pages_text.append(f"\n{'=' * 70}\n")
            all_pages_text.append(f"PAGINA {page_num}\n")
            all_pages_text.append(f"{'=' * 70}\n\n")
            all_pages_text.append(text)
            
            print(f"✅ {len(text)} caractere")
        
        # Salvează toate paginile unite într-un singur fișier
        filename = f"{date.replace('.', '-')}.txt"
        filepath = os.path.join(download_path, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(f"URL: {base_url}\n")
            f.write(f"Data: {date}\n")
            f.write(f"Total pagini: {total_pages}\n")
            f.write(f"Extras: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}\n")
            f.write("=" * 70 + "\n")
            f.write(''.join(all_pages_text))
        
        total_chars = sum(len(text) for text in all_pages_text if not text.startswith('='))
        
        print(f"\n{'=' * 70}")
        print(f"🎉 GATA! Unite {total_pages} pagini în 1 fișier")
        print(f"📄 Fișier: {filename}")
        print(f"📝 Total: {total_chars} caractere")
        print(f"📁 Locație: {download_path}")
        print(f"{'=' * 70}\n")
        
    except Exception as e:
        print(f"\n❌ Eroare: {e}")
    finally:
        driver.quit()

def main():
    if len(sys.argv) > 1:
        url = sys.argv[1]
    else:
        print("=" * 70)
        print("DESCĂRCARE AUTOMATĂ - TOATE PAGINILE")
        print("=" * 70)
        print("\nIntrodu URL-ul documentului:")
        url = input("> ").strip()
    
    if not url:
        print("❌ URL invalid!")
        return
    
    download_all_pages(url)

if __name__ == "__main__":
    main()

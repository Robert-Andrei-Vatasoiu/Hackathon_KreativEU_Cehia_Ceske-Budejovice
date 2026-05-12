import os
import re
import requests
from bs4 import BeautifulSoup
from datetime import datetime

def extract_date_from_html(soup):
    """Extrage data din HTML"""
    # Caută în <p class="date-label">
    date_elem = soup.find('p', class_='date-label')
    if not date_elem:
        date_elem = soup.find('p', class_='mobile-date-label')
    
    if date_elem:
        date_text = date_elem.get_text().strip()
        # Extrage data în format DD.MM.YYYY
        match = re.search(r'(\d{2})\.(\d{2})\.(\d{4})', date_text)
        if match:
            day, month, year = match.groups()
            return f"{day}.{month}.{year}"
    
    # Fallback: caută orice dată în format DD.MM.YYYY
    date_match = re.search(r'(\d{2})\.(\d{2})\.(\d{4})', str(soup))
    if date_match:
        return date_match.group(0)
    
    # Dacă nu găsește, folosește timestamp
    return datetime.now().strftime("%d.%m.%Y")

def extract_text_content(soup):
    """Extrage textul principal din pagină"""
    # Caută div-ul cu textul (partea stângă)
    text_containers = [
        soup.find('div', class_='text-content'),
        soup.find('div', class_='article-text'),
        soup.find('div', class_='content-text'),
        soup.find('article'),
        soup.find('main')
    ]
    
    for container in text_containers:
        if container:
            # Extrage tot textul, elimină spații multiple
            text = container.get_text(separator='\n', strip=True)
            # Curăță textul
            text = re.sub(r'\n\s*\n', '\n\n', text)  # Max 2 newlines consecutive
            return text
    
    # Fallback: extrage tot textul din body
    body = soup.find('body')
    if body:
        return body.get_text(separator='\n', strip=True)
    
    return ""

def download_text_from_url(url):
    """Descarcă textul dintr-un URL și salvează în .txt"""
    
    print("=" * 70)
    print("TEXT EXTRACTOR - Descarcă text din pagini web")
    print("=" * 70)
    print(f"\n🌐 Accesez: {url}\n")
    
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=15)
        response.encoding = response.apparent_encoding  # Detectează encoding corect
        
        if response.status_code != 200:
            print(f"❌ Eroare: Status code {response.status_code}")
            return
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Extrage data
        date = extract_date_from_html(soup)
        print(f"📅 Data găsită: {date}")
        
        # Extrage textul
        text = extract_text_content(soup)
        
        if not text:
            print("❌ Nu am găsit text pe această pagină!")
            return
        
        print(f"📝 Text extras: {len(text)} caractere")
        
        # Salvează în fișier
        download_path = os.path.join(os.path.expanduser("~"), "Downloads", "Texte_Extrase")
        if not os.path.exists(download_path):
            os.makedirs(download_path)
        
        # Numele fișierului = data
        filename = f"{date.replace('.', '-')}.txt"
        filepath = os.path.join(download_path, filename)
        
        # Salvează cu encoding UTF-8
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(f"URL: {url}\n")
            f.write(f"Data: {date}\n")
            f.write(f"Extras la: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}\n")
            f.write("=" * 70 + "\n\n")
            f.write(text)
        
        print(f"\n✅ Salvat: {filename}")
        print(f"📁 Locație: {filepath}")
        print(f"\n{'=' * 70}\n")
        
    except Exception as e:
        print(f"❌ Eroare: {e}")

def main():
    print("=" * 70)
    print("TEXT EXTRACTOR")
    print("=" * 70)
    print("\nIntrodu URL-ul paginii:")
    url = input("> ").strip()
    
    if not url:
        print("❌ URL invalid!")
        return
    
    download_text_from_url(url)
    input("\nApasă Enter pentru a închide...")

if __name__ == "__main__":
    main()

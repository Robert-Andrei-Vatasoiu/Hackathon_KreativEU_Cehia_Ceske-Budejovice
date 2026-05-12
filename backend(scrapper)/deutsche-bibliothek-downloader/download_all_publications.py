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

def extract_newspaper_name(soup):
    """Extrage numele ziarului din HTML"""
    # Caută în title
    title_elem = soup.find('title')
    if title_elem:
        title_text = title_elem.get_text().strip()
        # Extrage numele înainte de " - "
        if ' - ' in title_text:
            name = title_text.split(' - ')[0].strip()
            # Curăță numele pentru a fi valid ca nume de fișier
            name = re.sub(r'[<>:"/\\|?*]', '', name)
            name = re.sub(r'\s+', '_', name)
            return name
    
    # Caută în h1 sau alte elemente
    h1_elem = soup.find('h1')
    if h1_elem:
        name = h1_elem.get_text().strip()
        name = re.sub(r'[<>:"/\\|?*]', '', name)
        name = re.sub(r'\s+', '_', name)
        return name
    
    return "Newspaper"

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
    # Încearcă mai întâi div-ul principal
    fulltext_div = soup.find('div', id='tx-dlf-fulltextselection')
    if fulltext_div:
        text = fulltext_div.get_text(separator='\n', strip=True)
        text = re.sub(r'\n\s*\n', '\n\n', text)
        if text:
            return text
    
    # Încearcă div-ul wrapper
    wrapper_div = soup.find('div', id='tx-dlf-fulltext-wrapper')
    if wrapper_div:
        text = wrapper_div.get_text(separator='\n', strip=True)
        text = re.sub(r'\n\s*\n', '\n\n', text)
        if text:
            return text
    
    # Încearcă div-ul fulltext direct
    fulltext_inner = soup.find('div', id='tx-dlf-fulltext')
    if fulltext_inner:
        text = fulltext_inner.get_text(separator='\n', strip=True)
        text = re.sub(r'\n\s*\n', '\n\n', text)
        return text
    
    return ""

def get_total_pages(soup):
    """Detectează numărul total de pagini"""
    pagination_elements = soup.find_all(class_='tx-dlf-pagegrid-pagination')
    
    if pagination_elements:
        return len(pagination_elements)
    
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

def download_publications_realtime(search_url, limit, year_start, year_end, max_seconds, output_folder):
    """Descarcă publicațiile în timp real pe măsură ce le găsește"""
    
    print(f"🔍 Caut și descarc publicații în timp real...\n")
    
    chrome_options = Options()
    # chrome_options.add_argument('--headless')  # Dezactivat - nu funcționează în headless
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--no-sandbox')
    
    driver = webdriver.Chrome(options=chrome_options)
    
    seen_ids = set()
    start_time = time.time()
    downloaded = 0
    page_num = 1
    
    try:
        while True:
            # Verifică timeout
            if max_seconds and (time.time() - start_time) > max_seconds:
                print(f"\n⏱️  Timeout atins ({max_seconds}s) - opresc căutarea\n")
                break
            
            # Verifică limita
            if limit > 0 and downloaded >= limit:
                print(f"\n✅ Limită atinsă: {limit} publicații descărcate\n")
                break
            
            # Construiește URL-ul cu numărul paginii
            if '?' in search_url:
                page_url = f"{search_url}&page={page_num}"
            else:
                page_url = f"{search_url}?page={page_num}"
            
            elapsed = int(time.time() - start_time)
            print(f"📄 Pagina {page_num} ({elapsed}s)...")
            
            driver.get(page_url)
            
            soup = BeautifulSoup(driver.page_source, 'html.parser')
            
            # Caută rezultate pe pagina curentă (extrage anul din pagina de căutare!)
            found_on_page = 0
            results = soup.find_all('div', class_='result')
            print(f"  📰 Rezultate pe pagină: {len(results)}")
            
            for result_div in results:
                # Găsește linkul către publicație
                link = result_div.find('a', href=re.compile(r'/newspaper/item/'))
                if not link:
                    continue
                
                href = link.get('href', '')
                match = re.search(r'/newspaper/item/([A-Z0-9]+)', href)
                if not match:
                    continue
                
                item_id = match.group(1)
                if item_id in seen_ids:
                    continue
                
                seen_ids.add(item_id)
                found_on_page += 1
                
                # Extrage anul din elementul <time> de pe pagina de căutare
                time_elem = result_div.find('time', datetime=True)
                if not time_elem:
                    print("? ", end="", flush=True)
                    continue
                
                datetime_attr = time_elem.get('datetime')
                pub_year = int(datetime_attr.split('-')[0])
                
                # Verifică dacă e în interval
                if year_start and pub_year < year_start:
                    print(f"{pub_year} ", end="", flush=True)
                    continue
                if year_end and pub_year > year_end:
                    print(f"{pub_year}↑ ", end="", flush=True)
                    continue
                
                # E în interval - descarcă
                # Curăță URL-ul - elimină parametrii query și issuepage
                clean_href = re.sub(r'\?.*$', '', href)
                full_url = f"https://www.deutsche-digitale-bibliothek.de{clean_href}"
                print(f"\n\n  [{downloaded + 1}] ✅ {datetime_attr} ({pub_year})")
                print(f"  🔗 URL: {full_url}")
                
                result = download_single_publication_fast(driver, full_url, output_folder, downloaded + 1)
                
                if result == True:
                    downloaded += 1
                    
                    # Verifică limita după fiecare descărcare
                    if limit > 0 and downloaded >= limit:
                        print(f"\n✅ Limită atinsă: {limit} publicații\n")
                        return downloaded
            
            print(f"  ✅ Găsite {found_on_page} linkuri noi pe pagina {page_num}")
            print(f"  📊 Total descărcate până acum: {downloaded}\n")
            
            # Verifică dacă mai sunt rezultate
            if found_on_page == 0:
                print(f"  ℹ️  Nu mai sunt rezultate noi\n")
                if downloaded == 0:
                    print(f"  ⚠️  ATENȚIE: Nu s-au găsit publicații în intervalul {year_start}-{year_end}!")
                    print(f"  💡 Posibil că nu există publicații în această perioadă pe server.\n")
                break
            
            page_num += 1
            
            # Limită de siguranță
            if page_num > 500:
                print("\n  ⚠️  Limită de siguranță atinsă (500 pagini)\n")
                break
        
        return downloaded
    
    finally:
        driver.quit()

def download_single_publication_fast(driver, pub_url, output_folder, index):
    """Descarcă o singură publicație (versiune rapidă, refolosește driver-ul)"""
    
    try:
        # Navighează la pagina publicației
        driver.get(pub_url)
        time.sleep(2)
        
        # Acceptă cookies dacă apare popup-ul
        try:
            # Caută butonul de acceptare cookies
            cookie_button = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Ich stimme zu') or contains(text(), 'stimme zu')]"))
            )
            cookie_button.click()
            print(f"  🍪 Cookies acceptate")
            time.sleep(1)
        except:
            # Nu există popup sau a fost deja acceptat
            pass
        
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        
        # Extrage numele ziarului și data
        newspaper_name = extract_newspaper_name(soup)
        date = extract_date_from_html(soup)
        
        # Detectează numărul de pagini
        total_pages = get_total_pages(soup)
        
        print(f"  📄 Pagini: {total_pages}")
        
        # Lista pentru textul tuturor paginilor
        all_pages_text = []
        
        # Descarcă fiecare pagină
        for page_num in range(1, total_pages + 1):
            # Construiește URL-ul paginii
            page_url = f"{pub_url}?issuepage={page_num}"
            
            # Navighează la pagină
            driver.get(page_url)
            
            # Acceptă cookies dacă apare popup-ul (poate apărea pe fiecare pagină)
            try:
                cookie_button = WebDriverWait(driver, 3).until(
                    EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Ich stimme zu') or contains(text(), 'stimme zu')]"))
                )
                cookie_button.click()
                time.sleep(1)
            except:
                pass
            
            # Așteaptă ca pagina să se încarce complet
            time.sleep(5)
            
            # Așteaptă explicit ca textul să se încarce
            text = ""
            try:
                wait = WebDriverWait(driver, 15)
                
                # Așteaptă ca elementul să existe
                fulltext_elem = wait.until(
                    EC.presence_of_element_located((By.ID, "tx-dlf-fulltextselection"))
                )
                
                # Așteaptă până textul se încarcă (max 5 încercări = 10 secunde)
                for attempt in range(5):
                    time.sleep(2)
                    current_text = fulltext_elem.text.strip()
                    
                    # Dacă e gol sau prea scurt după 3 încercări, acceptă că e gol
                    if not current_text or len(current_text) < 10:
                        if attempt >= 3:
                            break
                        continue
                    
                    # Dacă încă e "wird geladen" după 4 încercări, skip
                    if "wird geladen" in current_text.lower():
                        if attempt >= 3:
                            current_text = ""
                            break
                        continue
                    
                    # Textul s-a încărcat!
                    text = current_text
                    break
                
            except Exception as e:
                # Dacă nu merge cu Selenium, skip
                pass
            
            if text and len(text.strip()) > 10:
                all_pages_text.append(f"\n{'=' * 70}\n")
                all_pages_text.append(f"PAGINA {page_num}\n")
                all_pages_text.append(f"{'=' * 70}\n\n")
                all_pages_text.append(text)
                print(f"    ✓ Pagina {page_num}: {len(text)} caractere")
            else:
                print(f"    ✗ Pagina {page_num}: fără text")
        
        # Salvează fișierul cu numele ziarului și data
        filename = f"{newspaper_name}_{date.replace('.', '-')}.txt"
        filepath = os.path.join(output_folder, filename)
        
        # Verifică dacă avem conținut valid
        total_chars = sum(len(text) for text in all_pages_text if not text.startswith('='))
        if total_chars < 100:
            print(f"  ⚠️  Conținut prea mic ({total_chars} caractere) - posibil fișier gol\n")
            return False
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(f"Ziar: {newspaper_name}\n")
            f.write(f"Data: {date}\n")
            f.write(f"URL: {pub_url}\n")
            f.write(f"Total pagini: {total_pages}\n")
            f.write(f"Extras: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}\n")
            f.write("=" * 70 + "\n")
            f.write(''.join(all_pages_text))
        
        print(f"  ✅ Salvat: {filename} ({total_chars} caractere)\n")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Eroare: {str(e)[:50]}\n")
        return False

def main():
    print("=" * 70)
    print("DESCĂRCARE AUTOMATĂ - TOATE PUBLICAȚIILE")
    print("=" * 70)
    print()
    
    if len(sys.argv) > 1:
        limit = int(sys.argv[1]) if len(sys.argv) > 1 else -1
        year_start = int(sys.argv[2]) if len(sys.argv) > 2 else None
        year_end_arg = int(sys.argv[3]) if len(sys.argv) > 3 else None
        year_end = year_end_arg if year_end_arg and year_end_arg > 0 else None
        max_seconds = int(sys.argv[4]) if len(sys.argv) > 4 else None
    else:
        print("Limită publicații (-1 = toate):")
        limit_input = input("> ").strip()
        limit = int(limit_input) if limit_input else -1
        print("\nAn început (lasă gol pentru toate):")
        year_start_input = input("> ").strip()
        year_start = int(year_start_input) if year_start_input else None
        print("\nAn sfârșit (lasă gol pentru toate):")
        year_end_input = input("> ").strip()
        year_end = int(year_end_input) if year_end_input else None
        print("\nTimeout maxim în secunde (lasă gol pentru nelimitat):")
        max_seconds_input = input("> ").strip()
        max_seconds = int(max_seconds_input) if max_seconds_input else None
    
    # Construiește URL-ul cu filtre de ani (parametri corecți)
    search_url = "https://www.deutsche-digitale-bibliothek.de/search/newspaper?sort=sort.publication_date+asc&rows=100"
    
    if year_start and year_end:
        search_url += f"&fromDay=1&fromMonth=1&fromYear={year_start}&toDay=31&toMonth=12&toYear={year_end}"
        print(f"🔍 Filtrare pe server: {year_start}-{year_end}")
    elif year_start:
        search_url += f"&fromDay=1&fromMonth=1&fromYear={year_start}&toDay=31&toMonth=12&toYear=9999"
        print(f"🔍 Filtrare pe server: de la {year_start}")
    elif year_end:
        search_url += f"&fromDay=1&fromMonth=1&fromYear=1&toDay=31&toMonth=12&toYear={year_end}"
        print(f"🔍 Filtrare pe server: până la {year_end}")
    
    print(f"🔗 URL: {search_url}\n")
    
    print(f"\n🔍 Căutare în: TOATE publicațiile disponibile")
    if year_start or year_end:
        print(f"📅 Filtrare ani: {year_start or 'început'} - {year_end or 'sfârșit'}")
    if max_seconds:
        print(f"⏱️  Timeout: {max_seconds} secunde")
    
    # Creează folder pentru publicații
    newspaper_name = "Deutsche_Allgemeine_Zeitung"
    output_folder = os.path.join(os.path.expanduser("~"), "Downloads", newspaper_name)
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
    
    print(f"📁 Folder: {output_folder}\n")
    print("=" * 70)
    print()
    
    # Descarcă publicațiile în timp real
    downloaded = download_publications_realtime(search_url, limit, year_start, year_end, max_seconds, output_folder)
    
    print("=" * 70)
    print(f"🎉 GATA!")
    print(f"✅ Descărcate: {downloaded}")
    print(f"📁 Locație: {output_folder}")
    print("=" * 70)

if __name__ == "__main__":
    main()

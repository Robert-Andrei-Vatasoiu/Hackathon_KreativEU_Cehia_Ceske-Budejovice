import os
import sys
import time
import random
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from bs4 import BeautifulSoup

def extract_pdf_ids_from_url(url):
    """Extrage ID-urile PDF dintr-o pagină JSTOR"""
    try:
        import requests
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        response = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        pdf_ids = []
        for link in soup.find_all('a', href=True):
            href = link['href']
            if '/stable/pdf/' in href:
                pdf_id = href.split('/stable/pdf/')[1].replace('.pdf', '')
                if pdf_id not in pdf_ids:
                    pdf_ids.append(pdf_id)
        
        return pdf_ids
    except:
        return []

def setup_chrome_with_profile():
    """Setup Chrome cu profilul utilizatorului"""
    chrome_options = Options()
    
    # Folosește profilul Chrome existent
    user_data_dir = os.path.join(os.path.expanduser("~"), "AppData", "Local", "Google", "Chrome", "User Data")
    
    # Creează un profil temporar pentru a evita conflictele
    temp_profile = os.path.join(os.path.expanduser("~"), "ChromeTemp")
    
    download_path = os.path.join(os.path.expanduser("~"), "Downloads", "JSTOR_Auto")
    if not os.path.exists(download_path):
        os.makedirs(download_path)
    
    prefs = {
        "download.default_directory": download_path,
        "download.prompt_for_download": False,
        "plugins.always_open_pdf_externally": True,
        "profile.default_content_setting_values.automatic_downloads": 1
    }
    
    chrome_options.add_experimental_option("prefs", prefs)
    chrome_options.add_argument(f"--user-data-dir={temp_profile}")
    
    # Anti-detecție
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    
    return chrome_options, download_path

def human_delay():
    """Întârziere random pentru a simula comportament uman"""
    time.sleep(random.uniform(2, 4))

def download_jstor_collection(jstor_url):
    """Descarcă automat toate PDF-urile dintr-o colecție JSTOR"""
    
    print("=" * 70)
    print("JSTOR AUTO DOWNLOADER - SISTEM COMPLET AUTOMAT")
    print("=" * 70)
    print(f"\n📎 Link: {jstor_url}\n")
    
    # Extrage PDF IDs
    print("🔍 Extrag lista de PDF-uri...")
    pdf_ids = extract_pdf_ids_from_url(jstor_url)
    
    if not pdf_ids:
        print("❌ Nu am putut extrage PDF-urile din HTML.")
        print("Folosesc lista hardcoded pentru această colecție...\n")
        pdf_ids = [
            "40947817", "40947818", "40947819", "40947820", "40947821",
            "40947822", "40947823", "40947824", "40947825", "40947826",
            "40947827", "40947828", "40947829", "40947830", "40947831",
            "40947832", "40947833", "40947834", "40947835"
        ]
    
    print(f"✅ Găsite {len(pdf_ids)} PDF-uri\n")
    
    # Setup Chrome
    chrome_options, download_path = setup_chrome_with_profile()
    
    print(f"📁 Salvare în: {download_path}")
    print("🌐 Pornesc Chrome...\n")
    
    driver = webdriver.Chrome(options=chrome_options)
    
    # Ascunde webdriver
    driver.execute_cdp_cmd('Network.setUserAgentOverride', {
        "userAgent": 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    })
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    success = 0
    failed = 0
    
    try:
        # Deschide prima pagină pentru a verifica accesul
        first_url = f"https://www.jstor.org/stable/pdf/{pdf_ids[0]}.pdf"
        driver.get(first_url)
        human_delay()
        
        # Verifică CAPTCHA
        if "recaptcha" in driver.page_source.lower() or "unusual traffic" in driver.page_source.lower():
            print("\n⚠️  CAPTCHA detectat!")
            print("Te rog rezolvă CAPTCHA-ul în browser...")
            input("Apasă Enter după ce ai rezolvat CAPTCHA-ul...")
        
        print(f"[1/{len(pdf_ids)}] {pdf_ids[0]} - Deschis")
        success += 1
        
        # Deschide restul PDF-urilor în tab-uri noi
        for i, pdf_id in enumerate(pdf_ids[1:], 2):
            try:
                pdf_url = f"https://www.jstor.org/stable/pdf/{pdf_id}.pdf"
                
                # Deschide în tab nou
                driver.execute_script(f"window.open('{pdf_url}', '_blank');")
                
                print(f"[{i}/{len(pdf_ids)}] {pdf_id} - Deschis")
                success += 1
                
                # Întârziere random
                time.sleep(random.uniform(2, 4))
                
            except Exception as e:
                print(f"[{i}/{len(pdf_ids)}] {pdf_id} - ❌ Eroare: {str(e)[:30]}")
                failed += 1
        
        print(f"\n{'=' * 70}")
        print(f"✅ Deschise cu succes: {success}")
        print(f"❌ Eșuate: {failed}")
        print(f"📁 Locație: {download_path}")
        print(f"{'=' * 70}\n")
        
        print("⏳ Aștept 60 secunde pentru descărcarea PDF-urilor...")
        time.sleep(60)
        
    except Exception as e:
        print(f"\n❌ Eroare: {e}")
    finally:
        driver.quit()
        print("\n✓ Browser închis")

def main():
    if len(sys.argv) > 1:
        url = sys.argv[1]
    else:
        print("=" * 70)
        print("JSTOR AUTO DOWNLOADER")
        print("=" * 70)
        print("\nIntrodu link-ul colecției JSTOR:")
        url = input("> ").strip()
    
    if not url:
        print("❌ Link invalid!")
        return
    
    download_jstor_collection(url)

if __name__ == "__main__":
    main()

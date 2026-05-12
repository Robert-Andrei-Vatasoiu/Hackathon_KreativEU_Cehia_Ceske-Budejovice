import os
import time
import json
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

class BatchDocumentDownloader:
    def __init__(self, download_path=None):
        if download_path is None:
            download_path = os.path.join(os.path.expanduser("~"), "Downloads", "DocumentDownloader")
        
        if not os.path.exists(download_path):
            os.makedirs(download_path)
        
        self.download_path = download_path
        self.driver = None
        self.credentials_file = "credentials.json"
        self.credentials = self.load_credentials()
        
    def setup_driver(self, use_existing_profile=True):
        chrome_options = Options()
        
        prefs = {
            "download.default_directory": self.download_path,
            "download.prompt_for_download": False,
            "download.directory_upgrade": True,
            "plugins.always_open_pdf_externally": True
        }
        chrome_options.add_experimental_option("prefs", prefs)
        
        # Folosește profilul Chrome existent pentru a evita CAPTCHA
        if use_existing_profile:
            user_data_dir = os.path.join(os.path.expanduser("~"), "AppData", "Local", "Google", "Chrome", "User Data")
            chrome_options.add_argument(f"--user-data-dir={user_data_dir}")
            chrome_options.add_argument("--profile-directory=Default")
        
        # Setări anti-detecție
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        self.driver = webdriver.Chrome(options=chrome_options)
        
        # Ascunde faptul că e Selenium
        self.driver.execute_cdp_cmd('Network.setUserAgentOverride', {
            "userAgent": 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    def load_credentials(self):
        if os.path.exists(self.credentials_file):
            with open(self.credentials_file, 'r') as f:
                return json.load(f)
        return {}
    
    def save_credentials(self, site, username, password):
        self.credentials[site] = {"username": username, "password": password}
        with open(self.credentials_file, 'w') as f:
            json.dump(self.credentials, f)
    
    def login_jstor(self, username, password):
        try:
            print("🔐 Încerc să mă loghezi pe JSTOR...")
            
            # Caută butonul de login
            login_button = self.driver.find_element(By.XPATH, "//a[contains(text(), 'Log in')] | //button[contains(text(), 'Log in')]")
            login_button.click()
            time.sleep(2)
            
            # Completează formularul
            email_field = self.driver.find_element(By.XPATH, "//input[@type='email'] | //input[@name='email'] | //input[@id='email']")
            email_field.send_keys(username)
            
            password_field = self.driver.find_element(By.XPATH, "//input[@type='password'] | //input[@name='password'] | //input[@id='password']")
            password_field.send_keys(password)
            
            # Apasă submit
            submit_button = self.driver.find_element(By.XPATH, "//button[@type='submit'] | //input[@type='submit']")
            submit_button.click()
            
            time.sleep(3)
            print("✅ Logat cu succes!")
            return True
        except Exception as e:
            print(f"❌ Eroare la login: {e}")
            return False
    
    def download_all_from_collection(self, url):
        if self.driver is None:
            self.setup_driver()
        
        print(f"🌐 Deschid colecția: {url}")
        self.driver.get(url)
        
        # Așteaptă mai mult și verifică CAPTCHA
        time.sleep(5)
        
        # Verifică dacă apare CAPTCHA
        page_text = self.driver.page_source.lower()
        if "recaptcha" in page_text or "unusual traffic" in page_text:
            print("\n⚠️  JSTOR cere verificare CAPTCHA!")
            print("Te rog rezolvă CAPTCHA-ul în browser-ul deschis.")
            input("Apasă Enter după ce ai rezolvat CAPTCHA-ul...")
            time.sleep(2)
        
        # Verifică dacă e JSTOR și dacă avem credențiale
        if "jstor.org" in url:
            if "jstor" in self.credentials:
                creds = self.credentials["jstor"]
                self.login_jstor(creds["username"], creds["password"])
            else:
                print("\n⚠️  Acest site necesită autentificare.")
                save = input("Vrei să salvez credențialele pentru viitor? (da/nu): ").lower()
                if save == "da":
                    username = input("Email JSTOR: ")
                    password = input("Parolă JSTOR: ")
                    self.save_credentials("jstor", username, password)
                    self.login_jstor(username, password)
                else:
                    print("Te rog loghează-te manual în browser...")
                    input("Apasă Enter după ce te-ai logat...")
        
        time.sleep(2)
        
        # Găsește toate linkurile PDF de pe pagină
        pdf_links = []
        
        # Caută linkuri directe către PDF
        try:
            pdf_elements = self.driver.find_elements(By.XPATH, "//a[contains(@href, '/stable/pdf/')]")
            pdf_links.extend(pdf_elements)
        except:
            pass
        
        # Caută și alte butoane de download
        download_xpaths = [
            "//a[contains(@class, 'download')]",
            "//button[contains(@class, 'download')]",
            "//a[contains(text(), 'Download')]",
            "//button[contains(text(), 'Download')]",
            "//a[contains(@href, 'download')]",
        ]
        
        for xpath in download_xpaths:
            try:
                buttons = self.driver.find_elements(By.XPATH, xpath)
                pdf_links.extend(buttons)
            except:
                continue
        
        # Elimină duplicate bazat pe href
        seen_hrefs = set()
        unique_buttons = []
        for link in pdf_links:
            try:
                href = link.get_attribute('href')
                if href and href not in seen_hrefs:
                    seen_hrefs.add(href)
                    unique_buttons.append(link)
            except:
                continue
        
        if not unique_buttons:
            print("\n❌ Nu am găsit butoane de download pe această pagină.")
            print("Verifică dacă:")
            print("  - Ești logat corect")
            print("  - Pagina conține articole cu opțiune de download")
            print("\nBrowser-ul rămâne deschis pentru verificare manuală.")
            input("Apasă Enter pentru a continua...")
            return
        
        print(f"\n✅ Am găsit {len(unique_buttons)} documente PDF!")
        
        # Afișează primele 5 pentru preview
        print("\nPrimele documente găsite:")
        for i, button in enumerate(unique_buttons[:5], 1):
            try:
                href = button.get_attribute('href')
                print(f"  {i}. {href}")
            except:
                pass
        
        if len(unique_buttons) > 5:
            print(f"  ... și încă {len(unique_buttons) - 5} documente")
        
        confirm = input(f"\nVrei să descarci toate cele {len(unique_buttons)} documente? (da/nu): ").lower()
        
        if confirm != "da":
            print("Anulat.")
            return
        
        print("\n📥 Încep descărcarea...\n")
        
        for i, button in enumerate(unique_buttons, 1):
            try:
                print(f"[{i}/{len(unique_buttons)}] Descarc document...")
                
                # Scroll la buton
                self.driver.execute_script("arguments[0].scrollIntoView(true);", button)
                time.sleep(1)
                
                # Click pe buton
                button.click()
                time.sleep(3)
                
                print(f"✅ Document {i} descărcat!")
                
            except Exception as e:
                print(f"⚠️  Eroare la documentul {i}: {e}")
                continue
        
        print(f"\n🎉 Gata! Am încercat să descarc {len(unique_buttons)} documente.")
        print(f"📁 Verifică folderul: {self.download_path}")
        
    def close(self):
        if self.driver:
            self.driver.quit()

def main():
    print("=" * 60)
    print("Document Downloader - Descărcare în Masă")
    print("=" * 60)
    print()
    
    downloader = BatchDocumentDownloader()
    print(f"📁 Fișierele se vor descărca în: {downloader.download_path}")
    print()
    
    while True:
        url = input("Introdu link-ul colecției (sau 'exit' pentru ieșire): ").strip()
        
        if url.lower() in ['exit', 'quit', 'q']:
            break
        
        if not url:
            continue
        
        try:
            downloader.download_all_from_collection(url)
        except Exception as e:
            print(f"❌ Eroare: {e}")
        
        print()
    
    downloader.close()
    print("La revedere!")

if __name__ == "__main__":
    main()

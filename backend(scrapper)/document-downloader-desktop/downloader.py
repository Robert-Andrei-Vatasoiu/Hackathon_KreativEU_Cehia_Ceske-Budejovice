import os
import time
import json
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

class DocumentDownloader:
    def __init__(self, download_path=None):
        if download_path is None:
            download_path = os.path.join(os.path.expanduser("~"), "Downloads", "DocumentDownloader")
        
        if not os.path.exists(download_path):
            os.makedirs(download_path)
        
        self.download_path = download_path
        self.driver = None
        self.credentials_file = "credentials.json"
        self.credentials = self.load_credentials()
        
    def setup_driver(self):
        chrome_options = Options()
        
        prefs = {
            "download.default_directory": self.download_path,
            "download.prompt_for_download": False,
            "download.directory_upgrade": True,
            "plugins.always_open_pdf_externally": True
        }
        chrome_options.add_experimental_option("prefs", prefs)
        
        # Comentează linia de jos dacă vrei să vezi browser-ul
        # chrome_options.add_argument("--headless")
        
        self.driver = webdriver.Chrome(options=chrome_options)
    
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
        
    def download_from_url(self, url):
        if self.driver is None:
            self.setup_driver()
        
        print(f"🌐 Deschid: {url}")
        self.driver.get(url)
        
        # Așteaptă încărcarea paginii
        time.sleep(3)
        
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
        
        # Încearcă să găsească butonul de download
        download_buttons = [
            # JSTOR specific
            "//a[contains(@class, 'download-pdf')]",
            "//button[contains(@class, 'download-pdf')]",
            "//a[contains(@href, 'download')]",
            "//a[contains(text(), 'Download PDF')]",
            "//button[contains(text(), 'Download PDF')]",
            # Generic
            "//a[contains(text(), 'Download')]",
            "//button[contains(text(), 'Download')]",
            "//a[contains(@class, 'download')]",
            "//button[contains(@class, 'download')]",
            "//a[contains(text(), 'PDF')]",
            "//button[contains(text(), 'PDF')]",
            "//a[contains(@aria-label, 'download')]",
            "//button[contains(@aria-label, 'download')]",
            # ResearchGate
            "//a[contains(@class, 'download-button')]",
            # Academia.edu
            "//a[contains(@class, 'js-download-button')]",
        ]
        
        for xpath in download_buttons:
            try:
                button = self.driver.find_element(By.XPATH, xpath)
                print(f"✅ Am găsit buton de download!")
                button.click()
                time.sleep(5)
                print("📥 Descărcare inițiată!")
                return True
            except:
                continue
        
        print("\n⚠️  Nu am găsit buton de download automat.")
        print("Verifică dacă:")
        print("  - Link-ul duce la un document specific (nu la o listă/colecție)")
        print("  - Documentul necesită autentificare (loghează-te în browser)")
        print("  - Există un buton 'Download PDF' pe pagină")
        print("\nBrowser-ul rămâne deschis. Poți descărca manual.")
        print("Apasă Enter pentru a continua...")
        input()
        return False
        
    def close(self):
        if self.driver:
            self.driver.quit()

def main():
    print("=" * 60)
    print("Document Downloader - Versiune Desktop")
    print("=" * 60)
    print()
    
    downloader = DocumentDownloader()
    print(f"Fișierele se vor descărca în: {downloader.download_path}")
    print()
    
    while True:
        url = input("Introdu link-ul (sau 'exit' pentru ieșire): ").strip()
        
        if url.lower() in ['exit', 'quit', 'q']:
            break
        
        if not url:
            continue
        
        try:
            downloader.download_from_url(url)
        except Exception as e:
            print(f"Eroare: {e}")
        
        print()
    
    downloader.close()
    print("La revedere!")

if __name__ == "__main__":
    main()

import os
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Linkurile PDF
pdf_ids = [
    "40947817", "40947818", "40947819", "40947820", "40947821",
    "40947822", "40947823", "40947824", "40947825", "40947826",
    "40947827", "40947828", "40947829", "40947830", "40947831",
    "40947832", "40947833", "40947834", "40947835"
]

print("=" * 70)
print("JSTOR PDF Downloader - Cu Accept Terms")
print("=" * 70)
print(f"\n✅ Voi descărca {len(pdf_ids)} documente PDF!")
print("\n📥 Aplicația va:")
print("   1. Deschide fiecare pagină PDF")
print("   2. Apăsa automat pe 'Accept Terms'")
print("   3. Apăsa pe 'Download'")
print("   4. Aștepta descărcarea")

input("\nApasă Enter pentru a începe...")

# Setup Chrome
download_path = os.path.join(os.path.expanduser("~"), "Downloads", "JSTOR_PDFs")
if not os.path.exists(download_path):
    os.makedirs(download_path)

chrome_options = Options()
prefs = {
    "download.default_directory": download_path,
    "download.prompt_for_download": False,
    "plugins.always_open_pdf_externally": True
}
chrome_options.add_experimental_option("prefs", prefs)

print(f"\n📁 PDF-urile se vor descărca în: {download_path}")
print("\n🌐 Deschid Chrome...\n")

driver = webdriver.Chrome(options=chrome_options)

try:
    for i, pdf_id in enumerate(pdf_ids, 1):
        pdf_url = f"https://www.jstor.org/stable/pdf/{pdf_id}.pdf"
        print(f"[{i}/{len(pdf_ids)}] Procesez: {pdf_id}")
        
        driver.get(pdf_url)
        time.sleep(2)
        
        try:
            # Caută și apasă butonul "Accept"
            accept_button = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, 
                    "//button[contains(text(), 'Accept')] | //a[contains(text(), 'Accept')] | //button[contains(@class, 'accept')]"))
            )
            accept_button.click()
            print(f"  ✅ Accept Terms apăsat")
            time.sleep(1)
        except:
            print(f"  ℹ️  Nu necesită Accept (sau deja acceptat)")
        
        try:
            # Caută și apasă butonul "Download"
            download_button = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.XPATH,
                    "//button[contains(text(), 'Download')] | //a[contains(text(), 'Download')] | //a[contains(@class, 'download')]"))
            )
            download_button.click()
            print(f"  ✅ Download apăsat")
            time.sleep(3)
        except:
            print(f"  ⚠️  Nu am găsit buton Download")
        
        print()

    print(f"\n🎉 Gata! Am procesat toate cele {len(pdf_ids)} PDF-uri.")
    print(f"📁 Verifică folderul: {download_path}")
    
except Exception as e:
    print(f"\n❌ Eroare: {e}")
finally:
    input("\nApasă Enter pentru a închide browser-ul...")
    driver.quit()

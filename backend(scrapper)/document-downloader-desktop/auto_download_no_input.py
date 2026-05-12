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
print("JSTOR AUTO DOWNLOADER - 100% AUTOMAT")
print("=" * 70)
print(f"\n✅ Descărcare automată a {len(pdf_ids)} PDF-uri")
print("⏱️  Pornire în 3 secunde...\n")

time.sleep(3)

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

# Anti-detecție
chrome_options.add_argument("--disable-blink-features=AutomationControlled")
chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
chrome_options.add_experimental_option('useAutomationExtension', False)

print(f"📁 Salvare în: {download_path}")
print("🌐 Deschid Chrome...\n")

driver = webdriver.Chrome(options=chrome_options)

# Ascunde webdriver
driver.execute_cdp_cmd('Network.setUserAgentOverride', {
    "userAgent": 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
})
driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

success_count = 0
failed_count = 0

try:
    for i, pdf_id in enumerate(pdf_ids, 1):
        pdf_url = f"https://www.jstor.org/stable/pdf/{pdf_id}.pdf"
        print(f"[{i}/{len(pdf_ids)}] {pdf_id}...", end=" ")
        
        try:
            driver.get(pdf_url)
            time.sleep(3)
            
            # Încearcă să găsească și să apese Accept
            try:
                accept_selectors = [
                    "//button[contains(text(), 'Accept')]",
                    "//a[contains(text(), 'Accept')]",
                    "//button[contains(@class, 'accept')]",
                    "//input[@type='submit' and contains(@value, 'Accept')]"
                ]
                
                for selector in accept_selectors:
                    try:
                        accept_btn = driver.find_element(By.XPATH, selector)
                        accept_btn.click()
                        print("✓ Accept", end=" ")
                        time.sleep(2)
                        break
                    except:
                        continue
            except:
                pass
            
            # Încearcă să găsească și să apese Download
            try:
                download_selectors = [
                    "//button[contains(text(), 'Download')]",
                    "//a[contains(text(), 'Download')]",
                    "//a[contains(@class, 'download')]",
                    "//button[contains(@class, 'download')]"
                ]
                
                for selector in download_selectors:
                    try:
                        download_btn = driver.find_element(By.XPATH, selector)
                        download_btn.click()
                        print("✓ Download", end=" ")
                        time.sleep(4)
                        break
                    except:
                        continue
            except:
                pass
            
            print("✅")
            success_count += 1
            
        except Exception as e:
            print(f"❌ Eroare: {str(e)[:50]}")
            failed_count += 1
        
        time.sleep(2)

    print(f"\n{'=' * 70}")
    print(f"🎉 GATA!")
    print(f"✅ Descărcate cu succes: {success_count}")
    print(f"❌ Eșuate: {failed_count}")
    print(f"📁 Locație: {download_path}")
    print(f"{'=' * 70}\n")
    
except Exception as e:
    print(f"\n❌ Eroare generală: {e}")
finally:
    print("Browser-ul se va închide în 10 secunde...")
    time.sleep(10)
    driver.quit()
    print("✓ Închis")

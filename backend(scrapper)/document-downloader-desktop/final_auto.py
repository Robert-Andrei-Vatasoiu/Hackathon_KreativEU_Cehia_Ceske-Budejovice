import os
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

pdf_ids = [
    "40947817", "40947818", "40947819", "40947820", "40947821",
    "40947822", "40947823", "40947824", "40947825", "40947826",
    "40947827", "40947828", "40947829", "40947830", "40947831",
    "40947832", "40947833", "40947834", "40947835"
]

print("=" * 70)
print("JSTOR AUTO DOWNLOADER - FINAL")
print("=" * 70)
print(f"\n✅ Voi deschide {len(pdf_ids)} PDF-uri")
print("⏱️  Pornire în 3 secunde...\n")
time.sleep(3)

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

print(f"📁 Salvare în: {download_path}")
print("🌐 Deschid Chrome...\n")

driver = webdriver.Chrome(options=chrome_options)

try:
    for i, pdf_id in enumerate(pdf_ids, 1):
        pdf_url = f"https://www.jstor.org/stable/pdf/{pdf_id}.pdf"
        print(f"[{i}/{len(pdf_ids)}] Deschid: {pdf_id}")
        
        # Deschide în tab nou
        if i == 1:
            driver.get(pdf_url)
        else:
            driver.execute_script(f"window.open('{pdf_url}', '_blank');")
        
        time.sleep(3)
    
    print(f"\n✅ Am deschis toate cele {len(pdf_ids)} PDF-uri!")
    print(f"📁 Verifică: {download_path}")
    print("\n⏳ Browser-ul rămâne deschis 30 secunde pentru descărcare...")
    time.sleep(30)
    
except Exception as e:
    print(f"\n❌ Eroare: {e}")
finally:
    driver.quit()
    print("✓ Închis")

import os
import time
import requests
from bs4 import BeautifulSoup

# DOI-urile articolelor din colecția JSTOR
dois = [
    "10.2307/40947817", "10.2307/40947818", "10.2307/40947819", 
    "10.2307/40947820", "10.2307/40947821", "10.2307/40947822",
    "10.2307/40947823", "10.2307/40947824", "10.2307/40947825",
    "10.2307/40947826", "10.2307/40947827", "10.2307/40947828",
    "10.2307/40947829", "10.2307/40947830", "10.2307/40947831",
    "10.2307/40947832", "10.2307/40947833", "10.2307/40947834",
    "10.2307/40947835"
]

# Sci-Hub mirrors (încearcă primul disponibil)
scihub_urls = [
    "https://sci-hub.se",
    "https://sci-hub.st",
    "https://sci-hub.ru",
    "https://sci-hub.wf"
]

print("=" * 70)
print("SCI-HUB AUTO DOWNLOADER")
print("=" * 70)
print(f"\n✅ Voi descărca {len(dois)} articole de pe Sci-Hub")
print("⚠️  Sci-Hub e în zona gri legal - folosește pe propria răspundere\n")

# Setup download folder
download_path = os.path.join(os.path.expanduser("~"), "Downloads", "SciHub_PDFs")
if not os.path.exists(download_path):
    os.makedirs(download_path)

print(f"📁 Salvare în: {download_path}\n")

# Găsește un mirror Sci-Hub funcțional
scihub_base = None
print("🔍 Caut un mirror Sci-Hub funcțional...")
for url in scihub_urls:
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            scihub_base = url
            print(f"✅ Găsit: {url}\n")
            break
    except:
        continue

if not scihub_base:
    print("❌ Nu am găsit niciun mirror Sci-Hub funcțional!")
    print("Încearcă manual pe: sci-hub.se, sci-hub.st, sci-hub.ru")
    input("\nApasă Enter pentru a închide...")
    exit()

# Descarcă fiecare articol
success_count = 0
failed_count = 0

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}

for i, doi in enumerate(dois, 1):
    print(f"[{i}/{len(dois)}] {doi}...", end=" ")
    
    try:
        # Accesează Sci-Hub cu DOI-ul
        scihub_url = f"{scihub_base}/{doi}"
        response = requests.get(scihub_url, headers=headers, timeout=15)
        
        if response.status_code != 200:
            print("❌ Nu am putut accesa Sci-Hub")
            failed_count += 1
            continue
        
        # Parsează HTML-ul pentru a găsi link-ul PDF
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Caută link-ul PDF
        pdf_link = None
        
        # Metodă 1: iframe cu PDF
        iframe = soup.find('iframe', {'id': 'pdf'})
        if iframe and iframe.get('src'):
            pdf_link = iframe['src']
        
        # Metodă 2: button/link de download
        if not pdf_link:
            download_button = soup.find('button', {'onclick': True})
            if download_button:
                onclick = download_button.get('onclick', '')
                if 'location.href' in onclick:
                    pdf_link = onclick.split("'")[1]
        
        # Metodă 3: link direct
        if not pdf_link:
            pdf_a = soup.find('a', href=True, text=lambda t: t and 'pdf' in t.lower())
            if pdf_a:
                pdf_link = pdf_a['href']
        
        if not pdf_link:
            print("❌ Nu am găsit PDF")
            failed_count += 1
            continue
        
        # Construiește URL complet
        if pdf_link.startswith('//'):
            pdf_link = 'https:' + pdf_link
        elif pdf_link.startswith('/'):
            pdf_link = scihub_base + pdf_link
        
        # Descarcă PDF-ul
        pdf_response = requests.get(pdf_link, headers=headers, timeout=30)
        
        if pdf_response.status_code == 200:
            # Salvează PDF-ul
            filename = f"{doi.replace('/', '_')}.pdf"
            filepath = os.path.join(download_path, filename)
            
            with open(filepath, 'wb') as f:
                f.write(pdf_response.content)
            
            print(f"✅ Descărcat ({len(pdf_response.content)//1024} KB)")
            success_count += 1
        else:
            print("❌ Eroare la descărcare PDF")
            failed_count += 1
        
        # Pauză între request-uri
        time.sleep(2)
        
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

input("Apasă Enter pentru a închide...")

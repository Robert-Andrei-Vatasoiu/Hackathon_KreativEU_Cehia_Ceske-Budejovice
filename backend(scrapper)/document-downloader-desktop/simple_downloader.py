import time
import webbrowser
import requests
from bs4 import BeautifulSoup

def extract_pdf_links(url):
    """Extrage toate linkurile PDF dintr-o pagină JSTOR"""
    print(f"🌐 Accesez: {url}")
    
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Găsește toate linkurile PDF
        pdf_links = []
        for link in soup.find_all('a', href=True):
            href = link['href']
            if '/stable/pdf/' in href:
                # Construiește URL complet
                if href.startswith('http'):
                    full_url = href
                else:
                    full_url = f"https://www.jstor.org{href}"
                
                if full_url not in pdf_links:
                    pdf_links.append(full_url)
        
        return pdf_links
    
    except Exception as e:
        print(f"❌ Eroare: {e}")
        return []

def download_pdfs_in_browser(pdf_links, delay=3):
    """Deschide fiecare PDF în browser pentru descărcare automată"""
    print(f"\n✅ Am găsit {len(pdf_links)} documente PDF!")
    print("\nPrimele 5 documente:")
    for i, link in enumerate(pdf_links[:5], 1):
        print(f"  {i}. {link}")
    
    if len(pdf_links) > 5:
        print(f"  ... și încă {len(pdf_links) - 5} documente")
    
    print(f"\n📥 Voi deschide fiecare PDF în browser-ul tău.")
    print(f"⏱️  Pauză de {delay} secunde între fiecare descărcare.")
    print("💡 Browser-ul tău va descărca automat PDF-urile.")
    
    input("\nApasă Enter pentru a începe descărcarea...")
    
    for i, pdf_url in enumerate(pdf_links, 1):
        print(f"\n[{i}/{len(pdf_links)}] Deschid: {pdf_url}")
        webbrowser.open(pdf_url)
        
        if i < len(pdf_links):
            print(f"⏳ Aștept {delay} secunde...")
            time.sleep(delay)
    
    print(f"\n🎉 Gata! Am deschis toate cele {len(pdf_links)} PDF-uri.")
    print("📁 Verifică folderul Downloads din browser-ul tău.")

def main():
    import sys
    
    print("=" * 70)
    print("Document Downloader - Versiune Simplă (fără CAPTCHA)")
    print("=" * 70)
    print()
    print("💡 Această aplicație:")
    print("   - Extrage linkurile PDF din pagina JSTOR")
    print("   - Le deschide în browser-ul tău normal")
    print("   - Browser-ul descarcă automat PDF-urile")
    print("   - NU necesită login (folosești sesiunea ta din browser)")
    print()
    
    # Verifică dacă link-ul e dat ca parametru
    if len(sys.argv) >= 2:
        url = sys.argv[1]
        delay = int(sys.argv[2]) if len(sys.argv) >= 3 else 3
        print(f"📎 Link: {url}")
        print(f"⏱️  Delay: {delay} secunde")
    else:
        url = input("Introdu link-ul colecției JSTOR: ").strip()
        
        if not url:
            print("❌ Link invalid!")
            return
        
        # Întreabă despre delay
        print(f"\nCât timp să aștept între descărcări?")
        delay_input = input("Secunde (default 3, recomandat 2-5): ").strip()
        
        try:
            delay = int(delay_input) if delay_input else 3
        except:
            delay = 3
    
    # Extrage linkurile PDF
    pdf_links = extract_pdf_links(url)
    
    if not pdf_links:
        print("\n❌ Nu am găsit linkuri PDF.")
        print("Verifică dacă link-ul este corect.")
        return
    
    # Descarcă PDF-urile
    download_pdfs_in_browser(pdf_links, delay)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Întrerupt de utilizator.")
    except Exception as e:
        print(f"\n❌ Eroare: {e}")
    finally:
        input("\nApasă Enter pentru a închide...")

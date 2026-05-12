import time
import webbrowser

# Linkurile PDF extrase din HTML-ul JSTOR
pdf_ids = [
    "40947817", "40947818", "40947819", "40947820", "40947821",
    "40947822", "40947823", "40947824", "40947825", "40947826",
    "40947827", "40947828", "40947829", "40947830", "40947831",
    "40947832", "40947833", "40947834", "40947835"
]

print("=" * 70)
print("JSTOR PDF Downloader")
print("=" * 70)
print(f"\n✅ Am găsit {len(pdf_ids)} documente PDF!")
print("\nPrimele 5 documente:")
for i, pdf_id in enumerate(pdf_ids[:5], 1):
    print(f"  {i}. https://www.jstor.org/stable/pdf/{pdf_id}.pdf")

if len(pdf_ids) > 5:
    print(f"  ... și încă {len(pdf_ids) - 5} documente")

print("\n📥 Voi deschide fiecare PDF în browser-ul tău.")
print("⏱️  Pauză de 3 secunde între fiecare descărcare.")
print("💡 Browser-ul tău va descărca automat PDF-urile.")

input("\nApasă Enter pentru a începe descărcarea...")

for i, pdf_id in enumerate(pdf_ids, 1):
    pdf_url = f"https://www.jstor.org/stable/pdf/{pdf_id}.pdf"
    print(f"\n[{i}/{len(pdf_ids)}] Deschid: {pdf_url}")
    webbrowser.open(pdf_url)
    
    if i < len(pdf_ids):
        print(f"⏳ Aștept 3 secunde...")
        time.sleep(3)

print(f"\n🎉 Gata! Am deschis toate cele {len(pdf_ids)} PDF-uri.")
print("📁 Verifică folderul Downloads din browser-ul tău.")

input("\nApasă Enter pentru a închide...")

import sys
from downloader_batch import BatchDocumentDownloader

def main():
    if len(sys.argv) < 2:
        print("Utilizare: python auto_download.py <URL>")
        print("Exemplu: python auto_download.py https://www.jstor.org/stable/i40042652")
        sys.exit(1)
    
    url = sys.argv[1]
    
    print("=" * 60)
    print("Document Downloader - Descărcare Automată")
    print("=" * 60)
    print()
    
    downloader = BatchDocumentDownloader()
    print(f"📁 Fișierele se vor descărca în: {downloader.download_path}")
    print(f"🌐 URL: {url}")
    print()
    
    try:
        downloader.download_all_from_collection(url)
    except Exception as e:
        print(f"❌ Eroare: {e}")
    finally:
        downloader.close()
    
    print("\nGata!")

if __name__ == "__main__":
    main()

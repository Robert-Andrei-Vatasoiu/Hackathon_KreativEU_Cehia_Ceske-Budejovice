import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from bs4 import BeautifulSoup

# URL-ul primei publicații din 1609
url = "https://www.deutsche-digitale-bibliothek.de/newspaper/item/WFJRRPAFWLAEKZWKBLGRWSDCGF6NUY5E?issuepage=1"

chrome_options = Options()
# chrome_options.add_argument('--headless')  # Comentat pentru debugging
chrome_options.add_argument('--disable-gpu')
chrome_options.add_argument('--no-sandbox')

driver = webdriver.Chrome(options=chrome_options)

try:
    print("Navighez la pagina...")
    driver.get(url)
    
    print("Aștept 5 secunde...")
    time.sleep(5)
    
    print("\n" + "="*70)
    print("VERIFICARE ELEMENT tx-dlf-fulltextselection")
    print("="*70)
    
    soup = BeautifulSoup(driver.page_source, 'html.parser')
    
    # Caută div-ul
    fulltext_div = soup.find('div', id='tx-dlf-fulltextselection')
    
    if fulltext_div:
        print("✅ Elementul există!")
        print(f"Clase: {fulltext_div.get('class')}")
        print(f"Lungime HTML: {len(str(fulltext_div))}")
        
        text = fulltext_div.get_text(separator='\n', strip=True)
        print(f"Lungime text: {len(text)}")
        
        if text:
            print("\nPrimele 500 caractere:")
            print(text[:500])
        else:
            print("\n⚠️  Elementul există dar e gol!")
            print("\nHTML complet al elementului:")
            print(str(fulltext_div)[:1000])
    else:
        print("❌ Elementul NU există!")
        
        # Caută alte elemente care ar putea conține text
        print("\nCaut alte elemente cu 'fulltext' în id sau class...")
        fulltext_elements = soup.find_all(lambda tag: tag.get('id') and 'fulltext' in tag.get('id').lower())
        fulltext_elements += soup.find_all(lambda tag: tag.get('class') and any('fulltext' in c.lower() for c in tag.get('class')))
        
        print(f"Găsite {len(fulltext_elements)} elemente")
        for elem in fulltext_elements[:5]:
            print(f"  - {elem.name} id={elem.get('id')} class={elem.get('class')}")
    
    print("\n" + "="*70)
    print("Salvez HTML-ul complet în debug_page.html...")
    with open('debug_page.html', 'w', encoding='utf-8') as f:
        f.write(driver.page_source)
    print("✅ Salvat!")
    
    input("\nApasă Enter pentru a închide...")
    
finally:
    driver.quit()

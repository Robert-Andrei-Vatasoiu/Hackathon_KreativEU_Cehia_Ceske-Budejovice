from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from bs4 import BeautifulSoup
import time

opts = Options()
opts.add_argument('--headless')
driver = webdriver.Chrome(options=opts)
driver.get('https://www.deutsche-digitale-bibliothek.de/newspaper/item/X4UTKSI6P4XEQZ5QVCSUBIG7N22A5CNZ?issuepage=1')
time.sleep(5)

soup = BeautifulSoup(driver.page_source, 'html.parser')

print("CAUTARE PAGINATIE:")
print("\n1. Linkuri cu 'page':")
page_links = soup.find_all('a', href=lambda x: x and 'issuepage=' in x)
for link in page_links[:10]:
    print(f"  {link.get_text().strip()} - {link.get('href')}")

print("\n2. Elemente cu class 'pagination':")
pagination_divs = soup.find_all(class_=lambda x: x and 'paginat' in x.lower())
for div in pagination_divs[:5]:
    print(f"  {div.get('class')} - {div.get_text()[:100]}")

print("\n3. Cautare text 'Seite' (pagina in germana):")
seite_elements = soup.find_all(string=lambda x: x and 'Seite' in x)
for elem in seite_elements[:5]:
    print(f"  {elem.strip()[:100]}")

driver.quit()

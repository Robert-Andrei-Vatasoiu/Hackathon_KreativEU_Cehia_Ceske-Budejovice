from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from bs4 import BeautifulSoup
import time

opts = Options()
opts.add_argument('--headless')
driver = webdriver.Chrome(options=opts)
driver.get('https://www.deutsche-digitale-bibliothek.de/search/newspaper?query=Deutsche+allgemeine+Zeitung')
time.sleep(10)  # Așteaptă mai mult pentru încărcare

soup = BeautifulSoup(driver.page_source, 'html.parser')

print("CAUTARE LINKURI PUBLICATII:\n")

# Caută toate linkurile
all_links = soup.find_all('a', href=True)
print(f"Total linkuri: {len(all_links)}\n")

# Filtrează linkuri relevante
newspaper_links = []
for link in all_links:
    href = link.get('href', '')
    if '/newspaper/item/' in href:
        print(f"Găsit: {href}")
        newspaper_links.append(href)

print(f"\nTotal linkuri newspaper: {len(newspaper_links)}")

driver.quit()

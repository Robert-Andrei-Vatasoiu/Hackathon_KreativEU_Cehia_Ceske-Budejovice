# Document Downloader - Desktop

Aplicație Python care descarcă automat documente de pe orice site.

## Cerințe

- Python 3.7+
- Google Chrome instalat
- ChromeDriver (se instalează automat cu selenium)

## Instalare

1. Rulează `INSTALL.bat` pentru a instala dependințele
2. Rulează `START.bat` pentru a porni aplicația

## Cum funcționează

1. Introduci link-ul
2. Aplicația deschide pagina în Chrome
3. Caută automat butonul de "Download" sau "PDF"
4. Descarcă fișierul automat

## Note

- Pentru site-uri care necesită autentificare (JSTOR, etc.), browser-ul va rămâne deschis pentru a te autentifica manual
- Fișierele se salvează în: `C:\Users\[User]\Downloads\DocumentDownloader`
- Dacă nu găsește butonul automat, poți descărca manual din browser-ul deschis

## Exemple de site-uri suportate

- JSTOR (cu autentificare)
- Google Drive
- Dropbox
- ResearchGate
- Academia.edu
- Orice site cu buton de download

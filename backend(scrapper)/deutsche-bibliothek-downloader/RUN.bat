@echo off
echo ====================================
echo Deutsche Digitale Bibliothek Downloader
echo ====================================
echo.
echo Usage: python download_all_publications.py [limit] [year_start] [year_end] [timeout]
echo Example: python download_all_publications.py -1 1650 1680 3600
echo.
echo Press Enter to run with interactive prompts...
pause
python download_all_publications.py
pause

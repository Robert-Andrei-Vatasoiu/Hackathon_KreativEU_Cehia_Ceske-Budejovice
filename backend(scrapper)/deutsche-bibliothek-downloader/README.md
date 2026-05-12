# Deutsche Digitale Bibliothek Newspaper Downloader

Downloads historical newspaper publications from Deutsche Digitale Bibliothek with OCR text extraction.

## Requirements
- Python 3.7+
- Chrome browser
- ChromeDriver (automatically managed by Selenium)

## Installation

1. Run `INSTALL.bat` or manually:
```bash
pip install -r requirements.txt
```

## Usage

### Easy Mode (Windows):
Double-click `RUN.bat` and follow the prompts

### Interactive mode:
```bash
python download_all_publications.py
```

### Command line mode:
```bash
python download_all_publications.py [limit] [year_start] [year_end] [timeout_seconds]
```

## Examples

```bash
# Download all publications from 1650-1680 (2 hour timeout)
python download_all_publications.py -1 1650 1680 7200

# Download first 10 publications from 1920
python download_all_publications.py 10 1920 1920 600

# Download all from 1609 (first year available)
python download_all_publications.py -1 1609 1609 3600

# Download 2 publications from 1650-1680 for testing
python download_all_publications.py 2 1650 1680 120
```

## Features

✅ **Server-side year filtering** - Fast filtering using URL parameters  
✅ **Real-time downloading** - Downloads one by one as they are found  
✅ **Multi-page extraction** - Combines all pages into single file  
✅ **Smart URL cleaning** - Removes problematic query parameters  
✅ **Progress tracking** - Shows timestamps and character counts  
✅ **Automatic folder creation** - Organizes downloads automatically  

## Output

Files saved to: `C:\Users\[YourUsername]\Downloads\Deutsche_Allgemeine_Zeitung\`

Filename format: `NewspaperName_DD-MM-YYYY.txt`

Example: `Mercurij_Relation_oder_Zeittungen_16-10-1659.txt`

## File Structure

Each downloaded file contains:
- Newspaper name
- Publication date
- Source URL
- Total pages
- Extraction timestamp
- Full text from all pages with page separators

## Technical Details

### How it works:
1. Constructs search URL with year filters
2. Fetches 100 results per page
3. Extracts year from `<time datetime>` element on search page
4. Cleans publication URLs (removes `?query=` parameters)
5. Downloads each page with 5-second JavaScript load delay
6. Extracts text from `tx-dlf-fulltextselection` div
7. Combines all pages into single file

### Success Rate:
- ~97% text extraction success rate
- Some publications may have poor OCR quality
- A few publications may fail due to timing issues

## Important Notes

⚠️ **Browser window must be visible** - Headless mode doesn't work reliably for text extraction  
⚠️ **5-second delay per page** - Required for JavaScript to load text content  
⚠️ **Some OCR errors** - Historical documents may have poor quality text  

## Troubleshooting

**Problem:** No text extracted  
**Solution:** Increase delay in code from 5 to 8-10 seconds

**Problem:** Chrome driver error  
**Solution:** Update Chrome browser to latest version

**Problem:** Timeout too short  
**Solution:** Increase timeout parameter (e.g., 7200 for 2 hours)

## Parameters Explained

- **limit**: Number of publications to download (-1 = unlimited)
- **year_start**: Start year for filtering (e.g., 1650)
- **year_end**: End year for filtering (e.g., 1680)
- **timeout_seconds**: Maximum time to run (e.g., 3600 = 1 hour)

## URL Parameters Used

The script uses these server-side filters:
- `sort=sort.publication_date+asc` - Sort chronologically
- `rows=100` - 100 results per page
- `fromDay=1&fromMonth=1&fromYear=YYYY` - Start date
- `toDay=31&toMonth=12&toYear=YYYY` - End date

## License

Free to use for research and educational purposes.

## Credits

Created for downloading historical German newspapers from Deutsche Digitale Bibliothek.

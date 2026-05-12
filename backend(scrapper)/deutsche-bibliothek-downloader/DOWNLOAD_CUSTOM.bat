@echo off
echo ====================================
echo Custom Year Range Downloader
echo ====================================
echo.
set /p START_YEAR="Enter start year: "
set /p END_YEAR="Enter end year: "
set /p LIMIT="Enter limit (-1 for all): "
set /p TIMEOUT="Enter timeout in seconds (7200 = 2 hours): "
echo.
echo Downloading from %START_YEAR% to %END_YEAR%...
python download_all_publications.py %LIMIT% %START_YEAR% %END_YEAR% %TIMEOUT%
pause

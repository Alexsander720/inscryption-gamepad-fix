@echo off
chcp 65001 >nul
where py >nul 2>nul && (py -3 "%~dp0install.py" %* & goto :eof)
where python >nul 2>nul && (python "%~dp0install.py" %* & goto :eof)
echo Python 3 not found. Install it from https://www.python.org/downloads/ and run again.
pause

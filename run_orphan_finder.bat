@echo off
title SharePoint/OneDrive Orphan Finder
echo Starting SharePoint/OneDrive Orphan Finder...
echo.

:: Check for Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo.
    echo Please install Python 3.7+ from https://python.org
    pause
    exit /b 1
)

:: Run the application
pythonw sharepoint_orphan_finder.py

if errorlevel 1 (
    echo.
    echo Error starting application. Running with console for debugging...
    echo.
    python sharepoint_orphan_finder.py
    pause
)

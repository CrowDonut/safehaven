@echo off
title SafeHaven Launcher
echo ===============================================================
echo            🛡️ SAFEHAVEN DISASTER MANAGEMENT FRAMEWORK
echo             Discrete Mathematics Course Project (MM0705)
echo ===============================================================
echo.
echo Select how you want to run SafeHaven:
echo [1] Run Automated Unit Tests (Verify Invariants and Math)
echo [2] Run Interactive Terminal Demo (CLI Menu)
echo [3] Launch Streamlit Web Dashboard (Browser GUI via Python Module)
echo [4] Open Comprehensive Academic Report
echo [5] Exit
echo.
set /p opt="Enter option (1-5): "

if "%opt%"=="1" (
    echo Running Unit Tests...
    python -m unittest discover -s tests
    pause
    goto :eof
)
if "%opt%"=="2" (
    python cli_demo.py
    pause
    goto :eof
)
if "%opt%"=="3" (
    echo Launching Streamlit Web App at http://localhost:8501 ...
    python -m streamlit run ui\app.py
    pause
    goto :eof
)
if "%opt%"=="4" (
    start notepad.exe "..\..\brain\a63a28fc-12d2-4b30-b1c9-9b65c2e1b490\safehaven_project_report.md"
    goto :eof
)
if "%opt%"=="5" (
    exit
)

@echo off
rem Starts the College Assistant with the project's own Python environment (.venv).
cd /d "%~dp0"
".venv\Scripts\python.exe" -m streamlit run streamlit_app.py %*

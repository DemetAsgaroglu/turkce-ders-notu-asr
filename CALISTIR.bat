@echo off
REM tum final deneylerini calistirir ve belgeleri Masaustu\NLP_Final_Projesi klasorune yazar
cd /d %~dp0
if not exist .venv python -m venv .venv
call .venv\Scripts\activate
pip install torch --index-url https://download.pytorch.org/whl/cu126
pip install -r requirements.txt
python -m pytest testler -q
python kod\deneyleri_calistir.py
python kod\rapor\belge_uret.py --masaustu
pause

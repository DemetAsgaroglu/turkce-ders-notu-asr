@echo off
chcp 65001 >nul
set PYTHONUTF8=1
cd /d %~dp0
if not exist .venv (
  python -m venv .venv
  call .venv\Scripts\activate
  pip install torch==2.14.1 --index-url https://download.pytorch.org/whl/cu126
) else (
  call .venv\Scripts\activate
)
pip install -q -r requirements.txt
python kod\demo\demo.py --video EEFm-EhVjTk --baslangic 300 --bitis 435 > demo_kaydi.txt 2>&1
type demo_kaydi.txt
echo.
echo Bitti. Hata varsa demo_kaydi.txt dosyasini Claude ile paylasin.
pause

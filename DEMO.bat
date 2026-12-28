@echo off
chcp 65001 >nul
set PYTHONUTF8=1
set TRANSFORMERS_VERBOSITY=error
set HF_HUB_DISABLE_PROGRESS_BARS=1
title Demo: ders sesinden ders notu
cd /d %~dp0
if exist .venv goto calistir
echo Ilk kurulum yapiliyor, uzun surebilir...
python -m venv .venv
call .venv\Scripts\activate
pip install torch==2.14.1 --index-url https://download.pytorch.org/whl/cu126
pip install -r requirements.txt
:calistir
call .venv\Scripts\activate
python kod\demo\demo.py --video EEFm-EhVjTk --baslangic 300 --bitis 435
echo.
pause

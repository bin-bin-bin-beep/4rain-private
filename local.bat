@echo off
title Discord Bot

echo ==========================
echo Start bot (venv)...
echo ==========================

cd /d %~dp0

call venv\Scripts\activate

python main.py

echo.
echo Bot stop
pause
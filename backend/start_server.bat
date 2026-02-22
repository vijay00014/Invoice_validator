@echo off
cd /d %~dp0
py -3.12 main.py > output.txt 2>&1

@echo off
title Praise Lyrics
cd /d "%~dp0"
python praise_lyrics.py
if errorlevel 1 pause

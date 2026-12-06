@echo off
rem Praise Lyrics with its window open, to read what it says (normally start it from the Praise Lyrics icon)
title Praise Lyrics
cd /d "%~dp0.."
python praise_lyrics.py
if errorlevel 1 pause

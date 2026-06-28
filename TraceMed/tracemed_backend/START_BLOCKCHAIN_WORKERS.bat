@echo off
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0start_blockchain_workers.ps1" %*

@echo off
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0stop_blockchain_workers.ps1" %*

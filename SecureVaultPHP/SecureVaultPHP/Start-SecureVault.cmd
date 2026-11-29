@echo off
setlocal
cd /d "%~dp0"
set "PHP_DIR=%LOCALAPPDATA%\SecureVaultTools\php"
set "PATH=%PHP_DIR%;%PATH%"
if not exist "%PHP_DIR%\php.exe" (
  echo Missing PHP. Follow the PHP installation instructions first.
  pause
  exit /b 1
)
"%PHP_DIR%\php.exe" -c "%PHP_DIR%\php.ini" tools\launch.php
if errorlevel 1 pause

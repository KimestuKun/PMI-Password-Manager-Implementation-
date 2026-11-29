# SecureVault PHP for Windows x64

A local, single-user classroom demo. All paths below belong to your Windows account. Use fictional credentials. The PHP project is independent of the Python repository.

## 1. Install the Windows runtime

1. Open Settings → System → About. Confirm System type says x64-based processor.
2. Visit https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist . Choose the current Visual C++ v14 x64 Redistributable (vc_redist.x64.exe). Open the downloaded installer, accept the terms, and click Install. An existing current installation is fine.
3. Open https://www.php.net/downloads.php?os=windows . Choose a stable PHP 8.4.x or 8.5.x **Windows x64 Non Thread Safe Zip**. Download the binary Zip. Keep the DLLs and ext folder together.
4. Press Win+R, type %LOCALAPPDATA%, and press Enter. Create SecureVaultTools. Inside it create php. Extract the PHP ZIP there. Move the contents up one level if necessary so the executable is exactly %LOCALAPPDATA%\SecureVaultTools\php\php.exe.
5. Open Start, type PowerShell, and open Windows PowerShell as your normal account. Paste this block for a fresh PHP installation. It creates php.ini from the production template, enables three extensions, and sets the DLL search path for the current window. It stops if php.ini already exists.

```powershell
$phpDir = Join-Path $env:LOCALAPPDATA 'SecureVaultTools\php'
$php = Join-Path $phpDir 'php.exe'
$ini = Join-Path $phpDir 'php.ini'
if (!(Test-Path $php)) { throw "Missing $php. Check the extracted PHP folder." }
if (Test-Path $ini) { throw "php.ini already exists. Use the verification block below." }
Copy-Item (Join-Path $phpDir 'php.ini-production') $ini
@"

extension_dir="$phpDir\ext"
extension=openssl
extension=sodium
extension=pdo_sqlite
"@ | Add-Content -LiteralPath $ini -Encoding ASCII
```

6. Verify the installation. This block also works after you reopen PowerShell.

```powershell
$phpDir = Join-Path $env:LOCALAPPDATA 'SecureVaultTools\php'
$php = Join-Path $phpDir 'php.exe'
$ini = Join-Path $phpDir 'php.ini'
$env:Path = "$phpDir;$env:Path"
& $php -c $ini -v
& $php -c $ini -m | Select-String '^(openssl|sodium|pdo_sqlite|session)$'
```

Expect PHP 8.4 or 8.5 and four matching module names. If a module is missing, open php.ini in Notepad. Check the extension_dir path and three active extension lines against the first block. Keep only one active line for each extension. If Windows reports a missing runtime or DLL, check the x64 redistributable, the whole PHP ZIP and its ext folder.

## 2. Extract this application

1. Right-click the project ZIP in Downloads, click Extract All, and browse to your user folder (%USERPROFILE%). The archive contains its own SecureVaultPHP folder. Change the extraction destination to the user folder itself, or move the inner SecureVaultPHP folder afterward.
2. Open %USERPROFILE%\SecureVaultPHP. Start-SecureVault.cmd, public, src, tools and data should all be visible at this level. In Windows 11 use View → Show → File name extensions if needed.
3. From the same PowerShell window:

```powershell
Set-Location (Join-Path $env:USERPROFILE 'SecureVaultPHP')
& $php -c $ini .\tools\check.php
```

Expect six PASS lines and “All checks passed.” This check uses a Python-generated fixture and a temporary in-memory SQL database.

## 3. Choose a vault before first launch

**New vault:** Do nothing. PHP creates data\securevault.db on first launch. Opening an empty vault for the first time displays Create vault.

**Existing Python vault:** Close the original Python app. On the computer where you used it, press Win+R and open %USERPROFILE%\.securevault_demo. Copy securevault.db to %USERPROFILE%\SecureVaultPHP\data on the PHP computer. Preserve the original. If a destination database already exists, stop PHP and move that database to a separate backup folder before copying. The original project ZIP supplied for review contains source code only. Vault data created on a different computer must be copied separately. Avoid copying a live database or running both clients against one database.

## 4. Open, use, and stop

1. Double-click Start-SecureVault.cmd. Keep its server window open. The browser should open http://127.0.0.1:8765/ . You can also type that address yourself.
2. New database: enter the same master password twice (12 characters minimum) and click Create vault. Imported database: enter its original master password and click Unlock.
3. Under Add credential, enter Campus Demo, demo-student and a fictional password, or click Generate password. Click Save credential. The new row should appear in Saved credentials.
4. Click View / edit, then Reveal saved password. To replace the password, enter a new value in New password and click Save credential. A blank replacement keeps the existing password. Each service name identifies one record. Use separate names for two accounts at the same service.
5. Click Lock vault, then unlock again. Stop and reopen the app and check that Campus Demo persists. To remove the demo entry, click Delete, then Confirm deletion.
6. The session expires after five minutes without a server request. The dashboard refreshes after five minutes. Typing alone does not extend the session. Click Lock vault when finished. Close the browser tab, then focus the server window and press Ctrl+C. If Windows asks whether to terminate the batch job, enter Y. Closing the server window also stops the local demo.
7. For desktop access, right-click Start-SecureVault.cmd → Show more options → Send to → Desktop (create shortcut). Leave the application files together.

## 5. Optional round trip through the original Python code

To verify an actual PHP save with the original software, use a machine on which the original Python project and its dependencies already work. Stop PHP. Make a new copy of the PHP-edited demo database and put it beside the original project's database.py under the unique filename php-roundtrip.db. Open PowerShell in that source folder and run the following using the same Python interpreter as the original project (replace python with its path if necessary):

```powershell
python -c "from pathlib import Path; from getpass import getpass; from database import SecureVaultStore; p=Path('php-roundtrip.db'); assert p.is_file(), 'Copy missing'; s=SecureVaultStore(p); s.unlock(getpass('Demo master password: ')); print(s.list_services()); s.close()"
```

Enter the demo master password when prompted. A list containing the service you saved in PHP confirms that Python authenticated, decrypted and parsed the updated vault. This optional check does not install Python on the PHP machine.

## Code map

| Path | Responsibility |
|---|---|
| Start-SecureVault.cmd | Selects the PHP installation and starts the local launcher |
| tools/launch.php | Creates a temporary server-side session-wrapping key, starts PHP on loopback, opens your browser |
| public/index.php | Unlock, create, list, add, edit, generate-button UI, delete and lock flows, session expiry and form validation |
| public/app.js and public/style.css | Browser-side password generation, dashboard refresh and visual layout |
| src/vault.php | Argon2id, AES-256-GCM, prepared SQL statements, schema and conflict detection |
| tools/check.php and tools/vector.json | Independent Python fixture plus PHP compatibility and SQLite checks |
| data/securevault.db | Encrypted SQLite database created on first use, outside public |
| data/sessions/ | Local session files. The vault key is wrapped with a random key that exists for the life of the server. Restarting the server requires unlocking again. |

The existing SQL row contains id=1, a 16-byte salt, and the encrypted payload. The crypto code derives 32 bytes with Argon2id v1.3 using three iterations, 64 MiB and one lane, and stores a 12-byte nonce followed by AES-GCM ciphertext and a 16-byte tag. Saves compare the previous ciphertext to avoid overwriting another PHP save. The original Python writer does not perform this check. Back up the database with all writers closed. Only public is served. The PHP development server is intended for the local demo.

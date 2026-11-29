# PMI-Password-Manager-Implementation-
Build a secure application that lets a user store and retrieve passwords while ensuring that an attacker who obtains the password database cannot read or tamper with the stored credentials.

# SecureVault — Python Password Manager

## Installation Instructions
To use the application, extract the php zip onto a user profile, have ubuntu installed open an ubuntu terminal and run the below:
cd "$env:USERPROFILE\SecureVaultPHP"
wsl -d Ubuntu-24.04 -- php tools/check.php

Once all checks pass run this:
wsl -d Ubuntu-24.04 -- php tools/launch.php

Leave it open as is and open the following on your browser:
http://127.0.0.1:8765/
I kept the data\securevault.db file from my quick testing in there in case you wanted to see it, though if you wanted a fresh copy of the password manager just make a new data\securevault.db file and delete the old one.
Master password is IL0V3CODING1 in case you wanted to use the test version.

## Overview

SecureVault is a Python-based password manager designed to securely store and manage account credentials through modern cryptographic techniques.

The project aims to demonstrate how encryption, key derivation, authentication, and secure storage can be implemented within a practical cybersecurity application.

SecureVault will initially operate as a command-line application, allowing users to manage credentials through a locally encrypted password vault.

**Project Status:** Planning / Early Development

## Project Objectives

The primary objective is to develop a password manager that protects sensitive credentials even if an unauthorized individual obtains access to the encrypted vault file.

Key learning objectives include:

- Understanding symmetric encryption and authenticated encryption.
- Implementing secure password-based key derivation.
- Learning how cryptographic keys, salts, and nonces are managed.
- Developing secure file storage and retrieval mechanisms.
- Applying secure software development practices.
- Identifying and mitigating common security vulnerabilities.

## Planned Features

### Core Functionality
- Create an encrypted password vault.
- Unlock the vault using a master password.
- Add new account credentials.
- Retrieve saved credentials.
- Update existing credentials.
- Delete stored credentials.
- Generate cryptographically secure passwords.
- Lock and unlock the vault.

### Cryptographic Security
- **AES-256-GCM:** Encrypt and authenticate stored credentials.
- **Argon2id:** Derive an encryption key from the master password.
- **Random Salts:** Strengthen password-based key derivation.
- **Secure Nonces:** Prevent unsafe reuse of AES-GCM key/nonce combinations.
- **Integrity Verification:** Detect unauthorized changes to encrypted vault data.

### Future Enhancements
- SQLite database integration.
- Automatic vault locking.
- Password strength analysis.
- Clipboard management.
- Secure vault backup and recovery.
- Graphical user interface.
- Security event logging.
- Automated unit and security tests.

## Planned Technologies

| Technology | Purpose |
|---|---|
| Python 3 | Main programming language |
| cryptography | AES-GCM encryption and decryption |
| argon2-cffi | Argon2id key derivation |
| JSON | Initial encrypted vault storage format |
| SQLite | Potential future database |
| Git / GitHub | Version control and documentation |

## How SecureVault Will Work

**1. Vault Creation**

The user creates a master password. The application generates a random salt and derives an encryption key using Argon2id.

**2. Credential Storage**

The user provides a website, username, and password. The application encrypts the vault using AES-256-GCM before saving it locally.

**3. Vault Unlocking**

The user enters their master password. The application derives the encryption key and attempts to decrypt and authenticate the stored vault.

**4. Credential Retrieval**

Once the vault is unlocked, the user can retrieve, modify, or delete saved credentials.

**5. Vault Locking**

The application closes access to decrypted credentials and releases sensitive information from memory where practical.

## Security Considerations

SecureVault is designed around the following principles:

- Never store the master password in plaintext.
- Never store account credentials in plaintext on disk.
- Use established cryptographic libraries rather than custom encryption algorithms.
- Generate passwords and cryptographic values using secure randomness.
- Avoid exposing passwords through application logs.
- Validate encrypted data before accepting it.
- Minimize the time sensitive information remains accessible in memory.

### Threat Model

The initial threat model assumes an attacker may obtain a copy of the encrypted vault file but does not know the master password or control the running application.

SecureVault aims to protect confidentiality and detect tampering under those conditions.

The application is not intended to protect against malware, keyloggers, compromised operating systems, or attackers who already know the master password. Offline password guessing remains possible, although Argon2id is intended to make guessing more expensive.

## Development Roadmap

### Phase 1 — Application Foundation
- [ ] Establish Python project structure.
- [ ] Create command-line menu.
- [ ] Implement basic credential management.
- [ ] Design vault storage format.

### Phase 2 — Cryptography
- [ ] Implement Argon2id key derivation.
- [ ] Generate cryptographically secure salts.
- [ ] Implement AES-256-GCM encryption.
- [ ] Implement AES-256-GCM decryption.
- [ ] Handle incorrect passwords and corrupted vaults.

### Phase 3 — Password Management
- [ ] Add credential creation.
- [ ] Add credential retrieval.
- [ ] Add credential updates.
- [ ] Add credential deletion.
- [ ] Implement secure password generation.

### Phase 4 — Security Testing
- [ ] Test incorrect master passwords.
- [ ] Test encrypted vault tampering.
- [ ] Verify plaintext passwords are not stored on disk.
- [ ] Test vault recovery after application restart.
- [ ] Add automated unit tests.
- [ ] Document security limitations.

### Phase 5 — Future Improvements
- [ ] Implement automatic locking.
- [ ] Add secure backup functionality.
- [ ] Evaluate SQLite integration.
- [ ] Develop an optional graphical interface.

## Educational Purpose

SecureVault is an educational cybersecurity and cryptography project.

It is intended to provide practical experience with secure application development, cryptographic operations, and threat modeling.

**Security Disclaimer:** SecureVault is not a professionally audited password manager. It should be developed and tested using dummy credentials and should not be trusted with real account passwords.

## Author

Computer Science / Cybersecurity Portfolio Project

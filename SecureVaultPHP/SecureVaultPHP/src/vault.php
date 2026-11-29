<?php
declare(strict_types=1);

final class VaultIssue extends RuntimeException {}

function vaultKey(string $master, string $salt): string {
    if (strlen($salt) !== 16 || $master === '') {
        throw new VaultIssue('A master password and a valid vault salt are required.');
    }
    return sodium_crypto_pwhash(32, $master, $salt, 3, 64 * 1024 * 1024,
        SODIUM_CRYPTO_PWHASH_ALG_ARGON2ID13);
}

function sealVault(array $records, string $key): string {
    $nonce = random_bytes(12);
    $json = json_encode((object)$records, JSON_THROW_ON_ERROR | JSON_UNESCAPED_UNICODE);
    $encrypted = openssl_encrypt($json, 'aes-256-gcm', $key, OPENSSL_RAW_DATA, $nonce, $tag, '', 16);
    if ($encrypted === false) throw new RuntimeException('Encryption failed.');
    return $nonce . $encrypted . $tag;
}

function openVault(string $payload, string $key): array {
    if (strlen($payload) < 28) throw new VaultIssue('Invalid vault payload.');
    $json = openssl_decrypt(substr($payload, 12, -16), 'aes-256-gcm', $key, OPENSSL_RAW_DATA,
        substr($payload, 0, 12), substr($payload, -16), '');
    if ($json === false) throw new VaultIssue('Incorrect master password or modified vault.');
    if (!str_starts_with(ltrim($json), '{')) throw new VaultIssue('Invalid vault format.');
    $records = json_decode($json, true, 512, JSON_THROW_ON_ERROR);
    foreach ($records as $label => $entry) {
        if (trim((string)$label) === '' || !is_array($entry) || count($entry) !== 2 ||
            !is_string($entry['username'] ?? null) || trim($entry['username']) === '' ||
            !is_string($entry['password'] ?? null) || $entry['password'] === '') {
            throw new VaultIssue('Unrecognized credential in vault. Save cancelled.');
        }
    }
    return $records;
}

function vaultDatabase(string $file): PDO {
    $db = new PDO('sqlite:' . $file, null, null, [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION]);
    $db->exec('PRAGMA busy_timeout=3000');
    $db->exec('CREATE TABLE IF NOT EXISTS secure_vault (
        id INTEGER PRIMARY KEY CHECK (id = 1), salt BLOB NOT NULL, payload BLOB NOT NULL)');
    return $db;
}

function readRow(PDO $db): ?array {
    return $db->query('SELECT salt, payload FROM secure_vault WHERE id=1')->fetch(PDO::FETCH_ASSOC) ?: null;
}

function createRow(PDO $db, string $salt, string $key): void {
    $stmt = $db->prepare('INSERT INTO secure_vault (id,salt,payload) VALUES (1,?,?)');
    $stmt->bindValue(1, $salt, PDO::PARAM_LOB);
    $stmt->bindValue(2, sealVault([], $key), PDO::PARAM_LOB);
    $stmt->execute();
}

function saveRow(PDO $db, array $records, string $key, string $previous): void {
    $stmt = $db->prepare('UPDATE secure_vault SET payload=? WHERE id=1 AND payload=?');
    $stmt->bindValue(1, sealVault($records, $key), PDO::PARAM_LOB);
    $stmt->bindValue(2, $previous, PDO::PARAM_LOB);
    $stmt->execute();
    if ($stmt->rowCount() !== 1) throw new VaultIssue('Vault changed. Refresh and try again.');
}

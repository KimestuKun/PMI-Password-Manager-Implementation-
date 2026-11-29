<?php
declare(strict_types=1);
require dirname(__DIR__).'/src/vault.php';
function check(bool $ok, string $message): void {
    if (!$ok) throw new RuntimeException("FAIL: $message");
    echo "PASS: $message\n";
}
$v = json_decode(file_get_contents(__DIR__.'/vector.json'), true, flags: JSON_THROW_ON_ERROR);
$salt = hex2bin($v['salt']);
$key = vaultKey('Classroom-vector-2026', $salt);
check(bin2hex($key) === $v['key'], 'Python and PHP derive the same key');
$payload = hex2bin($v['payload']);
$entries = openVault($payload, $key);
check($entries === ['Demo'=>['username'=>'student','password'=>'fictional']], 'PHP reads Python AES-GCM payload');
$payload[12] = $payload[12] ^ "\x01";
try { openVault($payload, $key); throw new RuntimeException('Tampering went undetected'); }
catch (VaultIssue $e) { echo "PASS: changed ciphertext rejected\n"; }
$db = vaultDatabase(':memory:');
createRow($db, $salt, $key);
$row = readRow($db);
check(openVault($row['payload'], $key) === [], 'Empty SQLite vault');
saveRow($db, $entries, $key, $row['payload']);
check(openVault(readRow($db)['payload'], $key) === $entries, 'PHP saves and reopens credentials');
check($db->query("SELECT typeof(salt)||','||typeof(payload) FROM secure_vault")->fetchColumn() === 'blob,blob', 'SQLite binary storage');
echo "All checks passed. Your vault file was not used.\n";

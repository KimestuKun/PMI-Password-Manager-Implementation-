<?php
declare(strict_types=1);
require dirname(__DIR__) . '/src/vault.php';

const HOST = '127.0.0.1:8765';
if (($_SERVER['HTTP_HOST'] ?? '') !== HOST) { http_response_code(403); exit; }
header('Cache-Control: no-store');
header('Referrer-Policy: same-origin');
header('X-Content-Type-Options: nosniff');
header("Content-Security-Policy: default-src 'none'; style-src 'self'; script-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'");
$serverSecret = getenv('SECUREVAULT_SESSION_KEY');
if (!$serverSecret || !preg_match('/^[0-9a-f]{64}$/D', $serverSecret)) {
    http_response_code(503); exit('Start the app with Start-SecureVault.cmd.');
}
$wrappingKey = hex2bin($serverSecret);
$data = dirname(__DIR__) . '/data';
session_name('SecureVaultLocal');
ini_set('session.use_strict_mode', '1');
ini_set('session.use_only_cookies', '1');
session_save_path($data . '/sessions');
session_set_cookie_params(['httponly'=>true, 'samesite'=>'Strict', 'path'=>'/']);
session_start();
function resetLogin(): void {
    $_SESSION = [];
    session_regenerate_id(true);
    $_SESSION['csrf'] = bin2hex(random_bytes(32));
}
function field(string $name): string {
    return is_string($_POST[$name] ?? null) ? $_POST[$name] : '';
}
function h(string $value): string {
    return htmlspecialchars($value, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}
function home(): never { header('Location: /', true, 303); exit; }
if (isset($_SESSION['box']) && time() - ($_SESSION['active'] ?? 0) >= 300) resetLogin();
$_SESSION['csrf'] ??= bin2hex(random_bytes(32));
$isPost = $_SERVER['REQUEST_METHOD'] === 'POST';
if ($isPost && (!hash_equals($_SESSION['csrf'], field('csrf')) ||
    (isset($_SERVER['HTTP_ORIGIN']) && $_SERVER['HTTP_ORIGIN'] !== 'http://' . HOST))) {
    http_response_code(403); exit('This form expired. Open the home page and try again.');
}
$key = null;
$error = '';
$notice = $_SESSION['notice'] ?? '';
unset($_SESSION['notice']);
$selected = null;
try {
    $db = vaultDatabase($data . '/securevault.db');
    $row = readRow($db);
    $action = $isPost ? field('action') : '';
    if ($action === 'lock') { resetLogin(); home(); }
    if (isset($_SESSION['box'])) {
        $box = $_SESSION['box'];
        $key = sodium_crypto_secretbox_open(substr($box, 24), substr($box, 0, 24), $wrappingKey);
        if ($key === false || !$row) { resetLogin(); home(); }
        $_SESSION['active'] = time();
    }
    if (in_array($action, ['create','unlock'], true)) {
        resetLogin();
        $key = null;
        $master = field('master');
        if ($action === 'create') {
            if ($row) throw new VaultIssue('A vault already exists.');
            if (preg_match('/^.{12,}$/usD', $master) !== 1 || $master !== field('confirm'))
                throw new VaultIssue('Enter matching master passwords of at least 12 characters.');
            $salt = random_bytes(16);
            $candidate = vaultKey($master, $salt);
            createRow($db, $salt, $candidate);
        } else {
            if (!$row) throw new VaultIssue('No vault exists yet.');
            $candidate = vaultKey($master, $row['salt']);
            openVault($row['payload'], $candidate);
        }
        $nonce = random_bytes(24);
        $_SESSION['box'] = $nonce . sodium_crypto_secretbox($candidate, $nonce, $wrappingKey);
        $_SESSION['active'] = time();
        home();
    }
    if ($key !== null) {
        $records = openVault($row['payload'], $key);
        $version = hash('sha256', $row['payload']);
        $service = field('service');
        if (in_array($action, ['add','edit','delete'], true)) {
            if (!hash_equals($version, field('version'))) throw new VaultIssue('Another save changed this vault. Reopen the entry and try again.');
            if ($action === 'add') {
                $service = trim($service);
                if ($service === '' || isset($records[$service])) throw new VaultIssue('Choose a unique service name.');
            } elseif (!isset($records[$service])) throw new VaultIssue('Entry no longer exists.');
            if ($action === 'delete') {
                unset($records[$service]);
            } else {
                $username = field('username');
                $password = field('password');
                if ($action === 'edit' && $password === '') $password = $records[$service]['password'];
                if (trim($username) === '' || $password === '') throw new VaultIssue('A username and password are required.');
                $records[$service] = ['username'=>$username, 'password'=>$password];
            }
            saveRow($db, $records, $key, $row['payload']);
            $_SESSION['notice'] = 'Changes saved.';
            home();
        }
        if (in_array($action, ['view','confirm-delete'], true) && isset($records[$service])) $selected = $service;
    }
} catch (VaultIssue $e) {
    $error = $e->getMessage();
    if (!isset($records) && $key !== null) { resetLogin(); $key = null; }
} catch (Throwable $e) {
    http_response_code(500); exit('Cannot open or save the vault. Check the data folder, database file and PHP extensions.');
}
function formFields(string $action): void {
    echo '<input type="hidden" name="csrf" value="'.h($_SESSION['csrf']).'"><input type="hidden" name="action" value="'.h($action).'">';
}
?>
<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>SecureVault</title><link rel="stylesheet" href="/style.css"><script defer src="/app.js"></script>
<main><header><h1>SecureVault</h1><?php if ($key !== null): ?><form method="post"><?php formFields('lock'); ?><button>Lock vault</button></form><?php endif; ?></header>
<?php if ($notice): ?><p role="status"><?=h($notice)?></p><?php endif; ?>
<?php if ($error): ?><p role="alert"><?=h($error)?></p><?php endif; ?>
<?php if ($key === null): ?>
<section><h2><?=$row ? 'Unlock vault' : 'Create vault'?></h2><form method="post"><?php formFields($row ? 'unlock' : 'create'); ?>
<label>Master password<input type="password" name="master" required autofocus autocomplete="<?=$row ? 'current-password' : 'new-password'?>"></label>
<?php if (!$row): ?><label>Confirm master password<input type="password" name="confirm" required autocomplete="new-password"></label><p>Use at least 12 characters. A forgotten master password cannot be recovered.</p><?php endif; ?>
<button><?=$row ? 'Unlock' : 'Create vault'?></button></form></section>
<?php else: ?>
<section><h2>Saved credentials</h2>
<?php if (!$records): ?><p>Your vault is empty.</p><?php endif; uksort($records, 'strnatcasecmp'); foreach ($records as $name=>$entry): ?>
<form class="row" method="post"><input type="hidden" name="csrf" value="<?=h($_SESSION['csrf'])?>"><input type="hidden" name="service" value="<?=h((string)$name)?>">
<div><strong><?=h((string)$name)?></strong><small><?=h($entry['username'])?></small></div><button name="action" value="view">View / edit</button><button name="action" value="confirm-delete">Delete</button></form>
<?php endforeach; ?></section>
<?php if ($selected !== null && $action === 'confirm-delete'): ?>
<section><h2>Delete <?=h($selected)?>?</h2><form method="post"><?php formFields('delete'); ?><input type="hidden" name="service" value="<?=h($selected)?>"><input type="hidden" name="version" value="<?=h($version)?>"><button>Confirm deletion</button> <a href="/">Cancel</a></form></section>
<?php else: ?>
<section><h2><?=$selected === null ? 'Add credential' : 'Edit credential'?></h2><form method="post" autocomplete="off"><?php formFields($selected === null ? 'add' : 'edit'); ?>
<input type="hidden" name="version" value="<?=h($version)?>">
<label>Service / website<input name="service" required value="<?=h($selected ?? '')?>" <?=$selected === null ? '' : 'readonly'?>></label>
<label>Username<input name="username" required value="<?=h($selected === null ? '' : $records[$selected]['username'])?>"></label>
<?php if ($selected !== null): ?><details><summary>Reveal saved password</summary><pre><?=h($records[$selected]['password'])?></pre></details><?php endif; ?>
<label><?=$selected === null ? 'Password' : 'New password (leave blank to keep current)'?><input id="password" type="password" name="password" autocomplete="new-password" <?=$selected === null ? 'required' : ''?>></label>
<button id="generate" type="button">Generate password</button> <button>Save credential</button> <?php if ($selected !== null): ?><a href="/">Cancel</a><?php endif; ?></form></section>
<?php endif; endif; ?></main></html>

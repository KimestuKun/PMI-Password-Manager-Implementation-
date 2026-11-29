<?php
declare(strict_types=1);
if (PHP_SAPI !== 'cli') exit(1);
foreach (['openssl','sodium','pdo_sqlite','session'] as $module) {
    if (!extension_loaded($module)) { fwrite(STDERR,"Missing PHP extension: $module\n"); exit(1); }
}
$base = dirname(__DIR__);
$sessions = $base . '/data/sessions';
if (!is_dir($sessions) && !mkdir($sessions, 0700, true)) exit(1);
$port = 8765;
$probe = @stream_socket_client("tcp://127.0.0.1:$port", $errno, $error, 0.3);
if ($probe) { fclose($probe); fwrite(STDERR,"Port 8765 is in use. Close the existing server before starting another.\n"); exit(1); }
putenv('SECUREVAULT_SESSION_KEY=' . bin2hex(random_bytes(32)));
$server = proc_open([PHP_BINARY, '-c', php_ini_loaded_file(), '-d', 'display_errors=0',
    '-d','log_errors=1','-S',"127.0.0.1:$port",'-t',$base . '/public'],
    [STDIN, STDOUT, STDERR], $pipes, $base);
if (!is_resource($server)) exit(1);
for ($i = 0; $i < 50; $i++) {
    usleep(100000);
    if (!proc_get_status($server)['running']) { fwrite(STDERR,"Server failed to start.\n"); exit(1); }
    $probe = @stream_socket_client("tcp://127.0.0.1:$port", $errno, $error, 0.2);
    if ($probe) {
        fclose($probe);
        echo "Open http://127.0.0.1:8765/ . Keep this window open. Press Ctrl+C here to stop.\n";
        if (PHP_OS_FAMILY === 'Windows') pclose(popen('start "" "http://127.0.0.1:8765/"', 'r'));
        proc_close($server); exit;
    }
}
proc_terminate($server); fwrite(STDERR,"Server did not start in time.\n"); exit(1);

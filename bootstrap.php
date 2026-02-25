<?php

declare(strict_types=1);

require_once __DIR__ . '/vendor/autoload.php';

$config = require __DIR__ . '/config/app.php';

if ($config['debug']) {
    ini_set('display_errors', '1');
    error_reporting(E_ALL);
} else {
    ini_set('display_errors', '0');
    error_reporting(0);
}

date_default_timezone_set($config['timezone']);

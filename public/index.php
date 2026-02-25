<?php

declare(strict_types=1);

define('FLOWSCRIPT_ROOT', dirname(__DIR__));

require_once FLOWSCRIPT_ROOT . '/vendor/autoload.php';

$uri = parse_url($_SERVER['REQUEST_URI'] ?? '/', PHP_URL_PATH);

if (str_starts_with($uri, '/api/')) {
    $controller = new \FlowScript\Controller\ApiController();
    $controller->handleRequest();
    exit;
}

if ($uri === '/' || $uri === '/ide' || $uri === '/ide/') {
    $idePath = FLOWSCRIPT_ROOT . '/ide/index.html';
    if (file_exists($idePath)) {
        header('Content-Type: text/html; charset=UTF-8');
        readfile($idePath);
    } else {
        http_response_code(404);
        echo 'IDE not found.';
    }
    exit;
}

$staticFile = FLOWSCRIPT_ROOT . '/ide' . $uri;
if (file_exists($staticFile) && is_file($staticFile)) {
    $ext = strtolower(pathinfo($staticFile, PATHINFO_EXTENSION));
    $mimeTypes = [
        'js'   => 'application/javascript',
        'css'  => 'text/css',
        'html' => 'text/html',
        'json' => 'application/json',
        'png'  => 'image/png',
        'svg'  => 'image/svg+xml',
        'ico'  => 'image/x-icon',
        'woff2'=> 'font/woff2',
        'woff' => 'font/woff',
    ];
    if (isset($mimeTypes[$ext])) {
        header('Content-Type: ' . $mimeTypes[$ext]);
    }
    readfile($staticFile);
    exit;
}

http_response_code(404);
header('Content-Type: text/html; charset=UTF-8');
echo '<!DOCTYPE html><html><body><h1>404 Not Found</h1><p><a href="/">Go to IDE</a></p></body></html>';

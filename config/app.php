<?php

declare(strict_types=1);

return [
    'name'     => 'FlowScript',
    'env'      => $_ENV['APP_ENV'] ?? 'production',
    'debug'    => ($_ENV['APP_DEBUG'] ?? 'false') === 'true',
    'url'      => $_ENV['APP_URL'] ?? 'http://localhost:8080',
    'timezone' => 'UTC',
];

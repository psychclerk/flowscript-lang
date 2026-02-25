<?php

declare(strict_types=1);

namespace FlowScript\Security;

class CsrfToken
{
    private const SESSION_KEY = '_csrf_tokens';
    private const TOKEN_TTL   = 3600;

    public static function generate(string $formName): string
    {
        if (session_status() !== PHP_SESSION_ACTIVE) {
            session_start();
        }

        $token = bin2hex(random_bytes(32));

        if (!isset($_SESSION[self::SESSION_KEY])) {
            $_SESSION[self::SESSION_KEY] = [];
        }

        $_SESSION[self::SESSION_KEY][$formName] = [
            'token'   => $token,
            'expires' => time() + self::TOKEN_TTL,
        ];

        return $token;
    }

    public static function validate(string $formName, string $token): bool
    {
        if (session_status() !== PHP_SESSION_ACTIVE) {
            session_start();
        }

        if (!isset($_SESSION[self::SESSION_KEY][$formName])) {
            return false;
        }

        $stored = $_SESSION[self::SESSION_KEY][$formName];

        if ($stored['expires'] < time()) {
            unset($_SESSION[self::SESSION_KEY][$formName]);
            return false;
        }

        $valid = hash_equals($stored['token'], $token);

        if ($valid) {
            unset($_SESSION[self::SESSION_KEY][$formName]);
        }

        return $valid;
    }

    public static function getHiddenInput(string $formName): string
    {
        $token = self::generate($formName);
        $safe  = htmlspecialchars($token, ENT_QUOTES | ENT_HTML5, 'UTF-8');
        $name  = htmlspecialchars('_csrf_' . $formName, ENT_QUOTES | ENT_HTML5, 'UTF-8');
        return "<input type=\"hidden\" name=\"{$name}\" value=\"{$safe}\">";
    }
}

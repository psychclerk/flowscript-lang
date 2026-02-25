<?php

declare(strict_types=1);

namespace FlowScript\Security;

class Sanitizer
{
    public static function html(string $value): string
    {
        return htmlspecialchars($value, ENT_QUOTES | ENT_HTML5, 'UTF-8');
    }

    public static function attr(string $value): string
    {
        return htmlspecialchars($value, ENT_QUOTES | ENT_HTML5, 'UTF-8');
    }

    public static function js(string $value): string
    {
        return json_encode($value, JSON_HEX_TAG | JSON_HEX_AMP | JSON_HEX_APOS | JSON_HEX_QUOT);
    }

    public static function url(string $value): string
    {
        $url = filter_var($value, FILTER_SANITIZE_URL);
        if ($url === false) {
            return '';
        }
        if (!preg_match('/^https?:\/\//i', $url) && !str_starts_with($url, '/')) {
            return '';
        }
        return $url;
    }

    public static function identifier(string $value): string
    {
        return preg_replace('/[^a-zA-Z0-9_]/', '', $value);
    }

    public static function integer(mixed $value): int
    {
        return (int) $value;
    }

    public static function email(string $value): string|false
    {
        return filter_var($value, FILTER_VALIDATE_EMAIL);
    }
}

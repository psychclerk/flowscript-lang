<?php

declare(strict_types=1);

namespace FlowScript\Parser;

class Token
{
    public const PAGE       = 'PAGE';
    public const ENTITY     = 'ENTITY';
    public const FORM       = 'FORM';
    public const INPUT      = 'INPUT';
    public const TEXTAREA   = 'TEXTAREA';
    public const SUBMIT     = 'SUBMIT';
    public const END        = 'END';
    public const ON         = 'ON';
    public const SHOW       = 'SHOW';
    public const SAVE       = 'SAVE';
    public const TO         = 'TO';
    public const LIST_KW    = 'LIST';
    public const ORDER      = 'ORDER';
    public const BY         = 'BY';
    public const LIMIT      = 'LIMIT';
    public const TYPE       = 'TYPE';
    public const REQUIRED   = 'REQUIRED';
    public const DEFAULT_KW = 'DEFAULT';
    public const TITLE      = 'TITLE';
    public const ASC        = 'ASC';
    public const DESC       = 'DESC';
    public const NOW        = 'NOW';
    public const INCLUDE    = 'INCLUDE';
    public const REDIRECT   = 'REDIRECT';
    public const IF_KW      = 'IF';
    public const THEN       = 'THEN';
    public const ELSE_KW    = 'ELSE';
    public const VALIDATE   = 'VALIDATE';
    public const AUTH       = 'AUTH';
    public const LOGIN      = 'LOGIN';
    public const LOGOUT     = 'LOGOUT';
    public const PROTECT    = 'PROTECT';
    public const LINK       = 'LINK';
    public const HEADING    = 'HEADING';
    public const TEXT       = 'TEXT';
    public const BUTTON     = 'BUTTON';

    public const VARCHAR    = 'VARCHAR';
    public const INT_TYPE   = 'INT';
    public const TEXT_TYPE  = 'TEXT_TYPE';
    public const DECIMAL    = 'DECIMAL';
    public const BOOLEAN    = 'BOOLEAN';
    public const DATE       = 'DATE';
    public const DATETIME   = 'DATETIME';
    public const TIMESTAMP  = 'TIMESTAMP';
    public const EMAIL_TYPE = 'EMAIL_TYPE';

    public const IDENTIFIER = 'IDENTIFIER';
    public const STRING     = 'STRING';
    public const NUMBER     = 'NUMBER';
    public const COMMA      = 'COMMA';
    public const LPAREN     = 'LPAREN';
    public const RPAREN     = 'RPAREN';
    public const NEWLINE    = 'NEWLINE';
    public const EOF        = 'EOF';

    public function __construct(
        public readonly string $type,
        public readonly string $value,
        public readonly int    $line,
        public readonly int    $column
    ) {
    }

    public function is(string ...$types): bool
    {
        return in_array($this->type, $types, true);
    }

    public function __toString(): string
    {
        return sprintf('Token(%s, %s, line=%d)', $this->type, $this->value, $this->line);
    }
}

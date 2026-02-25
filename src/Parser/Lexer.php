<?php

declare(strict_types=1);

namespace FlowScript\Parser;

use FlowScript\Exceptions\LexerException;

class Lexer
{
    private int $pos    = 0;
    private int $line   = 1;
    private int $column = 1;
    private string $source;

    private const KEYWORDS = [
        'PAGE'      => Token::PAGE,
        'ENTITY'    => Token::ENTITY,
        'FORM'      => Token::FORM,
        'INPUT'     => Token::INPUT,
        'TEXTAREA'  => Token::TEXTAREA,
        'SUBMIT'    => Token::SUBMIT,
        'END'       => Token::END,
        'ON'        => Token::ON,
        'SHOW'      => Token::SHOW,
        'SAVE'      => Token::SAVE,
        'TO'        => Token::TO,
        'LIST'      => Token::LIST_KW,
        'ORDER'     => Token::ORDER,
        'BY'        => Token::BY,
        'LIMIT'     => Token::LIMIT,
        'TYPE'      => Token::TYPE,
        'REQUIRED'  => Token::REQUIRED,
        'DEFAULT'   => Token::DEFAULT_KW,
        'TITLE'     => Token::TITLE,
        'ASC'       => Token::ASC,
        'DESC'      => Token::DESC,
        'NOW'       => Token::NOW,
        'INCLUDE'   => Token::INCLUDE,
        'REDIRECT'  => Token::REDIRECT,
        'IF'        => Token::IF_KW,
        'THEN'      => Token::THEN,
        'ELSE'      => Token::ELSE_KW,
        'VALIDATE'  => Token::VALIDATE,
        'AUTH'      => Token::AUTH,
        'LOGIN'     => Token::LOGIN,
        'LOGOUT'    => Token::LOGOUT,
        'PROTECT'   => Token::PROTECT,
        'LINK'      => Token::LINK,
        'HEADING'   => Token::HEADING,
        'TEXT'      => Token::TEXT,
        'BUTTON'    => Token::BUTTON,
        'VARCHAR'   => Token::VARCHAR,
        'INT'       => Token::INT_TYPE,
        'DECIMAL'   => Token::DECIMAL,
        'BOOLEAN'   => Token::BOOLEAN,
        'DATE'      => Token::DATE,
        'DATETIME'  => Token::DATETIME,
        'TIMESTAMP' => Token::TIMESTAMP,
        'EMAIL'     => Token::EMAIL_TYPE,
    ];

    public function __construct(string $source)
    {
        $this->source = $source;
    }

    /** @return Token[] */
    public function tokenize(): array
    {
        $tokens = [];

        while ($this->pos < strlen($this->source)) {
            $this->skipWhitespaceAndComments();

            if ($this->pos >= strlen($this->source)) {
                break;
            }

            $char = $this->source[$this->pos];

            if ($char === "\n") {
                $tokens[] = new Token(Token::NEWLINE, "\n", $this->line, $this->column);
                $this->pos++;
                $this->line++;
                $this->column = 1;
                continue;
            }

            if ($char === '"' || $char === "'") {
                $tokens[] = $this->readString($char);
                continue;
            }

            if ($char === '(') {
                $tokens[] = new Token(Token::LPAREN, '(', $this->line, $this->column);
                $this->advance();
                continue;
            }

            if ($char === ')') {
                $tokens[] = new Token(Token::RPAREN, ')', $this->line, $this->column);
                $this->advance();
                continue;
            }

            if ($char === ',') {
                $tokens[] = new Token(Token::COMMA, ',', $this->line, $this->column);
                $this->advance();
                continue;
            }

            if (is_numeric($char)) {
                $tokens[] = $this->readNumber();
                continue;
            }

            if (ctype_alpha($char) || $char === '_') {
                $tokens[] = $this->readWord();
                continue;
            }

            $this->advance();
        }

        $tokens[] = new Token(Token::EOF, '', $this->line, $this->column);
        return $tokens;
    }

    private function skipWhitespaceAndComments(): void
    {
        while ($this->pos < strlen($this->source)) {
            $char = $this->source[$this->pos];

            if ($char === ' ' || $char === "\t" || $char === "\r") {
                $this->advance();
                continue;
            }

            if ($char === '#') {
                while ($this->pos < strlen($this->source) && $this->source[$this->pos] !== "\n") {
                    $this->advance();
                }
                continue;
            }

            if ($char === '/' && $this->pos + 1 < strlen($this->source) && $this->source[$this->pos + 1] === '/') {
                while ($this->pos < strlen($this->source) && $this->source[$this->pos] !== "\n") {
                    $this->advance();
                }
                continue;
            }

            break;
        }
    }

    private function readString(string $quote): Token
    {
        $startLine   = $this->line;
        $startColumn = $this->column;
        $this->advance();
        $value = '';

        while ($this->pos < strlen($this->source)) {
            $char = $this->source[$this->pos];

            if ($char === $quote) {
                $this->advance();
                return new Token(Token::STRING, $value, $startLine, $startColumn);
            }

            if ($char === '\\' && $this->pos + 1 < strlen($this->source)) {
                $this->advance();
                $escaped = $this->source[$this->pos];
                $value  .= match($escaped) {
                    'n'  => "\n",
                    't'  => "\t",
                    '"'  => '"',
                    "'"  => "'",
                    '\\' => '\\',
                    default => '\\' . $escaped,
                };
                $this->advance();
                continue;
            }

            $value .= $char;
            $this->advance();
        }

        throw new LexerException("Unterminated string literal at line {$startLine}");
    }

    private function readNumber(): Token
    {
        $startLine   = $this->line;
        $startColumn = $this->column;
        $value       = '';

        while ($this->pos < strlen($this->source) && (is_numeric($this->source[$this->pos]) || $this->source[$this->pos] === '.')) {
            $value .= $this->source[$this->pos];
            $this->advance();
        }

        return new Token(Token::NUMBER, $value, $startLine, $startColumn);
    }

    private function readWord(): Token
    {
        $startLine   = $this->line;
        $startColumn = $this->column;
        $value       = '';

        while ($this->pos < strlen($this->source) && (ctype_alnum($this->source[$this->pos]) || $this->source[$this->pos] === '_')) {
            $value .= $this->source[$this->pos];
            $this->advance();
        }

        $upper = strtoupper($value);
        $type  = self::KEYWORDS[$upper] ?? Token::IDENTIFIER;
        return new Token($type, $value, $startLine, $startColumn);
    }

    private function advance(): void
    {
        $this->pos++;
        $this->column++;
    }
}

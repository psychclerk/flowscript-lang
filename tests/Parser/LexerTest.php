<?php

declare(strict_types=1);

namespace FlowScript\Tests\Parser;

use FlowScript\Parser\Lexer;
use FlowScript\Parser\Token;
use PHPUnit\Framework\TestCase;

class LexerTest extends TestCase
{
    private function tokenize(string $source): array
    {
        $lexer = new Lexer($source);
        return $lexer->tokenize();
    }

    private function getTypes(array $tokens): array
    {
        return array_map(fn($t) => $t->type, $tokens);
    }

    public function testTokenizesPageKeyword(): void
    {
        $tokens = $this->tokenize('PAGE home');
        $types  = $this->getTypes($tokens);
        $this->assertContains(Token::PAGE, $types);
        $this->assertContains(Token::IDENTIFIER, $types);
    }

    public function testTokenizesStringLiteral(): void
    {
        $tokens = $this->tokenize('"Hello World"');
        $this->assertSame(Token::STRING, $tokens[0]->type);
        $this->assertSame('Hello World', $tokens[0]->value);
    }

    public function testTokenizesSingleQuoteString(): void
    {
        $tokens = $this->tokenize("'Hello World'");
        $this->assertSame(Token::STRING, $tokens[0]->type);
        $this->assertSame('Hello World', $tokens[0]->value);
    }

    public function testTokenizesEscapedString(): void
    {
        $tokens = $this->tokenize('"Hello \\"World\\""');
        $this->assertSame(Token::STRING, $tokens[0]->type);
        $this->assertSame('Hello "World"', $tokens[0]->value);
    }

    public function testTokenizesNumber(): void
    {
        $tokens = $this->tokenize('42');
        $this->assertSame(Token::NUMBER, $tokens[0]->type);
        $this->assertSame('42', $tokens[0]->value);
    }

    public function testTokenizesDecimalNumber(): void
    {
        $tokens = $this->tokenize('3.14');
        $this->assertSame(Token::NUMBER, $tokens[0]->type);
        $this->assertSame('3.14', $tokens[0]->value);
    }

    public function testSkipsHashComments(): void
    {
        $tokens = $this->tokenize("# this is a comment\nPAGE home");
        $types  = $this->getTypes($tokens);
        $this->assertNotContains(Token::IDENTIFIER, array_slice($types, 0, 2));
        $this->assertContains(Token::PAGE, $types);
    }

    public function testSkipsDoubleSlashComments(): void
    {
        $tokens = $this->tokenize("// this is a comment\nPAGE home");
        $types  = $this->getTypes($tokens);
        $this->assertContains(Token::PAGE, $types);
    }

    public function testTokenizesAllKeywords(): void
    {
        $keywords = [
            'PAGE' => Token::PAGE,
            'ENTITY' => Token::ENTITY,
            'FORM' => Token::FORM,
            'INPUT' => Token::INPUT,
            'SUBMIT' => Token::SUBMIT,
            'END' => Token::END,
            'SAVE' => Token::SAVE,
            'SHOW' => Token::SHOW,
            'LIST' => Token::LIST_KW,
            'LIMIT' => Token::LIMIT,
        ];

        foreach ($keywords as $word => $expectedType) {
            $tokens = $this->tokenize($word);
            $this->assertSame($expectedType, $tokens[0]->type, "Expected keyword {$word} to have type {$expectedType}");
        }
    }

    public function testTokenizesVarcharType(): void
    {
        $tokens = $this->tokenize('VARCHAR(255)');
        $types  = $this->getTypes($tokens);
        $this->assertContains(Token::VARCHAR, $types);
        $this->assertContains(Token::LPAREN, $types);
        $this->assertContains(Token::NUMBER, $types);
        $this->assertContains(Token::RPAREN, $types);
    }

    public function testTokenizesParentheses(): void
    {
        $tokens = $this->tokenize('DECIMAL(10,2)');
        $types  = $this->getTypes($tokens);
        $this->assertContains(Token::DECIMAL, $types);
        $this->assertContains(Token::LPAREN, $types);
        $this->assertContains(Token::COMMA, $types);
        $this->assertContains(Token::RPAREN, $types);
    }

    public function testTracksLineNumbers(): void
    {
        $tokens = $this->tokenize("PAGE home\nEND");
        $pageToken = array_values(array_filter($tokens, fn($t) => $t->type === Token::PAGE))[0];
        $endToken  = array_values(array_filter($tokens, fn($t) => $t->type === Token::END))[0];

        $this->assertSame(1, $pageToken->line);
        $this->assertSame(2, $endToken->line);
    }

    public function testAlwaysEndsWithEof(): void
    {
        $tokens = $this->tokenize('PAGE home');
        $last   = $tokens[count($tokens) - 1];
        $this->assertSame(Token::EOF, $last->type);
    }

    public function testTokenizesEmailType(): void
    {
        $tokens = $this->tokenize('EMAIL');
        $this->assertSame(Token::EMAIL_TYPE, $tokens[0]->type);
    }

    public function testTokenizesCaseInsensitiveKeywords(): void
    {
        $tokens = $this->tokenize('page');
        $this->assertSame(Token::PAGE, $tokens[0]->type);
    }
}

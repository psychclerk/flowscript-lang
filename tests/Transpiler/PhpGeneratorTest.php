<?php

declare(strict_types=1);

namespace FlowScript\Tests\Transpiler;

use FlowScript\Parser\Parser;
use FlowScript\Transpiler\PhpGenerator;
use PHPUnit\Framework\TestCase;

class PhpGeneratorTest extends TestCase
{
    private Parser       $parser;
    private PhpGenerator $generator;

    protected function setUp(): void
    {
        $this->parser    = new Parser();
        $this->generator = new PhpGenerator();
    }

    private function generate(string $source): array
    {
        $ast = $this->parser->parse($source);
        return $this->generator->generate($ast);
    }

    public function testGeneratesNoFilesForEmptyProgram(): void
    {
        $pages = $this->generate('');
        $this->assertEmpty($pages);
    }

    public function testGeneratesPhpFileForEachPage(): void
    {
        $source = "PAGE home\nEND\n\nPAGE about\nEND";
        $pages  = $this->generate($source);
        $this->assertArrayHasKey('home.php', $pages);
        $this->assertArrayHasKey('about.php', $pages);
    }

    public function testGeneratedPhpHasCorrectOpening(): void
    {
        $pages = $this->generate("PAGE home\nEND");
        $this->assertStringStartsWith('<?php', $pages['home.php']);
    }

    public function testGeneratedPageContainsDeclareStrictTypes(): void
    {
        $pages = $this->generate("PAGE home\nEND");
        $this->assertStringContainsString('declare(strict_types=1)', $pages['home.php']);
    }

    public function testGeneratedPageHasHtmlStructure(): void
    {
        $pages = $this->generate("PAGE home\nEND");
        $html  = $pages['home.php'];
        $this->assertStringContainsString('<!DOCTYPE html>', $html);
        $this->assertStringContainsString('<html', $html);
        $this->assertStringContainsString('</html>', $html);
    }

    public function testGeneratedPageUsesTitle(): void
    {
        $pages = $this->generate("PAGE home\n  TITLE \"My App\"\nEND");
        $this->assertStringContainsString('My App', $pages['home.php']);
    }

    public function testGeneratedPageHasTailwindCss(): void
    {
        $pages = $this->generate("PAGE home\nEND");
        $this->assertStringContainsString('tailwindcss', $pages['home.php']);
    }

    public function testGeneratedFormHasCsrfToken(): void
    {
        $source = "PAGE home\n  FORM contact\n    INPUT name TYPE text\n    SUBMIT \"Send\"\n  END\nEND";
        $pages  = $this->generate($source);
        $this->assertStringContainsString('CsrfToken', $pages['home.php']);
    }

    public function testGeneratedFormHasHiddenFormField(): void
    {
        $source = "PAGE home\n  FORM contact\n    INPUT name TYPE text\n    SUBMIT \"Send\"\n  END\nEND";
        $pages  = $this->generate($source);
        $this->assertStringContainsString('_form', $pages['home.php']);
    }

    public function testGeneratedFormInputHasCorrectType(): void
    {
        $source = "PAGE home\n  FORM contact\n    INPUT email TYPE email REQUIRED\n    SUBMIT \"Send\"\n  END\nEND";
        $pages  = $this->generate($source);
        $this->assertStringContainsString('type="email"', $pages['home.php']);
    }

    public function testGeneratedFormHasTextareaForTextareaInput(): void
    {
        $source = "PAGE home\n  FORM contact\n    TEXTAREA message REQUIRED\n    SUBMIT \"Send\"\n  END\nEND";
        $pages  = $this->generate($source);
        $this->assertStringContainsString('<textarea', $pages['home.php']);
    }

    public function testGeneratedSubmitHandlerChecksCsrf(): void
    {
        $source = "PAGE home\n  FORM contact\n    INPUT name TYPE text\n    SUBMIT \"Send\"\n  END\n  ON SUBMIT contact\n    SAVE TO contacts\n  END\nEND";
        $pages  = $this->generate($source);
        $this->assertStringContainsString('CsrfToken::validate', $pages['home.php']);
    }

    public function testGeneratedSaveStatementUsesInsert(): void
    {
        $source = "PAGE home\n  FORM contact\n    INPUT name TYPE text\n    SUBMIT \"Send\"\n  END\n  ON SUBMIT contact\n    SAVE TO contacts\n  END\nEND";
        $pages  = $this->generate($source);
        $this->assertStringContainsString('->insert(', $pages['home.php']);
    }

    public function testGeneratedListHasTableStructure(): void
    {
        $source = "PAGE list\n  LIST contacts\n    SHOW name, email\n    LIMIT 20\n  END\nEND";
        $pages  = $this->generate($source);
        $this->assertStringContainsString('<table', $pages['list.php']);
        $this->assertStringContainsString('<thead', $pages['list.php']);
        $this->assertStringContainsString('<tbody', $pages['list.php']);
    }

    public function testGeneratedListHasCorrectColumnHeaders(): void
    {
        $source = "PAGE list\n  LIST contacts\n    SHOW name, email\n    LIMIT 20\n  END\nEND";
        $pages  = $this->generate($source);
        $this->assertStringContainsString('Name', $pages['list.php']);
        $this->assertStringContainsString('Email', $pages['list.php']);
    }

    public function testGeneratedOutputEscapesValues(): void
    {
        $source = "PAGE list\n  LIST contacts\n    SHOW name\n  END\nEND";
        $pages  = $this->generate($source);
        $this->assertStringContainsString('htmlspecialchars', $pages['list.php']);
    }

    public function testGeneratedRedirectUsesHeader(): void
    {
        $source = "PAGE home\n  FORM post\n    INPUT title TYPE text\n    SUBMIT \"Save\"\n  END\n  ON SUBMIT post\n    SAVE TO posts\n    REDIRECT list_posts\n  END\nEND";
        $pages  = $this->generate($source);
        $this->assertStringContainsString("header('Location:", $pages['home.php']);
    }

    public function testGeneratedFormUsesPostMethod(): void
    {
        $source = "PAGE home\n  FORM contact\n    INPUT name TYPE text\n    SUBMIT \"Send\"\n  END\nEND";
        $pages  = $this->generate($source);
        $this->assertStringContainsString('method="POST"', $pages['home.php']);
    }

    public function testRequiredInputHasRequiredAttribute(): void
    {
        $source = "PAGE home\n  FORM contact\n    INPUT name TYPE text REQUIRED\n    SUBMIT \"Send\"\n  END\nEND";
        $pages  = $this->generate($source);
        $this->assertStringContainsString('required', $pages['home.php']);
    }

    public function testValidatesRequiredFieldsServerSide(): void
    {
        $source = "PAGE home\n  FORM contact\n    INPUT name TYPE text REQUIRED\n    SUBMIT \"Send\"\n  END\n  ON SUBMIT contact\n    SAVE TO contacts\n  END\nEND";
        $pages  = $this->generate($source);
        $this->assertStringContainsString('empty(trim(', $pages['home.php']);
    }

    public function testValidatesEmailFormat(): void
    {
        $source = "PAGE home\n  FORM contact\n    INPUT email TYPE email REQUIRED\n    SUBMIT \"Send\"\n  END\n  ON SUBMIT contact\n    SAVE TO contacts\n  END\nEND";
        $pages  = $this->generate($source);
        $this->assertStringContainsString('FILTER_VALIDATE_EMAIL', $pages['home.php']);
    }
}

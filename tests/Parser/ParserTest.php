<?php

declare(strict_types=1);

namespace FlowScript\Tests\Parser;

use FlowScript\Parser\Parser;
use FlowScript\Parser\AST\{
    EntityNode,
    FormNode,
    ListNode,
    OnSubmitNode,
    PageNode,
    ProgramNode,
    SaveStatementNode,
    ShowStatementNode
};
use FlowScript\Exceptions\ParseException;
use PHPUnit\Framework\TestCase;

class ParserTest extends TestCase
{
    private Parser $parser;

    protected function setUp(): void
    {
        $this->parser = new Parser();
    }

    public function testParsesEmptyProgram(): void
    {
        $ast = $this->parser->parse('');
        $this->assertInstanceOf(ProgramNode::class, $ast);
        $this->assertEmpty($ast->children);
    }

    public function testParsesSimplePage(): void
    {
        $source = "PAGE home\nEND";
        $ast    = $this->parser->parse($source);

        $this->assertCount(1, $ast->getPages());
        $page = $ast->getPages()[0];
        $this->assertInstanceOf(PageNode::class, $page);
        $this->assertSame('home', $page->name);
    }

    public function testParsesPageWithTitle(): void
    {
        $source = "PAGE home\n  TITLE \"My App\"\nEND";
        $ast    = $this->parser->parse($source);

        $page = $ast->getPages()[0];
        $this->assertSame('My App', $page->title);
    }

    public function testParsesMultiplePages(): void
    {
        $source = "PAGE home\nEND\n\nPAGE about\nEND";
        $ast    = $this->parser->parse($source);

        $this->assertCount(2, $ast->getPages());
        $this->assertSame('home', $ast->getPages()[0]->name);
        $this->assertSame('about', $ast->getPages()[1]->name);
    }

    public function testParsesEntityDefinition(): void
    {
        $source = "ENTITY contacts\n  name VARCHAR(100)\n  email EMAIL\nEND";
        $ast    = $this->parser->parse($source);

        $entities = $ast->getEntities();
        $this->assertCount(1, $entities);
        $this->assertSame('contacts', $entities[0]->name);
        $this->assertCount(2, $entities[0]->fields);
    }

    public function testParsesEntityFieldTypes(): void
    {
        $source = "ENTITY items\n  name VARCHAR(200)\n  description TEXT\n  price DECIMAL(10,2)\n  count INT\n  active BOOLEAN\nEND";
        $ast    = $this->parser->parse($source);

        $fields = $ast->getEntities()[0]->fields;
        $types  = array_map(fn($f) => $f->type, $fields);

        $this->assertContains('VARCHAR', $types);
        $this->assertContains('TEXT', $types);
        $this->assertContains('DECIMAL', $types);
        $this->assertContains('INT', $types);
        $this->assertContains('BOOLEAN', $types);
    }

    public function testParsesVarcharLength(): void
    {
        $source = "ENTITY items\n  name VARCHAR(100)\nEND";
        $ast    = $this->parser->parse($source);

        $field = $ast->getEntities()[0]->fields[0];
        $this->assertSame(100, $field->length);
    }

    public function testParsesDecimalPrecision(): void
    {
        $source = "ENTITY items\n  price DECIMAL(10,2)\nEND";
        $ast    = $this->parser->parse($source);

        $field = $ast->getEntities()[0]->fields[0];
        $this->assertSame(10, $field->precision);
        $this->assertSame(2, $field->scale);
    }

    public function testParsesFormInsidePage(): void
    {
        $source = "PAGE home\n  FORM contact\n    INPUT name TYPE text REQUIRED\n    SUBMIT \"Send\"\n  END\nEND";
        $ast    = $this->parser->parse($source);

        $page  = $ast->getPages()[0];
        $forms = $page->getForms();
        $this->assertCount(1, $forms);
        $this->assertSame('contact', $forms[0]->name);
    }

    public function testParsesFormInputs(): void
    {
        $source = "PAGE home\n  FORM contact\n    INPUT name TYPE text REQUIRED\n    INPUT email TYPE email\n    TEXTAREA message REQUIRED\n  END\nEND";
        $ast    = $this->parser->parse($source);

        $form   = $ast->getPages()[0]->getForms()[0];
        $inputs = $form->inputs;
        $this->assertCount(3, $inputs);

        $this->assertSame('name', $inputs[0]->name);
        $this->assertSame('text', $inputs[0]->inputType);
        $this->assertTrue($inputs[0]->required);

        $this->assertSame('email', $inputs[1]->name);
        $this->assertSame('email', $inputs[1]->inputType);
        $this->assertFalse($inputs[1]->required);

        $this->assertTrue($inputs[2]->isTextarea);
        $this->assertTrue($inputs[2]->required);
    }

    public function testParsesOnSubmitHandler(): void
    {
        $source = "PAGE home\n  ON SUBMIT contact\n    SAVE TO contacts\n    SHOW \"Thank you!\"\n  END\nEND";
        $ast    = $this->parser->parse($source);

        $handlers = $ast->getPages()[0]->getSubmitHandlers();
        $this->assertCount(1, $handlers);
        $this->assertSame('contact', $handlers[0]->formName);
        $this->assertCount(2, $handlers[0]->statements);
    }

    public function testParsesSaveStatement(): void
    {
        $source = "PAGE home\n  ON SUBMIT form\n    SAVE TO contacts\n  END\nEND";
        $ast    = $this->parser->parse($source);

        $stmt = $ast->getPages()[0]->getSubmitHandlers()[0]->statements[0];
        $this->assertInstanceOf(SaveStatementNode::class, $stmt);
        $this->assertSame('contacts', $stmt->entity);
    }

    public function testParsesShowStatement(): void
    {
        $source = "PAGE home\n  ON SUBMIT form\n    SHOW \"Done!\"\n  END\nEND";
        $ast    = $this->parser->parse($source);

        $stmt = $ast->getPages()[0]->getSubmitHandlers()[0]->statements[0];
        $this->assertInstanceOf(ShowStatementNode::class, $stmt);
        $this->assertSame('Done!', $stmt->message);
    }

    public function testParsesListBlock(): void
    {
        $source = "PAGE list\n  LIST contacts\n    SHOW name, email\n    ORDER BY created_at DESC\n    LIMIT 20\n  END\nEND";
        $ast    = $this->parser->parse($source);

        $lists = $ast->getPages()[0]->getLists();
        $this->assertCount(1, $lists);

        $list = $lists[0];
        $this->assertSame('contacts', $list->entity);
        $this->assertSame(['name', 'email'], $list->columns);
        $this->assertSame('created_at', $list->orderBy);
        $this->assertSame('DESC', $list->orderDir);
        $this->assertSame(20, $list->limit);
    }

    public function testParsesEntityRequiredField(): void
    {
        $source = "ENTITY users\n  email EMAIL REQUIRED\nEND";
        $ast    = $this->parser->parse($source);

        $field = $ast->getEntities()[0]->fields[0];
        $this->assertFalse($field->nullable);
    }

    public function testParsesEntityDefaultNow(): void
    {
        $source = "ENTITY events\n  created_at TIMESTAMP DEFAULT NOW\nEND";
        $ast    = $this->parser->parse($source);

        $field = $ast->getEntities()[0]->fields[0];
        $this->assertSame('NOW()', $field->defaultValue);
    }

    public function testParsesComments(): void
    {
        $source = "# This is a comment\nPAGE home\n// Another comment\nEND";
        $ast    = $this->parser->parse($source);
        $this->assertCount(1, $ast->getPages());
    }

    public function testParsesComplexDocument(): void
    {
        $source = <<<FS
PAGE home
  TITLE "Contact App"
  FORM contact
    INPUT name TYPE text REQUIRED
    INPUT email TYPE email REQUIRED
    TEXTAREA message REQUIRED
    SUBMIT "Send Message"
  END
  ON SUBMIT contact
    SAVE TO contacts
    SHOW "Thank you!"
  END
END

ENTITY contacts
  name VARCHAR(100) REQUIRED
  email EMAIL REQUIRED
  message TEXT
END
FS;

        $ast = $this->parser->parse($source);

        $this->assertCount(1, $ast->getPages());
        $this->assertCount(1, $ast->getEntities());

        $page = $ast->getPages()[0];
        $this->assertSame('home', $page->name);
        $this->assertSame('Contact App', $page->title);
        $this->assertCount(1, $page->getForms());
        $this->assertCount(1, $page->getSubmitHandlers());
    }
}

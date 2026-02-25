<?php

declare(strict_types=1);

namespace FlowScript\Tests\Schema;

use FlowScript\Parser\Parser;
use FlowScript\Schema\MySqlGenerator;
use FlowScript\Schema\SchemaExtractor;
use PHPUnit\Framework\TestCase;

class SchemaExtractorTest extends TestCase
{
    private Parser          $parser;
    private SchemaExtractor $extractor;
    private MySqlGenerator  $generator;

    protected function setUp(): void
    {
        $this->parser    = new Parser();
        $this->extractor = new SchemaExtractor();
        $this->generator = new MySqlGenerator();
    }

    private function generateSchema(string $source): string
    {
        $ast      = $this->parser->parse($source);
        $entities = $this->extractor->extract($ast);
        return $this->generator->generate($entities);
    }

    public function testExtractsNoEntities(): void
    {
        $source   = "PAGE home\nEND";
        $ast      = $this->parser->parse($source);
        $entities = $this->extractor->extract($ast);
        $this->assertEmpty($entities);
    }

    public function testExtractsSingleEntity(): void
    {
        $source   = "ENTITY contacts\n  name VARCHAR(100)\nEND";
        $ast      = $this->parser->parse($source);
        $entities = $this->extractor->extract($ast);
        $this->assertCount(1, $entities);
        $this->assertSame('contacts', $entities[0]->name);
    }

    public function testExtractsMultipleEntities(): void
    {
        $source   = "ENTITY users\n  name VARCHAR(100)\nEND\n\nENTITY posts\n  title VARCHAR(200)\nEND";
        $ast      = $this->parser->parse($source);
        $entities = $this->extractor->extract($ast);
        $this->assertCount(2, $entities);
    }

    public function testGeneratesCreateTable(): void
    {
        $schema = $this->generateSchema("ENTITY contacts\n  name VARCHAR(100)\nEND");
        $this->assertStringContainsString('CREATE TABLE', $schema);
        $this->assertStringContainsString('contacts', $schema);
    }

    public function testGeneratesPrimaryKey(): void
    {
        $schema = $this->generateSchema("ENTITY contacts\n  name VARCHAR(100)\nEND");
        $this->assertStringContainsString('PRIMARY KEY', $schema);
        $this->assertStringContainsString('AUTO_INCREMENT', $schema);
    }

    public function testGeneratesTimestampColumns(): void
    {
        $schema = $this->generateSchema("ENTITY contacts\n  name VARCHAR(100)\nEND");
        $this->assertStringContainsString('created_at', $schema);
        $this->assertStringContainsString('updated_at', $schema);
    }

    public function testGeneratesVarcharColumn(): void
    {
        $schema = $this->generateSchema("ENTITY contacts\n  name VARCHAR(100)\nEND");
        $this->assertStringContainsString('VARCHAR(100)', $schema);
    }

    public function testGeneratesTextColumn(): void
    {
        $schema = $this->generateSchema("ENTITY posts\n  body TEXT\nEND");
        $this->assertStringContainsString('TEXT', $schema);
    }

    public function testGeneratesEmailAsVarchar(): void
    {
        $schema = $this->generateSchema("ENTITY users\n  email EMAIL\nEND");
        $this->assertStringContainsString('VARCHAR(255)', $schema);
    }

    public function testGeneratesIntColumn(): void
    {
        $schema = $this->generateSchema("ENTITY products\n  stock INT\nEND");
        $this->assertStringContainsString('INT', $schema);
    }

    public function testGeneratesDecimalColumn(): void
    {
        $schema = $this->generateSchema("ENTITY products\n  price DECIMAL(10,2)\nEND");
        $this->assertStringContainsString('DECIMAL(10,2)', $schema);
    }

    public function testGeneratesBooleanAsTinyint(): void
    {
        $schema = $this->generateSchema("ENTITY items\n  active BOOLEAN\nEND");
        $this->assertStringContainsString('TINYINT(1)', $schema);
    }

    public function testNotNullForRequiredField(): void
    {
        $schema = $this->generateSchema("ENTITY users\n  email EMAIL REQUIRED\nEND");
        $this->assertStringContainsString('NOT NULL', $schema);
    }

    public function testNullableByDefault(): void
    {
        $schema = $this->generateSchema("ENTITY users\n  bio TEXT\nEND");
        $this->assertStringContainsString('NULL', $schema);
    }

    public function testDefaultNowGeneratesCurrentTimestamp(): void
    {
        $schema = $this->generateSchema("ENTITY events\n  happened_at TIMESTAMP DEFAULT NOW\nEND");
        $this->assertStringContainsString('CURRENT_TIMESTAMP', $schema);
    }

    public function testGeneratesDropTable(): void
    {
        $schema = $this->generateSchema("ENTITY contacts\n  name VARCHAR(100)\nEND");
        $this->assertStringContainsString('DROP TABLE IF EXISTS', $schema);
    }

    public function testGeneratesEngineUtf8mb4(): void
    {
        $schema = $this->generateSchema("ENTITY contacts\n  name VARCHAR(100)\nEND");
        $this->assertStringContainsString('ENGINE=InnoDB', $schema);
        $this->assertStringContainsString('utf8mb4', $schema);
    }

    public function testSchemaHeaderComment(): void
    {
        $schema = $this->generateSchema("ENTITY contacts\n  name VARCHAR(100)\nEND");
        $this->assertStringContainsString('FlowScript Auto-Generated MySQL Schema', $schema);
    }
}

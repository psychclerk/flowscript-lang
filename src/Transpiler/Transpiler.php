<?php

declare(strict_types=1);

namespace FlowScript\Transpiler;

use FlowScript\Parser\Parser;
use FlowScript\Parser\AST\ProgramNode;
use FlowScript\Schema\SchemaExtractor;
use FlowScript\Schema\MySqlGenerator;

class Transpiler
{
    private Parser          $parser;
    private PhpGenerator    $phpGenerator;
    private SchemaExtractor $schemaExtractor;
    private MySqlGenerator  $mysqlGenerator;

    public function __construct()
    {
        $this->parser          = new Parser();
        $this->phpGenerator    = new PhpGenerator();
        $this->schemaExtractor = new SchemaExtractor();
        $this->mysqlGenerator  = new MySqlGenerator();
    }

    public function transpile(string $source): TranspileResult
    {
        $ast     = $this->parser->parse($source);
        $pages   = $this->phpGenerator->generate($ast);
        $schema  = $this->generateSchema($ast);
        $bootstrap = $this->generateBootstrap();

        return new TranspileResult(
            pages: $pages,
            schema: $schema,
            bootstrap: $bootstrap,
            ast: $ast,
        );
    }

    private function generateSchema(ProgramNode $ast): string
    {
        $entities = $this->schemaExtractor->extract($ast);
        return $this->mysqlGenerator->generate($entities);
    }

    private function generateBootstrap(): string
    {
        return <<<'PHP'
<?php
declare(strict_types=1);

require_once __DIR__ . '/vendor/autoload.php';

PHP;
    }
}

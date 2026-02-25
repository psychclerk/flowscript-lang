<?php

declare(strict_types=1);

namespace FlowScript\Transpiler;

use FlowScript\Parser\AST\ProgramNode;

class TranspileResult
{
    /**
     * @param array<string, string> $pages
     */
    public function __construct(
        public readonly array       $pages,
        public readonly string      $schema,
        public readonly string      $bootstrap,
        public readonly ProgramNode $ast,
    ) {
    }

    public function toArray(): array
    {
        return [
            'pages'     => $this->pages,
            'schema'    => $this->schema,
            'bootstrap' => $this->bootstrap,
        ];
    }
}

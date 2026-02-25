<?php

declare(strict_types=1);

namespace FlowScript\Parser\AST;

class OnSubmitNode extends Node
{
    public string $formName = '';

    /** @var Node[] */
    public array $statements = [];

    public function accept(Visitor $visitor): mixed
    {
        return $visitor->visitOnSubmit($this);
    }

    public function addStatement(Node $node): void
    {
        $this->statements[] = $node;
    }
}

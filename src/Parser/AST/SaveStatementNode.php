<?php

declare(strict_types=1);

namespace FlowScript\Parser\AST;

class SaveStatementNode extends Node
{
    public string $entity = '';

    public function accept(Visitor $visitor): mixed
    {
        return $visitor->visitSaveStatement($this);
    }
}

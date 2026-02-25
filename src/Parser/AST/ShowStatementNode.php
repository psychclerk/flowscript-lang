<?php

declare(strict_types=1);

namespace FlowScript\Parser\AST;

class ShowStatementNode extends Node
{
    public string $message = '';

    /** @var string[] */
    public array $fields = [];

    public bool $isFieldList = false;

    public function accept(Visitor $visitor): mixed
    {
        return $visitor->visitShowStatement($this);
    }
}

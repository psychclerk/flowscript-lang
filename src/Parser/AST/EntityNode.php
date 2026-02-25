<?php

declare(strict_types=1);

namespace FlowScript\Parser\AST;

class EntityNode extends Node
{
    public string $name = '';

    /** @var EntityFieldNode[] */
    public array $fields = [];

    public function accept(Visitor $visitor): mixed
    {
        return $visitor->visitEntity($this);
    }

    public function addField(EntityFieldNode $field): void
    {
        $this->fields[] = $field;
    }
}

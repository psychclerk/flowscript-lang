<?php

declare(strict_types=1);

namespace FlowScript\Parser\AST;

class ProgramNode extends Node
{
    /** @var Node[] */
    public array $children = [];

    public function accept(Visitor $visitor): mixed
    {
        return $visitor->visitProgram($this);
    }

    public function addChild(Node $node): void
    {
        $this->children[] = $node;
    }

    /** @return PageNode[] */
    public function getPages(): array
    {
        return array_values(array_filter($this->children, fn($n) => $n instanceof PageNode));
    }

    /** @return EntityNode[] */
    public function getEntities(): array
    {
        return array_values(array_filter($this->children, fn($n) => $n instanceof EntityNode));
    }
}

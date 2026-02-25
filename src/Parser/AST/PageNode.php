<?php

declare(strict_types=1);

namespace FlowScript\Parser\AST;

class PageNode extends Node
{
    public string  $name  = '';
    public ?string $title = null;

    /** @var Node[] */
    public array $body = [];

    public function accept(Visitor $visitor): mixed
    {
        return $visitor->visitPage($this);
    }

    public function addBodyNode(Node $node): void
    {
        $this->body[] = $node;
    }

    /** @return FormNode[] */
    public function getForms(): array
    {
        return array_values(array_filter($this->body, fn($n) => $n instanceof FormNode));
    }

    /** @return ListNode[] */
    public function getLists(): array
    {
        return array_values(array_filter($this->body, fn($n) => $n instanceof ListNode));
    }

    /** @return OnSubmitNode[] */
    public function getSubmitHandlers(): array
    {
        return array_values(array_filter($this->body, fn($n) => $n instanceof OnSubmitNode));
    }
}

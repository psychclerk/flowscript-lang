<?php

declare(strict_types=1);

namespace FlowScript\Parser\AST;

class FormNode extends Node
{
    public string  $name        = '';
    public string  $submitLabel = 'Submit';
    public ?string $action      = null;
    public string  $method      = 'POST';

    /** @var InputNode[] */
    public array $inputs = [];

    public function accept(Visitor $visitor): mixed
    {
        return $visitor->visitForm($this);
    }

    public function addInput(InputNode $input): void
    {
        $this->inputs[] = $input;
    }
}

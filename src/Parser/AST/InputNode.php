<?php

declare(strict_types=1);

namespace FlowScript\Parser\AST;

class InputNode extends Node
{
    public string  $name         = '';
    public string  $inputType    = 'text';
    public bool    $required     = false;
    public ?string $label        = null;
    public ?string $placeholder  = null;
    public ?string $defaultValue = null;
    public bool    $isTextarea   = false;

    public function accept(Visitor $visitor): mixed
    {
        return $visitor->visitInput($this);
    }

    public function getLabel(): string
    {
        if ($this->label !== null) {
            return $this->label;
        }
        return ucwords(str_replace('_', ' ', $this->name));
    }
}

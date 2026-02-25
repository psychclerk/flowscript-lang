<?php

declare(strict_types=1);

namespace FlowScript\Parser\AST;

class ButtonNode extends Node
{
    public string  $label  = '';
    public ?string $target = null;

    public function accept(Visitor $visitor): mixed
    {
        return $visitor->visitButton($this);
    }
}

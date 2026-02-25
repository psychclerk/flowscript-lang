<?php

declare(strict_types=1);

namespace FlowScript\Parser\AST;

class LinkNode extends Node
{
    public string $label  = '';
    public string $target = '';

    public function accept(Visitor $visitor): mixed
    {
        return $visitor->visitLink($this);
    }
}

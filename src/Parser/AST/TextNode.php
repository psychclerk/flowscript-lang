<?php

declare(strict_types=1);

namespace FlowScript\Parser\AST;

class TextNode extends Node
{
    public string $content = '';

    public function accept(Visitor $visitor): mixed
    {
        return $visitor->visitText($this);
    }
}

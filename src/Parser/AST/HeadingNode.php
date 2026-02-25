<?php

declare(strict_types=1);

namespace FlowScript\Parser\AST;

class HeadingNode extends Node
{
    public string $text  = '';
    public int    $level = 2;

    public function accept(Visitor $visitor): mixed
    {
        return $visitor->visitHeading($this);
    }
}

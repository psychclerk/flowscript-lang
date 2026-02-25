<?php

declare(strict_types=1);

namespace FlowScript\Parser\AST;

abstract class Node
{
    public function __construct(public readonly int $line = 0)
    {
    }

    abstract public function accept(Visitor $visitor): mixed;
}

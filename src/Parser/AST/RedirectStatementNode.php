<?php

declare(strict_types=1);

namespace FlowScript\Parser\AST;

class RedirectStatementNode extends Node
{
    public string $target = '';

    public function accept(Visitor $visitor): mixed
    {
        return $visitor->visitRedirectStatement($this);
    }
}

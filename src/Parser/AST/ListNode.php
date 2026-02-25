<?php

declare(strict_types=1);

namespace FlowScript\Parser\AST;

class ListNode extends Node
{
    public string  $entity  = '';
    public ?int    $limit   = null;
    public ?string $orderBy = null;
    public string  $orderDir = 'ASC';

    /** @var string[] */
    public array $columns = [];

    public function accept(Visitor $visitor): mixed
    {
        return $visitor->visitList($this);
    }
}

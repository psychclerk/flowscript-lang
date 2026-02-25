<?php

declare(strict_types=1);

namespace FlowScript\Parser\AST;

class EntityFieldNode extends Node
{
    public string  $name         = '';
    public string  $type         = '';
    public ?int    $length       = null;
    public ?int    $precision    = null;
    public ?int    $scale        = null;
    public bool    $nullable     = true;
    public ?string $defaultValue = null;

    public function accept(Visitor $visitor): mixed
    {
        return $visitor->visitEntityField($this);
    }

    public function getMysqlType(): string
    {
        return match(strtoupper($this->type)) {
            'VARCHAR'   => "VARCHAR({$this->length})",
            'INT'       => 'INT',
            'TEXT'      => 'TEXT',
            'DECIMAL'   => "DECIMAL({$this->precision},{$this->scale})",
            'BOOLEAN'   => 'TINYINT(1)',
            'DATE'      => 'DATE',
            'DATETIME'  => 'DATETIME',
            'TIMESTAMP' => 'TIMESTAMP',
            'EMAIL'     => 'VARCHAR(255)',
            default     => 'VARCHAR(255)',
        };
    }
}

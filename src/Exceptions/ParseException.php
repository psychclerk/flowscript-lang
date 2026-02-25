<?php

declare(strict_types=1);

namespace FlowScript\Exceptions;

use RuntimeException;

class ParseException extends RuntimeException
{
    public function __construct(string $message, public readonly int $sourceLine = 0, int $code = 0, ?\Throwable $previous = null)
    {
        parent::__construct($message, $code, $previous);
    }
}

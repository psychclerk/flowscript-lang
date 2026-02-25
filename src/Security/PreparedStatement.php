<?php

declare(strict_types=1);

namespace FlowScript\Security;

use PDO;
use PDOStatement;
use RuntimeException;

class PreparedStatement
{
    private PDO $pdo;

    public function __construct(PDO $pdo)
    {
        $this->pdo = $pdo;
    }

    /** @param array<string, mixed> $params */
    public function insert(string $table, array $params): int|string
    {
        $table   = Sanitizer::identifier($table);
        $columns = array_keys($params);

        foreach ($columns as $col) {
            if (!preg_match('/^[a-zA-Z_][a-zA-Z0-9_]*$/', $col)) {
                throw new RuntimeException("Invalid column name: {$col}");
            }
        }

        $cols        = implode(', ', array_map(fn($c) => "`{$c}`", $columns));
        $placeholders = implode(', ', array_map(fn($c) => ":{$c}", $columns));
        $sql          = "INSERT INTO `{$table}` ({$cols}) VALUES ({$placeholders})";

        $stmt = $this->pdo->prepare($sql);
        $stmt->execute($params);

        return $this->pdo->lastInsertId();
    }

    /**
     * @param array<string, mixed> $conditions
     * @return array<int, array<string, mixed>>
     */
    public function select(
        string $table,
        array $conditions = [],
        array $columns = [],
        ?string $orderBy = null,
        string $orderDir = 'ASC',
        ?int $limit = null
    ): array {
        $table  = Sanitizer::identifier($table);
        $select = empty($columns) ? '*' : implode(', ', array_map(fn($c) => '`' . Sanitizer::identifier($c) . '`', $columns));
        $sql    = "SELECT {$select} FROM `{$table}`";
        $params = [];

        if (!empty($conditions)) {
            $clauses = [];
            foreach ($conditions as $col => $val) {
                $col       = Sanitizer::identifier($col);
                $clauses[] = "`{$col}` = :{$col}";
                $params[$col] = $val;
            }
            $sql .= ' WHERE ' . implode(' AND ', $clauses);
        }

        if ($orderBy !== null) {
            $orderBy  = Sanitizer::identifier($orderBy);
            $orderDir = strtoupper($orderDir) === 'DESC' ? 'DESC' : 'ASC';
            $sql     .= " ORDER BY `{$orderBy}` {$orderDir}";
        }

        if ($limit !== null) {
            $sql .= ' LIMIT ' . abs($limit);
        }

        $stmt = $this->pdo->prepare($sql);
        $stmt->execute($params);

        return $stmt->fetchAll(PDO::FETCH_ASSOC);
    }
}

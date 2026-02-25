<?php

declare(strict_types=1);

namespace FlowScript\Schema;

use FlowScript\Parser\AST\EntityFieldNode;
use FlowScript\Parser\AST\EntityNode;

class MySqlGenerator
{
    public function generate(array $entities): string
    {
        $parts = [];

        $parts[] = '-- FlowScript Auto-Generated MySQL Schema';
        $parts[] = '-- Generated: ' . date('Y-m-d H:i:s');
        $parts[] = '-- DO NOT EDIT MANUALLY - regenerate from FlowScript source';
        $parts[] = '';
        $parts[] = 'SET NAMES utf8mb4;';
        $parts[] = 'SET FOREIGN_KEY_CHECKS = 0;';
        $parts[] = '';

        foreach ($entities as $entity) {
            $parts[] = $this->generateTable($entity);
        }

        $parts[] = 'SET FOREIGN_KEY_CHECKS = 1;';

        return implode("\n", $parts);
    }

    private function generateTable(EntityNode $entity): string
    {
        $tableName = strtolower($entity->name);
        $lines     = [];

        $lines[] = "-- Table: `{$tableName}`";
        $lines[] = "DROP TABLE IF EXISTS `{$tableName}`;";
        $lines[] = "CREATE TABLE `{$tableName}` (";
        $lines[] = "  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,";

        foreach ($entity->fields as $field) {
            $lines[] = '  ' . $this->generateColumn($field) . ',';
        }

        $lines[] = "  `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,";
        $lines[] = "  `updated_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,";
        $lines[] = "  PRIMARY KEY (`id`),";

        $indexes = $this->generateIndexes($entity);
        foreach ($indexes as $index) {
            $lines[] = "  {$index},";
        }

        $lastLine   = array_pop($lines);
        $lines[]    = rtrim($lastLine, ',');
        $lines[]    = ") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;";
        $lines[]    = '';

        return implode("\n", $lines);
    }

    private function generateColumn(EntityFieldNode $field): string
    {
        $colName   = strtolower($field->name);
        $mysqlType = $field->getMysqlType();
        $nullable  = $field->nullable ? 'NULL' : 'NOT NULL';
        $default   = '';

        if ($field->defaultValue !== null) {
            if ($field->defaultValue === 'NOW()') {
                $default = ' DEFAULT CURRENT_TIMESTAMP';
                $nullable = 'NOT NULL';
            } elseif (is_numeric($field->defaultValue)) {
                $default = " DEFAULT {$field->defaultValue}";
            } else {
                $escaped = addslashes($field->defaultValue);
                $default = " DEFAULT '{$escaped}'";
            }
        }

        return "`{$colName}` {$mysqlType} {$nullable}{$default}";
    }

    /** @return string[] */
    private function generateIndexes(EntityNode $entity): array
    {
        $indexes = [];

        foreach ($entity->fields as $field) {
            $colName = strtolower($field->name);

            if (str_ends_with($colName, '_id')) {
                $indexes[] = "INDEX `idx_{$colName}` (`{$colName}`)";
            }

            if ($field->type === 'EMAIL') {
                $indexes[] = "INDEX `idx_{$colName}` (`{$colName}`)";
            }

            if (strtolower($field->name) === 'email') {
                $indexes[] = "INDEX `idx_email` (`email`)";
            }
        }

        return array_unique($indexes);
    }
}

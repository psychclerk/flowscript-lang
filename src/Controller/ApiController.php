<?php

declare(strict_types=1);

namespace FlowScript\Controller;

use FlowScript\Transpiler\Transpiler;
use FlowScript\Exceptions\LexerException;
use FlowScript\Exceptions\ParseException;

class ApiController
{
    private Transpiler $transpiler;

    public function __construct()
    {
        $this->transpiler = new Transpiler();
    }

    public function handleRequest(): void
    {
        header('Content-Type: application/json; charset=UTF-8');
        header('X-Content-Type-Options: nosniff');
        header('X-Frame-Options: DENY');

        $origin = $_SERVER['HTTP_ORIGIN'] ?? '';
        if ($origin === 'http://localhost:8080' || $origin === 'http://127.0.0.1:8080') {
            header("Access-Control-Allow-Origin: {$origin}");
        }
        header('Access-Control-Allow-Methods: POST, GET, OPTIONS');
        header('Access-Control-Allow-Headers: Content-Type');

        if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
            http_response_code(204);
            return;
        }

        $path   = parse_url($_SERVER['REQUEST_URI'] ?? '/', PHP_URL_PATH);
        $method = $_SERVER['REQUEST_METHOD'];

        match(true) {
            $path === '/api/transpile' && $method === 'POST' => $this->transpile(),
            $path === '/api/schema'    && $method === 'POST' => $this->schema(),
            $path === '/api/preview'   && $method === 'POST' => $this->preview(),
            $path === '/api/health'    && $method === 'GET'  => $this->health(),
            default                                          => $this->notFound(),
        };
    }

    private function transpile(): void
    {
        $body   = $this->readBody();
        $source = $body['source'] ?? '';

        if (empty(trim($source))) {
            $this->error('Source code is required.', 400);
            return;
        }

        try {
            $result = $this->transpiler->transpile($source);
            $this->json([
                'success'   => true,
                'pages'     => $result->pages,
                'schema'    => $result->schema,
                'bootstrap' => $result->bootstrap,
            ]);
        } catch (LexerException | ParseException $e) {
            $this->error($e->getMessage(), 422, [
                'line' => $e instanceof ParseException ? $e->sourceLine : null,
            ]);
        } catch (\Throwable $e) {
            $this->error('An unexpected error occurred: ' . $e->getMessage(), 500);
        }
    }

    private function schema(): void
    {
        $body   = $this->readBody();
        $source = $body['source'] ?? '';

        if (empty(trim($source))) {
            $this->error('Source code is required.', 400);
            return;
        }

        try {
            $result = $this->transpiler->transpile($source);
            $this->json([
                'success' => true,
                'schema'  => $result->schema,
            ]);
        } catch (LexerException | ParseException $e) {
            $this->error($e->getMessage(), 422, [
                'line' => $e instanceof ParseException ? $e->sourceLine : null,
            ]);
        } catch (\Throwable $e) {
            $this->error('An unexpected error occurred: ' . $e->getMessage(), 500);
        }
    }

    private function preview(): void
    {
        $body   = $this->readBody();
        $source = $body['source'] ?? '';

        if (empty(trim($source))) {
            $this->error('Source code is required.', 400);
            return;
        }

        try {
            $result    = $this->transpiler->transpile($source);
            $pages     = $result->pages;
            $firstPage = reset($pages);
            $pageName  = key($pages);

            if ($firstPage === false) {
                $this->json(['success' => true, 'html' => '<p>No pages defined.</p>', 'page' => null]);
                return;
            }

            $previewHtml = $this->renderPreview($firstPage, $pageName);

            $this->json([
                'success'    => true,
                'html'       => $previewHtml,
                'page'       => $pageName,
                'all_pages'  => array_keys($pages),
            ]);
        } catch (LexerException | ParseException $e) {
            $this->error($e->getMessage(), 422, [
                'line' => $e instanceof ParseException ? $e->sourceLine : null,
            ]);
        } catch (\Throwable $e) {
            $this->error('An unexpected error occurred: ' . $e->getMessage(), 500);
        }
    }

    private function renderPreview(string $phpSource, string $pageName): string
    {
        $stripped = preg_replace('/<\?php.*?\?>/s', '', $phpSource);
        $stripped = preg_replace('/\<\?=.*?\?>/s', '&lt;?= ... ?&gt;', $stripped);
        $stripped = str_replace(['<?php', '<?=', '?>'], '', $stripped);

        return $stripped ?: '<p>Preview not available.</p>';
    }

    private function health(): void
    {
        $this->json([
            'status'  => 'ok',
            'version' => '1.0.0',
            'php'     => PHP_VERSION,
        ]);
    }

    private function notFound(): void
    {
        $this->error('Endpoint not found.', 404);
    }

    private function readBody(): array
    {
        $raw = file_get_contents('php://input');
        if (empty($raw)) {
            return [];
        }
        $decoded = json_decode($raw, true);
        return is_array($decoded) ? $decoded : [];
    }

    private function json(array $data, int $status = 200): void
    {
        http_response_code($status);
        echo json_encode($data, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
    }

    private function error(string $message, int $status = 400, array $extra = []): void
    {
        http_response_code($status);
        echo json_encode(array_merge(['success' => false, 'error' => $message], $extra), JSON_UNESCAPED_UNICODE);
    }
}

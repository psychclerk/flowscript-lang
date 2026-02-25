/**
 * FlowScript Dev Server (Node.js)
 * Serves the IDE static files and proxies API calls to the PHP backend.
 * Use this when PHP is not available for a pure static preview of the IDE.
 *
 * Usage: node server.js [port]
 * Default port: 3000
 */

const http = require('http');
const fs   = require('fs');
const path = require('path');

const PORT     = parseInt(process.argv[2] || '3000', 10);
const IDE_DIR  = path.join(__dirname, 'ide');

const MIME_TYPES = {
    '.html': 'text/html; charset=UTF-8',
    '.js':   'application/javascript; charset=UTF-8',
    '.css':  'text/css; charset=UTF-8',
    '.json': 'application/json',
    '.svg':  'image/svg+xml',
    '.png':  'image/png',
    '.ico':  'image/x-icon',
    '.woff2':'font/woff2',
    '.woff': 'font/woff',
};

const server = http.createServer((req, res) => {
    const url  = new URL(req.url, `http://localhost:${PORT}`);
    let urlPath = url.pathname;

    res.setHeader('X-Content-Type-Options', 'nosniff');

    if (urlPath.startsWith('/api/')) {
        res.writeHead(503, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({
            success: false,
            error:   'PHP server not running. The IDE uses client-side transpilation in this mode.',
        }));
        return;
    }

    if (urlPath === '/' || urlPath === '/ide' || urlPath === '/ide/') {
        urlPath = '/index.html';
    }

    const filePath = path.join(IDE_DIR, urlPath);

    if (!filePath.startsWith(IDE_DIR)) {
        res.writeHead(403);
        res.end('Forbidden');
        return;
    }

    fs.readFile(filePath, (err, data) => {
        if (err) {
            res.writeHead(404, { 'Content-Type': 'text/plain' });
            res.end(`404 Not Found: ${urlPath}`);
            return;
        }

        const ext      = path.extname(filePath).toLowerCase();
        const mimeType = MIME_TYPES[ext] || 'application/octet-stream';

        res.writeHead(200, { 'Content-Type': mimeType });
        res.end(data);
    });
});

server.listen(PORT, '0.0.0.0', () => {
    console.log(`\n⚡ FlowScript IDE Server`);
    console.log(`   URL:  http://localhost:${PORT}`);
    console.log(`   Mode: Static (client-side transpilation only)`);
    console.log(`\n   For full features, run: php -S localhost:8080 public/index.php\n`);
});

/**
 * FlowScript Preview & Transpiler Output Handler
 * Manages the preview iframe, PHP output, schema display, and file exports
 */
const FlowScriptPreview = (function () {
    'use strict';

    let lastResult  = null;
    let lastHtml    = '';
    let currentPages = {};

    const statusDot  = document.getElementById('status-dot');
    const statusText = document.getElementById('status-text');
    const footerStatus = document.getElementById('footer-status');

    function setStatus(state, text) {
        statusDot.className = `w-2 h-2 rounded-full ${state}`;
        statusText.textContent = text;
        footerStatus.textContent = text;
    }

    function showLoading() {
        document.getElementById('preview-loading').classList.remove('hidden');
        document.getElementById('preview-error').classList.add('hidden');
        setStatus('bg-yellow-500', 'Transpiling...');
    }

    function hideLoading() {
        document.getElementById('preview-loading').classList.add('hidden');
    }

    function showError(message, line) {
        document.getElementById('preview-loading').classList.add('hidden');
        const errDiv = document.getElementById('preview-error');
        const errMsg = document.getElementById('error-message');
        errDiv.classList.remove('hidden');

        let display = message;
        if (line) display = `Line ${line}: ${message}`;
        errMsg.textContent = display;

        setStatus('bg-red-500', 'Parse error');
    }

    async function run() {
        const source = window.FlowScriptEditor.getSource();
        if (!source.trim()) {
            setStatus('bg-gray-500', 'Ready');
            return;
        }

        showLoading();

        try {
            const result = await FlowScriptAPI.transpile(source);

            if (!result.success) {
                showError(result.error, result.line);
                return;
            }

            lastResult   = result;
            currentPages = result.pages || {};
            hideLoading();

            document.getElementById('preview-error').classList.add('hidden');
            setStatus('bg-green-500', `OK · ${Object.keys(currentPages).length} page(s)`);

            renderPreview(currentPages);
            renderPhpOutput(currentPages);
            renderSchemaOutput(result.schema);
            renderAllFiles(currentPages, result.schema);

            setTimeout(() => setStatus('bg-gray-500', 'Ready'), 2000);

        } catch (err) {
            if (err.message && err.message.includes('fetch')) {
                showError('Cannot connect to server. Is the PHP server running?\n\nStart with: php -S localhost:8080 public/index.php');
            } else {
                showError(err.message || 'Unexpected error');
            }
        }
    }

    function renderPreview(pages) {
        const frame  = document.getElementById('preview-frame');
        const pageKeys = Object.keys(pages);
        if (pageKeys.length === 0) return;

        const firstPageCode = pages[pageKeys[0]];
        const previewHtml   = extractHtmlFromPhp(firstPageCode, pageKeys[0]);
        lastHtml = previewHtml;

        frame.srcdoc = previewHtml;
    }

    function extractHtmlFromPhp(phpCode) {
        let html = phpCode;

        html = html.replace(/^<\?php[\s\S]*?\?>\n*/m, '');
        html = html.replace(/<\?php[\s\S]*?endif;\s*\?>\n*/g, '');
        html = html.replace(/<\?php[\s\S]*?endforeach;\s*\?>\n*/g, '');
        html = html.replace(/\<\?php[^?]*\?>/g, '');
        html = html.replace(/\<\?=[^?]*\?>/g, '<span class="preview-dynamic">[dynamic]</span>');

        html = html.replace(/\$[\w_]+ = \[\];\n/g, '');

        if (!html.includes('<!DOCTYPE')) {
            html = wrapInLayout(html);
        }

        return html;
    }

    function wrapInLayout(content) {
        return `<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Preview</title>
    <script src="https://cdn.tailwindcss.com"><\/script>
    <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap">
    <style>
        body { font-family: 'Inter', sans-serif; }
        .preview-dynamic { background: #fef3c7; color: #92400e; padding: 0 3px; border-radius: 3px; font-size: 11px; font-family: monospace; }
    </style>
</head>
<body class="bg-gray-50 min-h-screen">
<div class="max-w-4xl mx-auto px-4 py-8">
${content}
</div>
</body>
</html>`;
    }

    function syntaxHighlightPhp(code) {
        return escapeHtml(code)
            .replace(/(&lt;\?php|&lt;\?=|\?&gt;)/g, '<span class="hl-tag">$1</span>')
            .replace(/\b(declare|require_once|session_start|if|else|elseif|foreach|return|echo|exit|header|try|catch|function|class|namespace|use|new|true|false|null|match|throw)\b/g, '<span class="hl-keyword">$1</span>')
            .replace(/(&#039;[^&#]*&#039;|&quot;[^&]*&quot;)/g, '<span class="hl-string">$1</span>')
            .replace(/(\$[a-zA-Z_]\w*)/g, '<span style="color:#c4b5fd">$1</span>')
            .replace(/(\/\/[^\n]*)/g, '<span class="hl-comment">$1</span>')
            .replace(/(\b\d+\.?\d*\b)/g, '<span class="hl-number">$1</span>');
    }

    function syntaxHighlightSql(code) {
        const keywords = ['CREATE', 'TABLE', 'DROP', 'IF', 'EXISTS', 'NOT', 'NULL', 'DEFAULT',
            'PRIMARY', 'KEY', 'INDEX', 'AUTO_INCREMENT', 'UNSIGNED', 'ENGINE',
            'CHARSET', 'COLLATE', 'SET', 'NAMES', 'FOREIGN', 'CHECKS', 'ON', 'UPDATE'];
        const types = ['VARCHAR', 'TEXT', 'INT', 'BIGINT', 'TINYINT', 'DECIMAL', 'DATE',
            'DATETIME', 'TIMESTAMP', 'BOOLEAN', 'FLOAT', 'DOUBLE'];

        return escapeHtml(code)
            .replace(/(--[^\n]*)/g, '<span class="hl-comment">$1</span>')
            .replace(new RegExp(`\\b(${keywords.join('|')})\\b`, 'g'), '<span class="hl-keyword">$1</span>')
            .replace(new RegExp(`\\b(${types.join('|')})\\b`, 'g'), '<span class="hl-type">$1</span>')
            .replace(/(`[^`]*`)/g, '<span style="color:#67e8f9">$1</span>')
            .replace(/('([^']*)')/g, '<span class="hl-string">$1</span>')
            .replace(/(\b\d+\b)/g, '<span class="hl-number">$1</span>');
    }

    function renderPhpOutput(pages) {
        const out   = document.getElementById('php-output');
        const keys  = Object.keys(pages);
        if (keys.length === 0) {
            out.innerHTML = '<span class="text-gray-500 italic">No pages generated.</span>';
            return;
        }

        const firstPage = pages[keys[0]];
        out.innerHTML = syntaxHighlightPhp(firstPage);
    }

    function renderSchemaOutput(schema) {
        const out = document.getElementById('schema-output');
        if (!schema || schema.trim() === '') {
            out.innerHTML = '<span class="text-gray-500 italic">No entities defined. Add ENTITY blocks to generate a schema.</span>';
            return;
        }
        out.innerHTML = syntaxHighlightSql(schema);
    }

    function renderAllFiles(pages, schema) {
        const container = document.getElementById('pages-output');
        container.innerHTML = '';

        const select = document.getElementById('page-select');
        select.innerHTML = '';

        const files = { ...pages };
        if (schema && schema.trim()) {
            files['schema.sql'] = schema;
        }
        files['bootstrap.php'] = generateBootstrapPreview();

        Object.entries(files).forEach(([filename, content]) => {
            const option = document.createElement('option');
            option.value = filename;
            option.textContent = filename;
            select.appendChild(option);

            const card = document.createElement('div');
            card.className = 'file-card';
            card.innerHTML = `
                <div class="file-card-header">
                    <span class="file-card-name">📄 ${escapeHtml(filename)}</span>
                    <button class="file-card-copy" data-filename="${escapeHtml(filename)}">Copy</button>
                </div>
                <pre>${escapeHtml(filename).endsWith('.sql')
                    ? syntaxHighlightSql(content)
                    : syntaxHighlightPhp(content)
                }</pre>
            `;
            card.querySelector('.file-card-copy').addEventListener('click', () => {
                navigator.clipboard.writeText(content).then(() => showToast(`Copied ${filename}!`, 'success'));
            });
            container.appendChild(card);
        });
    }

    function generateBootstrapPreview() {
        return `<?php
declare(strict_types=1);

require_once __DIR__ . '/vendor/autoload.php';

// Load environment variables
$dotenv = \\Dotenv\\Dotenv::createImmutable(__DIR__);
$dotenv->safeLoad();
`;
    }

    async function showSchema() {
        window.FlowScriptEditor.switchTab('schema');
        await run();
    }

    function showPage(filename) {
        const out = document.getElementById('php-output');
        if (!currentPages[filename]) return;

        const ext = filename.split('.').pop();
        if (ext === 'sql') {
            out.innerHTML = syntaxHighlightSql(currentPages[filename]);
        } else {
            out.innerHTML = syntaxHighlightPhp(currentPages[filename]);
        }
    }

    function exportFiles() {
        if (!lastResult) {
            showToast('Run the transpiler first!', 'error');
            return;
        }

        const content = buildExportContent(lastResult);
        const blob    = new Blob([content], { type: 'text/plain' });
        const url     = URL.createObjectURL(blob);
        const a       = document.createElement('a');
        a.href        = url;
        a.download    = 'flowscript-export.txt';
        a.click();
        URL.revokeObjectURL(url);
        showToast('Files exported!', 'success');
    }

    function buildExportContent(result) {
        const lines = [
            '# FlowScript Export',
            `# Generated: ${new Date().toISOString()}`,
            '# ==========================================',
            '',
        ];

        Object.entries(result.pages || {}).forEach(([filename, content]) => {
            lines.push(`## FILE: ${filename}`);
            lines.push('```php');
            lines.push(content);
            lines.push('```');
            lines.push('');
        });

        if (result.schema) {
            lines.push('## FILE: schema.sql');
            lines.push('```sql');
            lines.push(result.schema);
            lines.push('```');
        }

        return lines.join('\n');
    }

    return {
        run,
        showSchema,
        export: exportFiles,
        showPage,
        get lastHtml() { return lastHtml; },
    };
})();

document.addEventListener('DOMContentLoaded', () => {
    setTimeout(() => {
        if (window.FlowScriptEditor && window.FlowScriptEditor.getSource().trim()) {
            FlowScriptPreview.run();
        }
    }, 50);
});

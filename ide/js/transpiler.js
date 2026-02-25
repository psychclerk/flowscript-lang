/**
 * FlowScript Client-Side Transpiler
 * A JavaScript port of the PHP parser + transpiler that runs entirely in the browser.
 * This enables the IDE to function without a PHP backend.
 */
(function (global) {
    'use strict';

    // ── Token Types ──────────────────────────────────────────────────────────
    const T = {
        PAGE: 'PAGE', ENTITY: 'ENTITY', FORM: 'FORM', INPUT: 'INPUT',
        TEXTAREA: 'TEXTAREA', SUBMIT: 'SUBMIT', END: 'END', ON: 'ON',
        SHOW: 'SHOW', SAVE: 'SAVE', TO: 'TO', LIST: 'LIST', ORDER: 'ORDER',
        BY: 'BY', LIMIT: 'LIMIT', TYPE: 'TYPE', REQUIRED: 'REQUIRED',
        DEFAULT: 'DEFAULT', TITLE: 'TITLE', ASC: 'ASC', DESC: 'DESC',
        NOW: 'NOW', REDIRECT: 'REDIRECT', HEADING: 'HEADING', TEXT: 'TEXT',
        BUTTON: 'BUTTON', LINK: 'LINK', VARCHAR: 'VARCHAR', INT: 'INT',
        DECIMAL: 'DECIMAL', BOOLEAN: 'BOOLEAN', DATE: 'DATE',
        DATETIME: 'DATETIME', TIMESTAMP: 'TIMESTAMP', EMAIL: 'EMAIL',
        IDENTIFIER: 'IDENTIFIER', STRING: 'STRING', NUMBER: 'NUMBER',
        COMMA: 'COMMA', LPAREN: 'LPAREN', RPAREN: 'RPAREN',
        NEWLINE: 'NEWLINE', EOF: 'EOF',
    };

    const KEYWORDS = new Map([
        ['PAGE', T.PAGE], ['ENTITY', T.ENTITY], ['FORM', T.FORM],
        ['INPUT', T.INPUT], ['TEXTAREA', T.TEXTAREA], ['SUBMIT', T.SUBMIT],
        ['END', T.END], ['ON', T.ON], ['SHOW', T.SHOW], ['SAVE', T.SAVE],
        ['TO', T.TO], ['LIST', T.LIST], ['ORDER', T.ORDER], ['BY', T.BY],
        ['LIMIT', T.LIMIT], ['TYPE', T.TYPE], ['REQUIRED', T.REQUIRED],
        ['DEFAULT', T.DEFAULT], ['TITLE', T.TITLE], ['ASC', T.ASC],
        ['DESC', T.DESC], ['NOW', T.NOW], ['REDIRECT', T.REDIRECT],
        ['HEADING', T.HEADING], ['TEXT', T.TEXT], ['BUTTON', T.BUTTON],
        ['LINK', T.LINK], ['VARCHAR', T.VARCHAR], ['INT', T.INT],
        ['DECIMAL', T.DECIMAL], ['BOOLEAN', T.BOOLEAN], ['DATE', T.DATE],
        ['DATETIME', T.DATETIME], ['TIMESTAMP', T.TIMESTAMP], ['EMAIL', T.EMAIL],
    ]);

    // ── Lexer ─────────────────────────────────────────────────────────────────
    class Lexer {
        constructor(source) {
            this.source = source;
            this.pos    = 0;
            this.line   = 1;
            this.col    = 1;
        }

        tokenize() {
            const tokens = [];
            while (this.pos < this.source.length) {
                this._skipSpaces();
                if (this.pos >= this.source.length) break;
                const ch = this.source[this.pos];
                if (ch === '\n') {
                    tokens.push({ type: T.NEWLINE, value: '\n', line: this.line });
                    this.pos++; this.line++; this.col = 1;
                } else if (ch === '"' || ch === "'") {
                    tokens.push(this._readString(ch));
                } else if (ch === '(') {
                    tokens.push({ type: T.LPAREN, value: '(', line: this.line });
                    this._adv();
                } else if (ch === ')') {
                    tokens.push({ type: T.RPAREN, value: ')', line: this.line });
                    this._adv();
                } else if (ch === ',') {
                    tokens.push({ type: T.COMMA, value: ',', line: this.line });
                    this._adv();
                } else if (/\d/.test(ch)) {
                    tokens.push(this._readNumber());
                } else if (/[a-zA-Z_]/.test(ch)) {
                    tokens.push(this._readWord());
                } else {
                    this._adv();
                }
            }
            tokens.push({ type: T.EOF, value: '', line: this.line });
            return tokens;
        }

        _skipSpaces() {
            while (this.pos < this.source.length) {
                const ch = this.source[this.pos];
                if (ch === ' ' || ch === '\t' || ch === '\r') { this._adv(); continue; }
                if (ch === '#') {
                    while (this.pos < this.source.length && this.source[this.pos] !== '\n') this._adv();
                    continue;
                }
                if (ch === '/' && this.source[this.pos + 1] === '/') {
                    while (this.pos < this.source.length && this.source[this.pos] !== '\n') this._adv();
                    continue;
                }
                break;
            }
        }

        _readString(q) {
            const line = this.line;
            this._adv();
            let value = '';
            while (this.pos < this.source.length) {
                const ch = this.source[this.pos];
                if (ch === q) { this._adv(); return { type: T.STRING, value, line }; }
                if (ch === '\\' && this.pos + 1 < this.source.length) {
                    this._adv();
                    const e = this.source[this.pos];
                    value += e === 'n' ? '\n' : e === 't' ? '\t' : e;
                    this._adv();
                    continue;
                }
                value += ch;
                this._adv();
            }
            throw new Error(`Unterminated string at line ${line}`);
        }

        _readNumber() {
            const line = this.line;
            let value = '';
            while (this.pos < this.source.length && /[\d.]/.test(this.source[this.pos])) {
                value += this.source[this.pos];
                this._adv();
            }
            return { type: T.NUMBER, value, line };
        }

        _readWord() {
            const line = this.line;
            let value = '';
            while (this.pos < this.source.length && /[a-zA-Z0-9_]/.test(this.source[this.pos])) {
                value += this.source[this.pos];
                this._adv();
            }
            const type = KEYWORDS.get(value.toUpperCase()) || T.IDENTIFIER;
            return { type, value, line };
        }

        _adv() { this.pos++; this.col++; }
    }

    // ── Parser ────────────────────────────────────────────────────────────────
    class Parser {
        parse(source) {
            this.tokens = new Lexer(source).tokenize();
            this.pos    = 0;
            return this._parseProgram();
        }

        _parseProgram() {
            const pages    = [];
            const entities = [];
            while (!this._cur().type === T.EOF || this.pos < this.tokens.length) {
                this._skipNL();
                if (this._cur().type === T.EOF) break;
                if (this._cur().type === T.PAGE) {
                    pages.push(this._parsePage());
                } else if (this._cur().type === T.ENTITY) {
                    entities.push(this._parseEntity());
                } else {
                    this._adv();
                }
                if (this.pos >= this.tokens.length) break;
            }
            return { pages, entities };
        }

        _parsePage() {
            this._adv(); // PAGE
            const name  = this._adv().value;
            const page  = { name, title: null, body: [] };
            this._skipNL();

            while (this._cur().type !== T.END && this._cur().type !== T.EOF) {
                this._skipNL();
                if (this._cur().type === T.END || this._cur().type === T.EOF) break;

                if (this._cur().type === T.TITLE) {
                    this._adv();
                    page.title = this._adv().value;
                    this._skipNL();
                } else if (this._cur().type === T.FORM) {
                    page.body.push(this._parseForm());
                } else if (this._cur().type === T.LIST) {
                    page.body.push(this._parseList());
                } else if (this._cur().type === T.ON) {
                    page.body.push(this._parseOnSubmit());
                } else if (this._cur().type === T.HEADING) {
                    this._adv();
                    page.body.push({ kind: 'heading', text: this._adv().value });
                    this._skipNL();
                } else if (this._cur().type === T.TEXT) {
                    this._adv();
                    page.body.push({ kind: 'text', content: this._adv().value });
                    this._skipNL();
                } else if (this._cur().type === T.BUTTON) {
                    this._adv();
                    const label  = this._adv().value;
                    const target = this._cur().type === T.IDENTIFIER ? this._adv().value : null;
                    page.body.push({ kind: 'button', label, target });
                    this._skipNL();
                } else if (this._cur().type === T.LINK) {
                    this._adv();
                    const label  = this._adv().value;
                    const target = this._adv().value;
                    page.body.push({ kind: 'link', label, target });
                    this._skipNL();
                } else {
                    this._adv();
                }
            }

            if (this._cur().type === T.END) this._adv();
            return page;
        }

        _parseForm() {
            this._adv(); // FORM
            const name   = this._adv().value;
            const form   = { kind: 'form', name, inputs: [], submitLabel: 'Submit' };
            this._skipNL();

            while (this._cur().type !== T.END && this._cur().type !== T.EOF) {
                this._skipNL();
                if (this._cur().type === T.END || this._cur().type === T.EOF) break;

                if (this._cur().type === T.INPUT || this._cur().type === T.TEXTAREA) {
                    const isTextarea = this._cur().type === T.TEXTAREA;
                    this._adv();
                    const iname = this._adv().value;
                    const input = { name: iname, inputType: 'text', required: false, isTextarea };
                    while (![T.NEWLINE, T.EOF, T.END, T.INPUT, T.TEXTAREA, T.SUBMIT].includes(this._cur().type)) {
                        if (this._cur().type === T.TYPE) { this._adv(); input.inputType = this._adv().value; }
                        else if (this._cur().type === T.REQUIRED) { input.required = true; this._adv(); }
                        else { this._adv(); }
                    }
                    this._skipNL();
                    form.inputs.push(input);
                } else if (this._cur().type === T.SUBMIT) {
                    this._adv();
                    if (this._cur().type === T.STRING) form.submitLabel = this._adv().value;
                    this._skipNL();
                } else {
                    this._adv();
                }
            }

            if (this._cur().type === T.END) this._adv();
            return form;
        }

        _parseList() {
            this._adv(); // LIST
            const entity = this._adv().value;
            const list   = { kind: 'list', entity, columns: [], orderBy: null, orderDir: 'ASC', limit: null };
            this._skipNL();

            while (this._cur().type !== T.END && this._cur().type !== T.EOF) {
                this._skipNL();
                if (this._cur().type === T.END || this._cur().type === T.EOF) break;
                if (this._cur().type === T.SHOW) {
                    this._adv();
                    list.columns = this._parseIdentList();
                } else if (this._cur().type === T.ORDER) {
                    this._adv();
                    if (this._cur().type === T.BY) this._adv();
                    list.orderBy  = this._adv().value;
                    list.orderDir = this._cur().type === T.DESC ? (this._adv(), 'DESC') : 'ASC';
                    if (this._cur().type === T.ASC) this._adv();
                } else if (this._cur().type === T.LIMIT) {
                    this._adv();
                    list.limit = parseInt(this._adv().value, 10);
                } else {
                    this._adv();
                }
                this._skipNL();
            }

            if (this._cur().type === T.END) this._adv();
            return list;
        }

        _parseOnSubmit() {
            this._adv(); // ON
            this._adv(); // SUBMIT
            const formName = this._adv().value;
            const handler  = { kind: 'onsubmit', formName, statements: [] };
            this._skipNL();

            while (this._cur().type !== T.END && this._cur().type !== T.EOF) {
                this._skipNL();
                if (this._cur().type === T.END || this._cur().type === T.EOF) break;
                if (this._cur().type === T.SAVE) {
                    this._adv();
                    if (this._cur().type === T.TO) this._adv();
                    handler.statements.push({ kind: 'save', entity: this._adv().value });
                    this._skipNL();
                } else if (this._cur().type === T.SHOW) {
                    this._adv();
                    handler.statements.push({ kind: 'show', message: this._adv().value });
                    this._skipNL();
                } else if (this._cur().type === T.REDIRECT) {
                    this._adv();
                    handler.statements.push({ kind: 'redirect', target: this._adv().value });
                    this._skipNL();
                } else {
                    this._adv();
                }
            }

            if (this._cur().type === T.END) this._adv();
            return handler;
        }

        _parseEntity() {
            this._adv(); // ENTITY
            const name   = this._adv().value;
            const entity = { name, fields: [] };
            this._skipNL();

            while (this._cur().type !== T.END && this._cur().type !== T.EOF) {
                this._skipNL();
                if (this._cur().type === T.END || this._cur().type === T.EOF) break;
                if (this._cur().type === T.IDENTIFIER) {
                    const field = this._parseEntityField();
                    if (field) entity.fields.push(field);
                } else {
                    this._adv();
                }
            }

            if (this._cur().type === T.END) this._adv();
            return entity;
        }

        _parseEntityField() {
            const name  = this._adv().value;
            const field = { name, type: 'VARCHAR', length: 255, precision: null, scale: null, nullable: true, defaultValue: null };
            const t     = this._cur().type;

            if (t === T.VARCHAR) {
                field.type = 'VARCHAR';
                this._adv();
                if (this._cur().type === T.LPAREN) {
                    this._adv();
                    field.length = parseInt(this._adv().value, 10);
                    if (this._cur().type === T.RPAREN) this._adv();
                }
            } else if (t === T.TEXT) {
                field.type = 'TEXT'; this._adv();
            } else if (t === T.INT) {
                field.type = 'INT'; this._adv();
            } else if (t === T.DECIMAL) {
                field.type = 'DECIMAL'; this._adv();
                if (this._cur().type === T.LPAREN) {
                    this._adv();
                    field.precision = parseInt(this._adv().value, 10);
                    if (this._cur().type === T.COMMA) { this._adv(); field.scale = parseInt(this._adv().value, 10); }
                    if (this._cur().type === T.RPAREN) this._adv();
                } else { field.precision = 10; field.scale = 2; }
            } else if (t === T.BOOLEAN) {
                field.type = 'BOOLEAN'; this._adv();
            } else if (t === T.DATE) {
                field.type = 'DATE'; this._adv();
            } else if (t === T.DATETIME) {
                field.type = 'DATETIME'; this._adv();
            } else if (t === T.TIMESTAMP) {
                field.type = 'TIMESTAMP'; this._adv();
            } else if (t === T.EMAIL) {
                field.type = 'EMAIL'; this._adv();
            } else {
                while (![T.NEWLINE, T.EOF, T.END].includes(this._cur().type)) this._adv();
            }

            while (![T.NEWLINE, T.EOF, T.END].includes(this._cur().type)) {
                if (this._cur().type === T.DEFAULT) {
                    this._adv();
                    field.defaultValue = this._cur().type === T.NOW ? (this._adv(), 'NOW()') : this._adv().value;
                } else if (this._cur().type === T.REQUIRED) {
                    field.nullable = false; this._adv();
                } else {
                    this._adv();
                }
            }

            this._skipNL();
            return field;
        }

        _parseIdentList() {
            const items = [];
            while (this._cur().type === T.IDENTIFIER) {
                items.push(this._adv().value);
                if (this._cur().type === T.COMMA) this._adv(); else break;
            }
            return items;
        }

        _skipNL() { while (this._cur().type === T.NEWLINE) this._adv(); }
        _cur()    { return this.tokens[this.pos] || { type: T.EOF, value: '' }; }
        _adv()    { return this.tokens[this.pos++] || { type: T.EOF, value: '' }; }
    }

    // ── PHP Generator ────────────────────────────────────────────────────────
    class PhpGenerator {
        generate(program) {
            const pages = {};
            for (const page of program.pages) {
                pages[page.name.toLowerCase() + '.php'] = this._buildPage(page, program);
            }
            return pages;
        }

        _buildPage(page, program) {
            const title    = page.title || this._titleCase(page.name);
            const handlers = page.body.filter(n => n.kind === 'onsubmit');
            const forms    = page.body.filter(n => n.kind === 'form');
            const lists    = page.body.filter(n => n.kind === 'list');

            let php = `<?php\ndeclare(strict_types=1);\n\n`;
            php    += `require_once __DIR__ . '/../bootstrap.php';\n\n`;
            php    += `session_start();\n\n`;
            php    += `$errors = [];\n$success = '';\n\n`;

            for (const handler of handlers) {
                php += this._buildHandler(handler, forms, program);
            }

            for (const list of lists) {
                php += this._buildListQuery(list);
            }

            php += `?>\n`;
            php += this._htmlTop(title);
            php += `<?php if (!empty($errors)): ?>\n`;
            php += `<div class="bg-red-50 border border-red-200 text-red-800 rounded-lg p-4 mb-6">\n`;
            php += `    <ul class="list-disc list-inside space-y-1">\n`;
            php += `        <?php foreach ($errors as $error): ?>\n`;
            php += `        <li><?= htmlspecialchars($error, ENT_QUOTES, 'UTF-8') ?></li>\n`;
            php += `        <?php endforeach; ?>\n`;
            php += `    </ul>\n</div>\n<?php endif; ?>\n\n`;
            php += `<?php if (!empty($success)): ?>\n`;
            php += `<div class="bg-green-50 border border-green-200 text-green-800 rounded-lg p-4 mb-6">\n`;
            php += `    <?= htmlspecialchars($success, ENT_QUOTES, 'UTF-8') ?>\n`;
            php += `</div>\n<?php endif; ?>\n\n`;

            for (const node of page.body) {
                php += this._renderNode(node, forms);
            }

            php += this._htmlBottom();
            return php;
        }

        _buildHandler(handler, forms, program) {
            const formName = JSON.stringify(handler.formName);
            let php  = `if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_POST['_form']) && $_POST['_form'] === ${formName}) {\n`;
            php     += `    if (!\\FlowScript\\Security\\CsrfToken::validate(${formName}, $_POST['_csrf_' . ${formName}] ?? '')) {\n`;
            php     += `        $errors[] = 'Invalid security token. Please try again.';\n`;
            php     += `    } else {\n`;

            const form = forms.find(f => f.name === handler.formName);
            if (form) {
                for (const input of form.inputs) {
                    if (input.required) {
                        const fname = JSON.stringify(input.name);
                        const label = JSON.stringify(this._titleCase(input.name) + ' is required.');
                        php += `        if (empty(trim($_POST[${fname}] ?? ''))) {\n`;
                        php += `            $errors[] = ${label};\n`;
                        php += `        }\n`;
                    }
                    if (input.inputType === 'email') {
                        const fname = JSON.stringify(input.name);
                        const label = JSON.stringify(this._titleCase(input.name) + ' must be a valid email address.');
                        php += `        if (!empty($_POST[${fname}]) && !filter_var($_POST[${fname}], FILTER_VALIDATE_EMAIL)) {\n`;
                        php += `            $errors[] = ${label};\n`;
                        php += `        }\n`;
                    }
                }
            }

            php += `        if (empty($errors)) {\n`;

            for (const stmt of handler.statements) {
                if (stmt.kind === 'save' && form) {
                    const entity = stmt.entity.toLowerCase();
                    php += `            try {\n`;
                    php += `                $db = \\FlowScript\\Database\\Connection::getInstance();\n`;
                    php += `                $ps = new \\FlowScript\\Security\\PreparedStatement($db);\n`;
                    php += `                $ps->insert(${JSON.stringify(entity)}, [\n`;
                    for (const input of form.inputs) {
                        const col   = JSON.stringify(input.name.toLowerCase());
                        const fname = JSON.stringify(input.name);
                        php += `                    ${col} => htmlspecialchars(trim($_POST[${fname}] ?? ''), ENT_QUOTES, 'UTF-8'),\n`;
                    }
                    php += `                ]);\n`;
                    php += `            } catch (\\Exception $e) {\n`;
                    php += `                $errors[] = 'Failed to save data. Please try again.';\n`;
                    php += `            }\n`;
                } else if (stmt.kind === 'show') {
                    php += `            $success = ${JSON.stringify(stmt.message)};\n`;
                } else if (stmt.kind === 'redirect') {
                    const target = stmt.target.toLowerCase() + '.php';
                    php += `            header('Location: ${target}');\n`;
                    php += `            exit;\n`;
                }
            }

            php += `        }\n    }\n}\n\n`;
            return php;
        }

        _buildListQuery(list) {
            const entity  = list.entity.toLowerCase();
            const varName = '$' + list.entity.charAt(0).toLowerCase() + list.entity.slice(1) + 'Records';
            let php  = `${varName} = [];\n`;
            php     += `try {\n`;
            php     += `    $db = \\FlowScript\\Database\\Connection::getInstance();\n`;
            php     += `    $ps = new \\FlowScript\\Security\\PreparedStatement($db);\n`;
            php     += `    ${varName} = $ps->select(\n`;
            php     += `        ${JSON.stringify(entity)},\n`;
            php     += `        [],\n`;
            php     += `        ${JSON.stringify(list.columns)},\n`;
            php     += `        ${list.orderBy ? JSON.stringify(list.orderBy) : 'null'},\n`;
            php     += `        ${JSON.stringify(list.orderDir)},\n`;
            php     += `        ${list.limit !== null ? list.limit : 'null'}\n`;
            php     += `    );\n`;
            php     += `} catch (\\Exception $e) {\n`;
            php     += `    $errors[] = 'Failed to load records.';\n`;
            php     += `}\n\n`;
            return php;
        }

        _renderNode(node, forms) {
            if (!node || !node.kind) return '';
            switch (node.kind) {
                case 'form':      return this._renderForm(node);
                case 'list':      return this._renderList(node);
                case 'heading':   return `<h2 class="text-2xl font-bold text-gray-900 mb-4">${this._esc(node.text)}</h2>\n\n`;
                case 'text':      return `<p class="text-gray-600 mb-4">${this._esc(node.content)}</p>\n\n`;
                case 'button': {
                    const href = node.target ? `${node.target.toLowerCase()}.php` : '#';
                    return `<a href="${this._esc(href)}" class="inline-block bg-indigo-600 text-white font-semibold py-2.5 px-6 rounded-lg hover:bg-indigo-700 transition-colors mb-4">${this._esc(node.label)}</a>\n\n`;
                }
                case 'link': {
                    const href = `${node.target.toLowerCase()}.php`;
                    return `<a href="${this._esc(href)}" class="text-indigo-600 hover:text-indigo-800 underline">${this._esc(node.label)}</a>\n\n`;
                }
                case 'onsubmit': return '';
                default:         return '';
            }
        }

        _renderForm(form) {
            let html  = `<form method="POST" action="" class="space-y-4" novalidate>\n`;
            html     += `    <input type="hidden" name="_form" value="${this._esc(form.name)}">\n`;
            html     += `    <?= \\FlowScript\\Security\\CsrfToken::getHiddenInput(${JSON.stringify(form.name)}) ?>\n\n`;

            for (const input of form.inputs) {
                const label = this._titleCase(input.name);
                const req   = input.required ? ' required aria-required="true"' : '';
                const fname = JSON.stringify(input.name);

                html += `    <div class="space-y-1">\n`;
                html += `        <label for="${this._esc(input.name)}" class="block text-sm font-medium text-gray-700">${this._esc(label)}`;
                if (input.required) html += ` <span class="text-red-500">*</span>`;
                html += `</label>\n`;

                if (input.isTextarea) {
                    html += `        <textarea id="${this._esc(input.name)}" name="${this._esc(input.name)}"${req}\n`;
                    html += `            class="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm shadow-sm focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 resize-y min-h-[100px]"\n`;
                    html += `            placeholder="Enter ${this._esc(label)}"><?= htmlspecialchars($_POST[${fname}] ?? '', ENT_QUOTES, 'UTF-8') ?></textarea>\n`;
                } else {
                    html += `        <input type="${this._esc(input.inputType)}" id="${this._esc(input.name)}" name="${this._esc(input.name)}"${req}\n`;
                    html += `            value="<?= htmlspecialchars($_POST[${fname}] ?? '', ENT_QUOTES, 'UTF-8') ?>"\n`;
                    html += `            class="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm shadow-sm focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500"\n`;
                    html += `            placeholder="Enter ${this._esc(label)}">\n`;
                }
                html += `    </div>\n\n`;
            }

            html += `    <button type="submit" class="w-full bg-indigo-600 text-white font-semibold py-2.5 px-4 rounded-lg hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:ring-offset-2 transition-colors">\n`;
            html += `        ${this._esc(form.submitLabel)}\n`;
            html += `    </button>\n`;
            html += `</form>\n\n`;
            return html;
        }

        _renderList(list) {
            const varName = '$' + list.entity.charAt(0).toLowerCase() + list.entity.slice(1) + 'Records';
            const cols    = list.columns;
            let html = `<div class="overflow-x-auto rounded-lg border border-gray-200 shadow-sm">\n`;
            html    += `    <table class="min-w-full divide-y divide-gray-200">\n`;
            html    += `        <thead class="bg-gray-50"><tr>\n`;

            if (cols.length > 0) {
                for (const col of cols) {
                    html += `            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">${this._esc(this._titleCase(col))}</th>\n`;
                }
            } else {
                html += `            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">ID</th>\n`;
                html += `            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Created At</th>\n`;
            }

            html += `        </tr></thead>\n`;
            html += `        <tbody class="bg-white divide-y divide-gray-200">\n`;
            html += `        <?php foreach (${varName} as $row): ?>\n`;
            html += `            <tr class="hover:bg-gray-50 transition-colors">\n`;

            if (cols.length > 0) {
                for (const col of cols) {
                    html += `                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900"><?= htmlspecialchars((string)($row[${JSON.stringify(col)}] ?? ''), ENT_QUOTES, 'UTF-8') ?></td>\n`;
                }
            } else {
                html += `                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900"><?= htmlspecialchars((string)($row['id'] ?? ''), ENT_QUOTES, 'UTF-8') ?></td>\n`;
                html += `                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900"><?= htmlspecialchars((string)($row['created_at'] ?? ''), ENT_QUOTES, 'UTF-8') ?></td>\n`;
            }

            html += `            </tr>\n`;
            html += `        <?php endforeach; ?>\n`;
            html += `        <?php if (empty(${varName})): ?>\n`;
            const span = cols.length > 0 ? cols.length : 2;
            html += `            <tr><td colspan="${span}" class="px-6 py-8 text-center text-sm text-gray-500">No records found.</td></tr>\n`;
            html += `        <?php endif; ?>\n`;
            html += `        </tbody>\n    </table>\n</div>\n\n`;
            return html;
        }

        _htmlTop(title) {
            const t = this._esc(title);
            return `<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>${t}</title>
    <script src="https://cdn.tailwindcss.com"><\/script>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap">
    <style>body { font-family: 'Inter', sans-serif; }</style>
</head>
<body class="bg-gray-50 min-h-screen">
<div class="max-w-4xl mx-auto px-4 py-8">
    <h1 class="text-3xl font-bold text-gray-900 mb-8">${t}</h1>

`;
        }

        _htmlBottom() {
            return `</div>\n</body>\n</html>\n`;
        }

        _esc(s) {
            return String(s)
                .replace(/&/g, '&amp;')
                .replace(/</g, '&lt;')
                .replace(/>/g, '&gt;')
                .replace(/"/g, '&quot;')
                .replace(/'/g, '&#039;');
        }

        _titleCase(s) {
            return s.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase());
        }
    }

    // ── SQL Generator ────────────────────────────────────────────────────────
    class SqlGenerator {
        generate(entities) {
            if (entities.length === 0) return '';

            let sql  = `-- FlowScript Auto-Generated MySQL Schema\n`;
            sql     += `-- Generated: ${new Date().toISOString()}\n`;
            sql     += `-- DO NOT EDIT MANUALLY - regenerate from FlowScript source\n\n`;
            sql     += `SET NAMES utf8mb4;\nSET FOREIGN_KEY_CHECKS = 0;\n\n`;

            for (const entity of entities) {
                sql += this._table(entity);
            }

            sql += `SET FOREIGN_KEY_CHECKS = 1;\n`;
            return sql;
        }

        _table(entity) {
            const name  = entity.name.toLowerCase();
            let sql  = `-- Table: \`${name}\`\n`;
            sql     += `DROP TABLE IF EXISTS \`${name}\`;\n`;
            sql     += `CREATE TABLE \`${name}\` (\n`;
            sql     += `  \`id\` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,\n`;

            for (const field of entity.fields) {
                sql += `  ${this._col(field)},\n`;
            }

            sql += `  \`created_at\` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,\n`;
            sql += `  \`updated_at\` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,\n`;

            const indexes = this._indexes(entity);
            if (indexes.length > 0) {
                sql += `  PRIMARY KEY (\`id\`),\n`;
                indexes.forEach((idx, i) => {
                    sql += `  ${idx}${i < indexes.length - 1 ? ',' : ''}\n`;
                });
            } else {
                sql += `  PRIMARY KEY (\`id\`)\n`;
            }

            sql += `) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;\n\n`;
            return sql;
        }

        _col(field) {
            const name  = field.name.toLowerCase();
            const type  = this._mysqlType(field);
            const nulls = field.nullable ? 'NULL' : 'NOT NULL';
            let def = '';
            if (field.defaultValue === 'NOW()') {
                def = ' DEFAULT CURRENT_TIMESTAMP';
            } else if (field.defaultValue !== null) {
                def = isNaN(field.defaultValue) ? ` DEFAULT '${field.defaultValue}'` : ` DEFAULT ${field.defaultValue}`;
            }
            return `\`${name}\` ${type} ${nulls}${def}`;
        }

        _mysqlType(field) {
            switch (field.type.toUpperCase()) {
                case 'VARCHAR':   return `VARCHAR(${field.length || 255})`;
                case 'INT':       return 'INT';
                case 'TEXT':      return 'TEXT';
                case 'DECIMAL':   return `DECIMAL(${field.precision || 10},${field.scale || 2})`;
                case 'BOOLEAN':   return 'TINYINT(1)';
                case 'DATE':      return 'DATE';
                case 'DATETIME':  return 'DATETIME';
                case 'TIMESTAMP': return 'TIMESTAMP';
                case 'EMAIL':     return 'VARCHAR(255)';
                default:          return 'VARCHAR(255)';
            }
        }

        _indexes(entity) {
            const seen = new Set();
            const idxs = [];
            for (const f of entity.fields) {
                const n = f.name.toLowerCase();
                if ((n.endsWith('_id') || f.type === 'EMAIL' || n === 'email') && !seen.has(n)) {
                    seen.add(n);
                    idxs.push(`INDEX \`idx_${n}\` (\`${n}\`)`);
                }
            }
            return idxs;
        }
    }

    // ── Main Transpiler ──────────────────────────────────────────────────────
    class Transpiler {
        transpile(source) {
            const parser    = new Parser();
            const program   = parser.parse(source);
            const pages     = new PhpGenerator().generate(program);
            const schema    = new SqlGenerator().generate(program.entities);
            return { success: true, pages, schema, program };
        }
    }

    global.FlowScriptTranspiler = new Transpiler();

})(window);

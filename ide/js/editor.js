/**
 * FlowScript Editor
 * Custom code editor with syntax highlighting, line numbers, and keyboard shortcuts
 */
(function () {
    'use strict';

    const FLOWSCRIPT_KEYWORDS = [
        'PAGE', 'ENTITY', 'FORM', 'INPUT', 'TEXTAREA', 'SUBMIT', 'END',
        'ON', 'SHOW', 'SAVE', 'TO', 'LIST', 'ORDER', 'BY', 'LIMIT',
        'TYPE', 'REQUIRED', 'DEFAULT', 'TITLE', 'ASC', 'DESC', 'NOW',
        'INCLUDE', 'REDIRECT', 'IF', 'THEN', 'ELSE', 'VALIDATE',
        'AUTH', 'LOGIN', 'LOGOUT', 'PROTECT', 'LINK', 'HEADING', 'TEXT', 'BUTTON',
    ];

    const FLOWSCRIPT_TYPES = [
        'VARCHAR', 'INT', 'TEXT', 'DECIMAL', 'BOOLEAN',
        'DATE', 'DATETIME', 'TIMESTAMP', 'EMAIL',
    ];

    const INPUT_TYPES = [
        'text', 'email', 'password', 'number', 'date', 'tel', 'url', 'search',
    ];

    const EXAMPLES = [
        {
            name: 'Contact Form',
            description: 'A simple contact form that saves messages to the database',
            tags: ['form', 'database'],
            code: `PAGE home
  TITLE "Contact Us"
  HEADING "Get in Touch"
  TEXT "Fill out the form below and we'll get back to you."

  FORM contact
    INPUT name TYPE text REQUIRED
    INPUT email TYPE email REQUIRED
    TEXTAREA message REQUIRED
    SUBMIT "Send Message"
  END

  ON SUBMIT contact
    SAVE TO contacts
    SHOW "Thank you! We'll be in touch soon."
  END
END

PAGE list_contacts
  TITLE "All Messages"
  HEADING "Contact Messages"

  LIST contacts
    SHOW name, email, created_at
    ORDER BY created_at DESC
    LIMIT 50
  END

  LINK "Back to Home" home
END

ENTITY contacts
  name VARCHAR(100) REQUIRED
  email EMAIL REQUIRED
  message TEXT REQUIRED
END`,
        },
        {
            name: 'User Registration',
            description: 'User signup form with account creation',
            tags: ['auth', 'form'],
            code: `PAGE register
  TITLE "Create Account"
  HEADING "Join Us Today"

  FORM signup
    INPUT username TYPE text REQUIRED
    INPUT email TYPE email REQUIRED
    INPUT password TYPE password REQUIRED
    SUBMIT "Create Account"
  END

  ON SUBMIT signup
    SAVE TO users
    SHOW "Account created! You can now log in."
  END

  LINK "Already have an account? Log in" login
END

ENTITY users
  username VARCHAR(50) REQUIRED
  email EMAIL REQUIRED
  password VARCHAR(255) REQUIRED
END`,
        },
        {
            name: 'Blog Post Manager',
            description: 'Create and list blog posts',
            tags: ['crud', 'list'],
            code: `PAGE new_post
  TITLE "New Blog Post"
  HEADING "Write a New Post"

  FORM post
    INPUT title TYPE text REQUIRED
    INPUT slug TYPE text REQUIRED
    TEXTAREA body REQUIRED
    SUBMIT "Publish Post"
  END

  ON SUBMIT post
    SAVE TO posts
    REDIRECT posts
  END
END

PAGE posts
  TITLE "All Posts"
  HEADING "Blog Posts"

  BUTTON "Write New Post" new_post

  LIST posts
    SHOW title, slug, created_at
    ORDER BY created_at DESC
    LIMIT 20
  END
END

ENTITY posts
  title VARCHAR(200) REQUIRED
  slug VARCHAR(200) REQUIRED
  body TEXT REQUIRED
END`,
        },
        {
            name: 'Product Catalog',
            description: 'Product listing with price and inventory',
            tags: ['catalog', 'list'],
            code: `PAGE add_product
  TITLE "Add Product"
  HEADING "New Product"

  FORM product
    INPUT name TYPE text REQUIRED
    INPUT sku TYPE text REQUIRED
    INPUT price TYPE number REQUIRED
    INPUT stock TYPE number REQUIRED
    TEXTAREA description
    SUBMIT "Add Product"
  END

  ON SUBMIT product
    SAVE TO products
    SHOW "Product added successfully!"
  END
END

PAGE products
  TITLE "Product Catalog"
  HEADING "All Products"

  BUTTON "Add New Product" add_product

  LIST products
    SHOW name, sku, price, stock
    ORDER BY name ASC
    LIMIT 100
  END
END

ENTITY products
  name VARCHAR(200) REQUIRED
  sku VARCHAR(50) REQUIRED
  price DECIMAL(10,2) REQUIRED
  stock INT DEFAULT 0
  description TEXT
END`,
        },
        {
            name: 'Event Registration',
            description: 'Event sign-up with attendee tracking',
            tags: ['events', 'form'],
            code: `PAGE register_event
  TITLE "Event Registration"
  HEADING "Register for the Event"
  TEXT "Limited seats available. Register now!"

  FORM registration
    INPUT first_name TYPE text REQUIRED
    INPUT last_name TYPE text REQUIRED
    INPUT email TYPE email REQUIRED
    INPUT phone TYPE tel
    INPUT company VARCHAR
    SUBMIT "Register Now"
  END

  ON SUBMIT registration
    SAVE TO registrations
    SHOW "You're registered! Check your email for confirmation."
  END
END

PAGE attendees
  TITLE "Attendees"
  HEADING "Registered Attendees"

  LIST registrations
    SHOW first_name, last_name, email, company, created_at
    ORDER BY created_at DESC
    LIMIT 200
  END
END

ENTITY registrations
  first_name VARCHAR(100) REQUIRED
  last_name VARCHAR(100) REQUIRED
  email EMAIL REQUIRED
  phone VARCHAR(20)
  company VARCHAR(200)
END`,
        },
    ];

    const DOCS_SECTIONS = [
        {
            title: 'Pages',
            content: `A PAGE defines a single web page in your application. Each page transpiles to a PHP file.`,
            keywords: ['PAGE', 'END', 'TITLE'],
            example: `PAGE home
  TITLE "My App"
  # page content here
END`,
        },
        {
            title: 'Forms',
            content: 'FORM creates an HTML form with CSRF protection and server-side validation built in.',
            keywords: ['FORM', 'INPUT', 'TEXTAREA', 'SUBMIT'],
            example: `FORM contact
  INPUT name TYPE text REQUIRED
  INPUT email TYPE email REQUIRED
  TEXTAREA message REQUIRED
  SUBMIT "Send"
END`,
        },
        {
            title: 'Form Handlers',
            content: 'ON SUBMIT handles form submission. Use SAVE TO to persist data and SHOW to display messages.',
            keywords: ['ON', 'SUBMIT', 'SAVE', 'TO', 'SHOW', 'REDIRECT'],
            example: `ON SUBMIT contact
  SAVE TO contacts
  SHOW "Thank you!"
END

# Or redirect after save:
ON SUBMIT post
  SAVE TO posts
  REDIRECT list_posts
END`,
        },
        {
            title: 'Data Listings',
            content: 'LIST displays records from a database table in a sortable, paginated table.',
            keywords: ['LIST', 'SHOW', 'ORDER', 'BY', 'LIMIT', 'ASC', 'DESC'],
            example: `LIST contacts
  SHOW name, email, created_at
  ORDER BY created_at DESC
  LIMIT 20
END`,
        },
        {
            title: 'Entities (Database)',
            content: 'ENTITY defines a MySQL database table. All entities get id, created_at, and updated_at columns automatically.',
            keywords: ['ENTITY', 'VARCHAR', 'TEXT', 'INT', 'DECIMAL', 'BOOLEAN', 'DATE', 'TIMESTAMP', 'EMAIL'],
            example: `ENTITY contacts
  name VARCHAR(100) REQUIRED
  email EMAIL REQUIRED
  message TEXT REQUIRED
  score DECIMAL(5,2)
  active BOOLEAN DEFAULT 1
  joined_at TIMESTAMP DEFAULT NOW
END`,
        },
        {
            title: 'UI Elements',
            content: 'Add headings, paragraphs, buttons, and links to your pages.',
            keywords: ['HEADING', 'TEXT', 'BUTTON', 'LINK'],
            example: `HEADING "Welcome Back"
TEXT "Here's what's new today."
BUTTON "Get Started" dashboard
LINK "Learn more" about`,
        },
        {
            title: 'Input Types',
            content: 'Specify the HTML input type for proper validation and mobile keyboards.',
            keywords: ['TYPE'],
            example: `INPUT username TYPE text REQUIRED
INPUT email TYPE email REQUIRED
INPUT age TYPE number
INPUT website TYPE url
INPUT phone TYPE tel
INPUT birthday TYPE date
INPUT password TYPE password REQUIRED`,
        },
        {
            title: 'Comments',
            content: 'Use # or // for single-line comments. Comments are ignored by the transpiler.',
            keywords: [],
            example: `# This is a comment
PAGE home
  // Another comment style
  TITLE "Home"
END`,
        },
    ];

    class FlowScriptEditor {
        constructor() {
            this.textarea    = document.getElementById('editor');
            this.lineNumbers = document.getElementById('line-numbers');
            this.cursorPos   = document.getElementById('cursor-pos');
            this.footerLines = document.getElementById('footer-lines');
            this.autoRunEnabled = true;
            this.autoRunTimer = null;

            this.init();
        }

        init() {
            this.bindEvents();
            this.updateLineNumbers();
            this.loadFromStorage();
            this.buildExamples();
            this.buildDocs();
        }

        bindEvents() {
            this.textarea.addEventListener('input', () => {
                this.updateLineNumbers();
                this.saveToStorage();
                this.scheduleAutoRun();
            });

            this.textarea.addEventListener('scroll', () => {
                this.lineNumbers.scrollTop = this.textarea.scrollTop;
            });

            this.textarea.addEventListener('keydown', (e) => this.handleKeydown(e));

            this.textarea.addEventListener('keyup', () => this.updateCursorPos());
            this.textarea.addEventListener('click', () => this.updateCursorPos());
            this.textarea.addEventListener('mouseup', () => this.updateCursorPos());

            document.getElementById('btn-run').addEventListener('click', () => FlowScriptPreview.run());
            document.getElementById('btn-schema').addEventListener('click', () => FlowScriptPreview.showSchema());
            document.getElementById('btn-export').addEventListener('click', () => FlowScriptPreview.export());
            document.getElementById('btn-copy').addEventListener('click', () => this.copyCurrentOutput());
            document.getElementById('btn-example').addEventListener('click', () => this.showModal('examples'));
            document.getElementById('btn-docs').addEventListener('click', () => this.showModal('docs'));

            document.getElementById('btn-autorun').addEventListener('click', (e) => {
                this.autoRunEnabled = !this.autoRunEnabled;
                e.target.textContent = this.autoRunEnabled ? 'ON' : 'OFF';
                e.target.className = this.autoRunEnabled
                    ? 'text-indigo-400 hover:text-indigo-300 font-medium'
                    : 'text-gray-500 hover:text-gray-400 font-medium';
            });

            document.querySelectorAll('.tab-btn').forEach(btn => {
                btn.addEventListener('click', () => this.switchTab(btn.dataset.tab));
            });

            document.querySelectorAll('.modal-close').forEach(btn => {
                btn.addEventListener('click', () => this.closeModal(btn.dataset.modal));
            });

            document.querySelectorAll('.modal-overlay').forEach(overlay => {
                overlay.addEventListener('click', (e) => {
                    if (e.target === overlay) {
                        overlay.classList.add('hidden');
                    }
                });
            });

            document.addEventListener('keydown', (e) => {
                if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
                    e.preventDefault();
                    FlowScriptPreview.run();
                }
                if (e.key === 'Escape') {
                    document.querySelectorAll('.modal-overlay').forEach(m => m.classList.add('hidden'));
                }
            });

            document.getElementById('page-select').addEventListener('change', (e) => {
                FlowScriptPreview.showPage(e.target.value);
            });
        }

        handleKeydown(e) {
            if (e.key === 'Tab') {
                e.preventDefault();
                const start = this.textarea.selectionStart;
                const end   = this.textarea.selectionEnd;
                const value = this.textarea.value;

                if (e.shiftKey) {
                    const lineStart = value.lastIndexOf('\n', start - 1) + 1;
                    const line = value.substring(lineStart, start);
                    if (line.startsWith('    ')) {
                        this.textarea.value = value.substring(0, lineStart) + line.substring(4) + value.substring(end);
                        this.textarea.selectionStart = this.textarea.selectionEnd = start - 4;
                    } else if (line.startsWith('\t')) {
                        this.textarea.value = value.substring(0, lineStart) + line.substring(1) + value.substring(end);
                        this.textarea.selectionStart = this.textarea.selectionEnd = start - 1;
                    }
                } else {
                    this.textarea.value = value.substring(0, start) + '    ' + value.substring(end);
                    this.textarea.selectionStart = this.textarea.selectionEnd = start + 4;
                }

                this.textarea.dispatchEvent(new Event('input'));
            }

            if (e.key === 'Enter') {
                const pos   = this.textarea.selectionStart;
                const value = this.textarea.value;
                const lineStart = value.lastIndexOf('\n', pos - 1) + 1;
                const line = value.substring(lineStart, pos);
                const indent = line.match(/^(\s+)/)?.[1] || '';

                const trimmed = line.trimStart().toUpperCase();
                const indentTriggers = ['PAGE', 'FORM', 'ON SUBMIT', 'LIST', 'ENTITY', 'IF', 'THEN', 'ELSE'];
                const shouldIndent = indentTriggers.some(kw => trimmed.startsWith(kw)) && !trimmed.startsWith('END');

                if (shouldIndent) {
                    e.preventDefault();
                    const newIndent = indent + '  ';
                    const newValue = value.substring(0, pos) + '\n' + newIndent + value.substring(pos);
                    this.textarea.value = newValue;
                    this.textarea.selectionStart = this.textarea.selectionEnd = pos + 1 + newIndent.length;
                    this.textarea.dispatchEvent(new Event('input'));
                }
            }
        }

        updateLineNumbers() {
            const lines = this.textarea.value.split('\n');
            const count = lines.length;
            this.lineNumbers.textContent = Array.from({ length: count }, (_, i) => i + 1).join('\n');
            this.footerLines.textContent = `${count} line${count !== 1 ? 's' : ''}`;
        }

        updateCursorPos() {
            const pos   = this.textarea.selectionStart;
            const value = this.textarea.value;
            const before = value.substring(0, pos);
            const lines  = before.split('\n');
            const line   = lines.length;
            const col    = lines[lines.length - 1].length + 1;
            this.cursorPos.textContent = `Ln ${line}, Col ${col}`;
        }

        scheduleAutoRun() {
            if (!this.autoRunEnabled) return;
            clearTimeout(this.autoRunTimer);
            this.autoRunTimer = setTimeout(() => {
                if (typeof FlowScriptPreview !== 'undefined') FlowScriptPreview.run();
            }, 800);
        }

        getSource() {
            return this.textarea.value;
        }

        setSource(code) {
            this.textarea.value = code;
            this.updateLineNumbers();
            this.saveToStorage();
            if (typeof FlowScriptPreview !== 'undefined') {
                FlowScriptPreview.run();
            }
        }

        saveToStorage() {
            try {
                localStorage.setItem('flowscript_source', this.textarea.value);
            } catch (e) {}
        }

        loadFromStorage() {
            try {
                const saved = localStorage.getItem('flowscript_source');
                if (saved && saved.trim()) {
                    this.textarea.value = saved;
                    this.updateLineNumbers();
                } else {
                    this.setSource(EXAMPLES[0].code);
                    return;
                }
            } catch (e) {
                this.setSource(EXAMPLES[0].code);
            }
        }

        switchTab(tab) {
            document.querySelectorAll('.tab-btn').forEach(btn => {
                btn.classList.toggle('active', btn.dataset.tab === tab);
            });
            document.querySelectorAll('.tab-content').forEach(content => {
                content.classList.toggle('active', content.id === `tab-${tab}`);
            });

            const pageSelector = document.getElementById('page-selector');
            pageSelector.classList.toggle('hidden', tab !== 'pages');
        }

        copyCurrentOutput() {
            const activeTab = document.querySelector('.tab-btn.active')?.dataset.tab;
            let text = '';

            if (activeTab === 'php') {
                text = document.getElementById('php-output').textContent;
            } else if (activeTab === 'schema') {
                text = document.getElementById('schema-output').textContent;
            } else if (activeTab === 'preview') {
                text = FlowScriptPreview.lastHtml || '';
            }

            if (text) {
                navigator.clipboard.writeText(text).then(() => showToast('Copied to clipboard!', 'success'));
            }
        }

        showModal(name) {
            document.getElementById(`modal-${name}`).classList.remove('hidden');
        }

        closeModal(name) {
            document.getElementById(`modal-${name}`).classList.add('hidden');
        }

        buildExamples() {
            const list = document.getElementById('examples-list');
            EXAMPLES.forEach((ex, i) => {
                const card = document.createElement('div');
                card.className = 'example-card';
                card.innerHTML = `
                    <h3>${escapeHtml(ex.name)}</h3>
                    <p>${escapeHtml(ex.description)}</p>
                    <div class="mt-2 flex gap-1.5 flex-wrap">
                        ${ex.tags.map(t => `<span class="tag bg-indigo-900/50 text-indigo-300 border border-indigo-800">${escapeHtml(t)}</span>`).join('')}
                    </div>
                `;
                card.addEventListener('click', () => {
                    this.setSource(ex.code);
                    this.closeModal('examples');
                    showToast(`Loaded: ${ex.name}`, 'success');
                });
                list.appendChild(card);
            });
        }

        buildDocs() {
            const container = document.getElementById('docs-content');
            DOCS_SECTIONS.forEach(section => {
                const div = document.createElement('div');
                div.className = 'docs-section';
                div.innerHTML = `
                    <h3>${escapeHtml(section.title)}</h3>
                    <p>${escapeHtml(section.content)}</p>
                    ${section.keywords.length > 0
                        ? `<div class="flex flex-wrap gap-1.5 mb-3">${section.keywords.map(k => `<span class="docs-keyword">${escapeHtml(k)}</span>`).join('')}</div>`
                        : ''}
                    ${section.example
                        ? `<div class="docs-code">${escapeHtml(section.example)}</div>`
                        : ''}
                `;
                container.appendChild(div);
            });
        }
    }

    function escapeHtml(text) {
        return text
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;')
            .replace(/'/g, '&#039;');
    }

    function showToast(message, type = 'success') {
        const existing = document.querySelector('.toast');
        if (existing) existing.remove();

        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        toast.innerHTML = `
            <span>${type === 'success' ? '✓' : '✗'}</span>
            <span>${escapeHtml(message)}</span>
        `;
        document.body.appendChild(toast);

        setTimeout(() => toast.classList.add('show'), 10);
        setTimeout(() => {
            toast.classList.remove('show');
            setTimeout(() => toast.remove(), 300);
        }, 2500);
    }

    window.FlowScriptEditor = new FlowScriptEditor();
    window.showToast = showToast;
    window.escapeHtml = escapeHtml;

})();

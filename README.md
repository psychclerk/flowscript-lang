# ⚡ FlowScript MVP

A PHP-based pseudocode-to-PHP/HTML/CSS/JS transpiler with an integrated web IDE and automatic MySQL schema generation. Write natural English-like syntax and get production-ready, secure PHP applications.

---

## Features

- **Natural English Syntax** — Write `FORM contact` and `SAVE TO contacts` instead of PHP boilerplate
- **Real-time Web IDE** — Split-screen editor with live transpilation preview
- **Auto MySQL Schema** — `ENTITY` blocks generate `CREATE TABLE` statements automatically
- **Security by Default** — Every generated app includes CSRF tokens, prepared statements, and XSS-encoded output
- **Zero Config Start** — Get running in seconds, no build tools required

---

## Quick Start

### Requirements
- PHP 8.2+
- Composer
- MySQL 8.0+ (for generated apps)

### Installation

```bash
git clone <repository-url> flowscript
cd flowscript
composer install
cp .env.example .env
# Edit .env with your database credentials
php -S localhost:8080 public/index.php
```

Open http://localhost:8080 to launch the IDE.

---

## FlowScript Language

### Pages

```
PAGE home
  TITLE "My Application"
  HEADING "Welcome!"
  TEXT "This is a paragraph."
END
```

### Forms

```
PAGE contact
  FORM contact
    INPUT name TYPE text REQUIRED
    INPUT email TYPE email REQUIRED
    TEXTAREA message REQUIRED
    SUBMIT "Send Message"
  END

  ON SUBMIT contact
    SAVE TO contacts
    SHOW "Thank you for your message!"
  END
END
```

### Data Listings

```
PAGE list_contacts
  TITLE "All Contacts"
  LIST contacts
    SHOW name, email, created_at
    ORDER BY created_at DESC
    LIMIT 20
  END
END
```

### Database Entities

```
ENTITY contacts
  name    VARCHAR(100) REQUIRED
  email   EMAIL        REQUIRED
  message TEXT
  score   DECIMAL(5,2)
  active  BOOLEAN      DEFAULT 1
  joined  TIMESTAMP    DEFAULT NOW
END
```

### UI Elements

```
HEADING "Section Title"
TEXT "Some paragraph text."
BUTTON "Click Me" target_page
LINK "Read more" about_page
```

### Redirects

```
ON SUBMIT post_form
  SAVE TO posts
  REDIRECT list_posts
END
```

---

## Language Reference

### Keywords

| Keyword | Description |
|---------|-------------|
| `PAGE` | Define a web page |
| `TITLE` | Set the page `<title>` and `<h1>` |
| `END` | Close a block |
| `ENTITY` | Define a database table |
| `FORM` | Define a form |
| `INPUT` | Text/email/number/etc. input field |
| `TEXTAREA` | Multi-line text input |
| `SUBMIT` | Form submit button label |
| `ON SUBMIT` | Handle form submission |
| `SAVE TO` | Insert form data into a table |
| `SHOW` | Display a success message |
| `REDIRECT` | Redirect to another page |
| `LIST` | Display records from a table |
| `SHOW` (in LIST) | Specify columns to display |
| `ORDER BY` | Sort direction |
| `LIMIT` | Maximum records to show |
| `HEADING` | `<h2>` element |
| `TEXT` | `<p>` element |
| `BUTTON` | Link-styled button |
| `LINK` | Anchor link |

### Input Types

`text` `email` `password` `number` `date` `tel` `url` `search`

### Field Types (ENTITY)

| Type | MySQL Type | Notes |
|------|-----------|-------|
| `VARCHAR(n)` | `VARCHAR(n)` | Variable length string |
| `TEXT` | `TEXT` | Long-form text |
| `INT` | `INT` | Integer |
| `DECIMAL(p,s)` | `DECIMAL(p,s)` | Decimal number |
| `BOOLEAN` | `TINYINT(1)` | True/false |
| `DATE` | `DATE` | Date only |
| `DATETIME` | `DATETIME` | Date and time |
| `TIMESTAMP` | `TIMESTAMP` | Auto-updated timestamp |
| `EMAIL` | `VARCHAR(255)` | Email with validation |

### Field Modifiers

| Modifier | Effect |
|----------|--------|
| `REQUIRED` | `NOT NULL` in SQL, `required` in HTML, server-side validation |
| `DEFAULT value` | Sets column default |
| `DEFAULT NOW` | Sets `DEFAULT CURRENT_TIMESTAMP` |

---

## Generated Output

For each `PAGE`, FlowScript generates a `{pagename}.php` file containing:

- Complete HTML page with Tailwind CSS
- PHP form handling with CSRF protection
- Server-side input validation
- Prepared statement database queries
- XSS-safe output encoding
- Error and success message display

For each `ENTITY`, a MySQL `CREATE TABLE` statement is generated with:
- `id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY`
- All defined columns
- `created_at` and `updated_at` timestamps
- Indexes on `_id` suffix columns and `email` fields
- `ENGINE=InnoDB DEFAULT CHARSET=utf8mb4`

---

## Security Features

All generated code is **secure by default**:

| Threat | Protection |
|--------|-----------|
| CSRF | Session-based tokens on every form |
| XSS | `htmlspecialchars()` on all output |
| SQL Injection | PDO prepared statements exclusively |
| Open Redirect | Only relative paths allowed |
| Column Injection | `Sanitizer::identifier()` validation |

---

## API Endpoints

The IDE communicates with these JSON endpoints:

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/api/transpile` | Transpile FlowScript → PHP + schema |
| `POST` | `/api/schema` | Generate MySQL DDL only |
| `POST` | `/api/preview` | Get HTML preview |
| `GET` | `/api/health` | Health check |

### Example Request

```bash
curl -X POST http://localhost:8080/api/transpile \
  -H 'Content-Type: application/json' \
  -d '{"source": "PAGE home\n  TITLE \"Hello\"\nEND"}'
```

---

## Running Tests

```bash
composer install
./vendor/bin/phpunit
```

---

## Project Structure

```
flowscript/
├── src/
│   ├── Parser/
│   │   ├── Lexer.php           # Tokenizer
│   │   ├── Token.php           # Token constants
│   │   ├── Parser.php          # Recursive descent parser
│   │   └── AST/                # AST node classes
│   ├── Transpiler/
│   │   ├── Transpiler.php      # Orchestrates generation
│   │   ├── PhpGenerator.php    # PHP + HTML output
│   │   └── TranspileResult.php # Result value object
│   ├── Schema/
│   │   ├── SchemaExtractor.php # Pulls ENTITY nodes from AST
│   │   └── MySqlGenerator.php  # Generates DDL
│   ├── Security/
│   │   ├── Sanitizer.php       # XSS helpers
│   │   ├── CsrfToken.php       # CSRF token management
│   │   └── PreparedStatement.php # Safe query builder
│   ├── Database/
│   │   └── Connection.php      # PDO singleton
│   ├── Controller/
│   │   └── ApiController.php   # REST API endpoints
│   └── Exceptions/             # Custom exceptions
├── ide/
│   ├── index.html              # Web IDE
│   ├── css/ide.css             # IDE styles
│   └── js/
│       ├── api.js              # API client
│       ├── editor.js           # Editor + examples + docs
│       └── preview.js          # Output rendering
├── public/
│   └── index.php               # Entry point + routing
├── config/
│   ├── app.php                 # App configuration
│   └── database.php            # DB configuration
├── tests/
│   ├── Parser/LexerTest.php
│   ├── Parser/ParserTest.php
│   ├── Schema/SchemaExtractorTest.php
│   └── Transpiler/PhpGeneratorTest.php
├── composer.json
├── phpunit.xml
└── .env.example
```

---

## Roadmap (Post-MVP)

- [ ] Entity relationships (`BELONGS TO`, `HAS MANY`)
- [ ] Authentication (`AUTH LOGIN`, `PROTECT PAGE`)
- [ ] Component reuse (`INCLUDE`, `COMPONENT`)
- [ ] REST API generation (`API GET`, `API POST`)
- [ ] File uploads
- [ ] Pagination for list views
- [ ] Dark/light mode in preview
- [ ] Multi-file project download as ZIP
- [ ] Monaco editor integration for richer syntax highlighting

---

## License

MIT

<?php

declare(strict_types=1);

namespace FlowScript\Transpiler;

use FlowScript\Parser\AST\{
    ButtonNode,
    EntityFieldNode,
    EntityNode,
    FormNode,
    HeadingNode,
    InputNode,
    LinkNode,
    ListNode,
    OnSubmitNode,
    PageNode,
    ProgramNode,
    RedirectStatementNode,
    SaveStatementNode,
    ShowStatementNode,
    TextNode,
    Visitor
};

class PhpGenerator implements Visitor
{
    /** @var array<string, string> */
    private array $pages = [];

    private ?PageNode $currentPage = null;

    /** @return array<string, string> */
    public function generate(ProgramNode $program): array
    {
        $this->pages = [];
        $program->accept($this);
        return $this->pages;
    }

    public function visitProgram(ProgramNode $node): mixed
    {
        foreach ($node->children as $child) {
            $child->accept($this);
        }
        return null;
    }

    public function visitPage(PageNode $node): mixed
    {
        $this->currentPage = $node;
        $filename          = strtolower($node->name) . '.php';
        $this->pages[$filename] = $this->buildPagePhp($node);
        $this->currentPage = null;
        return null;
    }

    private function buildPagePhp(PageNode $page): string
    {
        $handlers = $page->getSubmitHandlers();
        $forms    = $page->getForms();
        $lists    = $page->getLists();
        $title    = $page->title ?? ucwords(str_replace('_', ' ', $page->name));

        $php = "<?php\ndeclare(strict_types=1);\n\n";
        $php .= "require_once __DIR__ . '/../bootstrap.php';\n\n";
        $php .= "session_start();\n\n";

        $php .= "\$errors = [];\n";
        $php .= "\$success = '';\n\n";

        foreach ($handlers as $handler) {
            $php .= $this->buildSubmitHandler($handler, $forms);
        }

        foreach ($lists as $list) {
            $php .= $this->buildListQuery($list);
        }

        $php .= "?>\n";
        $php .= $this->buildHtmlWrapper($page, $title);

        return $php;
    }

    private function buildSubmitHandler(OnSubmitNode $handler, array $forms): string
    {
        $formName = $handler->formName;
        $php      = "if (\$_SERVER['REQUEST_METHOD'] === 'POST' && isset(\$_POST['_form']) && \$_POST['_form'] === " . var_export($formName, true) . ") {\n";
        $php     .= "    if (!\\FlowScript\\Security\\CsrfToken::validate(" . var_export($formName, true) . ", \$_POST['_csrf_' . " . var_export($formName, true) . "] ?? '')) {\n";
        $php     .= "        \$errors[] = 'Invalid security token. Please try again.';\n";
        $php     .= "    } else {\n";

        $form = $this->findForm($forms, $formName);
        if ($form !== null) {
            $php .= $this->buildValidation($form);
        }

        $php .= "        if (empty(\$errors)) {\n";

        foreach ($handler->statements as $stmt) {
            if ($stmt instanceof SaveStatementNode) {
                $php .= $this->buildSaveStatement($stmt, $form);
            } elseif ($stmt instanceof ShowStatementNode) {
                $php .= "            \$success = " . var_export($stmt->message, true) . ";\n";
            } elseif ($stmt instanceof RedirectStatementNode) {
                $target = strtolower($stmt->target) . '.php';
                $php   .= "            header('Location: " . $target . "');\n";
                $php   .= "            exit;\n";
            }
        }

        $php .= "        }\n";
        $php .= "    }\n";
        $php .= "}\n\n";

        return $php;
    }

    private function buildValidation(FormNode $form): string
    {
        $php = '';
        foreach ($form->inputs as $input) {
            if ($input->required) {
                $fieldName = var_export($input->name, true);
                $php      .= "        if (empty(trim(\$_POST[{$fieldName}] ?? ''))) {\n";
                $php      .= "            \$errors[] = " . var_export(ucwords(str_replace('_', ' ', $input->name)) . ' is required.', true) . ";\n";
                $php      .= "        }\n";
            }
            if ($input->inputType === 'email') {
                $fieldName = var_export($input->name, true);
                $php      .= "        if (!empty(\$_POST[{$fieldName}]) && !filter_var(\$_POST[{$fieldName}], FILTER_VALIDATE_EMAIL)) {\n";
                $php      .= "            \$errors[] = " . var_export(ucwords(str_replace('_', ' ', $input->name)) . ' must be a valid email address.', true) . ";\n";
                $php      .= "        }\n";
            }
        }
        return $php;
    }

    private function buildSaveStatement(SaveStatementNode $stmt, ?FormNode $form): string
    {
        if ($form === null) {
            return '';
        }

        $entity  = strtolower($stmt->entity);
        $php     = "            try {\n";
        $php    .= "                \$db = \\FlowScript\\Database\\Connection::getInstance();\n";
        $php    .= "                \$ps = new \\FlowScript\\Security\\PreparedStatement(\$db);\n";
        $php    .= "                \$ps->insert(" . var_export($entity, true) . ", [\n";

        foreach ($form->inputs as $input) {
            $colName = strtolower($input->name);
            $varName = var_export($input->name, true);
            $php    .= "                    " . var_export($colName, true) . " => htmlspecialchars(trim(\$_POST[{$varName}] ?? ''), ENT_QUOTES, 'UTF-8'),\n";
        }

        $php .= "                ]);\n";
        $php .= "            } catch (\\Exception \$e) {\n";
        $php .= "                \$errors[] = 'Failed to save data. Please try again.';\n";
        $php .= "            }\n";

        return $php;
    }

    private function buildListQuery(ListNode $list): string
    {
        $entity   = strtolower($list->entity);
        $varName  = '$' . lcfirst($list->entity) . 'Records';
        $php      = "{$varName} = [];\n";
        $php     .= "try {\n";
        $php     .= "    \$db = \\FlowScript\\Database\\Connection::getInstance();\n";
        $php     .= "    \$ps = new \\FlowScript\\Security\\PreparedStatement(\$db);\n";
        $php     .= "    {$varName} = \$ps->select(\n";
        $php     .= "        " . var_export($entity, true) . ",\n";
        $php     .= "        [],\n";
        $php     .= "        " . var_export($list->columns, true) . ",\n";
        $php     .= "        " . var_export($list->orderBy, true) . ",\n";
        $php     .= "        " . var_export($list->orderDir, true) . ",\n";
        $php     .= "        " . var_export($list->limit, true) . "\n";
        $php     .= "    );\n";
        $php     .= "} catch (\\Exception \$e) {\n";
        $php     .= "    \$errors[] = 'Failed to load records.';\n";
        $php     .= "}\n\n";

        return $php;
    }

    private function buildHtmlWrapper(PageNode $page, string $title): string
    {
        $html = $this->buildHtmlTop($title);
        $html .= "<?php if (!empty(\$errors)): ?>\n";
        $html .= "<div class=\"bg-red-50 border border-red-200 text-red-800 rounded-lg p-4 mb-6\">\n";
        $html .= "    <ul class=\"list-disc list-inside space-y-1\">\n";
        $html .= "        <?php foreach (\$errors as \$error): ?>\n";
        $html .= "        <li><?= htmlspecialchars(\$error, ENT_QUOTES, 'UTF-8') ?></li>\n";
        $html .= "        <?php endforeach; ?>\n";
        $html .= "    </ul>\n";
        $html .= "</div>\n";
        $html .= "<?php endif; ?>\n\n";
        $html .= "<?php if (!empty(\$success)): ?>\n";
        $html .= "<div class=\"bg-green-50 border border-green-200 text-green-800 rounded-lg p-4 mb-6\">\n";
        $html .= "    <?= htmlspecialchars(\$success, ENT_QUOTES, 'UTF-8') ?>\n";
        $html .= "</div>\n";
        $html .= "<?php endif; ?>\n\n";

        foreach ($page->body as $node) {
            if ($node instanceof PageNode) {
                continue;
            }
            $html .= $this->renderBodyNode($node);
        }

        $html .= $this->buildHtmlBottom();

        return $html;
    }

    private function renderBodyNode(object $node): string
    {
        return match(true) {
            $node instanceof FormNode          => $this->renderForm($node),
            $node instanceof ListNode          => $this->renderList($node),
            $node instanceof HeadingNode       => $this->renderHeading($node),
            $node instanceof TextNode          => $this->renderText($node),
            $node instanceof ButtonNode        => $this->renderButton($node),
            $node instanceof LinkNode          => $this->renderLink($node),
            $node instanceof OnSubmitNode      => '',
            default                            => '',
        };
    }

    private function renderForm(FormNode $form): string
    {
        $formName = htmlspecialchars($form->name, ENT_QUOTES, 'UTF-8');
        $html     = "<form method=\"POST\" action=\"\" class=\"space-y-4\" novalidate>\n";
        $html    .= "    <input type=\"hidden\" name=\"_form\" value=\"{$formName}\">\n";
        $html    .= "    <?= \\FlowScript\\Security\\CsrfToken::getHiddenInput(" . var_export($form->name, true) . ") ?>\n\n";

        foreach ($form->inputs as $input) {
            $html .= $this->renderInput($input);
        }

        $submitLabel = htmlspecialchars($form->submitLabel, ENT_QUOTES, 'UTF-8');
        $html .= "    <button type=\"submit\" class=\"w-full bg-indigo-600 text-white font-semibold py-2.5 px-4 rounded-lg hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:ring-offset-2 transition-colors\">\n";
        $html .= "        {$submitLabel}\n";
        $html .= "    </button>\n";
        $html .= "</form>\n\n";

        return $html;
    }

    private function renderInput(InputNode $input): string
    {
        $label       = htmlspecialchars($input->getLabel(), ENT_QUOTES, 'UTF-8');
        $name        = htmlspecialchars($input->name, ENT_QUOTES, 'UTF-8');
        $inputType   = htmlspecialchars($input->inputType, ENT_QUOTES, 'UTF-8');
        $required    = $input->required ? ' required' : '';
        $ariaRequired = $input->required ? ' aria-required="true"' : '';
        $varName     = var_export($input->name, true);

        $html = "    <div class=\"space-y-1\">\n";
        $html .= "        <label for=\"{$name}\" class=\"block text-sm font-medium text-gray-700\">{$label}";
        if ($input->required) {
            $html .= " <span class=\"text-red-500\">*</span>";
        }
        $html .= "</label>\n";

        if ($input->isTextarea) {
            $html .= "        <textarea id=\"{$name}\" name=\"{$name}\"{$required}{$ariaRequired}\n";
            $html .= "            class=\"w-full rounded-lg border border-gray-300 px-3 py-2 text-sm shadow-sm focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 resize-y min-h-[100px]\"\n";
            $html .= "            placeholder=\"Enter {$label}\">";
            $html .= "<?= htmlspecialchars(\$_POST[{$varName}] ?? '', ENT_QUOTES, 'UTF-8') ?>";
            $html .= "</textarea>\n";
        } else {
            $html .= "        <input type=\"{$inputType}\" id=\"{$name}\" name=\"{$name}\"{$required}{$ariaRequired}\n";
            $html .= "            value=\"<?= htmlspecialchars(\$_POST[{$varName}] ?? '', ENT_QUOTES, 'UTF-8') ?>\"\n";
            $html .= "            class=\"w-full rounded-lg border border-gray-300 px-3 py-2 text-sm shadow-sm focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500\"\n";
            $html .= "            placeholder=\"Enter {$label}\">\n";
        }

        $html .= "    </div>\n\n";

        return $html;
    }

    private function renderList(ListNode $list): string
    {
        $entity   = strtolower($list->entity);
        $varName  = '$' . lcfirst($list->entity) . 'Records';
        $columns  = $list->columns;

        $html  = "<div class=\"overflow-x-auto rounded-lg border border-gray-200 shadow-sm\">\n";
        $html .= "    <table class=\"min-w-full divide-y divide-gray-200\">\n";
        $html .= "        <thead class=\"bg-gray-50\">\n";
        $html .= "            <tr>\n";

        if (!empty($columns)) {
            foreach ($columns as $col) {
                $header = ucwords(str_replace('_', ' ', $col));
                $html  .= "                <th class=\"px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider\">" . htmlspecialchars($header, ENT_QUOTES, 'UTF-8') . "</th>\n";
            }
        } else {
            $html .= "                <th class=\"px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider\">ID</th>\n";
            $html .= "                <th class=\"px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider\">Created At</th>\n";
        }

        $html .= "            </tr>\n";
        $html .= "        </thead>\n";
        $html .= "        <tbody class=\"bg-white divide-y divide-gray-200\">\n";
        $html .= "        <?php foreach ({$varName} as \$row): ?>\n";
        $html .= "            <tr class=\"hover:bg-gray-50 transition-colors\">\n";

        if (!empty($columns)) {
            foreach ($columns as $col) {
                $colVar = var_export($col, true);
                $html  .= "                <td class=\"px-6 py-4 whitespace-nowrap text-sm text-gray-900\"><?= htmlspecialchars((string)(\$row[{$colVar}] ?? ''), ENT_QUOTES, 'UTF-8') ?></td>\n";
            }
        } else {
            $html .= "                <td class=\"px-6 py-4 whitespace-nowrap text-sm text-gray-900\"><?= htmlspecialchars((string)(\$row['id'] ?? ''), ENT_QUOTES, 'UTF-8') ?></td>\n";
            $html .= "                <td class=\"px-6 py-4 whitespace-nowrap text-sm text-gray-900\"><?= htmlspecialchars((string)(\$row['created_at'] ?? ''), ENT_QUOTES, 'UTF-8') ?></td>\n";
        }

        $html .= "            </tr>\n";
        $html .= "        <?php endforeach; ?>\n";
        $html .= "        <?php if (empty({$varName})): ?>\n";
        $html .= "            <tr>\n";
        $colSpan = !empty($columns) ? count($columns) : 2;
        $html .= "                <td colspan=\"{$colSpan}\" class=\"px-6 py-8 text-center text-sm text-gray-500\">No records found.</td>\n";
        $html .= "            </tr>\n";
        $html .= "        <?php endif; ?>\n";
        $html .= "        </tbody>\n";
        $html .= "    </table>\n";
        $html .= "</div>\n\n";

        return $html;
    }

    private function renderHeading(HeadingNode $node): string
    {
        $tag  = 'h' . $node->level;
        $text = htmlspecialchars($node->text, ENT_QUOTES, 'UTF-8');
        return "<{$tag} class=\"text-2xl font-bold text-gray-900 mb-4\">{$text}</{$tag}>\n\n";
    }

    private function renderText(TextNode $node): string
    {
        $text = htmlspecialchars($node->content, ENT_QUOTES, 'UTF-8');
        return "<p class=\"text-gray-600 mb-4\">{$text}</p>\n\n";
    }

    private function renderButton(ButtonNode $node): string
    {
        $label = htmlspecialchars($node->label, ENT_QUOTES, 'UTF-8');
        if ($node->target !== null) {
            $href = htmlspecialchars(strtolower($node->target) . '.php', ENT_QUOTES, 'UTF-8');
            return "<a href=\"{$href}\" class=\"inline-block bg-indigo-600 text-white font-semibold py-2.5 px-6 rounded-lg hover:bg-indigo-700 transition-colors mb-4\">{$label}</a>\n\n";
        }
        return "<button type=\"button\" class=\"bg-indigo-600 text-white font-semibold py-2.5 px-6 rounded-lg hover:bg-indigo-700 transition-colors mb-4\">{$label}</button>\n\n";
    }

    private function renderLink(LinkNode $node): string
    {
        $label  = htmlspecialchars($node->label, ENT_QUOTES, 'UTF-8');
        $target = htmlspecialchars(strtolower($node->target) . '.php', ENT_QUOTES, 'UTF-8');
        return "<a href=\"{$target}\" class=\"text-indigo-600 hover:text-indigo-800 underline\">{$label}</a>\n\n";
    }

    private function buildHtmlTop(string $title): string
    {
        $safeTitle = htmlspecialchars($title, ENT_QUOTES, 'UTF-8');
        return <<<HTML
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{$safeTitle}</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap">
    <style>body { font-family: 'Inter', sans-serif; }</style>
</head>
<body class="bg-gray-50 min-h-screen">
<div class="max-w-4xl mx-auto px-4 py-8">
    <h1 class="text-3xl font-bold text-gray-900 mb-8">{$safeTitle}</h1>

HTML;
    }

    private function buildHtmlBottom(): string
    {
        return <<<HTML
</div>
</body>
</html>

HTML;
    }

    private function findForm(array $forms, string $name): ?FormNode
    {
        foreach ($forms as $form) {
            if ($form->name === $name) {
                return $form;
            }
        }
        return null;
    }

    public function visitEntity(EntityNode $node): mixed { return null; }
    public function visitForm(FormNode $node): mixed { return null; }
    public function visitInput(InputNode $node): mixed { return null; }
    public function visitList(ListNode $node): mixed { return null; }
    public function visitOnSubmit(OnSubmitNode $node): mixed { return null; }
    public function visitSaveStatement(SaveStatementNode $node): mixed { return null; }
    public function visitShowStatement(ShowStatementNode $node): mixed { return null; }
    public function visitRedirectStatement(RedirectStatementNode $node): mixed { return null; }
    public function visitHeading(HeadingNode $node): mixed { return null; }
    public function visitText(TextNode $node): mixed { return null; }
    public function visitButton(ButtonNode $node): mixed { return null; }
    public function visitLink(LinkNode $node): mixed { return null; }
    public function visitEntityField(EntityFieldNode $node): mixed { return null; }
}

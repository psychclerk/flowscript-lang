<?php

declare(strict_types=1);

namespace FlowScript\Schema;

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

class SchemaExtractor implements Visitor
{
    /** @var EntityNode[] */
    private array $entities = [];

    /** @return EntityNode[] */
    public function extract(ProgramNode $program): array
    {
        $this->entities = [];
        $program->accept($this);
        return $this->entities;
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
        return null;
    }

    public function visitEntity(EntityNode $node): mixed
    {
        $this->entities[] = $node;
        return null;
    }

    public function visitForm(FormNode $node): mixed
    {
        return null;
    }

    public function visitInput(InputNode $node): mixed
    {
        return null;
    }

    public function visitList(ListNode $node): mixed
    {
        return null;
    }

    public function visitOnSubmit(OnSubmitNode $node): mixed
    {
        return null;
    }

    public function visitSaveStatement(SaveStatementNode $node): mixed
    {
        return null;
    }

    public function visitShowStatement(ShowStatementNode $node): mixed
    {
        return null;
    }

    public function visitRedirectStatement(RedirectStatementNode $node): mixed
    {
        return null;
    }

    public function visitHeading(HeadingNode $node): mixed
    {
        return null;
    }

    public function visitText(TextNode $node): mixed
    {
        return null;
    }

    public function visitButton(ButtonNode $node): mixed
    {
        return null;
    }

    public function visitLink(LinkNode $node): mixed
    {
        return null;
    }

    public function visitEntityField(EntityFieldNode $node): mixed
    {
        return null;
    }
}

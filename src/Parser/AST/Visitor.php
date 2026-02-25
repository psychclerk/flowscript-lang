<?php

declare(strict_types=1);

namespace FlowScript\Parser\AST;

interface Visitor
{
    public function visitProgram(ProgramNode $node): mixed;
    public function visitPage(PageNode $node): mixed;
    public function visitEntity(EntityNode $node): mixed;
    public function visitForm(FormNode $node): mixed;
    public function visitInput(InputNode $node): mixed;
    public function visitList(ListNode $node): mixed;
    public function visitOnSubmit(OnSubmitNode $node): mixed;
    public function visitSaveStatement(SaveStatementNode $node): mixed;
    public function visitShowStatement(ShowStatementNode $node): mixed;
    public function visitRedirectStatement(RedirectStatementNode $node): mixed;
    public function visitHeading(HeadingNode $node): mixed;
    public function visitText(TextNode $node): mixed;
    public function visitButton(ButtonNode $node): mixed;
    public function visitLink(LinkNode $node): mixed;
    public function visitEntityField(EntityFieldNode $node): mixed;
}

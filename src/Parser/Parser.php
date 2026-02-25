<?php

declare(strict_types=1);

namespace FlowScript\Parser;

use FlowScript\Exceptions\ParseException;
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
    TextNode
};

class Parser
{
    /** @var Token[] */
    private array $tokens = [];
    private int   $pos    = 0;

    public function parse(string $source): ProgramNode
    {
        $lexer        = new Lexer($source);
        $this->tokens = $lexer->tokenize();
        $this->pos    = 0;

        return $this->parseProgram();
    }

    private function parseProgram(): ProgramNode
    {
        $program = new ProgramNode();

        while (!$this->current()->is(Token::EOF)) {
            $this->skipNewlines();

            if ($this->current()->is(Token::EOF)) {
                break;
            }

            if ($this->current()->is(Token::PAGE)) {
                $program->addChild($this->parsePage());
            } elseif ($this->current()->is(Token::ENTITY)) {
                $program->addChild($this->parseEntity());
            } else {
                $this->advance();
            }
        }

        return $program;
    }

    private function parsePage(): PageNode
    {
        $line = $this->current()->line;
        $this->consume(Token::PAGE);
        $name = $this->consume(Token::IDENTIFIER)->value;

        $node       = new PageNode($line);
        $node->name = $name;
        $this->skipNewlines();

        while (!$this->current()->is(Token::END, Token::EOF)) {
            $this->skipNewlines();

            if ($this->current()->is(Token::END, Token::EOF)) {
                break;
            }

            if ($this->current()->is(Token::TITLE)) {
                $this->advance();
                $node->title = $this->consume(Token::STRING)->value;
                $this->skipNewlines();
                continue;
            }

            $child = $this->parsePageBody();
            if ($child !== null) {
                $node->addBodyNode($child);
            }
        }

        if ($this->current()->is(Token::END)) {
            $this->advance();
        }

        return $node;
    }

    private function parsePageBody(): ?object
    {
        $token = $this->current();

        return match(true) {
            $token->is(Token::FORM)     => $this->parseForm(),
            $token->is(Token::LIST_KW)  => $this->parseList(),
            $token->is(Token::ON)       => $this->parseOnSubmit(),
            $token->is(Token::HEADING)  => $this->parseHeading(),
            $token->is(Token::TEXT)     => $this->parseTextNode(),
            $token->is(Token::BUTTON)   => $this->parseButton(),
            $token->is(Token::LINK)     => $this->parseLinkNode(),
            $token->is(Token::NEWLINE)  => $this->skipAndReturnNull(),
            default                     => $this->skipAndReturnNull(),
        };
    }

    private function parseForm(): FormNode
    {
        $line = $this->current()->line;
        $this->consume(Token::FORM);
        $name = $this->consume(Token::IDENTIFIER)->value;

        $form       = new FormNode($line);
        $form->name = $name;
        $this->skipNewlines();

        while (!$this->current()->is(Token::END, Token::EOF)) {
            $this->skipNewlines();

            if ($this->current()->is(Token::END, Token::EOF)) {
                break;
            }

            if ($this->current()->is(Token::INPUT)) {
                $form->addInput($this->parseInput(false));
            } elseif ($this->current()->is(Token::TEXTAREA)) {
                $form->addInput($this->parseInput(true));
            } elseif ($this->current()->is(Token::SUBMIT)) {
                $this->advance();
                if ($this->current()->is(Token::STRING)) {
                    $form->submitLabel = $this->advance()->value;
                }
                $this->skipNewlines();
            } else {
                $this->advance();
            }
        }

        if ($this->current()->is(Token::END)) {
            $this->advance();
        }

        return $form;
    }

    private function parseInput(bool $isTextarea): InputNode
    {
        $line = $this->current()->line;
        $this->advance();
        $name = $this->consume(Token::IDENTIFIER)->value;

        $input             = new InputNode($line);
        $input->name       = $name;
        $input->isTextarea = $isTextarea;

        while (!$this->current()->is(Token::NEWLINE, Token::EOF, Token::END, Token::INPUT, Token::TEXTAREA, Token::SUBMIT)) {
            if ($this->current()->is(Token::TYPE)) {
                $this->advance();
                $input->inputType = $this->advance()->value;
            } elseif ($this->current()->is(Token::REQUIRED)) {
                $input->required = true;
                $this->advance();
            } elseif ($this->current()->is(Token::DEFAULT_KW)) {
                $this->advance();
                $input->defaultValue = $this->advance()->value;
            } else {
                $this->advance();
            }
        }

        $this->skipNewlines();
        return $input;
    }

    private function parseList(): ListNode
    {
        $line = $this->current()->line;
        $this->consume(Token::LIST_KW);
        $entity = $this->consume(Token::IDENTIFIER)->value;

        $listNode         = new ListNode($line);
        $listNode->entity = $entity;
        $this->skipNewlines();

        while (!$this->current()->is(Token::END, Token::EOF)) {
            $this->skipNewlines();

            if ($this->current()->is(Token::END, Token::EOF)) {
                break;
            }

            if ($this->current()->is(Token::SHOW)) {
                $this->advance();
                $listNode->columns = $this->parseIdentifierList();
            } elseif ($this->current()->is(Token::ORDER)) {
                $this->advance();
                if ($this->current()->is(Token::BY)) {
                    $this->advance();
                }
                $listNode->orderBy = $this->advance()->value;
                if ($this->current()->is(Token::ASC)) {
                    $listNode->orderDir = 'ASC';
                    $this->advance();
                } elseif ($this->current()->is(Token::DESC)) {
                    $listNode->orderDir = 'DESC';
                    $this->advance();
                }
            } elseif ($this->current()->is(Token::LIMIT)) {
                $this->advance();
                $listNode->limit = (int) $this->consume(Token::NUMBER)->value;
            } else {
                $this->advance();
            }

            $this->skipNewlines();
        }

        if ($this->current()->is(Token::END)) {
            $this->advance();
        }

        return $listNode;
    }

    private function parseOnSubmit(): OnSubmitNode
    {
        $line = $this->current()->line;
        $this->consume(Token::ON);
        $this->consume(Token::SUBMIT);
        $formName = $this->consume(Token::IDENTIFIER)->value;

        $handler           = new OnSubmitNode($line);
        $handler->formName = $formName;
        $this->skipNewlines();

        while (!$this->current()->is(Token::END, Token::EOF)) {
            $this->skipNewlines();

            if ($this->current()->is(Token::END, Token::EOF)) {
                break;
            }

            $stmt = $this->parseStatement();
            if ($stmt !== null) {
                $handler->addStatement($stmt);
            }
        }

        if ($this->current()->is(Token::END)) {
            $this->advance();
        }

        return $handler;
    }

    private function parseStatement(): ?object
    {
        $token = $this->current();

        if ($token->is(Token::SAVE)) {
            $line = $token->line;
            $this->advance();
            if ($this->current()->is(Token::TO)) {
                $this->advance();
            }
            $entity = $this->consume(Token::IDENTIFIER)->value;
            $stmt         = new SaveStatementNode($line);
            $stmt->entity = $entity;
            $this->skipNewlines();
            return $stmt;
        }

        if ($token->is(Token::SHOW)) {
            $line = $token->line;
            $this->advance();
            $stmt = new ShowStatementNode($line);
            if ($this->current()->is(Token::STRING)) {
                $stmt->message = $this->advance()->value;
            } else {
                $fields              = $this->parseIdentifierList();
                $stmt->fields        = $fields;
                $stmt->isFieldList   = true;
            }
            $this->skipNewlines();
            return $stmt;
        }

        if ($token->is(Token::REDIRECT)) {
            $line = $token->line;
            $this->advance();
            $stmt         = new RedirectStatementNode($line);
            $stmt->target = $this->advance()->value;
            $this->skipNewlines();
            return $stmt;
        }

        $this->advance();
        return null;
    }

    private function parseHeading(): HeadingNode
    {
        $line = $this->current()->line;
        $this->advance();
        $node        = new HeadingNode($line);
        $node->text  = $this->consume(Token::STRING)->value;
        $node->level = 2;
        $this->skipNewlines();
        return $node;
    }

    private function parseTextNode(): TextNode
    {
        $line = $this->current()->line;
        $this->advance();
        $node          = new TextNode($line);
        $node->content = $this->consume(Token::STRING)->value;
        $this->skipNewlines();
        return $node;
    }

    private function parseButton(): ButtonNode
    {
        $line = $this->current()->line;
        $this->advance();
        $node        = new ButtonNode($line);
        $node->label = $this->consume(Token::STRING)->value;
        if ($this->current()->is(Token::IDENTIFIER)) {
            $node->target = $this->advance()->value;
        }
        $this->skipNewlines();
        return $node;
    }

    private function parseLinkNode(): LinkNode
    {
        $line = $this->current()->line;
        $this->advance();
        $node         = new LinkNode($line);
        $node->label  = $this->consume(Token::STRING)->value;
        $node->target = $this->advance()->value;
        $this->skipNewlines();
        return $node;
    }

    private function parseEntity(): EntityNode
    {
        $line = $this->current()->line;
        $this->consume(Token::ENTITY);
        $name = $this->consume(Token::IDENTIFIER)->value;

        $entity       = new EntityNode($line);
        $entity->name = $name;
        $this->skipNewlines();

        while (!$this->current()->is(Token::END, Token::EOF)) {
            $this->skipNewlines();

            if ($this->current()->is(Token::END, Token::EOF)) {
                break;
            }

            $field = $this->parseEntityField();
            if ($field !== null) {
                $entity->addField($field);
            }
        }

        if ($this->current()->is(Token::END)) {
            $this->advance();
        }

        return $entity;
    }

    private function parseEntityField(): ?EntityFieldNode
    {
        if (!$this->current()->is(Token::IDENTIFIER)) {
            $this->advance();
            return null;
        }

        $line        = $this->current()->line;
        $name        = $this->advance()->value;
        $field       = new EntityFieldNode($line);
        $field->name = $name;

        $typeToken = $this->current();
        if ($typeToken->is(Token::VARCHAR)) {
            $field->type   = 'VARCHAR';
            $this->advance();
            if ($this->current()->is(Token::LPAREN)) {
                $this->advance();
                $field->length = (int) $this->consume(Token::NUMBER)->value;
                if ($this->current()->is(Token::RPAREN)) {
                    $this->advance();
                }
            } else {
                $field->length = 255;
            }
        } elseif ($typeToken->is(Token::TEXT)) {
            $field->type = 'TEXT';
            $this->advance();
        } elseif ($typeToken->is(Token::INT_TYPE)) {
            $field->type = 'INT';
            $this->advance();
        } elseif ($typeToken->is(Token::DECIMAL)) {
            $field->type = 'DECIMAL';
            $this->advance();
            if ($this->current()->is(Token::LPAREN)) {
                $this->advance();
                $field->precision = (int) $this->consume(Token::NUMBER)->value;
                if ($this->current()->is(Token::COMMA)) {
                    $this->advance();
                    $field->scale = (int) $this->consume(Token::NUMBER)->value;
                }
                if ($this->current()->is(Token::RPAREN)) {
                    $this->advance();
                }
            } else {
                $field->precision = 10;
                $field->scale     = 2;
            }
        } elseif ($typeToken->is(Token::BOOLEAN)) {
            $field->type = 'BOOLEAN';
            $this->advance();
        } elseif ($typeToken->is(Token::DATE)) {
            $field->type = 'DATE';
            $this->advance();
        } elseif ($typeToken->is(Token::DATETIME)) {
            $field->type = 'DATETIME';
            $this->advance();
        } elseif ($typeToken->is(Token::TIMESTAMP)) {
            $field->type = 'TIMESTAMP';
            $this->advance();
        } elseif ($typeToken->is(Token::EMAIL_TYPE)) {
            $field->type   = 'EMAIL';
            $this->advance();
        } else {
            $field->type = 'VARCHAR';
            $field->length = 255;
        }

        while (!$this->current()->is(Token::NEWLINE, Token::EOF, Token::END)) {
            if ($this->current()->is(Token::DEFAULT_KW)) {
                $this->advance();
                if ($this->current()->is(Token::NOW)) {
                    $field->defaultValue = 'NOW()';
                    $this->advance();
                } else {
                    $field->defaultValue = $this->advance()->value;
                }
            } elseif ($this->current()->is(Token::REQUIRED)) {
                $field->nullable = false;
                $this->advance();
            } else {
                $this->advance();
            }
        }

        $this->skipNewlines();
        return $field;
    }

    /** @return string[] */
    private function parseIdentifierList(): array
    {
        $items = [];

        while ($this->current()->is(Token::IDENTIFIER)) {
            $items[] = $this->advance()->value;
            if ($this->current()->is(Token::COMMA)) {
                $this->advance();
            } else {
                break;
            }
        }

        return $items;
    }

    private function skipNewlines(): void
    {
        while ($this->current()->is(Token::NEWLINE)) {
            $this->advance();
        }
    }

    private function skipAndReturnNull(): null
    {
        $this->advance();
        return null;
    }

    private function current(): Token
    {
        return $this->tokens[$this->pos] ?? new Token(Token::EOF, '', 0, 0);
    }

    private function advance(): Token
    {
        $token = $this->current();
        $this->pos++;
        return $token;
    }

    private function consume(string $type): Token
    {
        $token = $this->current();

        if (!$token->is($type)) {
            throw new ParseException(
                sprintf('Expected %s but got %s ("%s") at line %d', $type, $token->type, $token->value, $token->line),
                $token->line
            );
        }

        $this->advance();
        return $token;
    }
}

"""
Lark Parse Tree to AST Transformer
"""

from lark import Transformer, Token

from .ast_nodes import *


class LBToASTTransformer(Transformer):
    """Transform Lark parse trees to custom AST nodes"""
    
    def program(self, items):
        stmts = [item for item in items if item is not None]
        return Program(statements=stmts)
    
    def let_stmt(self, items):
        target = str(items[0])
        value = items[-1]
        return Assignment(target=target, value=value)
    
    def print_stmt(self, items):
        expr = items[0] if items else None
        return PrintStatement(items=[PrintItem(expr=expr)] if expr else [])
    
    def end_stmt(self, items):
        return EndStatement()
    
    def comment_stmt(self, items):
        return None
    
    def additive(self, items):
        if len(items) == 1:
            return items[0]
        return BinaryOp(left=items[0], op=str(items[1]), right=items[2])
    
    def multiplicative(self, items):
        if len(items) == 1:
            return items[0]
        return BinaryOp(left=items[0], op=str(items[1]), right=items[2])
    
    def power(self, items):
        if len(items) == 1:
            return items[0]
        return BinaryOp(left=items[0], op="^", right=items[1])
    
    def unary(self, items):
        if len(items) == 1:
            return items[0]
        return UnaryOp(op=str(items[0]), operand=items[1])
    
    def primary(self, items):
        return items[0]
    
    def number(self, items):
        token = items[0]
        value_str = str(token)
        if '.' in value_str:
            return Number(value=float(value_str))
        return Number(value=int(value_str))
    
    def string(self, items):
        token = items[0]
        # Token is a Lark Token object
        value = str(token)
        if value.startswith('"') and value.endswith('"'):
            value = value[1:-1]
        return String(value=value)
    
    def variable(self, items):
        name = str(items[0])
        return Variable(name=name)
    
    def IDENTIFIER(self, token):
        return str(token)
    
    def STRING(self, token):
        return str(token)
    
    def NUMBER(self, token):
        return str(token)

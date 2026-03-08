"""
AST Optimizer

Provides basic optimization passes for the Liberty BASIC AST.
These optimizations improve the generated Python code quality.
"""

from typing import Optional, List
from copy import deepcopy

from .ast_nodes import *


class BasicOptimizer:
    """
    Basic optimizer for LB AST.
    
    Performs simple optimizations like constant folding and
    dead code elimination.
    """
    
    def optimize(self, node: ASTNode) -> ASTNode:
        """
        Optimize an AST node and its children
        
        Args:
            node: Root AST node to optimize
            
        Returns:
            Optimized AST node
        """
        return self._optimize_node(node)
    
    def _optimize_node(self, node: ASTNode) -> ASTNode:
        """Optimize a single node"""
        if isinstance(node, Program):
            return self._optimize_program(node)
        elif isinstance(node, IfStatement):
            return self._optimize_if(node)
        elif isinstance(node, ForLoop):
            return self._optimize_for(node)
        elif isinstance(node, WhileLoop):
            return self._optimize_while(node)
        elif isinstance(node, DoLoop):
            return self._optimize_do(node)
        elif isinstance(node, BinaryOp):
            return self._optimize_binary_op(node)
        elif isinstance(node, FunctionDef):
            return self._optimize_function(node)
        elif isinstance(node, SubroutineDef):
            return self._optimize_subroutine(node)
        else:
            return node
    
    def _optimize_program(self, node: Program) -> Program:
        """Optimize program node"""
        optimized = Program(
            statements=[self._optimize_node(s) for s in node.statements],
            functions=[self._optimize_node(f) for f in node.functions],
            subroutines=[self._optimize_node(s) for s in node.subroutines],
            labels=node.labels
        )
        return optimized
    
    def _optimize_if(self, node: IfStatement) -> ASTNode:
        """Optimize IF statement"""
        condition = self._optimize_node(node.condition)
        then_block = [self._optimize_node(s) for s in node.then_block]
        else_block = [self._optimize_node(s) for s in node.else_block]
        
        # Constant condition evaluation
        if isinstance(condition, Number):
            if condition.value:  # Non-zero is true in LB
                # Condition always true - replace with then block
                if len(then_block) == 1:
                    return then_block[0]
                return then_block[0] if then_block else EndStatement()
            else:
                # Condition always false - replace with else block
                if len(else_block) == 1:
                    return else_block[0]
                return else_block[0] if else_block else EndStatement()
        
        return IfStatement(
            condition=condition,
            then_block=then_block,
            else_block=else_block,
            is_single_line=node.is_single_line
        )
    
    def _optimize_for(self, node: ForLoop) -> ForLoop:
        """Optimize FOR loop"""
        start = self._optimize_node(node.start)
        end = self._optimize_node(node.end)
        step = self._optimize_node(node.step) if node.step else None
        body = [self._optimize_node(s) for s in node.body]
        
        # Check for loops that will never execute
        if isinstance(start, Number) and isinstance(end, Number):
            start_val = start.value
            end_val = end.value
            step_val = step.value if isinstance(step, Number) else 1
            
            if step_val > 0 and start_val > end_val:
                # Loop will never execute - return empty
                return EndStatement()
            elif step_val < 0 and start_val < end_val:
                # Loop will never execute
                return EndStatement()
        
        return ForLoop(
            var=node.var,
            start=start,
            end=end,
            step=step,
            body=body
        )
    
    def _optimize_while(self, node: WhileLoop) -> WhileLoop:
        """Optimize WHILE loop"""
        condition = self._optimize_node(node.condition)
        body = [self._optimize_node(s) for s in node.body]
        
        # Remove loop with constant false condition
        if isinstance(condition, Number) and not condition.value:
            return EndStatement()
        
        return WhileLoop(condition=condition, body=body)
    
    def _optimize_do(self, node: DoLoop) -> DoLoop:
        """Optimize DO/LOOP"""
        pre_condition = self._optimize_node(node.pre_condition) if node.pre_condition else None
        post_condition = self._optimize_node(node.post_condition) if node.post_condition else None
        body = [self._optimize_node(s) for s in node.body]
        
        # Remove loop with constant false pre-condition
        if isinstance(pre_condition, Number) and not pre_condition.value:
            return EndStatement()
        
        return DoLoop(
            pre_condition=pre_condition,
            post_condition=post_condition,
            is_pre_until=node.is_pre_until,
            is_post_until=node.is_post_until,
            body=body
        )
    
    def _optimize_binary_op(self, node: BinaryOp) -> ASTNode:
        """Optimize binary operation - constant folding"""
        left = self._optimize_node(node.left)
        right = self._optimize_node(node.right)
        op = node.op
        
        # Constant folding for numeric operations
        if isinstance(left, Number) and isinstance(right, Number):
            try:
                if op == '+':
                    return Number(value=left.value + right.value)
                elif op == '-':
                    return Number(value=left.value - right.value)
                elif op == '*':
                    return Number(value=left.value * right.value)
                elif op == '/':
                    return Number(value=left.value / right.value)
                elif op == '\\':
                    return Number(value=int(left.value) // int(right.value))
                elif op == '^':
                    return Number(value=left.value ** right.value)
                elif op == 'MOD':
                    return Number(value=left.value % right.value)
                elif op == 'AND':
                    return Number(value=1 if (left.value and right.value) else 0)
                elif op == 'OR':
                    return Number(value=1 if (left.value or right.value) else 0)
                elif op == '=':
                    return Number(value=1 if left.value == right.value else 0)
                elif op == '<>':
                    return Number(value=1 if left.value != right.value else 0)
                elif op == '<':
                    return Number(value=1 if left.value < right.value else 0)
                elif op == '>':
                    return Number(value=1 if left.value > right.value else 0)
                elif op == '<=':
                    return Number(value=1 if left.value <= right.value else 0)
                elif op == '>=':
                    return Number(value=1 if left.value >= right.value else 0)
            except (ZeroDivisionError, OverflowError):
                pass  # Fall through to return unoptimized
        
        # String concatenation with constants
        if op == '+' and isinstance(left, String) and isinstance(right, String):
            return String(value=left.value + right.value)
        
        return BinaryOp(left=left, op=op, right=right)
    
    def _optimize_function(self, node: FunctionDef) -> FunctionDef:
        """Optimize function definition"""
        body = [self._optimize_node(s) for s in node.body]
        
        return FunctionDef(
            name=node.name,
            params=node.params,
            body=body,
            return_type=node.return_type
        )
    
    def _optimize_subroutine(self, node: SubroutineDef) -> SubroutineDef:
        """Optimize subroutine definition"""
        body = [self._optimize_node(s) for s in node.body]
        
        return SubroutineDef(
            name=node.name,
            params=node.params,
            body=body
        )

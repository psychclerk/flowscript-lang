"""
Python Code Generator

Generates idiomatic Python code from the Liberty BASIC AST.
Handles all LB constructs and maps them to appropriate Python equivalents.
"""

from typing import List, Optional, Dict, Set, Any
import textwrap

from .ast_nodes import *


class PythonCodeGenerator:
    """
    Generate Python code from Liberty BASIC AST.
    
    This class traverses the AST and produces equivalent Python code,
    handling the semantic differences between LB and Python.
    """
    
    # Mapping of LB built-in functions to Python equivalents
    BUILTIN_FUNCTIONS = {
        # Math functions
        'ABS': 'abs',
        'ATN': 'math.atan',
        'COS': 'math.cos',
        'EXP': 'math.exp',
        'FIX': 'lb_fix',
        'INT': 'lb_int',
        'LOG': 'math.log',
        'RND': 'lb_rnd',
        'SGN': 'lb_sgn',
        'SIN': 'math.sin',
        'SQR': 'math.sqrt',
        'TAN': 'math.tan',
        
        # String functions
        'ASC': 'ord',
        'CHR$': 'chr',
        'INSTR': 'lb_instr',
        'LCASE$': 'str.lower',
        'LEFT$': 'lb_left',
        'LEN': 'len',
        'LOWER$': 'str.lower',
        'MID$': 'lb_mid',
        'RIGHT$': 'lb_right',
        'SPACE$': 'lb_space',
        'STR$': 'str',
        'TRIM$': 'str.strip',
        'UCASE$': 'str.upper',
        'UPPER$': 'str.upper',
        'VAL': 'lb_val',
        
        # File functions
        'EOF': 'lb_eof',
        'ERR': 'lb_get_err',
        'ERR$': 'lb_get_err_str',
        'LOC': 'lb_loc',
        'LOF': 'lb_lof',
        
        # Date/Time
        'DATE$': 'lb_date',
        'TIME$': 'lb_time',
        'TIMER': 'lb_timer',
        
        # Input
        'INKEY$': 'lb_inkey',
    }
    
    # LB operators to Python operators
    OPERATOR_MAP = {
        '=': '==',
        '<>': '!=',
        'AND': 'and',
        'OR': 'or',
        'XOR': '!=',  # Boolean XOR
        'NOT': 'not',
        'MOD': '%',
        '\\': '//',
    }
    
    def __init__(self, runtime_imports: bool = True, indent_size: int = 4):
        """
        Initialize the code generator.
        
        Args:
            runtime_imports: Include runtime library imports
            indent_size: Number of spaces per indentation level
        """
        self.runtime_imports = runtime_imports
        self.indent_size = indent_size
        self.indent_level = 0
        self.output: List[str] = []
        
        # Track variable types for array handling
        self._array_vars: Set[str] = set()
        self._string_vars: Set[str] = set()
        
        # Track labels for GOTO/GOSUB conversion
        self._labels: Dict[str, int] = {}
        self._gosub_labels: Set[str] = set()
        
        # Track functions and subs
        self._functions: Set[str] = set()
        self._subroutines: Set[str] = set()
    
    def generate(self, node: ASTNode) -> str:
        """
        Generate Python code from an AST node.
        
        Args:
            node: Root AST node (usually Program)
            
        Returns:
            Generated Python code as a string
        """
        self.output = []
        self._pre_scan(node)
        self._visit(node)
        return '\n'.join(self.output)
    
    def _pre_scan(self, node: ASTNode):
        """Pre-scan to collect information about labels, arrays, etc."""
        if isinstance(node, Program):
            for stmt in node.statements:
                self._collect_info(stmt)
            for func in node.functions:
                self._functions.add(func.name.upper())
                for stmt in func.body:
                    self._collect_info(stmt)
            for sub in node.subroutines:
                self._subroutines.add(sub.name.upper())
                for stmt in sub.body:
                    self._collect_info(stmt)
        
        self._labels = {name: i for i, name in enumerate(self._labels.keys())}
    
    def _collect_info(self, node: ASTNode):
        """Collect information about a node"""
        if isinstance(node, Label):
            self._labels[node.name] = 0
        elif isinstance(node, DimStatement):
            self._array_vars.add(node.name.upper())
        elif isinstance(node, Assignment):
            if node.target.upper() in self._array_vars:
                pass  # Already tracked
        elif isinstance(node, Variable):
            if node.is_array:
                self._array_vars.add(node.name.upper())
            if node.is_string:
                self._string_vars.add(node.name.upper())
        elif isinstance(node, Gosub):
            self._gosub_labels.add(node.label.upper())
        elif isinstance(node, (IfStatement, ForLoop, WhileLoop, DoLoop)):
            for stmt in getattr(node, 'then_block', []) or getattr(node, 'body', []):
                self._collect_info(stmt)
            for stmt in getattr(node, 'else_block', []):
                self._collect_info(stmt)
        elif hasattr(node, 'cases'):
            for case in getattr(node, 'cases', []):
                for stmt in case.body:
                    self._collect_info(stmt)
    
    def _write(self, line: str = ''):
        """Write a line to output with proper indentation"""
        if line:
            self.output.append(' ' * (self.indent_level * self.indent_size) + line)
        else:
            self.output.append('')
    
    def _visit(self, node: ASTNode):
        """Dispatch to the appropriate visitor method"""
        method_name = f'_visit_{type(node).__name__}'
        visitor = getattr(self, method_name, self._generic_visit)
        return visitor(node)
    
    def _generic_visit(self, node: ASTNode):
        """Default visitor for unhandled node types"""
        raise NotImplementedError(f"No visitor for {type(node).__name__}")
    
    # ========== Program Structure ==========
    
    def _visit_Program(self, node: Program):
        """Generate code for a complete program"""
        # Header comment
        self._write("# Generated by LB2Python - Liberty BASIC to Python Transpiler")
        self._write("# NOTE: Runtime library may be required for full compatibility")
        self._write()
        
        # Imports
        if self.runtime_imports:
            self._write("from lb2python.runtime import *")
        
        self._write("import math")
        self._write("import random")
        self._write("import sys")
        self._write("from typing import Any, List, Dict")
        
        # Check if GUI is needed
        needs_gui = self._needs_gui(node)
        if needs_gui:
            self._write("import tkinter as tk")
            self._write("from tkinter import ttk, messagebox, simpledialog")
        
        self._write()
        
        # Generate DATA statements storage
        data_values = self._collect_data(node)
        if data_values:
            self._write("# DATA statement storage")
            self._write(f"_DATA = {repr(data_values)}")
            self._write("_DATA_INDEX = 0")
            self._write()
        
        # Generate functions
        if node.functions:
            self._write("# ============== FUNCTIONS ==============")
            for func in node.functions:
                self._visit(func)
                self._write()
        
        # Generate subroutines
        if node.subroutines:
            self._write("# ============== SUBROUTINES ==============")
            for sub in node.subroutines:
                self._visit(sub)
                self._write()
        
        # Generate label functions for GOTO/GOSUB
        if self._labels:
            self._write("# ============== LABELS ==============")
            for label_name in sorted(self._labels.keys()):
                is_gosub = label_name.upper() in self._gosub_labels
                self._write(f"def __label_{label_name}():")
                self.indent_level += 1
                if is_gosub:
                    self._write("# GOSUB target - returns to caller")
                self._write("pass  # TODO: Implement label body")
                self.indent_level -= 1
                self._write()
        
        # Generate main code
        self._write("# ============== MAIN CODE ==============")
        self._write("def main():")
        self.indent_level += 1
        
        for stmt in node.statements:
            self._visit(stmt)
        
        self.indent_level -= 1
        self._write()
        
        # Entry point
        self._write("if __name__ == '__main__':")
        self.indent_level += 1
        self._write("main()")
        self.indent_level -= 1
    
    def _needs_gui(self, node: Program) -> bool:
        """Check if the program uses GUI features"""
        gui_types = (OpenWindowStatement, GUIControl, WaitStatement, 
                     TrapcloseStatement, ConfirmStatement, PromptStatement)
        
        def check_stmt(stmt):
            if isinstance(stmt, gui_types):
                return True
            if hasattr(stmt, 'body'):
                for s in stmt.body:
                    if check_stmt(s):
                        return True
            return False
        
        for stmt in node.statements:
            if check_stmt(stmt):
                return True
        
        return False
    
    def _collect_data(self, node: Program) -> List[Any]:
        """Collect all DATA statement values"""
        values = []
        
        def collect_stmt(stmt):
            if isinstance(stmt, DataStatement):
                values.extend(stmt.values)
            elif hasattr(stmt, 'body'):
                for s in stmt.body:
                    collect_stmt(s)
        
        for stmt in node.statements:
            collect_stmt(stmt)
        
        return values
    
    # ========== Statements ==========
    
    def _visit_Label(self, node: Label):
        """Generate label placeholder"""
        self._write(f"# Label: [{node.name}]")
        self._write(f"__label_{node.name}()")
    
    def _visit_Assignment(self, node: Assignment):
        """Generate assignment statement"""
        target = node.target
        
        # Remove $ suffix if present
        if target.endswith('$'):
            target = target[:-1]
        
        value = self._gen_expr(node.value)
        
        if node.is_array:
            # Array assignment - convert to Python indexing (0-based)
            indices = [self._gen_expr(idx) for idx in node.indices]
            # LB is 1-based, Python is 0-based
            index_str = ']['.join(f"({idx}) - 1" for idx in indices)
            self._write(f"{target}[{index_str}] = {value}")
        else:
            self._write(f"{target} = {value}")
    
    def _visit_IfStatement(self, node: IfStatement):
        """Generate IF statement"""
        cond = self._gen_expr(node.condition)
        
        if node.is_single_line:
            # Single-line IF
            self._write(f"if {cond}:")
            self.indent_level += 1
            if node.then_block:
                self._visit(node.then_block[0])
            self.indent_level -= 1
            
            if node.else_block:
                self._write("else:")
                self.indent_level += 1
                self._visit(node.else_block[0])
                self.indent_level -= 1
        else:
            # Block IF
            self._write(f"if {cond}:")
            self.indent_level += 1
            for stmt in node.then_block:
                self._visit(stmt)
            self.indent_level -= 1
            
            if node.else_block:
                self._write("else:")
                self.indent_level += 1
                for stmt in node.else_block:
                    self._visit(stmt)
                self.indent_level -= 1
    
    def _visit_ForLoop(self, node: ForLoop):
        """Generate FOR/NEXT loop"""
        var = node.var
        if var.endswith('$'):
            var = var[:-1]
        
        start = self._gen_expr(node.start)
        end = self._gen_expr(node.end)
        
        if node.step:
            step = self._gen_expr(node.step)
            self._write(f"for {var} in range({start}, {end} + 1, {step}):")
        else:
            self._write(f"for {var} in range({start}, {end} + 1):")
        
        self.indent_level += 1
        for stmt in node.body:
            self._visit(stmt)
        self.indent_level -= 1
    
    def _visit_WhileLoop(self, node: WhileLoop):
        """Generate WHILE/WEND loop"""
        cond = self._gen_expr(node.condition)
        self._write(f"while {cond}:")
        
        self.indent_level += 1
        for stmt in node.body:
            self._visit(stmt)
        self.indent_level -= 1
    
    def _visit_DoLoop(self, node: DoLoop):
        """Generate DO/LOOP"""
        if node.pre_condition:
            # DO WHILE/UNTIL condition
            cond = self._gen_expr(node.pre_condition)
            if node.is_pre_until:
                self._write(f"while not ({cond}):")
            else:
                self._write(f"while {cond}:")
            
            self.indent_level += 1
            for stmt in node.body:
                self._visit(stmt)
            self.indent_level -= 1
        
        elif node.post_condition:
            # DO ... LOOP WHILE/UNTIL
            self._write("while True:")
            self.indent_level += 1
            
            for stmt in node.body:
                self._visit(stmt)
            
            cond = self._gen_expr(node.post_condition)
            if node.is_post_until:
                self._write(f"if {cond}:")
            else:
                self._write(f"if not ({cond}):")
            
            self.indent_level += 1
            self._write("break")
            self.indent_level -= 1
            self.indent_level -= 1
        
        else:
            # Infinite loop
            self._write("while True:")
            self.indent_level += 1
            for stmt in node.body:
                self._visit(stmt)
            self.indent_level -= 1
    
    def _visit_SelectCase(self, node: SelectCase):
        """Generate SELECT CASE as if-elif chain"""
        expr = self._gen_expr(node.expr)
        
        first = True
        for case in node.cases:
            conditions = []
            for i, cond_expr in enumerate(case.conditions):
                if case.is_range and case.is_range[i]:
                    # Range condition: CASE 1 TO 10
                    if isinstance(cond_expr, tuple):
                        start, end = cond_expr
                        start_str = self._gen_expr(start)
                        end_str = self._gen_expr(end)
                        conditions.append(f"({start_str}) <= ({expr}) <= ({end_str})")
                else:
                    cond_str = self._gen_expr(cond_expr)
                    conditions.append(f"({expr}) == ({cond_str})")
            
            if first:
                self._write(f"if {' or '.join(conditions)}:")
                first = False
            else:
                self._write(f"elif {' or '.join(conditions)}:")
            
            self.indent_level += 1
            for stmt in case.body:
                self._visit(stmt)
            self.indent_level -= 1
        
        if node.else_block:
            self._write("else:")
            self.indent_level += 1
            for stmt in node.else_block:
                self._visit(stmt)
            self.indent_level -= 1
    
    def _visit_Goto(self, node: Goto):
        """Generate GOTO as function call"""
        self._write(f"__label_{node.label}()")
    
    def _visit_Gosub(self, node: Gosub):
        """Generate GOSUB as function call"""
        self._write(f"__gosub_{node.label}()")
    
    def _visit_Return(self, node: Return):
        """Generate RETURN statement"""
        if node.value:
            self._write(f"return {self._gen_expr(node.value)}")
        else:
            self._write("return")
    
    def _visit_ExitStatement(self, node: ExitStatement):
        """Generate EXIT statement"""
        if node.exit_type in ('FOR', 'WHILE', 'DO'):
            self._write("break")
        elif node.exit_type == 'FUNCTION':
            self._write("return result")
        elif node.exit_type == 'SUB':
            self._write("return")
    
    def _visit_EndStatement(self, node: EndStatement):
        """Generate END statement"""
        if node.end_type is None:
            self._write("sys.exit(0)")
        # END SUB/FUNCTION are handled by the containing block
    
    def _visit_DimStatement(self, node: DimStatement):
        """Generate DIM statement for array initialization"""
        name = node.name
        if name.endswith('$'):
            name = name[:-1]
        
        # Generate array initialization
        dims = []
        for dim in node.dimensions:
            dim_str = self._gen_expr(dim)
            # Add 1 because LB is 1-based but we want 0-based allocation
            dims.append(f"int({dim_str}) + 1")
        
        if len(dims) == 1:
            self._write(f"{name} = [0] * ({dims[0]})")
        elif len(dims) == 2:
            self._write(f"{name} = [[0 for _ in range({dims[1]})] for _ in range({dims[0]})]")
        else:
            # Multi-dimensional - use nested list comprehension
            self._write(f"{name} = lb_create_array([{', '.join(dims)}])")
    
    def _visit_InputStatement(self, node: InputStatement):
        """Generate INPUT statement"""
        prompt = node.prompt or ""
        
        for var in node.variables:
            var_clean = var
            if var.endswith('$'):
                var_clean = var[:-1]
            
            if node.channel:
                # File input
                self._write(f"{var_clean} = lb_input({node.channel})")
            else:
                # Console input
                if var.endswith('$'):
                    self._write(f"{var_clean} = input({repr(prompt)})")
                else:
                    # Numeric input - need to convert
                    self._write(f"try:")
                    self.indent_level += 1
                    self._write(f"{var_clean} = float(input({repr(prompt)}))")
                    self.indent_level -= 1
                    self._write("except ValueError:")
                    self.indent_level += 1
                    self._write(f"{var_clean} = 0")
                    self.indent_level -= 1
            prompt = ""  # Only show prompt for first variable
    
    def _visit_LineInputStatement(self, node: LineInputStatement):
        """Generate LINE INPUT statement"""
        var_clean = node.variable
        if var_clean.endswith('$'):
            var_clean = var_clean[:-1]
        
        if node.channel:
            self._write(f"{var_clean} = lb_line_input({node.channel})")
        else:
            prompt = node.prompt or ""
            self._write(f"{var_clean} = input({repr(prompt)})")
    
    def _visit_PrintStatement(self, node: PrintStatement):
        """Generate PRINT statement"""
        if node.channel:
            # Print to file/handle
            items_str = []
            for item in node.items:
                if item.expr:
                    items_str.append(self._gen_expr(item.expr))
            if items_str:
                self._write(f"lb_print({node.channel}, {' '.join(items_str)})")
            else:
                self._write(f"lb_print({node.channel}, '')")
        else:
            # Print to stdout
            parts = []
            newline = True
            
            for item in node.items:
                if item.tab_to is not None:
                    parts.append(f"' ' * ({item.tab_to} - len(''.join(str(x) for x in [{', '.join(parts)}])))")
                elif item.expr:
                    expr_str = self._gen_expr(item.expr)
                    # Don't wrap string literals with str()
                    if expr_str.startswith('"') or expr_str.startswith("'"):
                        parts.append(expr_str)
                    else:
                        parts.append(f"str({expr_str})")
                
                if item.semicolon:
                    newline = False
                elif item.comma:
                    parts.append("'\\t'")
                    newline = False
            
            if parts:
                if newline:
                    self._write(f"print({' + '.join(parts)})")
                else:
                    self._write(f"print({' + '.join(parts)}, end='')")
            else:
                if newline:
                    self._write("print()")
                else:
                    self._write("print(end='')")
    
    def _visit_OpenStatement(self, node: OpenStatement):
        """Generate OPEN statement"""
        filename = self._gen_expr(node.filename)
        mode_map = {
            'INPUT': 'r',
            'OUTPUT': 'w',
            'APPEND': 'a',
            'RANDOM': 'r+',
            'BINARY': 'rb'
        }
        py_mode = mode_map.get(node.mode, 'r')
        self._write(f"{node.handle} = lb_open({filename}, '{py_mode}')")
    
    def _visit_CloseStatement(self, node: CloseStatement):
        """Generate CLOSE statement"""
        for handle in node.handles:
            self._write(f"lb_close({handle})")
    
    def _visit_GetPutStatement(self, node: GetPutStatement):
        """Generate GET/PUT for random access files"""
        method = 'lb_get' if node.is_get else 'lb_put'
        if node.record_number:
            rec = self._gen_expr(node.record_number)
            self._write(f"{method}({node.handle}, {rec})")
        else:
            self._write(f"{method}({node.handle})")
    
    def _visit_SeekStatement(self, node: SeekStatement):
        """Generate SEEK statement"""
        pos = self._gen_expr(node.position)
        self._write(f"lb_seek({node.handle}, {pos})")
    
    def _visit_KillStatement(self, node: KillStatement):
        """Generate KILL statement"""
        filename = self._gen_expr(node.filename)
        self._write(f"import os; os.remove({filename})")
    
    def _visit_NameStatement(self, node: NameStatement):
        """Generate NAME statement"""
        oldname = self._gen_expr(node.oldname)
        newname = self._gen_expr(node.newname)
        self._write(f"import os; os.rename({oldname}, {newname})")
    
    def _visit_ReadStatement(self, node: ReadStatement):
        """Generate READ statement"""
        for var in node.variables:
            var_clean = var
            if var.endswith('$'):
                var_clean = var[:-1]
            self._write(f"global _DATA_INDEX")
            if var.endswith('$'):
                self._write(f"{var_clean} = str(_DATA[_DATA_INDEX]); _DATA_INDEX += 1")
            else:
                self._write(f"{var_clean} = float(_DATA[_DATA_INDEX]); _DATA_INDEX += 1")
    
    def _visit_RestoreStatement(self, node: RestoreStatement):
        """Generate RESTORE statement"""
        if node.label:
            self._write(f"# RESTORE to label {node.label} - manual implementation needed")
        else:
            self._write("global _DATA_INDEX; _DATA_INDEX = 0")
    
    def _visit_DataStatement(self, node: DataStatement):
        """DATA statements are handled at the module level"""
        self._write(f"# DATA - see _DATA list at module level")
    
    def _visit_ErrorStatement(self, node: ErrorStatement):
        """Generate ON ERROR statement"""
        if node.action == "disable":
            self._write("lb_on_error(None)")
        else:
            self._write(f"lb_on_error('{node.label}')")
    
    def _visit_ResumeStatement(self, node: ResumeStatement):
        """Generate RESUME statement"""
        if node.resume_type == "next":
            self._write("# RESUME NEXT - continuing to next statement")
        elif node.resume_type == "0":
            self._write("# RESUME - retry current statement")
        else:
            self._write(f"# RESUME {node.resume_type} - manual implementation needed")
    
    def _visit_TimerStatement(self, node: TimerStatement):
        """Generate TIMER statement"""
        if node.interval is None:
            self._write("lb_timer_disable()")
        else:
            interval = self._gen_expr(node.interval)
            self._write(f"lb_timer({interval}, __label_{node.label})")
    
    def _visit_BeepStatement(self, node: BeepStatement):
        """Generate BEEP statement"""
        self._write("print('\\a', end='')")  # Bell character
    
    def _visit_PlayStatement(self, node: PlayStatement):
        """Generate PLAY statement"""
        notes = self._gen_expr(node.notes)
        self._write(f"lb_play({notes})")
    
    def _visit_CLSStatement(self, node: CLSStatement):
        """Generate CLS statement"""
        if node.handle:
            self._write(f"lb_cls({node.handle})")
        else:
            self._write("import os; os.system('clear' if os.name != 'nt' else 'cls')")
    
    def _visit_ScanStatement(self, node: ScanStatement):
        """Generate SCAN statement"""
        self._write("# SCAN - event processing (tkinter handles this automatically)")
    
    def _visit_WaitStatement(self, node: WaitStatement):
        """Generate WAIT statement"""
        self._write("lb_wait()")
    
    def _visit_FrogmenStatement(self, node: FrogmenStatement):
        """Generate FROGMEN statement"""
        action = "enable" if node.action == "on" else "disable"
        self._write(f"# FROGMEN {action}d (Liberty BASIC debugger)")
    
    # ========== GUI Statements ==========
    
    def _visit_OpenWindowStatement(self, node: OpenWindowStatement):
        """Generate OPEN FOR WINDOW statement"""
        title = self._gen_expr(node.title)
        self._write(f"{node.handle} = lb_open_window({title}, '{node.style or 'normal'}')")
    
    def _visit_CloseWindowStatement(self, node: CloseWindowStatement):
        """Generate CLOSE window statement"""
        self._write(f"lb_close_window({node.handle})")
    
    def _visit_TrapcloseStatement(self, node: TrapcloseStatement):
        """Generate trapclose statement"""
        self._write(f"lb_trapclose({node.handle}, __label_{node.label})")
    
    def _visit_PrintToStatement(self, node: PrintToStatement):
        """Generate PRINT #handle, "command" statement"""
        self._write(f"lb_print_to({node.handle}, {repr(node.command)})")
    
    def _visit_NotifyStatement(self, node: NotifyStatement):
        """Generate NOTICE statement"""
        text = self._gen_expr(node.text)
        self._write(f"lb_notice({text})")
    
    def _visit_ConfirmStatement(self, node: ConfirmStatement):
        """Generate CONFIRM statement"""
        message = self._gen_expr(node.message)
        var_clean = node.result_var
        if var_clean.endswith('$'):
            var_clean = var_clean[:-1]
        self._write(f"{var_clean} = lb_confirm({message})")
    
    def _visit_PromptStatement(self, node: PromptStatement):
        """Generate PROMPT statement"""
        message = self._gen_expr(node.message)
        default = self._gen_expr(node.default_text)
        var_clean = node.result_var
        if var_clean.endswith('$'):
            var_clean = var_clean[:-1]
        self._write(f"{var_clean} = lb_prompt({message}, {default})")
    
    def _visit_GUIControl(self, node: GUIControl):
        """Generate GUI control creation"""
        props = node.properties
        control_type = node.control_type.lower()
        
        if control_type == 'button':
            self._write(f"lb_button({node.handle_id}, "
                       f"{repr(props.get('label', ''))}, "
                       f"{props.get('callback', 'None')}, "
                       f"{props.get('x', 0)}, {props.get('y', 0)}, "
                       f"{props.get('width', 80)}, {props.get('height', 30)})")
        elif control_type == 'textbox':
            self._write(f"lb_textbox({node.handle_id}, "
                       f"{props.get('x', 0)}, {props.get('y', 0)}, "
                       f"{props.get('width', 200)}, {props.get('height', 25)})")
        elif control_type == 'listbox':
            self._write(f"lb_listbox({node.handle_id}, "
                       f"{props.get('x', 0)}, {props.get('y', 0)}, "
                       f"{props.get('width', 200)}, {props.get('height', 100)})")
        else:
            self._write(f"# GUI Control {control_type}: {node.handle_id}")
    
    # ========== DLL Statements ==========
    
    def _visit_OpenDLLStatement(self, node: OpenDLLStatement):
        """Generate OPEN FOR DLL statement"""
        filename = self._gen_expr(node.filename)
        self._write(f"{node.handle} = lb_open_dll({filename})")
    
    def _visit_DLLCall(self, node: DLLCall):
        """Generate CALLDLL statement"""
        func = self._gen_expr(node.function)
        params = [f"({self._gen_expr(p.value)}, '{p.param_type}', {p.byref})" 
                  for p in node.params]
        
        return_var = "result" if not node.return_var else node.return_var
        self._write(f"{return_var} = lb_calldll({node.handle}, {func}, "
                   f"[{', '.join(params)}], '{node.return_type}')")
    
    def _visit_CloseDLLStatement(self, node: CloseDLLStatement):
        """Generate CLOSE DLL statement"""
        self._write(f"lb_close_dll({node.handle})")
    
    # ========== Function and Sub Definitions ==========
    
    def _visit_FunctionDef(self, node: FunctionDef):
        """Generate FUNCTION definition"""
        name = node.name
        if name.endswith('$'):
            name = name[:-1]
        
        # Process parameters
        params = []
        for p in node.params:
            if p.endswith('$'):
                params.append(p[:-1])
            else:
                params.append(p)
        
        self._write(f"def {name}({', '.join(params)}):")
        self.indent_level += 1
        
        # Initialize result variable
        if node.return_type == "string":
            self._write(f"result = ''")
        else:
            self._write(f"result = 0")
        
        # Function body
        for stmt in node.body:
            self._visit(stmt)
        
        # Return statement
        self._write("return result")
        self.indent_level -= 1
    
    def _visit_SubroutineDef(self, node: SubroutineDef):
        """Generate SUB definition"""
        name = node.name
        
        # Process parameters
        params = []
        for p in node.params:
            if p.endswith('$'):
                params.append(p[:-1])
            else:
                params.append(p)
        
        self._write(f"def {name}({', '.join(params)}):")
        self.indent_level += 1
        
        for stmt in node.body:
            self._visit(stmt)
        
        self.indent_level -= 1
    
    # ========== Expression Generation ==========
    
    def _gen_expr(self, expr: Any) -> str:
        """Generate code for an expression"""
        if expr is None:
            return "None"
        
        if isinstance(expr, bool):
            return str(expr)
        
        if isinstance(expr, (int, float)):
            return str(expr)
        
        if isinstance(expr, str):
            # Handle string token value directly
            return repr(expr)
        
        if isinstance(expr, Number):
            return str(expr.value)
        
        if isinstance(expr, String):
            # Return properly quoted string
            return '"' + expr.value.replace('"', '\\"') + '"'
        
        if isinstance(expr, Variable):
            name = expr.name
            if name.endswith('$'):
                name = name[:-1]
            
            if expr.is_array:
                indices = [self._gen_expr(idx) for idx in expr.indices]
                # Convert 1-based to 0-based
                index_str = ']['.join(f"({idx}) - 1" for idx in indices)
                return f"{name}[{index_str}]"
            
            return name
        
        if isinstance(expr, HandleRef):
            return expr.name
        
        if isinstance(expr, BinaryOp):
            left = self._gen_expr(expr.left)
            right = self._gen_expr(expr.right)
            op = self.OPERATOR_MAP.get(expr.op, expr.op)
            
            # Handle string concatenation
            if op == '+':
                # Check if either operand is a string
                if self._is_string_expr(expr.left) or self._is_string_expr(expr.right):
                    return f"str({left}) + str({right})"
            
            return f"({left} {op} {right})"
        
        if isinstance(expr, UnaryOp):
            operand = self._gen_expr(expr.operand)
            op = self.OPERATOR_MAP.get(expr.op, expr.op)
            return f"({op} {operand})"
        
        if isinstance(expr, FunctionCall):
            return self._gen_function_call(expr)
        
        return str(expr)
    
    def _is_string_expr(self, expr: Any) -> bool:
        """Check if an expression is a string type"""
        if isinstance(expr, String):
            return True
        if isinstance(expr, Variable) and expr.is_string:
            return True
        return False
    
    def _gen_function_call(self, node: FunctionCall) -> str:
        """Generate code for a function call"""
        name = node.name.upper()
        args = [self._gen_expr(arg) for arg in node.args]
        
        # Check if it's a user-defined function
        if name.upper() in self._functions:
            func_name = name
            if func_name.endswith('$'):
                func_name = func_name[:-1]
            return f"{func_name}({', '.join(args)})"
        
        # Check if it's a built-in
        if name in self.BUILTIN_FUNCTIONS:
            py_func = self.BUILTIN_FUNCTIONS[name]
            
            # Handle methods (str.upper, etc.)
            if '.' in py_func and len(args) > 0:
                method = py_func.split('.')[1]
                return f"str({args[0]}).{method}()"
            
            # Handle special cases
            if name in ('LEFT$', 'RIGHT$') and len(args) >= 2:
                return f"{py_func}({args[0]}, {args[1]})"
            
            if name == 'MID$':
                if len(args) == 2:
                    return f"{py_func}({args[0]}, {args[1]})"
                elif len(args) >= 3:
                    return f"{py_func}({args[0]}, {args[1]}, {args[2]})"
            
            if name == 'INSTR':
                if len(args) == 2:
                    return f"{py_func}({args[0]}, {args[1]})"
                elif len(args) >= 3:
                    return f"{py_func}({args[0]}, {args[1]}, {args[2]})"
            
            if name == 'RND':
                if args:
                    return f"{py_func}({args[0]})"
                return "random.random()"
            
            return f"{py_func}({', '.join(args)})"
        
        # Unknown function - try calling it anyway
        return f"{name}({', '.join(args)})"

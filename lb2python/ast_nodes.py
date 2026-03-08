"""
AST Node Classes for Liberty BASIC

Defines the complete set of Abstract Syntax Tree node types
for representing parsed Liberty BASIC code.
"""

from dataclasses import dataclass, field
from typing import Optional, List, Any, Union, Dict


@dataclass
class ASTNode:
    """Base class for all AST nodes"""
    lineno: int = 0
    col_offset: int = 0


@dataclass
class Program(ASTNode):
    """Root node representing a complete program"""
    statements: List[ASTNode] = field(default_factory=list)
    functions: List['FunctionDef'] = field(default_factory=list)
    subroutines: List['SubroutineDef'] = field(default_factory=list)
    labels: Dict[str, 'Label'] = field(default_factory=dict)


@dataclass
class Label(ASTNode):
    """A label definition like [mylabel]"""
    name: str = ""


@dataclass
class Assignment(ASTNode):
    """Variable assignment: LET x = 5 or x(1,2) = 10"""
    target: str = ""
    value: Optional['Expression'] = None
    is_array: bool = False
    indices: List['Expression'] = field(default_factory=list)


@dataclass
class IfStatement(ASTNode):
    """IF/THEN/ELSE statement"""
    condition: Optional['Expression'] = None
    then_block: List[ASTNode] = field(default_factory=list)
    else_block: List[ASTNode] = field(default_factory=list)
    is_single_line: bool = False


@dataclass
class ForLoop(ASTNode):
    """FOR/NEXT loop"""
    var: str = ""
    start: Optional['Expression'] = None
    end: Optional['Expression'] = None
    step: Optional['Expression'] = None
    body: List[ASTNode] = field(default_factory=list)


@dataclass
class WhileLoop(ASTNode):
    """WHILE/WEND loop"""
    condition: Optional['Expression'] = None
    body: List[ASTNode] = field(default_factory=list)


@dataclass
class DoLoop(ASTNode):
    """DO/LOOP with optional conditions"""
    pre_condition: Optional['Expression'] = None
    post_condition: Optional['Expression'] = None
    is_pre_until: bool = False
    is_post_until: bool = False
    body: List[ASTNode] = field(default_factory=list)


@dataclass
class SelectCase(ASTNode):
    """SELECT CASE statement"""
    expr: Optional['Expression'] = None
    cases: List['CaseClause'] = field(default_factory=list)
    else_block: List[ASTNode] = field(default_factory=list)


@dataclass
class CaseClause(ASTNode):
    """Individual CASE within SELECT CASE"""
    conditions: List['Expression'] = field(default_factory=list)
    is_range: List[bool] = field(default_factory=list)
    body: List[ASTNode] = field(default_factory=list)


@dataclass
class Goto(ASTNode):
    """GOTO statement"""
    label: str = ""


@dataclass
class Gosub(ASTNode):
    """GOSUB statement"""
    label: str = ""


@dataclass
class Return(ASTNode):
    """RETURN from GOSUB or function"""
    value: Optional['Expression'] = None


@dataclass
class ExitStatement(ASTNode):
    """EXIT statement (EXIT FOR, EXIT WHILE, etc.)"""
    exit_type: str = ""


@dataclass
class EndStatement(ASTNode):
    """END statement"""
    end_type: Optional[str] = None


@dataclass
class FunctionDef(ASTNode):
    """User-defined FUNCTION"""
    name: str = ""
    params: List[str] = field(default_factory=list)
    body: List[ASTNode] = field(default_factory=list)
    return_type: str = "number"


@dataclass
class SubroutineDef(ASTNode):
    """User-defined SUB"""
    name: str = ""
    params: List[str] = field(default_factory=list)
    body: List[ASTNode] = field(default_factory=list)


@dataclass
class FunctionCall(ASTNode):
    """Function or subroutine call"""
    name: str = ""
    args: List['Expression'] = field(default_factory=list)


@dataclass
class PrintStatement(ASTNode):
    """PRINT statement"""
    items: List['PrintItem'] = field(default_factory=list)
    channel: Optional[str] = None


@dataclass
class PrintItem(ASTNode):
    """Individual item in a PRINT statement"""
    expr: Optional['Expression'] = None
    tab_to: Optional[int] = None
    semicolon: bool = False
    comma: bool = False


@dataclass
class InputStatement(ASTNode):
    """INPUT statement"""
    prompt: Optional[str] = None
    variables: List[str] = field(default_factory=list)
    channel: Optional[str] = None


@dataclass
class DimStatement(ASTNode):
    """DIM statement for arrays"""
    name: str = ""
    dimensions: List['Expression'] = field(default_factory=list)
    default_value: Optional['Expression'] = None


@dataclass
class OpenStatement(ASTNode):
    """OPEN statement for files"""
    filename: Optional['Expression'] = None
    mode: str = "INPUT"
    handle: str = ""
    len_record: Optional['Expression'] = None


@dataclass
class CloseStatement(ASTNode):
    """CLOSE statement"""
    handles: List[str] = field(default_factory=list)


@dataclass
class GetPutStatement(ASTNode):
    """GET or PUT for random access files"""
    is_get: bool = True
    handle: str = ""
    record_number: Optional['Expression'] = None


@dataclass
class SeekStatement(ASTNode):
    """SEEK statement"""
    handle: str = ""
    position: Optional['Expression'] = None


@dataclass
class KillStatement(ASTNode):
    """KILL (delete file) statement"""
    filename: Optional['Expression'] = None


@dataclass
class NameStatement(ASTNode):
    """NAME (rename file) statement"""
    oldname: Optional['Expression'] = None
    newname: Optional['Expression'] = None


@dataclass
class LineInputStatement(ASTNode):
    """LINE INPUT statement"""
    prompt: Optional[str] = None
    variable: str = ""
    channel: Optional[str] = None


@dataclass
class FieldStatement(ASTNode):
    """FIELD statement for random files"""
    handle: str = ""
    fields: List[tuple] = field(default_factory=list)


@dataclass
class GUIControl(ASTNode):
    """GUI control creation (BUTTON, TEXTBOX, etc.)"""
    control_type: str = ""
    handle_id: str = ""
    properties: Dict[str, Any] = field(default_factory=dict)


@dataclass
class OpenWindowStatement(ASTNode):
    """OPEN FOR WINDOW statement"""
    title: Optional['Expression'] = None
    handle: str = ""
    style: Optional[str] = None


@dataclass
class CloseWindowStatement(ASTNode):
    """CLOSE #handle for windows"""
    handle: str = ""


@dataclass
class WaitStatement(ASTNode):
    """WAIT statement"""
    pass


@dataclass
class PrintToStatement(ASTNode):
    """PRINT #handle, "command" for graphics/GUI"""
    handle: str = ""
    command: str = ""


@dataclass
class GraphicsCommand(ASTNode):
    """Graphics operation (line, circle, etc.)"""
    handle: str = ""
    command: str = ""
    args: List['Expression'] = field(default_factory=list)


@dataclass
class DLLCall(ASTNode):
    """CALLDLL statement"""
    handle: str = ""
    function: Optional['Expression'] = None
    params: List['DLLParam'] = field(default_factory=list)
    return_type: str = "long"
    return_var: Optional[str] = None


@dataclass
class DLLParam(ASTNode):
    """Parameter for DLL call"""
    value: Optional['Expression'] = None
    param_type: str = "long"
    byref: bool = False


@dataclass
class OpenDLLStatement(ASTNode):
    """OPEN DLL statement"""
    filename: Optional['Expression'] = None
    handle: str = ""


@dataclass
class CloseDLLStatement(ASTNode):
    """CLOSE DLL statement"""
    handle: str = ""


@dataclass
class ErrorStatement(ASTNode):
    """ON ERROR statement"""
    action: str = ""
    label: Optional[str] = None


@dataclass
class ResumeStatement(ASTNode):
    """RESUME statement"""
    resume_type: str = "next"


@dataclass
class DataStatement(ASTNode):
    """DATA statement"""
    values: List[Any] = field(default_factory=list)


@dataclass
class ReadStatement(ASTNode):
    """READ statement"""
    variables: List[str] = field(default_factory=list)


@dataclass
class RestoreStatement(ASTNode):
    """RESTORE statement"""
    label: Optional[str] = None


@dataclass
class TimerStatement(ASTNode):
    """TIMER statement"""
    interval: Optional['Expression'] = None
    label: Optional[str] = None


@dataclass
class BeepStatement(ASTNode):
    """BEEP statement"""
    pass


@dataclass
class PlayStatement(ASTNode):
    """PLAY statement for sounds"""
    notes: Optional['Expression'] = None


@dataclass
class CLSStatement(ASTNode):
    """CLS (clear screen) statement"""
    handle: Optional[str] = None


@dataclass
class ScanStatement(ASTNode):
    """SCAN statement for event checking"""
    pass


@dataclass
class TrapcloseStatement(ASTNode):
    """Window close trap setup"""
    handle: str = ""
    label: str = ""


@dataclass
class NotifyStatement(ASTNode):
    """NOTIFY statement for notifications"""
    text: Optional['Expression'] = None


@dataclass
class ConfirmStatement(ASTNode):
    """CONFIRM dialog statement"""
    message: Optional['Expression'] = None
    result_var: str = ""


@dataclass
class PromptStatement(ASTNode):
    """PROMPT dialog statement"""
    message: Optional['Expression'] = None
    default_text: Optional['Expression'] = None
    result_var: str = ""


@dataclass
class FrogmenStatement(ASTNode):
    """Frogmen statement (Liberty BASIC debugger)"""
    action: str = ""


# Expression nodes

@dataclass
class BinaryOp(ASTNode):
    """Binary operation: a + b, x AND y, etc."""
    left: Optional['Expression'] = None
    op: str = ""
    right: Optional['Expression'] = None


@dataclass
class UnaryOp(ASTNode):
    """Unary operation: -x, NOT y, etc."""
    op: str = ""
    operand: Optional['Expression'] = None


@dataclass
class Number(ASTNode):
    """Numeric literal"""
    value: Union[int, float] = 0


@dataclass
class String(ASTNode):
    """String literal"""
    value: str = ""


@dataclass
class Variable(ASTNode):
    """Variable reference"""
    name: str = ""
    is_string: bool = False
    is_array: bool = False
    indices: List['Expression'] = field(default_factory=list)


@dataclass
class HandleRef(ASTNode):
    """File/GUI handle reference like #1 or #win"""
    name: str = ""


# Type alias for expressions
Expression = Union[BinaryOp, UnaryOp, Number, String, Variable, FunctionCall, HandleRef]

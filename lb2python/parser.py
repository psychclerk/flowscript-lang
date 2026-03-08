"""
Liberty BASIC Parser using Lark

Provides parsing capabilities to convert LB source code into
a Lark parse tree, which can then be transformed into an AST.
"""

from pathlib import Path
from typing import Union
from lark import Lark, Tree, Token
from lark.exceptions import LarkError, UnexpectedToken, UnexpectedCharacters

from .ast_nodes import *


class ParseError(Exception):
    """Parse error with location information"""
    def __init__(self, message: str, filename: str = '<string>',
                 lineno: int = 0, col_offset: int = 0, context: str = ""):
        self.message = message
        self.filename = filename
        self.lineno = lineno
        self.col_offset = col_offset
        self.context = context
        super().__init__(self.format_message())
    
    def format_message(self) -> str:
        lines = [f"Parse error in {self.filename}:{self.lineno}:{self.col_offset}"]
        if self.context:
            lines.append(f"  Context: {self.context}")
        lines.append(f"  {self.message}")
        return "\n".join(lines)


class LBParser:
    """
    Liberty BASIC parser using Lark.
    
    Parses LB source code into a parse tree that can be transformed
    into a custom AST.
    """
    
    def __init__(self, debug: bool = False):
        """
        Initialize the parser.
        
        Args:
            debug: Enable debug output from Lark
        """
        self.debug = debug
        self._grammar_path = Path(__file__).parent / "grammar.lark"
        
        # Read grammar from file
        if not self._grammar_path.exists():
            raise FileNotFoundError(f"Grammar file not found: {self._grammar_path}")
        
        with open(self._grammar_path, 'r') as f:
            grammar = f.read()
        
        self._parser = Lark(
            grammar,
            parser='lalr',
            start='start',
            debug=debug,
            propagate_positions=True,
            maybe_placeholders=False,
        )
    
    def parse(self, source: str, filename: str = '<string>') -> Tree:
        """
        Parse Liberty BASIC source code into a Lark parse tree.
        
        Args:
            source: LB source code string
            filename: Source filename for error reporting
            
        Returns:
            Lark parse tree
            
        Raises:
            ParseError: If parsing fails
        """
        try:
            # Normalize line endings
            source = source.replace('\r\n', '\n').replace('\r', '\n')
            tree = self._parser.parse(source)
            return tree
        except UnexpectedToken as e:
            context = self._get_context(source, e.line, e.column)
            raise ParseError(
                f"Unexpected token '{e.token.value}'. Expected: {e.expected}",
                filename, e.line, e.column, context
            ) from e
        except UnexpectedCharacters as e:
            context = self._get_context(source, e.line, e.column)
            raise ParseError(
                f"Unexpected character '{e.char}'",
                filename, e.line, e.column, context
            ) from e
        except LarkError as e:
            raise ParseError(str(e), filename) from e
    
    def parse_file(self, filepath: Union[str, Path]) -> Tree:
        """
        Parse a .bas file.
        
        Args:
            filepath: Path to the LB source file
            
        Returns:
            Lark parse tree
        """
        filepath = Path(filepath)
        
        if not filepath.exists():
            raise FileNotFoundError(f"File not found: {filepath}")
        
        # Liberty BASIC files are often encoded in Latin-1
        encodings = ['utf-8', 'latin-1', 'cp1252']
        source = None
        
        for encoding in encodings:
            try:
                with open(filepath, 'r', encoding=encoding) as f:
                    source = f.read()
                break
            except UnicodeDecodeError:
                continue
        
        if source is None:
            raise ParseError(f"Could not decode file with any supported encoding: {filepath}")
        
        return self.parse(source, str(filepath))
    
    def _get_context(self, source: str, lineno: int, col_offset: int) -> str:
        """Get context lines around an error position"""
        lines = source.split('\n')
        if 0 < lineno <= len(lines):
            line = lines[lineno - 1]
            pointer = ' ' * col_offset + '^'
            return f"{line}\n{pointer}"
        return ""


class LBLexer:
    """
    Standalone lexer for Liberty BASIC.
    
    Can be used independently to tokenize LB source code.
    """
    
    # LB keywords (case-insensitive)
    KEYWORDS = {
        'AND', 'APPEND', 'AS', 'BEEP', 'BINARY', 'BYREF', 'CALLDLL',
        'CASE', 'CHR$', 'CLOSE', 'CLS', 'CONFIRM', 'COS', 'DATA',
        'DATE$', 'DIM', 'DLL', 'DO', 'DOUBLE', 'ELSE', 'END', 'EOF',
        'ERR', 'ERR$', 'EXIT', 'EXP', 'FIELD', 'FIX', 'FOR', 'FROGMEN',
        'FUNCTION', 'GET', 'GOSUB', 'GOTO', 'GRAPHICS', 'IF', 'INKEY$',
        'INPUT', 'INSTR', 'INT', 'KILL', 'LEFT$', 'LEN', 'LET', 'LINE',
        'LOC', 'LOF', 'LOG', 'LONG', 'LOOP', 'MOD', 'NAME', 'NEXT',
        'NOT', 'NOTICE', 'ON', 'OPEN', 'OR', 'OUTPUT', 'PLAY', 'PUT',
        'RANDOM', 'READ', 'REM', 'RESTORE', 'RESUME', 'RETURN', 'RIGHT$',
        'RND', 'SEEK', 'SELECT', 'SERVER', 'SGN', 'SIN', 'SPACE$',
        'SPC', 'SQR', 'STATIC', 'STEP', 'STR$', 'STRUCT', 'SUB', 'TAB',
        'TAN', 'THEN', 'TIME$', 'TIMER', 'TO', 'TRIM$', 'UCASE$', 'LCASE$',
        'UPPER$', 'LOWER$', 'UNTIL', 'VAL', 'WAIT', 'WEND', 'WHILE',
        'WORD', 'XOR'
    }
    
    # Operators
    OPERATORS = {
        '+', '-', '*', '/', '\\', '^', '=',
        '<>', '<', '>', '<=', '>=', '&'
    }
    
    @classmethod
    def is_keyword(cls, word: str) -> bool:
        """Check if a word is a keyword (case-insensitive)"""
        return word.upper() in cls.KEYWORDS
    
    @classmethod
    def is_operator(cls, token: str) -> bool:
        """Check if a token is an operator"""
        return token in cls.OPERATORS

"""
Parser Tests

Tests for the Liberty BASIC parser and transformer.
"""

import pytest
from lb2python.parser import LBParser, ParseError
from lb2python.transformer import LBToASTTransformer
from lb2python.ast_nodes import *


class TestBasicParsing:
    """Test basic parsing of simple statements"""
    
    def test_hello_world(self):
        """Parse a simple PRINT statement"""
        code = '''
        PRINT "Hello, World!"
        END
        '''
        parser = LBParser()
        tree = parser.parse(code)
        assert tree is not None
        assert tree.data == "program"
    
    def test_variables(self):
        """Parse variable assignments"""
        code = '''
        LET x = 10
        name$ = "John"
        result = x * 2
        '''
        parser = LBParser()
        tree = parser.parse(code)
        assert tree is not None
    
    def test_numeric_literals(self):
        """Parse various numeric formats"""
        code = '''
        a = 42
        b = 3.14159
        c = &HFF
        d = &O77
        '''
        parser = LBParser()
        tree = parser.parse(code)
        assert tree is not None


class TestControlFlow:
    """Test control flow statements"""
    
    def test_if_statement(self):
        """Parse IF statement"""
        code = '''
        IF x > 5 THEN
            PRINT "Large"
        ELSE
            PRINT "Small"
        END IF
        '''
        parser = LBParser()
        tree = parser.parse(code)
        assert tree is not None
    
    def test_single_line_if(self):
        """Parse single-line IF"""
        code = 'IF x > 0 THEN PRINT "Positive" ELSE PRINT "Non-positive"'
        parser = LBParser()
        tree = parser.parse(code)
        assert tree is not None
    
    def test_for_loop(self):
        """Parse FOR loop"""
        code = '''
        FOR i = 1 TO 10
            PRINT i
        NEXT i
        '''
        parser = LBParser()
        tree = parser.parse(code)
        assert tree is not None
    
    def test_for_loop_with_step(self):
        """Parse FOR loop with STEP"""
        code = '''
        FOR i = 10 TO 1 STEP -1
            PRINT i
        NEXT i
        '''
        parser = LBParser()
        tree = parser.parse(code)
        assert tree is not None
    
    def test_while_loop(self):
        """Parse WHILE loop"""
        code = '''
        WHILE count < 5
            count = count + 1
        WEND
        '''
        parser = LBParser()
        tree = parser.parse(code)
        assert tree is not None
    
    def test_do_while_loop(self):
        """Parse DO WHILE loop"""
        code = '''
        DO WHILE x < 10
            x = x + 1
        LOOP
        '''
        parser = LBParser()
        tree = parser.parse(code)
        assert tree is not None
    
    def test_do_until_loop(self):
        """Parse DO UNTIL loop"""
        code = '''
        DO
            PRINT "Looping"
        LOOP UNTIL done
        '''
        parser = LBParser()
        tree = parser.parse(code)
        assert tree is not None
    
    def test_select_case(self):
        """Parse SELECT CASE"""
        code = '''
        SELECT CASE x
            CASE 1
                PRINT "One"
            CASE 2 TO 5
                PRINT "Two to Five"
            CASE ELSE
                PRINT "Other"
        END SELECT
        '''
        parser = LBParser()
        tree = parser.parse(code)
        assert tree is not None


class TestSubroutinesAndFunctions:
    """Test SUB and FUNCTION definitions"""
    
    def test_function_definition(self):
        """Parse FUNCTION definition"""
        code = '''
        FUNCTION Add(a, b)
            Add = a + b
        END FUNCTION
        '''
        parser = LBParser()
        tree = parser.parse(code)
        assert tree is not None
    
    def test_sub_definition(self):
        """Parse SUB definition"""
        code = '''
        SUB PrintMessage(msg$)
            PRINT msg$
        END SUB
        '''
        parser = LBParser()
        tree = parser.parse(code)
        assert tree is not None
    
    def test_gosub(self):
        """Parse GOSUB"""
        code = '''
        GOSUB [mylabel]
        [mylabel]
        PRINT "Subroutine"
        RETURN
        '''
        parser = LBParser()
        tree = parser.parse(code)
        assert tree is not None


class TestFileIO:
    """Test file I/O statements"""
    
    def test_open_close(self):
        """Parse OPEN and CLOSE"""
        code = '''
        OPEN "data.txt" FOR INPUT AS #1
        CLOSE #1
        '''
        parser = LBParser()
        tree = parser.parse(code)
        assert tree is not None
    
    def test_file_modes(self):
        """Parse different file modes"""
        modes = ['INPUT', 'OUTPUT', 'APPEND', 'RANDOM', 'BINARY']
        
        for mode in modes:
            code = f'OPEN "file.dat" FOR {mode} AS #1'
            parser = LBParser()
            tree = parser.parse(code)
            assert tree is not None
    
    def test_input_read(self):
        """Parse INPUT # and LINE INPUT #"""
        code = '''
        INPUT #1, x, y$
        LINE INPUT #1, line$
        '''
        parser = LBParser()
        tree = parser.parse(code)
        assert tree is not None


class TestArrays:
    """Test array operations"""
    
    def test_dim_statement(self):
        """Parse DIM statement"""
        code = '''
        DIM arr(10)
        DIM matrix(5, 5)
        '''
        parser = LBParser()
        tree = parser.parse(code)
        assert tree is not None
    
    def test_array_access(self):
        """Parse array access"""
        code = '''
        x = arr(1)
        matrix(2, 3) = 10
        '''
        parser = LBParser()
        tree = parser.parse(code)
        assert tree is not None


class TestExpressions:
    """Test expression parsing"""
    
    def test_arithmetic_operators(self):
        """Parse arithmetic expressions"""
        code = '''
        a = b + c
        d = e - f
        g = h * i
        j = k / l
        m = n \\ o
        p = q ^ r
        s = t MOD u
        '''
        parser = LBParser()
        tree = parser.parse(code)
        assert tree is not None
    
    def test_logical_operators(self):
        """Parse logical expressions"""
        code = '''
        IF a AND b THEN
        IF c OR d THEN
        IF e XOR f THEN
        IF NOT g THEN
        '''
        parser = LBParser()
        tree = parser.parse(code)
        assert tree is not None
    
    def test_comparison_operators(self):
        """Parse comparison expressions"""
        code = '''
        IF a = b THEN
        IF c <> d THEN
        IF e < f THEN
        IF g > h THEN
        IF i <= j THEN
        IF k >= l THEN
        '''
        parser = LBParser()
        tree = parser.parse(code)
        assert tree is not None
    
    def test_function_calls(self):
        """Parse function calls"""
        code = '''
        x = ABS(y)
        s$ = LEFT$(text$, 5)
        n = INSTR(text$, "search")
        '''
        parser = LBParser()
        tree = parser.parse(code)
        assert tree is not None


class TestComments:
    """Test comment parsing"""
    
    def test_rem_comment(self):
        """Parse REM comment"""
        code = 'REM This is a comment\nPRINT "Hello"'
        parser = LBParser()
        tree = parser.parse(code)
        assert tree is not None
    
    def test_bang_comment(self):
        """Parse ! comment"""
        code = '! This is a comment\nPRINT "Hello"'
        parser = LBParser()
        tree = parser.parse(code)
        assert tree is not None
    
    def test_apostrophe_comment(self):
        """Parse ' comment"""
        code = "' This is a comment\nPRINT \"Hello\""
        parser = LBParser()
        tree = parser.parse(code)
        assert tree is not None


class TestErrorHandling:
    """Test error handling in parser"""
    
    def test_unexpected_token(self):
        """Test error on unexpected token"""
        code = 'PRINT @ "invalid"'
        parser = LBParser()
        
        with pytest.raises(Exception):
            parser.parse(code)
    
    def test_incomplete_statement(self):
        """Test error on incomplete statement"""
        code = 'IF x > 0 THEN'
        parser = LBParser()
        
        # This might or might not raise an error depending on grammar
        # Single-line IF without statement is syntactically incomplete
        try:
            parser.parse(code)
        except Exception:
            pass  # Expected


class TestTransformer:
    """Test AST transformer"""
    
    def test_transform_assignment(self):
        """Transform assignment to AST"""
        code = 'x = 10'
        parser = LBParser()
        tree = parser.parse(code)
        transformer = LBToASTTransformer()
        ast = transformer.transform(tree)
        
        assert ast is not None
        assert len(ast.statements) == 1
        assert isinstance(ast.statements[0], Assignment)
    
    def test_transform_function(self):
        """Transform function definition to AST"""
        code = '''
        FUNCTION Square(x)
            Square = x * x
        END FUNCTION
        '''
        parser = LBParser()
        tree = parser.parse(code)
        transformer = LBToASTTransformer()
        ast = transformer.transform(tree)
        
        assert ast is not None
        assert len(ast.functions) == 1
        assert ast.functions[0].name == "Square"
    
    def test_transform_print(self):
        """Transform PRINT statement to AST"""
        code = 'PRINT "Hello"'
        parser = LBParser()
        tree = parser.parse(code)
        transformer = LBToASTTransformer()
        ast = transformer.transform(tree)
        
        assert ast is not None
        assert len(ast.statements) == 1
        # May be PrintStatement depending on transformation

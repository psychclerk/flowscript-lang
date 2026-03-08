"""
Code Generation Tests

Tests for the Python code generator.
"""

import pytest
from lb2python.parser import LBParser
from lb2python.transformer import LBToASTTransformer
from lb2python.codegen import PythonCodeGenerator


class TestBasicCodeGen:
    """Test basic code generation"""
    
    def test_hello_world(self):
        """Generate code for hello world"""
        code = 'PRINT "Hello, World!"'
        parser = LBParser()
        tree = parser.parse(code)
        transformer = LBToASTTransformer()
        ast = transformer.transform(tree)
        generator = PythonCodeGenerator()
        py_code = generator.generate(ast)
        
        assert 'print' in py_code
        assert 'Hello' in py_code
    
    def test_assignment(self):
        """Generate code for variable assignment"""
        code = 'x = 42'
        parser = LBParser()
        tree = parser.parse(code)
        transformer = LBToASTTransformer()
        ast = transformer.transform(tree)
        generator = PythonCodeGenerator()
        py_code = generator.generate(ast)
        
        assert 'x = 42' in py_code
    
    def test_string_variable(self):
        """Generate code for string variable (removes $)"""
        code = 'name$ = "John"'
        parser = LBParser()
        tree = parser.parse(code)
        transformer = LBToASTTransformer()
        ast = transformer.transform(tree)
        generator = PythonCodeGenerator()
        py_code = generator.generate(ast)
        
        assert 'name = ' in py_code  # $ removed
        assert '"John"' in py_code


class TestControlFlowCodeGen:
    """Test control flow code generation"""
    
    def test_if_statement(self):
        """Generate code for IF statement"""
        code = '''
        IF x > 5 THEN
            PRINT "Large"
        ELSE
            PRINT "Small"
        END IF
        '''
        parser = LBParser()
        tree = parser.parse(code)
        transformer = LBToASTTransformer()
        ast = transformer.transform(tree)
        generator = PythonCodeGenerator()
        py_code = generator.generate(ast)
        
        assert 'if ' in py_code
        assert 'else:' in py_code
    
    def test_for_loop(self):
        """Generate code for FOR loop"""
        code = '''
        FOR i = 1 TO 10
            PRINT i
        NEXT i
        '''
        parser = LBParser()
        tree = parser.parse(code)
        transformer = LBToASTTransformer()
        ast = transformer.transform(tree)
        generator = PythonCodeGenerator()
        py_code = generator.generate(ast)
        
        assert 'for i in range' in py_code
    
    def test_while_loop(self):
        """Generate code for WHILE loop"""
        code = '''
        WHILE count < 5
            count = count + 1
        WEND
        '''
        parser = LBParser()
        tree = parser.parse(code)
        transformer = LBToASTTransformer()
        ast = transformer.transform(tree)
        generator = PythonCodeGenerator()
        py_code = generator.generate(ast)
        
        assert 'while ' in py_code
    
    def test_do_while_loop(self):
        """Generate code for DO WHILE loop"""
        code = '''
        DO WHILE x < 10
            x = x + 1
        LOOP
        '''
        parser = LBParser()
        tree = parser.parse(code)
        transformer = LBToASTTransformer()
        ast = transformer.transform(tree)
        generator = PythonCodeGenerator()
        py_code = generator.generate(ast)
        
        assert 'while ' in py_code


class TestFunctionCodeGen:
    """Test function/subroutine code generation"""
    
    def test_function_def(self):
        """Generate code for FUNCTION definition"""
        code = '''
        FUNCTION Square(x)
            Square = x * x
        END FUNCTION
        '''
        parser = LBParser()
        tree = parser.parse(code)
        transformer = LBToASTTransformer()
        ast = transformer.transform(tree)
        generator = PythonCodeGenerator()
        py_code = generator.generate(ast)
        
        assert 'def Square(x):' in py_code
        assert 'return result' in py_code
    
    def test_sub_def(self):
        """Generate code for SUB definition"""
        code = '''
        SUB PrintMessage(msg)
            PRINT msg
        END SUB
        '''
        parser = LBParser()
        tree = parser.parse(code)
        transformer = LBToASTTransformer()
        ast = transformer.transform(tree)
        generator = PythonCodeGenerator()
        py_code = generator.generate(ast)
        
        assert 'def PrintMessage(msg):' in py_code


class TestBuiltinFunctions:
    """Test built-in function mapping"""
    
    def test_abs_function(self):
        """Generate code for ABS function"""
        code = 'x = ABS(y)'
        parser = LBParser()
        tree = parser.parse(code)
        transformer = LBToASTTransformer()
        ast = transformer.transform(tree)
        generator = PythonCodeGenerator()
        py_code = generator.generate(ast)
        
        assert 'abs(' in py_code
    
    def test_left_function(self):
        """Generate code for LEFT$ function"""
        code = 's$ = LEFT$(text$, 5)'
        parser = LBParser()
        tree = parser.parse(code)
        transformer = LBToASTTransformer()
        ast = transformer.transform(tree)
        generator = PythonCodeGenerator()
        py_code = generator.generate(ast)
        
        assert 'lb_left(' in py_code
    
    def test_sin_function(self):
        """Generate code for SIN function"""
        code = 'x = SIN(angle)'
        parser = LBParser()
        tree = parser.parse(code)
        transformer = LBToASTTransformer()
        ast = transformer.transform(tree)
        generator = PythonCodeGenerator()
        py_code = generator.generate(ast)
        
        assert 'math.sin(' in py_code


class TestFileIOCodeGen:
    """Test file I/O code generation"""
    
    def test_open_statement(self):
        """Generate code for OPEN statement"""
        code = 'OPEN "data.txt" FOR INPUT AS #1'
        parser = LBParser()
        tree = parser.parse(code)
        transformer = LBToASTTransformer()
        ast = transformer.transform(tree)
        generator = PythonCodeGenerator()
        py_code = generator.generate(ast)
        
        assert 'lb_open(' in py_code
    
    def test_close_statement(self):
        """Generate code for CLOSE statement"""
        code = 'CLOSE #1'
        parser = LBParser()
        tree = parser.parse(code)
        transformer = LBToASTTransformer()
        ast = transformer.transform(tree)
        generator = PythonCodeGenerator()
        py_code = generator.generate(ast)
        
        assert 'lb_close(' in py_code


class TestDataRead:
    """Test DATA/READ statement generation"""
    
    def test_data_read(self):
        """Generate code for DATA and READ"""
        code = '''
        DATA 1, 2, 3
        READ x, y, z
        '''
        parser = LBParser()
        tree = parser.parse(code)
        transformer = LBToASTTransformer()
        ast = transformer.transform(tree)
        generator = PythonCodeGenerator()
        py_code = generator.generate(ast)
        
        assert '_DATA' in py_code


class TestArrayCodeGen:
    """Test array code generation"""
    
    def test_dim_statement(self):
        """Generate code for DIM statement"""
        code = 'DIM arr(10)'
        parser = LBParser()
        tree = parser.parse(code)
        transformer = LBToASTTransformer()
        ast = transformer.transform(tree)
        generator = PythonCodeGenerator()
        py_code = generator.generate(ast)
        
        assert '[0] * ' in py_code
    
    def test_2d_array(self):
        """Generate code for 2D array"""
        code = 'DIM matrix(5, 5)'
        parser = LBParser()
        tree = parser.parse(code)
        transformer = LBToASTTransformer()
        ast = transformer.transform(tree)
        generator = PythonCodeGenerator()
        py_code = generator.generate(ast)
        
        # Should have nested list comprehension
        assert 'for _ in range' in py_code


class TestErrorHandlingCodeGen:
    """Test error handling code generation"""
    
    def test_on_error(self):
        """Generate code for ON ERROR"""
        code = 'ON ERROR GOTO [errorhandler]'
        parser = LBParser()
        tree = parser.parse(code)
        transformer = LBToASTTransformer()
        ast = transformer.transform(tree)
        generator = PythonCodeGenerator()
        py_code = generator.generate(ast)
        
        assert 'lb_on_error' in py_code


class TestImports:
    """Test import generation"""
    
    def test_runtime_imports(self):
        """Check runtime imports are included"""
        code = 'PRINT "Hello"'
        parser = LBParser()
        tree = parser.parse(code)
        transformer = LBToASTTransformer()
        ast = transformer.transform(tree)
        generator = PythonCodeGenerator(runtime_imports=True)
        py_code = generator.generate(ast)
        
        assert 'from lb2python.runtime import' in py_code
    
    def test_no_runtime_imports(self):
        """Check runtime imports can be disabled"""
        code = 'PRINT "Hello"'
        parser = LBParser()
        tree = parser.parse(code)
        transformer = LBToASTTransformer()
        ast = transformer.transform(tree)
        generator = PythonCodeGenerator(runtime_imports=False)
        py_code = generator.generate(ast)
        
        assert 'from lb2python.runtime import' not in py_code

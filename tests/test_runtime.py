"""
Runtime Function Tests

Tests for the Liberty BASIC runtime compatibility functions.
"""

import pytest
import math
from lb2python.runtime.basic_runtime import (
    lb_int, lb_fix, lb_sgn, lb_rnd,
    lb_left, lb_right, lb_mid, lb_instr, lb_val, lb_space,
    lb_date, lb_time, lb_timer,
    lb_eof, lb_get_err, lb_get_err_str,
    lb_create_array, lb_open, lb_close, lb_input, lb_print
)


class TestMathFunctions:
    """Test math functions"""
    
    def test_lb_int_positive(self):
        """Test INT with positive number"""
        assert lb_int(3.7) == 3
        assert lb_int(5.0) == 5
    
    def test_lb_int_negative(self):
        """Test INT with negative number (toward -inf)"""
        assert lb_int(-3.7) == -4
        assert lb_int(-5.0) == -5
    
    def test_lb_fix_positive(self):
        """Test FIX with positive number"""
        assert lb_fix(3.7) == 3
    
    def test_lb_fix_negative(self):
        """Test FIX with negative number (toward 0)"""
        assert lb_fix(-3.7) == -3
    
    def test_lb_sgn_positive(self):
        """Test SGN with positive number"""
        assert lb_sgn(5) == 1
    
    def test_lb_sgn_negative(self):
        """Test SGN with negative number"""
        assert lb_sgn(-5) == -1
    
    def test_lb_sgn_zero(self):
        """Test SGN with zero"""
        assert lb_sgn(0) == 0
    
    def test_lb_rnd_no_arg(self):
        """Test RND without argument (0-1 float)"""
        result = lb_rnd()
        assert 0 <= result < 1
    
    def test_lb_rnd_with_arg(self):
        """Test RND with argument (1-n integer)"""
        result = lb_rnd(10)
        assert 1 <= result <= 10


class TestStringFunctions:
    """Test string functions"""
    
    def test_lb_left(self):
        """Test LEFT$"""
        assert lb_left("Hello", 3) == "Hel"
        assert lb_left("Hello", 10) == "Hello"
        assert lb_left("Hello", 0) == ""
    
    def test_lb_right(self):
        """Test RIGHT$"""
        assert lb_right("Hello", 3) == "llo"
        assert lb_right("Hello", 10) == "Hello"
        assert lb_right("Hello", 0) == ""
    
    def test_lb_mid(self):
        """Test MID$ (1-based index)"""
        assert lb_mid("Hello", 2, 3) == "ell"
        assert lb_mid("Hello", 2) == "ello"
        assert lb_mid("Hello", 1, 5) == "Hello"
    
    def test_lb_instr_found(self):
        """Test INSTR when substring found"""
        assert lb_instr("Hello World", "World") == 7
        assert lb_instr("Hello World", "o") == 5
    
    def test_lb_instr_not_found(self):
        """Test INSTR when substring not found"""
        assert lb_instr("Hello World", "xyz") == 0
    
    def test_lb_instr_with_start(self):
        """Test INSTR with start position"""
        assert lb_instr("Hello World", "o", 6) == 8
    
    def test_lb_val_integer(self):
        """Test VAL with integer"""
        assert lb_val("42") == 42.0
    
    def test_lb_val_float(self):
        """Test VAL with float"""
        assert lb_val("3.14") == 3.14
    
    def test_lb_val_invalid(self):
        """Test VAL with invalid string"""
        assert lb_val("abc") == 0.0
    
    def test_lb_val_hex(self):
        """Test VAL with hexadecimal"""
        assert lb_val("&HFF") == 255.0
    
    def test_lb_space(self):
        """Test SPACE$"""
        assert lb_space(5) == "     "
        assert lb_space(0) == ""


class TestDateTimeFunctions:
    """Test date/time functions"""
    
    def test_lb_date_format(self):
        """Test DATE$ format (MM/DD/YYYY)"""
        result = lb_date()
        assert len(result) == 10
        assert result[2] == '/'
        assert result[5] == '/'
    
    def test_lb_time_format(self):
        """Test TIME$ format (HH:MM:SS)"""
        result = lb_time()
        assert len(result) == 8
        assert result[2] == ':'
        assert result[5] == ':'
    
    def test_lb_timer(self):
        """Test TIMER returns reasonable value"""
        result = lb_timer()
        assert 0 <= result < 86400  # Seconds in a day


class TestFileFunctions:
    """Test file I/O functions"""
    
    def test_create_array_1d(self):
        """Test 1D array creation"""
        arr = lb_create_array([5])
        assert len(arr) == 5
        assert all(x == 0 for x in arr)
    
    def test_create_array_2d(self):
        """Test 2D array creation"""
        arr = lb_create_array([3, 4])
        assert len(arr) == 3
        assert len(arr[0]) == 4
        assert all(arr[i][j] == 0 for i in range(3) for j in range(4))
    
    def test_file_open_close(self, tmp_path):
        """Test file open and close"""
        test_file = tmp_path / "test.txt"
        test_file.write_text("Hello")
        
        handle = lb_open(str(test_file), 'r')
        assert handle.startswith('#file_')
        
        lb_close(handle)
    
    def test_file_input(self, tmp_path):
        """Test file input"""
        test_file = tmp_path / "test.txt"
        test_file.write_text("Hello World")
        
        handle = lb_open(str(test_file), 'r')
        result = lb_input(handle)
        assert result == "Hello World"
        
        lb_close(handle)
    
    def test_file_print(self, tmp_path):
        """Test file print"""
        test_file = tmp_path / "output.txt"
        
        handle = lb_open(str(test_file), 'w')
        lb_print(handle, "Test", "line")
        lb_close(handle)
        
        content = test_file.read_text()
        assert "Test line" in content


class TestErrorFunctions:
    """Test error handling functions"""
    
    def test_get_err_initial(self):
        """Test ERR initial value"""
        assert lb_get_err() == 0
    
    def test_get_err_str_initial(self):
        """Test ERR$ initial value"""
        assert lb_get_err_str() == ""

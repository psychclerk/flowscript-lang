"""
Core Liberty BASIC Runtime Functions

Provides LB-compatible implementations of basic functions,
string operations, file I/O, and utility functions.
"""

import math
import random
import os
import sys
from datetime import datetime
from typing import Any, List, Dict, Optional, Union, TextIO
from io import StringIO


# ========== Math Functions ==========

def lb_int(x: float) -> int:
    """
    INT function - truncate toward negative infinity
    LB: INT(-3.7) = -4
    """
    return math.floor(x)


def lb_fix(x: float) -> int:
    """
    FIX function - truncate toward zero
    LB: FIX(-3.7) = -3
    """
    return int(x)


def lb_sgn(x: float) -> int:
    """
    SGN function - sign of number
    Returns: -1, 0, or 1
    """
    if x > 0:
        return 1
    elif x < 0:
        return -1
    return 0


def lb_rnd(limit: float = None) -> float:
    """
    RND function - random number
    
    RND       -> Returns random float between 0 and 1
    RND(n)    -> Returns random integer between 1 and n (inclusive)
    """
    if limit is None:
        return random.random()
    return random.randint(1, int(limit))


# ========== String Functions ==========

def lb_left(s: str, n: int) -> str:
    """
    LEFT$ function - returns leftmost n characters
    """
    return str(s)[:int(n)]


def lb_right(s: str, n: int) -> str:
    """
    RIGHT$ function - returns rightmost n characters
    """
    s = str(s)
    n = int(n)
    if n <= 0:
        return ''
    return s[-n:]


def lb_mid(s: str, start: int, length: int = None) -> str:
    """
    MID$ function - returns substring
    
    LB uses 1-based indexing for the start position.
    MID$("Hello", 2, 3) -> "ell"
    """
    s = str(s)
    start = int(start) - 1  # Convert to 0-based
    
    if length is None:
        return s[start:]
    
    length = int(length)
    return s[start:start + length]


def lb_instr(haystack: str, needle: str, start: int = 1) -> int:
    """
    INSTR function - find substring position
    
    Returns position (1-based) or 0 if not found
    """
    haystack = str(haystack)
    needle = str(needle)
    start = int(start) - 1  # Convert to 0-based
    
    try:
        return haystack.index(needle, start) + 1
    except ValueError:
        return 0


def lb_val(s: str) -> float:
    """
    VAL function - convert string to number
    
    Returns 0 if conversion fails
    """
    try:
        s = str(s).strip()
        # Handle hex/octal prefixes that LB might use
        if s.startswith('&H'):
            return float(int(s[2:], 16))
        elif s.startswith('&O'):
            return float(int(s[2:], 8))
        return float(s)
    except (ValueError, TypeError):
        return 0.0


def lb_space(n: int) -> str:
    """
    SPACE$ function - returns string of n spaces
    """
    return ' ' * int(n)


# ========== Date/Time Functions ==========

def lb_date() -> str:
    """
    DATE$ function - returns current date as "MM/DD/YYYY"
    """
    return datetime.now().strftime("%m/%d/%Y")


def lb_time() -> str:
    """
    TIME$ function - returns current time as "HH:MM:SS"
    """
    return datetime.now().strftime("%H:%M:%S")


def lb_timer() -> float:
    """
    TIMER function - seconds since midnight
    """
    now = datetime.now()
    return now.hour * 3600 + now.minute * 60 + now.second + now.microsecond / 1000000


# ========== File Functions ==========

def lb_eof(handle: Any) -> int:
    """
    EOF function - check if end of file reached
    Returns: -1 (True) or 0 (False)
    """
    if handle in _file_handles:
        f = _file_handles[handle]
        # Check if we've reached EOF
        pos = f.tell()
        f.seek(0, 2)  # Go to end
        end = f.tell()
        f.seek(pos)  # Restore position
        return -1 if pos >= end else 0
    return -1


def lb_get_err() -> int:
    """
    ERR function - returns last error number
    """
    return _error_state.get('number', 0)


def lb_get_err_str() -> str:
    """
    ERR$ function - returns last error message
    """
    return _error_state.get('message', '')


def lb_loc(handle: Any) -> int:
    """
    LOC function - returns current file position
    For random files: returns record number
    For sequential: returns byte position
    """
    if handle in _file_handles:
        f = _file_handles[handle]
        try:
            return f.tell()
        except:
            pass
    return 0


def lb_lof(handle: Any) -> int:
    """
    LOF function - returns length of file in bytes
    """
    if handle in _file_handles:
        f = _file_handles[handle]
        try:
            pos = f.tell()
            f.seek(0, 2)
            size = f.tell()
            f.seek(pos)
            return size
        except:
            pass
    return 0


def lb_inkey() -> str:
    """
    INKEY$ function - returns key pressed (non-blocking)
    """
    try:
        import msvcrt
        if msvcrt.kbhit():
            return msvcrt.getch().decode('utf-8', errors='ignore')
    except ImportError:
        # Unix-like systems
        import select
        import termios
        import tty
        
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setcbreak(fd)
            if select.select([sys.stdin], [], [], 0)[0]:
                return sys.stdin.read(1)
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
    
    return ''


# ========== Error Handling ==========

_error_state: Dict[str, Any] = {'number': 0, 'message': '', 'handler': None}


def lb_on_error(label: Optional[str]):
    """
    ON ERROR GOTO handler setup
    
    label: Label name to jump to on error, or None to disable
    """
    _error_state['handler'] = label


def _lb_raise_error(errno: int, message: str):
    """Internal: Raise a BASIC-style error"""
    _error_state['number'] = errno
    _error_state['message'] = message
    
    if _error_state['handler']:
        # Would jump to handler in real implementation
        pass
    else:
        raise RuntimeError(f"LB Error {errno}: {message}")


# ========== File I/O ==========

_file_handles: Dict[str, TextIO] = {}
_file_modes: Dict[str, str] = {}


def lb_open(filename: str, mode: str = 'r') -> str:
    """
    OPEN statement - open a file
    
    Returns: handle name
    """
    handle = f"#file_{len(_file_handles) + 1}"
    f = open(filename, mode)
    _file_handles[handle] = f
    _file_modes[handle] = mode
    return handle


def lb_close(handle: str):
    """
    CLOSE statement - close file(s)
    """
    if handle in _file_handles:
        _file_handles[handle].close()
        del _file_handles[handle]
        del _file_modes[handle]


def lb_input(handle: str = None) -> str:
    """
    INPUT #handle - read from file
    """
    if handle and handle in _file_handles:
        line = _file_handles[handle].readline()
        return line.strip() if line else ''
    return ''


def lb_line_input(handle: str = None) -> str:
    """
    LINE INPUT #handle - read entire line from file
    """
    if handle and handle in _file_handles:
        line = _file_handles[handle].readline()
        return line.rstrip('\n\r') if line else ''
    return ''


def lb_print(handle: str, *args):
    """
    PRINT #handle - write to file
    """
    if handle in _file_handles:
        output = ' '.join(str(a) for a in args)
        _file_handles[handle].write(output + '\n')
        _file_handles[handle].flush()


def lb_get(handle: str, record: int = None):
    """
    GET statement - read record from random access file
    """
    # Simplified implementation - actual would use FIELD and buffer
    if handle in _file_handles and record is not None:
        f = _file_handles[handle]
        # Assuming fixed record size for simplicity
        f.seek(record * 256)
        return f.read(256)
    return ''


def lb_put(handle: str, record: int = None):
    """
    PUT statement - write record to random access file
    """
    if handle in _file_handles and record is not None:
        f = _file_handles[handle]
        f.seek(record * 256)
        # Write buffer content
        f.write(' ' * 256)  # Placeholder


def lb_seek(handle: str, position: int):
    """
    SEEK statement - set file position
    """
    if handle in _file_handles:
        _file_handles[handle].seek(int(position))


# ========== Utility Functions ==========

def lb_create_array(dims: List[int]) -> Any:
    """
    Create multi-dimensional array with given dimensions
    """
    if len(dims) == 1:
        return [0] * dims[0]
    elif len(dims) == 2:
        return [[0 for _ in range(dims[1])] for _ in range(dims[0])]
    else:
        # Recursive for higher dimensions
        def create(d):
            if len(d) == 1:
                return [0] * d[0]
            return [create(d[1:]) for _ in range(d[0])]
        return create(dims)


def lb_play(notes: str):
    """
    PLAY statement - play musical notes
    Simplified implementation using beep
    """
    # This is a placeholder - real implementation would
    # parse note strings and play audio
    print(f"[PLAY: {notes}]")


def lb_cls(handle: str = None):
    """
    CLS statement - clear screen
    """
    if handle:
        # Graphics window CLS
        pass
    else:
        # Console CLS
        os.system('cls' if os.name == 'nt' else 'clear')

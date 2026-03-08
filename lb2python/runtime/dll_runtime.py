"""
DLL Runtime - Dynamic Library Call Support

Provides Liberty BASIC DLL call compatibility using Python's ctypes.
Supports Windows DLL calls with various parameter types.
"""

import ctypes
import os
import sys
from typing import Dict, Any, List, Tuple, Optional
from ctypes import wintypes


# ========== DLL Management ==========

_dlls: Dict[str, ctypes.CDLL] = {}


def lb_open_dll(filename: str) -> str:
    """
    OPEN "filename" FOR DLL AS #handle
    
    Load a DLL file
    """
    handle = f"#dll_{len(_dlls) + 1}"
    
    # Handle extension
    if not filename.endswith('.dll'):
        filename += '.dll'
    
    # Try to load the DLL
    try:
        dll = ctypes.WinDLL(filename) if sys.platform == 'win32' else ctypes.CDLL(filename)
        _dlls[handle] = dll
    except OSError as e:
        raise RuntimeError(f"Cannot load DLL '{filename}': {e}")
    
    return handle


def lb_close_dll(handle: str):
    """
    CLOSE #handle for DLLs
    """
    if handle in _dlls:
        # Note: Python doesn't directly support unloading DLLs
        # We just remove the reference
        del _dlls[handle]


# ========== Type Mapping ==========

_TYPE_MAP = {
    'word': ctypes.c_ushort,
    'short': ctypes.c_short,
    'long': ctypes.c_long,
    'ulong': ctypes.c_ulong,
    'int': ctypes.c_int,
    'uint': ctypes.c_uint,
    'float': ctypes.c_float,
    'double': ctypes.c_double,
    'byte': ctypes.c_byte,
    'ubyte': ctypes.c_ubyte,
    'char': ctypes.c_char,
    'uchar': ctypes.c_ubyte,
    'struct': ctypes.c_void_p,
    'ptr': ctypes.c_void_p,
    'pointer': ctypes.c_void_p,
    'lpstr': ctypes.c_char_p,
    'lpcstr': ctypes.c_char_p,
    'lpcwstr': ctypes.c_wchar_p,
    'lpwstr': ctypes.c_wchar_p,
    'bstr': ctypes.c_wchar_p,
    'boolean': ctypes.c_bool,
    'bool': ctypes.c_bool,
    'handle': wintypes.HANDLE if sys.platform == 'win32' else ctypes.c_void_p,
    'hwnd': wintypes.HWND if sys.platform == 'win32' else ctypes.c_void_p,
    'hdc': wintypes.HDC if sys.platform == 'win32' else ctypes.c_void_p,
}

_RETURN_TYPE_MAP = {
    'void': None,
    'none': None,
    'word': ctypes.c_ushort,
    'short': ctypes.c_short,
    'long': ctypes.c_long,
    'ulong': ctypes.c_ulong,
    'int': ctypes.c_int,
    'uint': ctypes.c_uint,
    'float': ctypes.c_float,
    'double': ctypes.c_double,
    'byte': ctypes.c_byte,
    'ubyte': ctypes.c_ubyte,
    'char': ctypes.c_char,
    'struct': ctypes.c_void_p,
    'ptr': ctypes.c_void_p,
    'pointer': ctypes.c_void_p,
    'lpstr': ctypes.c_char_p,
    'lpcstr': ctypes.c_char_p,
    'lpcwstr': ctypes.c_wchar_p,
    'lpwstr': ctypes.c_wchar_p,
    'bstr': ctypes.c_wchar_p,
    'boolean': ctypes.c_bool,
    'bool': ctypes.c_bool,
    'handle': wintypes.HANDLE if sys.platform == 'win32' else ctypes.c_void_p,
    'hwnd': wintypes.HWND if sys.platform == 'win32' else ctypes.c_void_p,
}


def lb_calldll(handle: str, function_name: str, 
               params: List[Tuple[Any, str, bool]],
               return_type: str = 'long') -> Any:
    """
    CALLDLL #handle, "function", params, return_type
    
    Args:
        handle: DLL handle
        function_name: Function name to call
        params: List of (value, type, byref) tuples
        return_type: Return type specification
    
    Returns:
        Function return value
    """
    if handle not in _dlls:
        raise RuntimeError(f"Invalid DLL handle: {handle}")
    
    dll = _dlls[handle]
    
    # Get function
    try:
        func = getattr(dll, function_name)
    except AttributeError:
        raise RuntimeError(f"Function '{function_name}' not found in DLL")
    
    # Set return type
    ret_type = _RETURN_TYPE_MAP.get(return_type.lower(), ctypes.c_long)
    func.restype = ret_type
    
    # Prepare arguments
    argtypes = []
    args = []
    byref_values = []  # Keep references to avoid garbage collection
    
    for value, param_type, byref in params:
        c_type = _TYPE_MAP.get(param_type.lower(), ctypes.c_long)
        
        if byref:
            # Create ctypes variable for byref
            c_val = c_type(value)
            byref_values.append(c_val)
            argtypes.append(ctypes.POINTER(c_type))
            args.append(ctypes.byref(c_val))
        else:
            argtypes.append(c_type)
            
            # Convert value appropriately
            if c_type == ctypes.c_char_p and isinstance(value, str):
                args.append(value.encode('utf-8'))
            elif c_type == ctypes.c_wchar_p and isinstance(value, str):
                args.append(value)
            else:
                args.append(c_type(value))
    
    func.argtypes = argtypes
    
    # Call function
    try:
        result = func(*args)
    except Exception as e:
        raise RuntimeError(f"DLL call failed: {e}")
    
    # Return appropriate value
    if return_type.lower() in ('void', 'none'):
        return None
    
    return result


# ========== Utility Functions ==========

def lb_get_last_error() -> int:
    """
    Get last Windows error code
    """
    if sys.platform == 'win32':
        return ctypes.GetLastError()
    return 0


def lb_set_last_error(error_code: int):
    """
    Set Windows last error code
    """
    if sys.platform == 'win32':
        ctypes.SetLastError(error_code)


# ========== Common Windows API Helpers ==========

def lb_message_box(text: str, caption: str = "", style: int = 0) -> int:
    """
    Display Windows message box
    
    Styles:
        0 = OK
        1 = OK/Cancel
        2 = Abort/Retry/Ignore
        3 = Yes/No/Cancel
        4 = Yes/No
        5 = Retry/Cancel
    """
    if sys.platform != 'win32':
        print(f"[{caption}] {text}")
        return 1
    
    try:
        user32 = ctypes.windll.user32
        result = user32.MessageBoxW(0, text, caption, style)
        return result
    except Exception as e:
        print(f"[{caption}] {text}")
        return 1


def lb_get_system_metrics(index: int) -> int:
    """
    Get Windows system metrics
    
    Common indexes:
        0 = Screen width
        1 = Screen height
    """
    if sys.platform != 'win32':
        return 0
    
    try:
        user32 = ctypes.windll.user32
        return user32.GetSystemMetrics(index)
    except:
        return 0

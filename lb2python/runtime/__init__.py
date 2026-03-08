"""
LB2Python Runtime Library

Provides Liberty BASIC compatibility functions for generated Python code.
"""

from .basic_runtime import (
    lb_int, lb_fix, lb_sgn, lb_rnd,
    lb_left, lb_right, lb_mid, lb_instr, lb_val, lb_space,
    lb_date, lb_time, lb_timer,
    lb_eof, lb_get_err, lb_get_err_str, lb_loc, lb_lof,
    lb_inkey, lb_on_error,
    lb_open, lb_close, lb_input, lb_line_input, lb_print, lb_get, lb_put, lb_seek,
    lb_create_array, lb_play, lb_cls
)

try:
    from .gui_runtime import (
        lb_open_window, lb_close_window, lb_button, lb_textbox, lb_listbox,
        lb_trapclose, lb_print_to, lb_wait, lb_notice, lb_confirm, lb_prompt
    )
except ImportError:
    # tkinter not available
    lb_open_window = lb_close_window = lb_button = lb_textbox = lb_listbox = None
    lb_trapclose = lb_print_to = lb_wait = lb_notice = lb_confirm = lb_prompt = None

from .network_runtime import (
    lb_open_tcp, lb_send, lb_receive, lb_close_socket, lb_http_get
)

from .dll_runtime import (
    lb_open_dll, lb_calldll, lb_close_dll
)

__all__ = [
    # Basic
    'lb_int', 'lb_fix', 'lb_sgn', 'lb_rnd',
    'lb_left', 'lb_right', 'lb_mid', 'lb_instr', 'lb_val', 'lb_space',
    'lb_date', 'lb_time', 'lb_timer',
    'lb_eof', 'lb_get_err', 'lb_get_err_str', 'lb_loc', 'lb_lof',
    'lb_inkey', 'lb_on_error',
    'lb_open', 'lb_close', 'lb_input', 'lb_line_input', 'lb_print', 'lb_get', 'lb_put', 'lb_seek',
    'lb_create_array', 'lb_play', 'lb_cls',
    # GUI
    'lb_open_window', 'lb_close_window', 'lb_button', 'lb_textbox', 'lb_listbox',
    'lb_trapclose', 'lb_print_to', 'lb_wait', 'lb_notice', 'lb_confirm', 'lb_prompt',
    # Network
    'lb_open_tcp', 'lb_send', 'lb_receive', 'lb_close_socket', 'lb_http_get',
    # DLL
    'lb_open_dll', 'lb_calldll', 'lb_close_dll',
]

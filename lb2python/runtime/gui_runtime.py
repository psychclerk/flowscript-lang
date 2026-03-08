"""
GUI Runtime - tkinter-based Liberty BASIC GUI compatibility

Provides LB-compatible window, control, and event handling
using Python's tkinter library.
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from typing import Dict, Any, Optional, Callable, List
import threading


# ========== Window Management ==========

_windows: Dict[str, tk.Tk] = {}
_controls: Dict[str, Any] = {}
_event_handlers: Dict[str, Callable] = {}
_main_loop_running = False


def lb_open_window(title: str, style: str = 'normal') -> str:
    """
    OPEN "title" FOR WINDOW AS #handle
    
    Creates a new window with given title and style.
    Styles: 'normal', 'nf' (no frame), 'nlf' (no line frame),
            'popup', 'dialog'
    """
    handle = f"#win_{len(_windows) + 1}"
    
    # Handle different window styles
    if style.lower() in ('nf', 'nlf'):
        root = tk.Toplevel()
        root.overrideredirect(True)
    elif style.lower() == 'popup':
        root = tk.Toplevel()
    elif style.lower() == 'dialog':
        root = tk.Toplevel()
    else:
        root = tk.Tk()
    
    root.title(title)
    root.geometry("400x300")
    
    _windows[handle] = root
    return handle


def lb_close_window(handle: str):
    """
    CLOSE #handle for windows
    """
    if handle in _windows:
        _windows[handle].destroy()
        del _windows[handle]


def lb_wait():
    """
    WAIT statement - enter event loop
    """
    global _main_loop_running
    
    # Start main loop in first window
    if _windows:
        main_window = list(_windows.values())[0]
        _main_loop_running = True
        main_window.mainloop()
        _main_loop_running = False


def lb_trapclose(handle: str, callback: Callable):
    """
    PRINT #handle, "trapclose [label]"
    
    Sets up window close handler
    """
    if handle in _windows:
        window = _windows[handle]
        
        def on_closing():
            callback()
        
        window.protocol("WM_DELETE_WINDOW", on_closing)


# ========== Control Creation ==========

def lb_button(handle_id: str, label: str, callback: Callable,
              x: int, y: int, width: int, height: int,
              parent: str = "#win_1"):
    """
    BUTTON #handle, "label", [label], x, y, width, height
    """
    if parent not in _windows:
        return
    
    window = _windows[parent]
    
    btn = tk.Button(window, text=label, command=callback)
    btn.place(x=x, y=y, width=width, height=height)
    
    _controls[handle_id] = btn
    _event_handlers[handle_id] = callback


def lb_textbox(handle_id: str, x: int, y: int, width: int, height: int,
               parent: str = "#win_1"):
    """
    TEXTBOX #handle, x, y, width, height
    """
    if parent not in _windows:
        return
    
    window = _windows[parent]
    
    txt = tk.Entry(window)
    txt.place(x=x, y=y, width=width, height=height)
    
    _controls[handle_id] = txt


def lb_listbox(handle_id: str, x: int, y: int, width: int, height: int,
               parent: str = "#win_1"):
    """
    LISTBOX #handle, x, y, width, height
    """
    if parent not in _windows:
        return
    
    window = _windows[parent]
    
    frame = tk.Frame(window)
    frame.place(x=x, y=y, width=width, height=height)
    
    lst = tk.Listbox(frame)
    scrollbar = tk.Scrollbar(frame, orient=tk.VERTICAL, command=lst.yview)
    lst.configure(yscrollcommand=scrollbar.set)
    
    lst.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    _controls[handle_id] = lst


def lb_combobox(handle_id: str, x: int, y: int, width: int, height: int,
                parent: str = "#win_1"):
    """
    COMBOBOX #handle, x, y, width, height
    """
    if parent not in _windows:
        return
    
    window = _windows[parent]
    
    combo = ttk.Combobox(window)
    combo.place(x=x, y=y, width=width)
    
    _controls[handle_id] = combo


def lb_statictext(handle_id: str, text: str, x: int, y: int, 
                  width: int, height: int, parent: str = "#win_1"):
    """
    STATICTEXT #handle, "text", x, y, width, height
    """
    if parent not in _windows:
        return
    
    window = _windows[parent]
    
    lbl = tk.Label(window, text=text)
    lbl.place(x=x, y=y, width=width, height=height)
    
    _controls[handle_id] = lbl


# ========== Control Access ==========

def lb_set_text(handle_id: str, text: str):
    """
    Set text of textbox, statictext, etc.
    """
    if handle_id in _controls:
        widget = _controls[handle_id]
        
        if isinstance(widget, tk.Entry):
            widget.delete(0, tk.END)
            widget.insert(0, text)
        elif isinstance(widget, tk.Label):
            widget.config(text=text)
        elif isinstance(widget, tk.Listbox):
            widget.delete(0, tk.END)
            widget.insert(tk.END, text)


def lb_get_text(handle_id: str) -> str:
    """
    Get text from textbox or other control
    """
    if handle_id in _controls:
        widget = _controls[handle_id]
        
        if isinstance(widget, tk.Entry):
            return widget.get()
        elif isinstance(widget, tk.Label):
            return widget.cget('text')
        elif isinstance(widget, tk.Listbox):
            selection = widget.curselection()
            if selection:
                return widget.get(selection[0])
    
    return ''


def lb_add_list(handle_id: str, item: str):
    """
    Add item to listbox
    """
    if handle_id in _controls:
        widget = _controls[handle_id]
        if isinstance(widget, tk.Listbox):
            widget.insert(tk.END, item)


def lb_clear_list(handle_id: str):
    """
    Clear all items from listbox
    """
    if handle_id in _controls:
        widget = _controls[handle_id]
        if isinstance(widget, tk.Listbox):
            widget.delete(0, tk.END)


# ========== Graphics Commands ==========

_graphics_canvases: Dict[str, tk.Canvas] = {}


def lb_graphics_window(handle_id: str, width: int = 400, height: int = 300,
                       parent: str = "#win_1") -> str:
    """
    OPEN "title" FOR GRAPHICS AS #handle
    """
    if parent not in _windows:
        return handle_id
    
    window = _windows[parent]
    
    canvas = tk.Canvas(window, width=width, height=height, bg='white')
    canvas.pack()
    
    _graphics_canvases[handle_id] = canvas
    return handle_id


def lb_print_to(handle: str, command: str):
    """
    PRINT #handle, "command" - graphics commands
    
    Commands: CLS, DOWN, UP, GOTO x y, LINE x y, BOX x y, CIRCLE x y r,
              PIE x y r start end, PSET x y, PRESET x y, etc.
    """
    if handle not in _graphics_canvases:
        return
    
    canvas = _graphics_canvases[handle]
    parts = command.strip().lower().split()
    
    if not parts:
        return
    
    cmd = parts[0]
    
    try:
        if cmd == 'cls':
            canvas.delete('all')
        
        elif cmd == 'down':
            # Enable drawing (pen down)
            pass
        
        elif cmd == 'up':
            # Disable drawing (pen up)
            pass
        
        elif cmd == 'goto' and len(parts) >= 3:
            x, y = int(parts[1]), int(parts[2])
            canvas.move('pen', x, y)
        
        elif cmd == 'line' and len(parts) >= 5:
            x1, y1, x2, y2 = int(parts[1]), int(parts[2]), int(parts[3]), int(parts[4])
            canvas.create_line(x1, y1, x2, y2)
        
        elif cmd == 'box' and len(parts) >= 5:
            x1, y1, x2, y2 = int(parts[1]), int(parts[2]), int(parts[3]), int(parts[4])
            canvas.create_rectangle(x1, y1, x2, y2)
        
        elif cmd == 'circle' and len(parts) >= 4:
            x, y, r = int(parts[1]), int(parts[2]), int(parts[3])
            canvas.create_oval(x - r, y - r, x + r, y + r)
        
        elif cmd == 'pie' and len(parts) >= 6:
            x, y, r, start, end = int(parts[1]), int(parts[2]), int(parts[3]), int(parts[4]), int(parts[5])
            canvas.create_arc(x - r, y - r, x + r, y + r, 
                            start=start, extent=end - start, style=tk.PIESLICE)
        
        elif cmd == 'pset' and len(parts) >= 3:
            x, y = int(parts[1]), int(parts[2])
            canvas.create_oval(x - 1, y - 1, x + 1, y + 1, fill='black')
        
        elif cmd == 'preset' and len(parts) >= 3:
            x, y = int(parts[1]), int(parts[2])
            canvas.create_oval(x - 1, y - 1, x + 1, y + 1, fill='white')
    
    except (ValueError, IndexError):
        pass  # Invalid command format


# ========== Dialog Functions ==========

def lb_notice(text: str):
    """
    NOTICE "message" - show message dialog
    """
    messagebox.showinfo("Notice", text)


def lb_confirm(message: str) -> str:
    """
    CONFIRM "message"; result$
    
    Returns: "yes" or "no"
    """
    result = messagebox.askyesno("Confirm", message)
    return "yes" if result else "no"


def lb_prompt(message: str, default: str = "") -> str:
    """
    PROMPT "message"; "default"; result$
    
    Returns: user input or default
    """
    result = simpledialog.askstring("Input", message, initialvalue=default)
    return result if result else default

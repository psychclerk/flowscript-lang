"""
Network Runtime - TCP/IP and HTTP operations

Provides Liberty BASIC network operation compatibility
using Python's socket and urllib modules.
"""

import socket
import urllib.request
import urllib.error
from typing import Dict, Optional, Tuple


# ========== Socket Management ==========

_sockets: Dict[str, socket.socket] = {}


def lb_open_tcp(host: str, port: int) -> str:
    """
    OPEN "host:port" FOR RANDOM AS #handle (TCP client)
    """
    handle = f"#tcp_{len(_sockets) + 1}"
    
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((host, int(port)))
    
    _sockets[handle] = sock
    return handle


def lb_close_socket(handle: str):
    """
    CLOSE #handle for network connections
    """
    if handle in _sockets:
        _sockets[handle].close()
        del _sockets[handle]


def lb_send(handle: str, data: str):
    """
    Send data over TCP socket
    """
    if handle in _sockets:
        sock = _sockets[handle]
        sock.sendall(data.encode('utf-8'))


def lb_receive(handle: str, size: int = 1024) -> str:
    """
    Receive data from TCP socket
    """
    if handle in _sockets:
        sock = _sockets[handle]
        try:
            data = sock.recv(int(size))
            return data.decode('utf-8', errors='ignore')
        except socket.error:
            return ''
    return ''


# ========== HTTP Operations ==========

def lb_http_get(url: str) -> str:
    """
    HTTP GET request
    
    Returns: Response body as string
    """
    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            return response.read().decode('utf-8', errors='ignore')
    except urllib.error.URLError as e:
        return f"Error: {e}"
    except Exception as e:
        return f"Error: {e}"


def lb_http_post(url: str, data: str, content_type: str = "application/x-www-form-urlencoded") -> str:
    """
    HTTP POST request
    
    Args:
        url: Target URL
        data: POST data string
        content_type: Content-Type header
    
    Returns: Response body as string
    """
    try:
        headers = {
            'Content-Type': content_type,
            'Content-Length': str(len(data))
        }
        
        req = urllib.request.Request(
            url,
            data=data.encode('utf-8'),
            headers=headers,
            method='POST'
        )
        
        with urllib.request.urlopen(req, timeout=30) as response:
            return response.read().decode('utf-8', errors='ignore')
    except urllib.error.URLError as e:
        return f"Error: {e}"
    except Exception as e:
        return f"Error: {e}"


# ========== Server Operations ==========

_server_sockets: Dict[str, socket.socket] = {}


def lb_open_server(port: int) -> str:
    """
    OPEN "port" FOR SERVER AS #handle
    
    Creates a listening socket
    """
    handle = f"#server_{len(_server_sockets) + 1}"
    
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(('', int(port)))
    sock.listen(5)
    
    _server_sockets[handle] = sock
    return handle


def lb_accept(handle: str) -> Tuple[str, str]:
    """
    Accept incoming connection on server socket
    
    Returns: (client_handle, client_address)
    """
    if handle not in _server_sockets:
        return ("", "")
    
    server_sock = _server_sockets[handle]
    client_sock, address = server_sock.accept()
    
    client_handle = f"#client_{len(_sockets) + 1}"
    _sockets[client_handle] = client_sock
    
    return (client_handle, f"{address[0]}:{address[1]}")


# ========== Utility Functions ==========

def lb_get_host_ip() -> str:
    """
    Get local machine IP address
    """
    try:
        # Connect to a remote host to get local IP
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def lb_get_host_name() -> str:
    """
    Get local machine hostname
    """
    return socket.gethostname()


def lb_resolve_host(hostname: str) -> str:
    """
    Resolve hostname to IP address
    """
    try:
        return socket.gethostbyname(hostname)
    except socket.gaierror:
        return ""

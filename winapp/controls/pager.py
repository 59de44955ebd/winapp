# https://learn.microsoft.com/en-us/windows/win32/controls/pager-control-reference
from winapp.window import *

class NMPGSCROLL(Structure):
    _fields_ = [
        ("hdr", NMHDR),
        ("fwKeys", WORD),
        ("rcParent", RECT),
        ("iDir", INT),
        ("iXpos", INT),
        ("iYpos", INT),
        ("iScroll", INT)
    ]

class NMPGCALCSIZE(Structure):
    _fields_ = [
        ("hdr",          NMHDR),
        ("dwFlag",       DWORD),
        ("iWidth",       INT),
        ("iHeight",      INT),
    ]

class NMPGHOTITEM(Structure):
    _fields_ = [
        ("hdr", NMHDR),
        ("idOld", INT),
        ("idNew", INT),
        ("dwFlags", DWORD),
    ]


########################################
# Wrapper Class
########################################
class Pager(Window):

    ########################################
    #
    ########################################
    def __init__(
        self,
        parent_window = None,
        style = WS_CHILD | WS_VISIBLE,
        ex_style = 0,
        left = 0, top = 0, width = 0, height = 0,
        window_title = None,
        wrap_hwnd = None
    ):
        super().__init__(
            WC_PAGER,
            parent_window = parent_window,
            style = style,
            ex_style = ex_style,
            left = left, top = top, width = width, height = height,
            window_title = window_title,
            wrap_hwnd = wrap_hwnd
        )

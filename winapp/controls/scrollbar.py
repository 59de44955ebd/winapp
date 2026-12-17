# https://learn.microsoft.com/en-us/windows/win32/controls/scroll-bars
from winapp.window import *

class SCROLLINFO(Structure):
    def __init__(self, *args, **kwargs):
        super(SCROLLINFO, self).__init__(*args, **kwargs)
        self.cbSize = sizeof(self)
    _fields_ = [
        ("cbSize",      UINT),
        ("fMask",       UINT),
        ("nMin",        INT),
        ("nMax",        INT),
        ("nPage",       UINT),
        ("nPos",        INT),
        ("nTrackPos",   INT),
    ]

user32.GetScrollInfo.argtypes = (HWND, INT, POINTER(SCROLLINFO))
user32.SetScrollInfo.argtypes = (HWND, INT, POINTER(SCROLLINFO), BOOL)


########################################
# Wrapper Class
########################################
class Scrollbar(Window):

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
        wrap_hwnd = None,
    ):
        super().__init__(
            WC_SCROLLBAR,
            parent_window = parent_window,
            style = style,
            ex_style = ex_style,
            left = left, top = top, width = width, height = height,
            window_title = window_title,
            wrap_hwnd = wrap_hwnd,
        )

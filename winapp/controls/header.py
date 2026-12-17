# https://learn.microsoft.com/en-us/windows/win32/controls/header-control-reference
from winapp.window import *

class HDITEMW(Structure):
    _fields_ = [
        ("mask", UINT),
        ("cxy", INT),
        ("pszText", LPWSTR),
        ("hbm", HBITMAP),
        ("cchTextMax", INT),
        ("fmt", INT),
        ("lParam", LPARAM),
        ("iImage", INT),
        ("iOrder", INT),
        ("type", UINT),
        ("pvFilter", c_voidp),
        ("state", UINT),
    ]

class NMHEADERW(Structure):
    _fields_ = [
        ("hdr", NMHDR),
        ("iItem", INT),
        ("iButton", INT),
        ("pitem", POINTER(HDITEMW)),
    ]

class NMHDDISPINFOW(Structure):
    _fields_ = [
        ("hdr", NMHDR),
        ("iItem", INT),
        ("mask", UINT),
        ("pszText", LPWSTR),
        ("cchTextMax", INT),
        ("iImage", INT),
        ("lParam", LPARAM),
    ]

class NMHDFILTERBTNCLICK(Structure):
    _fields_ = [
        ("hdr", NMHDR),
        ("iItem", INT),
        ("rc", RECT),
    ]


########################################
# Wrapper Class
########################################
class Header(Window):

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
            WC_HEADER,
            parent_window = parent_window,
            style = style,
            ex_style = ex_style,
            left = left, top = top, width = width, height = height,
            window_title = window_title,
            wrap_hwnd = wrap_hwnd
        )


if __name__ == '__main__':
    from winapp.mainwin import *

    main = MainWin(width=480, height=240, window_title='Header')

    header = Header(
        main,
        style=WS_CHILD | WS_VISIBLE | HDS_HORZ | HDS_DRAGDROP #| HDS_OVERFLOW | HDS_BUTTONS
    )

    hdi = HDITEMW()
    hdi.mask = HDI_TEXT | HDI_FORMAT | HDI_WIDTH
    hdi.cxy = 70
    hdi.fmt = HDF_LEFT | HDF_STRING #| HDF_SPLITBUTTON
    for i in range(5):
        hdi.pszText = f"Header {i + 1}"
        header.send_message(HDM_INSERTITEMW, i, byref(hdi))

    def _on_WM_SIZE(hwnd, wparam, lparam):
        width, height = lparam & 0xFFFF, (lparam >> 16) & 0xFFFF
        header.set_window_pos(width=width, height=20, flags=SWP_NOMOVE)

    main.register_message_callback(WM_SIZE, _on_WM_SIZE)

    main.show()
    main.run()

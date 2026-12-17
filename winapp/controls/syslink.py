# https://learn.microsoft.com/en-us/windows/win32/controls/syslink-control-entry
from winapp.window import *

MAX_LINKID_TEXT = 48
L_MAX_URL_LENGTH = (2048 + 32 + sizeof(c_wchar_p("://")))

class LITEM(Structure):
    _fields_ = [
        ("mask", UINT),
        ("iLink", INT),
        ("state", UINT),
        ("stateMask", UINT),
        ("szID", WCHAR * MAX_LINKID_TEXT),
        ("szUrl", WCHAR * L_MAX_URL_LENGTH),
    ]

class NMLINK(Structure):
    _fields_ = [
        ("hdr", NMHDR),
        ("item", LITEM),
    ]


########################################
# Wrapper Class
########################################
class SysLink(Window):

    ########################################
    #
    ########################################
    def __init__(
        self,
        parent_window = None,
        style = WS_CHILD | WS_VISIBLE | LWS_TRANSPARENT,
        ex_style = 0,
        left = 0, top = 0, width = 0, height = 0,
        window_title = None,
        wrap_hwnd = None
    ):
        super().__init__(
            WC_SYSLINK,
            parent_window = parent_window,
            style = style,
            ex_style = ex_style,
            left = left, top = top, width = width, height = height,
            window_title = window_title,
            wrap_hwnd = wrap_hwnd
        )


if __name__ == '__main__':
    from winapp.mainwin import *

    main = MainWin(width=360, height=110, window_title='SysLink')

    syslink = SysLink(
        main,
        style=WS_BORDER | WS_CHILD | WS_VISIBLE | WS_TABSTOP,
        left=20, top=20,
        width=300, height=20,
        window_title="For more information, <a href=\"https://www.microsoft.com\">click here</a> or <a id=\"INFO\">here</a>."
    )

    main.show()
    main.run()

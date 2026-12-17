# https://learn.microsoft.com/en-us/windows/win32/controls/toolbar-control-reference
from winapp.window import *

TBBUTTON_RESERVED_SIZE = 6

class TBBUTTON(Structure):
    def __init__(self, iBitmap = 0, idCommand = 0, iString = '', fsState = TBSTATE_ENABLED, fsStyle = BTNS_BUTTON, dwData = 0):
        super(TBBUTTON, self).__init__(
            iBitmap,
            idCommand,
            fsState,
            fsStyle,
            (BYTE * TBBUTTON_RESERVED_SIZE)(),
            dwData,
            iString
        )
    _fields_ = [
        ("iBitmap", INT),
        ("idCommand", INT),
        ("fsState", BYTE),
        ("fsStyle", BYTE),
        ("bReserved", BYTE * TBBUTTON_RESERVED_SIZE),
        ("dwData", DWORD_PTR),
        ("iString", c_wchar_p),  # INT_PTR
    ]

class TBMETRICS(Structure):
    def __init__(self, *args, **kwargs):
        super(TBMETRICS, self).__init__(*args, **kwargs)
        self.cbSize = sizeof(self)
    _fields_ = [
        ("cbSize", UINT),
        ("dwMask", DWORD),
        ("cxPad", INT),
        ("cyPad", INT),
        ("cxBarPad", INT),
        ("cyBarPad", INT),
        ("cxButtonSpacing", INT),
        ("cyButtonSpacing", INT),
    ]

class TBADDBITMAP(Structure):
    _fields_ = [
        ("hInst", HINSTANCE),
        ("nID", UINT_PTR),
    ]

class TBBUTTONINFOW(Structure):
    def __init__(self, *args, **kwargs):
        super(TBBUTTONINFOW, self).__init__(*args, **kwargs)
        self.cbSize = sizeof(self)
    _fields_ = [
        ("cbSize", UINT),
        ("dwMask", DWORD),
        ("idCommand", INT),
        ("iImage", INT),
        ("fsState", BYTE),
        ("fsStyle", BYTE),
        ("cx", WORD),
        ("lParam", DWORD_PTR),
        ("pszText", LPWSTR),
        ("cchText", INT)
    ]

class NMTBCUSTOMDRAW(Structure):
    _fields_ = [
        ("nmcd", NMCUSTOMDRAW),
        ("hbrMonoDither", HBRUSH),
        ("hbrLines", HBRUSH),
        ("hpenLines", HPEN),
        ("clrText", COLORREF),
        ("clrMark", COLORREF),
        ("clrTextHighlight", COLORREF),
        ("clrBtnFace", COLORREF),
        ("clrBtnHighlight", COLORREF),
        ("clrHighlightHotTrack", COLORREF),
        ("rcText", RECT),
        ("nStringBkMode", INT),
        ("nHLStringBkMode", INT),
        ("iListGap", INT),
    ]

class TBREPLACEBITMAP(Structure):
    _fields_ = [
        ("hInstOld", HINSTANCE),
        ("nIDOld", UINT_PTR),
        ("hInstNew", HINSTANCE),
        ("nIDNew", UINT_PTR),
        ("nButtons", INT),
    ]

class NMTOOLBARW(Structure):
    _fields_ = [
        ("hdr", NMHDR),
        ("iItem", INT),
        ("tbButton", TBBUTTON),
        ("cchText", INT),
        ("pszText", LPWSTR),
        ("rcButton", RECT),
    ]

class NMTBGETINFOTIPW(Structure):
    _fields_ = [
        ("hdr", NMHDR),
        ("pszText", LPVOID),
        ("cchTextMax", INT),
        ("iItem", INT),
        ("lParam", LPARAM),
    ]

class NMTBHOTITEM(Structure):
    _fields_ = [
        ("hdr", NMHDR),
        ("idOld", INT),
        ("idNew", INT),
        ("dwFlags", DWORD),
    ]

class TBINSERTMARK(Structure):
    _fields_ = [
        ("iButton", INT),
        ("dwFlags", DWORD),
    ]


########################################
# Wrapper Class
########################################
class Toolbar(Window):

    ########################################
    #
    ########################################
    def __init__(
        self,
        parent_window = None,
        style = WS_CHILD | WS_VISIBLE | CCS_NODIVIDER,
        ex_style = 0,
        left = 0, top = 0, width = 0, height = 0,
        window_title = None,
        wrap_hwnd = None,
        h_font = H_FONT_SHELL,
    ):
        super().__init__(
            WC_TOOLBAR,
            parent_window = parent_window,
            style = style,
            ex_style = ex_style,
            left = left, top = top, width = width, height = height,
            window_title = window_title,
            wrap_hwnd = wrap_hwnd,
            h_font = h_font,
        )

        if window_title:
            user32.SetWindowTextW(self.hwnd, window_title)

        self.send_message(TB_BUTTONSTRUCTSIZE, sizeof(TBBUTTON), 0)

    ########################################
    #
    ########################################
    def update_size(self, *args):
        self.send_message(WM_SIZE, 0, 0)


if __name__ == '__main__':
    from winapp.mainwin import *

    main = MainWin(width=280, height=240, window_title='Toolbar')
    toolbar = Toolbar(
        main,
        style=WS_CHILD | WS_VISIBLE | TBSTYLE_TOOLTIPS,
        window_title='Main',
    )

    h_imagelist = comctl32.ImageList_Create(16, 16, ILC_COLOR32, 0, 0)
    comctl32.ImageList_ReplaceIcon(h_imagelist, -1, user32.LoadIconW(kernel32.GetModuleHandleW(None), LPCWSTR(1)))
    toolbar.send_message(TB_SETIMAGELIST, 0, h_imagelist)
    toolbar.send_message(TB_SETMAXTEXTROWS, 0, 0)
    num_buttons = 3
    tb_buttons = (TBBUTTON * num_buttons)()
    for i in range(num_buttons):
        tb_buttons[i] = TBBUTTON(0, i, f'Button {i + 1}')
    toolbar.send_message(TB_ADDBUTTONS, num_buttons, tb_buttons)

    main.register_message_callback(WM_SIZE, lambda *args: toolbar.update_size())
    main.show()
    main.run()

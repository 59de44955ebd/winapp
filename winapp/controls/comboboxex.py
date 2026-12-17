# https://learn.microsoft.com/en-us/windows/win32/controls/comboboxex-control-reference
from winapp.window import *
from winapp.controls.combobox import *

class COMBOBOXEXITEMW(Structure):
    _fields_ = [
        ("mask", UINT),
        ("iItem",  INT_PTR),
        ("pszText", LPWSTR),
        ("cchTextMax",  INT),
        ("iImage",  INT),
        ("iSelectedImage",  INT),
        ("iOverlay",  INT),
        ("iIndent",  INT),
        ("lParam", LPARAM),  # LPARAM
    ]

class NMCBEENDEDITW(Structure):
    _fields_ = [
        ("hdr", NMHDR),
        ("fChanged",  BOOL),
        ("iNewSelection",  INT),
        ("szText",  WCHAR * MAX_PATH),  # WCHAR * ...
        ("iWhy",  INT),
    ]


########################################
# Wrapper Class
########################################
class ComboBoxEx(Window):

    ########################################
    #
    ########################################
    def __init__(
        self,
        parent_window = None,
        style = WS_CHILD | WS_VISIBLE,
        ex_style = 0,
        left = 0, top = 0, width = 0, height = 0,
        window_text = None,
        h_font = H_FONT_SHELL,
        wrap_hwnd = None,
    ):
        super().__init__(
            WC_COMBOBOXEX,
            parent_window = parent_window,
            style = style,
            left = left, top = top, width = width, height = height,
            window_text = window_text,
            h_font = h_font,
            wrap_hwnd = wrap_hwnd,
        )

        self.hwnd_edit = self.send_message(CBEM_GETEDITCONTROL, 0, 0)


if __name__ == '__main__':
    from winapp.mainwin import *

    main = MainWin(width=280, height=240, window_text='ComboBoxEx')

    comboboxex = ComboBoxEx(
        main,
        style = WS_CHILD | WS_VISIBLE | CBS_DROPDOWN,
        left = 20, top = 20, width = 220, height = 200,
    )

    cbei = COMBOBOXEXITEMW()
    cbei.mask = CBEIF_TEXT
    for i in range(5):
        cbei.pszText = f'Item {i + 1}'
        comboboxex.send_message(CBEM_INSERTITEMW, 0, byref(cbei))

    comboboxex.send_message(CB_SETCURSEL, 0, 0)

    main.show()
    main.run()

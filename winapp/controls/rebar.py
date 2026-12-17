# https://learn.microsoft.com/en-us/windows/win32/controls/rebar-control-reference
from winapp.window import *

# https://learn.microsoft.com/en-us/windows/win32/api/commctrl/ns-commctrl-rebarbandinfow
class REBARBANDINFOW(Structure):
    def __init__(self, *args, **kwargs):
        super(REBARBANDINFOW, self).__init__(*args, **kwargs)
        self.cbSize = sizeof(self)  # REBARBANDINFO_V6_SIZE
    _fields_ = [
        ("cbSize",                UINT),
        ("fMask",                 UINT),
        ("fStyle",                UINT),
        ("clrFore",               COLORREF),
        ("clrBack",               COLORREF),
        ("lpText",                LPWSTR),
        ("cch",                   UINT),
        ("iImage",                INT),
        ("hwndChild",             HWND),
        ("cxMinChild",            UINT),
        ("cyMinChild",            UINT),
        ("cx",                    UINT),
        ("hbmBack",               HBITMAP),
        ("wID",                   UINT),
        ("cyChild",               UINT),
        ("cyMaxChild",            UINT),
        ("cyIntegral",            UINT),
        ("cxIdeal",               UINT),
        ("lParam",                LPARAM),
        ("cxHeader",              UINT),
        ("rcChevronLocation",     RECT),
        ("uChevronState",         UINT),
    ]


########################################
# Wrapper Class
########################################
class Rebar(Window):

    def __init__(
        self,
        parent_window = None,
        style = WS_CHILD | WS_VISIBLE | WS_CLIPSIBLINGS | WS_CLIPCHILDREN | RBBS_USECHEVRON, # | RBS_VARHEIGHT | CCS_NODIVIDER, # | RBS_BANDBORDERS,
        ex_style = WS_EX_TOOLWINDOW,
        left = 0, top = 0, width = 0, height = 0,
        window_title = None,
        wrap_hwnd = None,
    ):
        super().__init__(
            WC_REBAR,
            parent_window = parent_window,
            style = style,
            ex_style = ex_style,
            left = left, top = top, width = width, height = height,
            window_title = window_title,
            wrap_hwnd = wrap_hwnd,
        )

    ########################################
    #
    ########################################
    def update_size(self, *args):
        self.send_message(WM_SIZE, 0, 0)


if __name__ == '__main__':
    from winapp.mainwin import *
    from winapp.controls.toolbar import *

    main = MainWin(width=280, height=240, window_title='Rebar')

    TOOLBAR_HEIGHT = 28

    rebar = Rebar(
        main,
        style = WS_CHILD | WS_VISIBLE | WS_CLIPSIBLINGS | WS_CLIPCHILDREN | RBS_BANDBORDERS
    )

    h_imagelist = comctl32.ImageList_Create(16, 16, ILC_COLOR32, 0, 0)
    comctl32.ImageList_ReplaceIcon(h_imagelist, -1, user32.LoadIconW(kernel32.GetModuleHandleW(None), LPCWSTR(1)))

    for i in range(2):
        toolbar = Toolbar(
            main,
            style = WS_CHILD | WS_VISIBLE | TBSTYLE_TOOLTIPS | TBSTYLE_FLAT | CCS_NORESIZE | CCS_NODIVIDER,
        )

        toolbar.send_message(TB_SETIMAGELIST, 0, h_imagelist)
        toolbar.send_message(TB_SETMAXTEXTROWS, 0, 0)
        num_buttons = 3
        tb_buttons = (TBBUTTON * num_buttons)()
        for j in range(num_buttons):
            tb_buttons[j] = TBBUTTON(0, i, f'Button {j + 1}')
        toolbar.send_message(TB_ADDBUTTONS, num_buttons, tb_buttons)

        ideal_size = 100

        # Initialize band info
        rb_info = REBARBANDINFOW()
        rb_info.fMask  = (
            RBBIM_CHILD         # hwndChild is valid.
            | RBBIM_TEXT        # lpText is valid.
            | RBBIM_STYLE       # fStyle is valid.
            | RBBIM_CHILDSIZE   # child size members are valid.
            | RBBIM_SIZE
            | RBBIM_IDEALSIZE   # otherwise no chevron
        )

        rb_info.hwndChild = toolbar.hwnd
        rb_info.lpText = f'ToolBar {i + 1}'
        rb_info.fStyle = RBBS_TOPALIGN | RBBS_HIDETITLE #| RBBS_NOGRIPPER #| RBBS_USECHEVRON #| RBBS_FIXEDSIZE # | RBBS_VARIABLEHEIGHT | RBBS_CHILDEDGE #

        # Length of the band, in pixels.
        # The default width should be set to some value wider than the text.
        rb_info.cx = ideal_size

        # Ideal width of the band, in pixels. If the band is maximized to the ideal width (see RB_MAXIMIZEBAND), the rebar control will attempt to make the band this width.
        rb_info.cxIdeal = ideal_size

        # Minimum width of the child window, in pixels. The band can't be sized smaller than this value.
    #    rb_info.cxMinChild = 0 #ideal_size

        # Minimum height of the child window, in pixels. The band can't be sized smaller than this value.
        rb_info.cyMinChild = TOOLBAR_HEIGHT

        # Add the band to the rebar
        rebar.send_message(RB_INSERTBANDW, -1, byref(rb_info))

    main.register_message_callback(WM_SIZE, lambda *args: rebar.update_size())

    main.show()
    main.run()

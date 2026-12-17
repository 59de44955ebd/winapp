from winapp.controls.rebar import *
from winapp.themes import *

REBAR_DARK_BORDER_PEN = gdi32.CreatePen(PS_SOLID, 0, REBAR_DARK_BORDER_COLOR)

lb = LOGBRUSH()
lb.lbColor = REBAR_DARK_GRIP_COLOR
lb.lbStyle = PS_SOLID
REBAR_DARK_GRIP_PEN = gdi32.ExtCreatePen(PS_COSMETIC | PS_ALTERNATE, 1, byref(lb), 0, None)


########################################
# Wrapper Class
########################################
class Rebar(Rebar):

    ########################################
    #
    ########################################
    def apply_theme(self, is_dark):
        super().apply_theme(is_dark)

        if is_dark:
            uxtheme.SetWindowTheme(self.hwnd, '', '')
            self.register_message_callback(WM_ERASEBKGND, self._on_WM_ERASEBKGND)
            self.parent_window.register_message_callback(WM_NOTIFY, self._on_WM_NOTIFY)

        else:
            uxtheme.SetWindowTheme(self.hwnd, 'Explorer', None)
            self.unregister_message_callback(WM_ERASEBKGND, self._on_WM_ERASEBKGND)
            self.parent_window.unregister_message_callback(WM_NOTIFY, self._on_WM_NOTIFY)

    ########################################
    #
    ########################################
    def _on_WM_ERASEBKGND(self, hwnd, wparam, lparam):
        rc = self.get_client_rect()
        gdi32.SetDCBrushColor(wparam, REBAR_DARK_BG_COLOR)
        user32.FillRect(wparam, byref(rc), gdi32.GetStockObject(DC_BRUSH))

        # Draw a decent border at the bottom of each band
        gdi32.SelectObject(wparam, REBAR_DARK_BORDER_PEN)
        gdi32.MoveToEx(wparam, rc.left, rc.bottom - 1, None)
        gdi32.LineTo(wparam, rc.right, rc.bottom - 1)
        for i in range(self.send_message(RB_GETBANDCOUNT, 0, 0)):
            self.send_message(RB_GETRECT, i, byref(rc))
            gdi32.MoveToEx(wparam, rc.left, rc.bottom - 1, None)
            gdi32.LineTo(wparam, rc.right, rc.bottom - 1)

        return 1

    ########################################
    #
    ########################################
    def _on_WM_NOTIFY(self, hwnd, wparam, lparam):
        nmhdr = cast(lparam, POINTER(NMHDR)).contents
        msg = nmhdr.code
        if nmhdr.hwndFrom == self.hwnd:
            if msg == NM_CUSTOMDRAW:
                nmcd = cast(lparam, POINTER(NMCUSTOMDRAW)).contents

                if nmcd.dwDrawStage == CDDS_PREPAINT:
                    return CDRF_NOTIFYITEMDRAW

                elif nmcd.dwDrawStage == CDDS_ITEMPREPAINT:
                    gdi32.SetTextColor(nmcd.hdc, REBAR_DARK_TEXT_COLOR)
                    return CDRF_NOTIFYPOSTPAINT

                elif nmcd.dwDrawStage == CDDS_ITEMPOSTPAINT:
                    nmcd.rc.right = nmcd.rc.left + 5
                    nmcd.rc.bottom -= 2

                    gdi32.SetDCBrushColor(nmcd.hdc, REBAR_DARK_BG_COLOR)
                    user32.FillRect(nmcd.hdc, byref(nmcd.rc), gdi32.GetStockObject(DC_BRUSH))

                    gdi32.SelectObject(nmcd.hdc, REBAR_DARK_GRIP_PEN)
                    gdi32.MoveToEx(nmcd.hdc, nmcd.rc.left + 4, nmcd.rc.top, None)
                    gdi32.LineTo(nmcd.hdc, nmcd.rc.left + 4, nmcd.rc.bottom)

                return CDRF_DODEFAULT


if __name__ == '__main__':
    from winapp.mainwin_themed import *
    from winapp.controls_themed.toolbar import *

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
            tb_buttons[j] = TBBUTTON(0, j, f'Button {j + 1}')
        toolbar.send_message(TB_ADDBUTTONS, num_buttons, tb_buttons)

        ideal_size = 100

        rb_info = REBARBANDINFOW()
        rb_info.fMask  = (
            RBBIM_CHILD         # hwndChild is valid.
            | RBBIM_TEXT        # lpText is valid.
            | RBBIM_STYLE       # fStyle is valid.
            | RBBIM_CHILDSIZE   # child size members are valid.
            | RBBIM_SIZE
            | RBBIM_IDEALSIZE   # otherwise no chevron
            | RBBIM_ID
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
        rb_info.cxMinChild = ideal_size

        # Minimum height of the child window, in pixels. The band can't be sized smaller than this value.
        rb_info.cyMinChild = TOOLBAR_HEIGHT

        rb_info.wID = 10 + i

        # Add the band to the rebar
        rebar.send_message(RB_INSERTBANDW, -1, byref(rb_info))

    main.register_message_callback(WM_SIZE, lambda *args: rebar.update_size())

    main.apply_theme(True)

    main.show()
    main.run()

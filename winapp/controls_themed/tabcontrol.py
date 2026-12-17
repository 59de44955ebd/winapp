from winapp.controls.tabcontrol import *
from winapp.themes import *


########################################
# Wrapper Class
########################################
class TabControl(TabControl):

    ########################################
    #
    ########################################
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.hover_index = -1
        self.hwnd_updown = None

    ########################################
    #
    ########################################
    def apply_theme(self, is_dark):
        if is_dark == self.is_dark:
            return
        super().apply_theme(is_dark)

        if is_dark:
            self.register_message_callback(WM_PAINT, self._on_WM_PAINT)
            self.register_message_callback(WM_SIZE, self._on_WM_SIZE)

            self.register_message_callback(WM_HSCROLL, self._on_WM_HSCROLL)
            self.register_message_callback(WM_MOUSEMOVE, self._on_WM_MOUSEMOVE)
            self.register_message_callback(WM_MOUSELEAVE, self._on_WM_MOUSELEAVE)

        else:
            self.unregister_message_callback(WM_PAINT, self._on_WM_PAINT)
            self.unregister_message_callback(WM_SIZE, self._on_WM_SIZE)

            self.unregister_message_callback(WM_HSCROLL, self._on_WM_HSCROLL)
            self.unregister_message_callback(WM_MOUSEMOVE, self._on_WM_MOUSEMOVE)
            self.unregister_message_callback(WM_MOUSELEAVE, self._on_WM_MOUSELEAVE)

        if self.hwnd_updown:
            uxtheme.SetWindowTheme(self.hwnd_updown, 'DarkMode_Explorer' if is_dark else 'Explorer', None)

        hwnd_tooltips = self.send_message(TCM_GETTOOLTIPS, 0, 0)
        if hwnd_tooltips:
            uxtheme.SetWindowTheme(hwnd_tooltips, 'DarkMode_Explorer' if is_dark else 'Explorer', None)

    ########################################
    #
    ########################################
    def _on_WM_PAINT(self, hwnd, wparam, lparam):
        ps = PAINTSTRUCT()
        hdc = user32.BeginPaint(hwnd, byref(ps))
        gdi32.SetBkMode(hdc, TRANSPARENT)
        gdi32.SetTextColor(hdc, TABCONTROL_DARK_TEXT_COLOR)
        gdi32.SelectObject(hdc, self.h_font)

        # Tabbar background
        gdi32.SetDCBrushColor(hdc, TABCONTROL_DARK_BG_COLOR)
        user32.FillRect(hdc, byref(ps.rcPaint),  gdi32.GetStockObject(DC_BRUSH))

        # Tabbar bottom border
        ps.rcPaint.top = ps.rcPaint.bottom - 1
        gdi32.SetDCBrushColor(hdc, TABCONTROL_DARK_TAB_BORDER_COLOR)
        user32.FillRect(hdc, byref(ps.rcPaint),  gdi32.GetStockObject(DC_BRUSH))

        tc_item = TCITEMW()
        tc_item.mask = TCIF_TEXT
        tc_item.cchTextMax = MAX_TAB_TEXT_LEN
        tc_item.pszText = cast(create_unicode_buffer(MAX_TAB_TEXT_LEN), LPWSTR)

        h_imagelist = self.send_message(TCM_GETIMAGELIST, 0, 0)
        if h_imagelist:
            tc_item.mask |= TCIF_IMAGE

        rc = RECT()
        selected_index = self.send_message(TCM_GETCURSEL, 0, 0)
        for idx in range(self.send_message(TCM_GETITEMCOUNT, 0, 0)):
            self.send_message(TCM_GETITEMRECT, idx, byref(rc))
            rc.left -= 1
            if idx == selected_index:
                rc.top -= 2

            # Tab border
            gdi32.SetDCBrushColor(hdc, TABCONTROL_DARK_TAB_BORDER_COLOR)
            user32.FrameRect(hdc, byref(rc), gdi32.GetStockObject(DC_BRUSH))

            # Tab background
            rc.left += 1
            rc.right -= 1
            rc.top += 1
            if idx == selected_index:
                rc.bottom += 1
                gdi32.SetDCBrushColor(hdc, TABCONTROL_DARK_TAB_SELECTED_BG_COLOR)
            elif idx == self.hover_index:
                gdi32.SetDCBrushColor(hdc, TABCONTROL_DARK_TAB_ROLLOVER_BG_COLOR)
            else:
                gdi32.SetDCBrushColor(hdc, TABCONTROL_DARK_TAB_BG_COLOR)
            user32.FillRect(hdc, byref(rc), gdi32.GetStockObject(DC_BRUSH))

            # Tab icon
            if h_imagelist:
                comctl32.ImageList_Draw(h_imagelist, idx, hdc, rc.left + 6, rc.top + 1, ILD_NORMAL)
                rc.left += 28
                rc.top += 3
            else:
                rc.left += 6
                rc.top += 2

            # Tab text
            self.send_message(TCM_GETITEMW, idx, byref(tc_item))
            user32.DrawTextW(hdc, tc_item.pszText, -1, rc, DT_SINGLELINE | DT_LEFT | DT_SINGLELINE | DT_TOP | DT_END_ELLIPSIS)

        user32.EndPaint(hwnd, byref(ps))

        if self.hwnd_updown is None:
            self.hwnd_updown = user32.FindWindowExW(self.hwnd, NULL, 'msctls_updown32', '')
            if self.hwnd_updown:
                uxtheme.SetWindowTheme(self.hwnd_updown, 'DarkMode_Explorer', None)

        return FALSE

    ########################################
    #
    ########################################
    def _on_WM_SIZE(self, hwnd, wparam, lparam):
        if self.hwnd_updown is None:
            self.hwnd_updown = user32.FindWindowExW(self.hwnd, NULL, 'msctls_updown32', '')
            if self.hwnd_updown:
                uxtheme.SetWindowTheme(self.hwnd_updown, 'DarkMode_Explorer', None)

    ########################################
    # Prevents visual artifacts around the UpDown control
    ########################################
    def _on_WM_HSCROLL(self, hwnd, wparam, lparam):
        self.redraw_window(flags = RDW_INVALIDATE)

    ########################################
    #
    ########################################
    def _on_WM_MOUSEMOVE(self, hwnd, wparam, lparam):
        x, y = lparam & 0xFFFF, (lparam >> 16) & 0xFFFF
        pt = POINT(x, y)
        idx = self.send_message(TCM_HITTEST, 0, byref(TCHITTESTINFO(pt, 0)))

        if idx != self.hover_index:
            rc = RECT()
            if self.hover_index >= 0:
                self.send_message(TCM_GETITEMRECT, self.hover_index, byref(rc))
                user32.InvalidateRect(self.hwnd, byref(rc), TRUE)
            self.hover_index = idx
            if self.hover_index >= 0:
                self.send_message(TCM_GETITEMRECT, self.hover_index, byref(rc))
                user32.InvalidateRect(self.hwnd, byref(rc), TRUE)

    ########################################
    #
    ########################################
    def _on_WM_MOUSELEAVE(self, hwnd, wparam, lparam):
        if self.hover_index >= 0:
            rc = RECT()
            self.send_message(TCM_GETITEMRECT, self.hover_index, byref(rc))
            self.hover_index = -1
            user32.InvalidateRect(self.hwnd, byref(rc), TRUE)


if __name__ == '__main__':
    from winapp.mainwin_themed import *

    main = MainWin(width=280, height=240, window_title='TabControl')
    tabcontrol = TabControl(main)
    tci = TCITEMW()
    tci.mask = TCIF_TEXT
    for i in range(3):
        text = f'Tab {i + 1}'
        tci.pszText = cast(create_unicode_buffer(text), LPWSTR)
        tci.cchTextMax = len(text)
        tabcontrol.send_message(TCM_INSERTITEMW, i, byref(tci))
    main.register_message_callback(WM_SIZE, lambda hwnd, wparam, lparam:
            tabcontrol.set_window_pos(width=lparam & 0xFFFF, height=21, flags=SWP_NOMOVE))
    main.apply_theme(True)
    main.show()
    main.run()

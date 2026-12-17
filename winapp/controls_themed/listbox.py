from winapp.controls.listbox import *
from winapp.themes import *


########################################
# Wrapper Class
########################################
class ListBox(ListBox):

    ########################################
    #
    ########################################
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.has_border = 'style' in kwargs and kwargs['style'] & WS_BORDER
#        self.has_client_edge = 'ex_style' in kwargs and kwargs['ex_style'] & WS_EX_CLIENTEDGE
        self.has_client_edge = user32.GetWindowLongW(self.hwnd, GWL_EXSTYLE) & WS_EX_CLIENTEDGE

    ########################################
    #
    ########################################
    def destroy_window(self):
        if self.is_dark:
            self.parent_window.unregister_message_callback(WM_CTLCOLORLISTBOX, self._on_WM_CTLCOLORLISTBOX)
        super().destroy_window()

    ########################################
    #
    ########################################
    def apply_theme(self, is_dark):
        super().apply_theme(is_dark)

        uxtheme.SetWindowTheme(self.hwnd, 'DarkMode_Explorer' if is_dark else 'Explorer', None)

        if self.has_client_edge:
            rc = self.get_window_rect()
            user32.MapWindowPoints(None, self.parent_window.hwnd, byref(rc), 2)
            if is_dark:
                # Replace client edge with border
                user32.SetWindowLongA(self.hwnd, GWL_EXSTYLE, user32.GetWindowLongW(self.hwnd, GWL_EXSTYLE) & ~WS_EX_CLIENTEDGE)
                user32.SetWindowLongA(self.hwnd, GWL_STYLE, user32.GetWindowLongW(self.hwnd, GWL_STYLE) | WS_BORDER)
                user32.InflateRect(byref(rc), -1, -1)
            else:
                # Replace border with client edge
                user32.SetWindowLongA(self.hwnd, GWL_STYLE, user32.GetWindowLongW(self.hwnd, GWL_STYLE) & ~ WS_BORDER)
                user32.SetWindowLongA(self.hwnd, GWL_EXSTYLE, user32.GetWindowLongW(self.hwnd, GWL_EXSTYLE) | WS_EX_CLIENTEDGE)
                user32.InflateRect(byref(rc), 1, 1)
            self.set_window_pos(x=rc.left, y=rc.top, width=rc.right - rc.left, height=rc.bottom - rc.top, flags=SWP_NOZORDER | SWP_FRAMECHANGED)

        if is_dark:
            self.parent_window.register_message_callback(WM_CTLCOLORLISTBOX, self._on_WM_CTLCOLORLISTBOX)
            if self.has_border or self.has_client_edge:
                self.register_message_callback(WM_NCPAINT, self._on_WM_NCPAINT)

        else:
            self.parent_window.unregister_message_callback(WM_CTLCOLORLISTBOX, self._on_WM_CTLCOLORLISTBOX)
            if self.has_border or self.has_client_edge:
                self.unregister_message_callback(WM_NCPAINT, self._on_WM_NCPAINT)

    ########################################
    #
    ########################################
    def _on_WM_CTLCOLORLISTBOX(self, hwnd, wparam, lparam):
        gdi32.SetTextColor(wparam, LISTBOX_DARK_TEXT_COLOR)
        gdi32.SetBkColor(wparam, LISTBOX_DARK_BG_COLOR)
        gdi32.SetDCBrushColor(wparam, LISTBOX_DARK_BG_COLOR)
        return gdi32.GetStockObject(DC_BRUSH)

    ########################################
    # Draws a custom border in dark mode
    # (ListBox with DarkMode_Explorer theme only has border on focus)
    ########################################
    def _on_WM_NCPAINT(self, hwnd, wparam, lparam):

        # WM_NCPAINT is also repsonsible for drawing scrollbars,
        # so first let it do its job
        self.old_proc(hwnd, WM_NCPAINT, wparam, lparam)

        hdc = user32.GetDC(hwnd)

        rc = self.get_window_rect()
        rc = RECT(-1, -1, rc.right - rc.left - 1, rc.bottom - rc.top - 1)

        gdi32.SetDCBrushColor(hdc, LISTBOX_DARK_BORDER_COLOR)
        user32.FrameRect(hdc, byref(rc), gdi32.GetStockObject(DC_BRUSH))
        user32.ReleaseDC(hwnd, hdc)
        return 0


if __name__ == '__main__':
    from winapp.mainwin_themed import *
    main = MainWin(width=240, height=240, window_text='ListBox')
    listbox = ListBox(
        main,
        style = WS_CHILD | WS_VISIBLE | WS_VSCROLL,
        ex_style=WS_EX_CLIENTEDGE,
        left=20, top=20, width=180, height=160,
    )
    for i in range(20):
        listbox.send_message(LB_ADDSTRING, 0, f'Line {i + 1}')
    main.apply_theme(True)
    main.show()
    main.run()

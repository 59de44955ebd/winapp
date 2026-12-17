from winapp.controls.button import *
from winapp.themes import *

BUTTON_DARK_TEXT_COLOR = DARK_TEXT_COLOR
BUTTON_GROUPBOX_BORDER_COLOR = DARK_CONTROL_BG_COLOR


########################################
# Wrapper Class
########################################
class Button(Button):

    ########################################
    #
    ########################################
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.bg_color = get_bgcolor(self.parent_window.hwnd)
        self.button_type = user32.GetWindowLongW(self.hwnd, GWL_STYLE) & BS_TYPEMASK
        if self.button_type in (BS_PUSHBUTTON, BS_DEFPUSHBUTTON):
            self.parent_window.register_message_callback(WM_CTLCOLORBTN, self._on_WM_CTLCOLORBTN)

    ########################################
    #
    ########################################
    def destroy_window(self):
        if self.button_type in (BS_CHECKBOX, BS_AUTOCHECKBOX, BS_RADIOBUTTON, BS_AUTORADIOBUTTON):
            if is_dark:
                self.parent_window.register_message_callback(WM_CTLCOLORSTATIC, self._on_WM_CTLCOLORSTATIC)
                self.parent_window.register_message_callback(WM_NOTIFY, self._on_WM_NOTIFY)
        elif self.button_type in (BS_PUSHBUTTON, BS_DEFPUSHBUTTON):
            self.parent_window.unregister_message_callback(WM_CTLCOLORBTN, self._on_WM_CTLCOLORBTN)
        super().destroy_window()

    ########################################
    #
    ########################################
    def _on_WM_CTLCOLORBTN(self, hwnd, wparam, lparam):
        if lparam == self.hwnd:
            gdi32.SetDCBrushColor(wparam, self.bg_color)
            return gdi32.GetStockObject(DC_BRUSH)

    ########################################
    #
    ########################################
    def _on_WM_NOTIFY(self, hwnd, wparam, lparam):
        nmhdr = cast(lparam, POINTER(NMHDR)).contents
        if nmhdr.hwndFrom == self.hwnd:
            msg = nmhdr.code
            if msg == NM_CUSTOMDRAW:
                nmcd = cast(lparam, POINTER(NMCUSTOMDRAW)).contents
                if nmcd.dwDrawStage == CDDS_PREPAINT:
                    return CDRF_NOTIFYPOSTPAINT
                elif nmcd.dwDrawStage == CDDS_POSTPAINT:
                    gdi32.SetTextColor(nmcd.hdc, BUTTON_DARK_TEXT_COLOR)
                    gdi32.SetBkMode(nmcd.hdc, OPAQUE)
                    gdi32.SelectObject(nmcd.hdc, self.h_font)
                    gdi32.SetBkColor(nmcd.hdc, self.bg_color)
                    rc = self.get_client_rect()
                    rc.left += 16
                    user32.DrawTextW(nmcd.hdc, self.get_window_text(), -1, rc, DT_SINGLELINE | DT_LEFT | DT_VCENTER )  # | DT_END_ELLIPSIS
                return CDRF_DODEFAULT

    ########################################
    #
    ########################################
    def _on_WM_CTLCOLORSTATIC(self, hwnd, wparam, lparam):
        if lparam == self.hwnd:
            gdi32.SetDCBrushColor(wparam, self.bg_color)
            return gdi32.GetStockObject(DC_BRUSH)

    ########################################
    #
    ########################################
    def _on_WM_PAINT(self, hwnd, wparam, lparam):
        ps = PAINTSTRUCT()
        hdc = user32.BeginPaint(hwnd, byref(ps))

        rc = self.get_client_rect()
        rc.top += 6
        gdi32.SetDCBrushColor(hdc, BUTTON_GROUPBOX_BORDER_COLOR)
        user32.FrameRect(hdc, byref(rc), gdi32.GetStockObject(DC_BRUSH))

        gdi32.SetTextColor(hdc, BUTTON_DARK_TEXT_COLOR)
        gdi32.SetBkMode(hdc, OPAQUE)
        gdi32.SelectObject(hdc, self.h_font)
        gdi32.SetBkColor(hdc, self.bg_color)

        rc.top -= 6
        rc.left += 10
        rc.bottom -= 1

        user32.DrawTextW(hdc, self.get_window_text(), -1, rc, DT_SINGLELINE | DT_LEFT | DT_TOP)

        user32.EndPaint(hwnd, byref(ps))
        return 0

    ########################################
    #
    ########################################
    def apply_theme(self, is_dark):
        self.bg_color = get_bgcolor(self.parent_window.hwnd)
        super().apply_theme(is_dark)

        uxtheme.SetWindowTheme(self.hwnd, 'DarkMode_Explorer' if is_dark else 'Explorer', None) #'Button')

        if self.button_type == BS_GROUPBOX:
            if is_dark:
                self.register_message_callback(WM_PAINT, self._on_WM_PAINT)
            else:
                self.unregister_message_callback(WM_PAINT, self._on_WM_PAINT)
        elif self.button_type in (BS_CHECKBOX, BS_AUTOCHECKBOX, BS_RADIOBUTTON, BS_AUTORADIOBUTTON):
            if is_dark:
                self.parent_window.register_message_callback(WM_CTLCOLORSTATIC, self._on_WM_CTLCOLORSTATIC)
                self.parent_window.register_message_callback(WM_NOTIFY, self._on_WM_NOTIFY)
            else:
                self.parent_window.unregister_message_callback(WM_CTLCOLORSTATIC, self._on_WM_CTLCOLORSTATIC)
                self.parent_window.unregister_message_callback(WM_NOTIFY, self._on_WM_NOTIFY)


if __name__ == '__main__':
    from winapp.mainwin_themed import *

    main = MainWin(width=240, height=240, window_text='Button')
    btn = Button(main, left=20, top=20)
    main.apply_theme(True)
    main.show()
    main.run()

from winapp.controls.hotkey import *
from winapp.themes import *

VKEY_NAME_MAP = {
    37: 'Left',
    38: 'Up',
    39: 'Right',
    40: 'Down',
    187: 'Plus',
    188: ',',
    189: 'Minus',
    190: '.',
    191: '#',
}

########################################
# Wrapper Class
########################################
class HotKey(HotKey):

    ########################################
    #
    ########################################
    def apply_theme(self, is_dark):
        uxtheme.SetWindowTheme(self.hwnd, 'DarkMode_Explorer' if is_dark else 'Explorer', None)
        if is_dark:
            self.register_message_callback(WM_NCPAINT, self._on_WM_NCPAINT)
            self.register_message_callback(WM_PAINT, self._on_WM_PAINT)
            self.register_message_callback(WM_SETFOCUS, self._on_WM_SETFOCUS)
        else:
            self.unregister_message_callback(WM_NCPAINT, self._on_WM_NCPAINT)
            self.unregister_message_callback(WM_PAINT, self._on_WM_PAINT)
            self.unregister_message_callback(WM_SETFOCUS, self._on_WM_SETFOCUS)

    ########################################
    #
    ########################################
    def _on_WM_SETFOCUS(self, hwnd, wparam, lparam):
        return 1

    ########################################
    #
    ########################################
    def _on_WM_NCPAINT(self, hwnd, wparam, lparam):
        hdc = user32.GetWindowDC(hwnd)
        rc = self.get_window_rect()
        rc = RECT(0, 0, rc.right - rc.left, rc.bottom - rc.top)

        gdi32.SetDCBrushColor(hdc, HOTKEY_DARK_BORDER_COLOR)
        user32.FrameRect(hdc, byref(rc), gdi32.GetStockObject(DC_BRUSH))
        user32.InflateRect(byref(rc), -1, -1)
        gdi32.SetDCBrushColor(hdc, HOTKEY_DARK_BG_COLOR)
        user32.FrameRect(hdc, byref(rc), gdi32.GetStockObject(DC_BRUSH))

        user32.ReleaseDC(hwnd, hdc)
        return 0

    ########################################
    #
    ########################################
    def _on_WM_PAINT(self, hwnd, wparam, lparam):
        ps = PAINTSTRUCT()
        hdc = user32.BeginPaint(hwnd, byref(ps))

        gdi32.SetDCBrushColor(hdc, HOTKEY_DARK_BG_COLOR)
        user32.FillRect(hdc, byref(ps.rcPaint), gdi32.GetStockObject(DC_BRUSH))

        res = self.send_message(HKM_GETHOTKEY, 0, 0)
        key_code = res & 0xff
        key_mod = res >> 8

        parts = []
        if key_mod & HOTKEYF_CONTROL:
            parts.append('Ctrl')
        if key_mod & HOTKEYF_SHIFT:
            parts.append('Shift')
        if key_mod & HOTKEYF_ALT:
            parts.append('Alt')

        if key_code:
            if key_code in VKEY_NAME_MAP:
                parts.append(VKEY_NAME_MAP[key_code])
            elif key_code >= 65 and key_code <= 90:  #key_code >= 65 and
                parts.append('SPACE' if key_code == 0 else chr(key_code))
            elif key_code >= 112 and key_code <= 123:
                parts.append(f'F{key_code - 111}')
            else:
                parts = ['None']

        elif key_mod == 0:
            parts = ['None']

        s = ' + '.join(parts)

        gdi32.SetBkMode(hdc, TRANSPARENT)
        gdi32.SetTextColor(hdc, HOTKEY_DARK_TEXT_COLOR)
        gdi32.SelectObject(hdc, self.h_font)
        ps.rcPaint.left += 2
        user32.DrawTextW(hdc, s, -1, ps.rcPaint, DT_SINGLELINE | DT_VCENTER)
        user32.EndPaint(hwnd, byref(ps))
        return FALSE


if __name__ == '__main__':
    from winapp.mainwin_themed import *

    main = MainWin(width=244, height=100, window_title='HotKey')

    hotkey = HotKey(
        main,
        style=WS_CHILD | WS_VISIBLE,
        left=20, top=20, width=140, height=20,
    )

    main.apply_theme(True)
    main.show()
    main.run()
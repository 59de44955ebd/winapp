from winapp.controls.ipaddress import *
from winapp.themes import *


########################################
# Wrapper Class
########################################
class IpAddress(IpAddress):

    ########################################
    #
    ########################################
    def apply_theme(self, is_dark):
        super().apply_theme(is_dark)
        if is_dark:
            self.register_message_callback(WM_NCPAINT, self._on_WM_NCPAINT)
            self.register_message_callback(WM_PAINT, self._on_WM_PAINT)
            self.register_message_callback(WM_CTLCOLOREDIT, self._on_WM_CTLCOLOREDIT)
        else:
            self.unregister_message_callback(WM_NCPAINT, self._on_WM_NCPAINT)
            self.unregister_message_callback(WM_PAINT, self._on_WM_PAINT)
            self.unregister_message_callback(WM_CTLCOLOREDIT, self._on_WM_CTLCOLOREDIT)

    ########################################
    # Removes inner white border
    ########################################
    def _on_WM_NCPAINT(self, hwnd, wparam, lparam):
        hdc = user32.GetWindowDC(hwnd)
        rc = self.get_window_rect()
        rc = RECT(0, 0, rc.right - rc.left, rc.bottom - rc.top)
        gdi32.SetDCBrushColor(hdc, IPADDRESS_DARK_CONTROL_BG_COLOR)
        user32.FillRect(hdc, byref(rc), gdi32.GetStockObject(DC_BRUSH))
        gdi32.SetDCBrushColor(hdc, IPADDRESS_DARK_BORDER_COLOR)
        user32.FrameRect(hdc, byref(rc), gdi32.GetStockObject(DC_BRUSH))
        user32.ReleaseDC(hwnd, hdc)
        return 0

    ########################################
    # Fills background, draws white dots
    ########################################
    def _on_WM_PAINT(self, hwnd, wparam, lparam):
        ps = PAINTSTRUCT()
        hdc = user32.BeginPaint(hwnd, byref(ps))
        gdi32.SetDCBrushColor(hdc, IPADDRESS_DARK_CONTROL_BG_COLOR)
        user32.FillRect(hdc, byref(ps.rcPaint), gdi32.GetStockObject(DC_BRUSH))
        gdi32.SetBkMode(hdc, TRANSPARENT)
        gdi32.SetTextColor(hdc, IPADDRESS_DARK_TEXT_COLOR)
        gdi32.SelectObject(hdc, self.h_font)
        dx = ps.rcPaint.right // 4
        for i in range(3):
            ps.rcPaint.left += dx
            user32.DrawTextW(hdc, '.', -1, ps.rcPaint, DT_SINGLELINE | DT_VCENTER)
        user32.EndPaint(hwnd, byref(ps))
        return 0

    ########################################
    #
    ########################################
    def _on_WM_CTLCOLOREDIT(self, hwnd, wparam, lparam):
        gdi32.SetTextColor(wparam, IPADDRESS_DARK_TEXT_COLOR)
        gdi32.SetBkColor(wparam, IPADDRESS_DARK_CONTROL_BG_COLOR)
        gdi32.SetDCBrushColor(wparam, IPADDRESS_DARK_CONTROL_BG_COLOR)
        return gdi32.GetStockObject(DC_BRUSH)


if __name__ == '__main__':
    from winapp.mainwin_themed import *

    main = MainWin(width=244, height=100, window_title='IpAddress')

    ipaddress = IpAddress(
        main,
        style=WS_CHILD | WS_VISIBLE,
        left=20, top=20, width=140, height=20,
    )

    main.apply_theme(True)
    main.show()
    main.run()


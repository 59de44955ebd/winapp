from winapp.controls.datetimepicker import *
from winapp.controls_themed.monthcalendar import *
from winapp.themes import *

# TODO: calculate based on current font
PARTS = [2, 17, 32]
PART_WIDTHS = [12, 12, 24]


########################################
# Wrapper Class
########################################
class DateTimePicker(DateTimePicker):

    ########################################
    #
    ########################################
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.focus_part = None
        self.dropdown = False

    ########################################
    #
    ########################################
    def destroy_window(self):
        if self.is_dark:
            self.parent_window.unregister_message_callback(WM_NOTIFY, self._on_WM_NOTIFY)
        super().destroy_window()

    ########################################
    #
    ########################################
    def apply_theme(self, is_dark):
        super().apply_theme(is_dark)
        uxtheme.SetWindowTheme(self.hwnd, 'DarkMode_Explorer' if is_dark else 'Explorer', None)

        if self.dropdown:
            self.send_message(DTM_CLOSEMONTHCAL, 0, 0)

        if is_dark:
            self.parent_window.register_message_callback(WM_NOTIFY, self._on_WM_NOTIFY)
            self.register_message_callback(WM_ERASEBKGND, self._on_WM_ERASEBKGND)
            self.register_message_callback(WM_PAINT, self._on_WM_PAINT)
            self.register_message_callback(WM_LBUTTONDOWN, self._on_WM_LBUTTONDOWN)
            self.register_message_callback(WM_KEYDOWN, self._on_WM_KEYDOWN)

        else:
            self.parent_window.unregister_message_callback(WM_NOTIFY, self._on_WM_NOTIFY)
            self.unregister_message_callback(WM_ERASEBKGND, self._on_WM_ERASEBKGND)
            self.unregister_message_callback(WM_PAINT, self._on_WM_PAINT)
            self.unregister_message_callback(WM_LBUTTONDOWN, self._on_WM_LBUTTONDOWN)
            self.unregister_message_callback(WM_KEYDOWN, self._on_WM_KEYDOWN)

    ########################################
    # Paints background and border
    ########################################
    def _on_WM_ERASEBKGND(self, hwnd, wparam, lparam):
        rc = self.get_client_rect()
        gdi32.SetDCBrushColor(wparam, DATETIMEPICKER_DARK_CONTROL_BG_COLOR)
        user32.FillRect(wparam, byref(rc), gdi32.GetStockObject(DC_BRUSH))
        gdi32.SetDCBrushColor(wparam, DATETIMEPICKER_DARK_BORDER_COLOR)
        user32.FrameRect(wparam, byref(rc), gdi32.GetStockObject(DC_BRUSH))
        return 1

    ########################################
    #
    ########################################
    def _on_WM_PAINT(self, hwnd, wparam, lparam):
        ps = PAINTSTRUCT()
        hdc = user32.BeginPaint(hwnd, byref(ps))

        rc = self.get_client_rect()

        gdi32.SetDCBrushColor(hdc, DATETIMEPICKER_DARK_CONTROL_BG_COLOR)
        user32.FillRect(hdc, byref(RECT(PARTS[0], 3, PARTS[2] + PART_WIDTHS[2], 16)), gdi32.GetStockObject(DC_BRUSH))

        if not self.dropdown and self.focus_part is not None:
            rc_focus = RECT(PARTS[self.focus_part], 3, PARTS[self.focus_part] + PART_WIDTHS[self.focus_part], 16)
            user32.FillRect(hdc, byref(rc_focus), HIGHLIGHT_BRUSH)

        gdi32.SetBkMode(hdc, TRANSPARENT)
        gdi32.SetTextColor(hdc, DATETIMEPICKER_DARK_TEXT_COLOR)
        gdi32.SelectObject(hdc, self.h_font)

        rc.left = PARTS[0]
        user32.DrawTextW(hdc, self.get_window_text(), -1, rc, DT_SINGLELINE | DT_VCENTER)

        if ps.rcPaint.right > 56:
            gdi32.SetDCPenColor(hdc, DATETIMEPICKER_DARK_BORDER_COLOR)
            gdi32.SelectObject(hdc, gdi32.GetStockObject(DC_PEN))
            gdi32.MoveToEx(hdc, rc.right - 33, rc.top, None)
            gdi32.LineTo(hdc, rc.right - 33, rc.bottom)

            # Draw drop-down arrow
            h_bitmap = user32.LoadBitmapW(None, MAKEINTRESOURCEW(OBM_DNARROWD))
            hdc_src = gdi32.CreateCompatibleDC(hdc)
            gdi32.SelectObject(hdc_src, h_bitmap)
            gdi32.BitBlt(
                hdc, rc.right - 15, rc.top + 8, 7, 4,
                hdc_src, 6, 8,
                MERGEPAINT
            )
            gdi32.DeleteObject(h_bitmap)
            gdi32.DeleteDC(hdc_src)

        user32.EndPaint(hwnd, byref(ps))

        return 0

    ########################################
    #
    ########################################
    def _on_WM_LBUTTONDOWN(self, hwnd, wparam, lparam):
        x = lparam & 0xFFFF
        if x < PARTS[1]:
            self.focus_part = 0
        elif x < PARTS[2]:
            self.focus_part = 1
        else:
            self.focus_part = 2
        user32.InvalidateRect(self.hwnd, None, TRUE)

    ########################################
    #
    ########################################
    def _on_WM_KEYDOWN(self, hwnd, wparam, lparam):
        if wparam == VK_LEFT:
            self.focus_part = (self.focus_part - 1) % 3
            user32.InvalidateRect(self.hwnd, None, TRUE)
        elif wparam == VK_RIGHT:
            self.focus_part = (self.focus_part + 1) % 3
            user32.InvalidateRect(self.hwnd, None, TRUE)

    ########################################
    #
    ########################################
    def _on_WM_NOTIFY(self, hwnd, wparam, lparam):
        nmhdr = cast(lparam, POINTER(NMHDR)).contents
        if nmhdr.hwndFrom == self.hwnd:
            msg = nmhdr.code

            if msg == DTN_DROPDOWN:
                hwnd_monthcal = self.send_message(DTM_GETMONTHCAL, 0, 0)
                hwnd_parent = user32.GetParent(hwnd_monthcal)
                user32.SetWindowLongA(hwnd_parent, GWL_STYLE, WS_POPUP | WS_CLIPSIBLINGS | WS_CLIPCHILDREN | 1)  # 0x86000001
                cal = MonthCalendar(parent_window = self, wrap_hwnd = hwnd_monthcal)
                cal.apply_theme(True)
                cal.set_window_pos(x=-9, flags=SWP_NOSIZE)
                self.dropdown = True

            elif msg == NM_KILLFOCUS:
                self.focus_part = None

            elif msg == DTN_CLOSEUP:
                self.focus_part = 0
                self.dropdown = False
                user32.InvalidateRect(self.hwnd, None, TRUE)


if __name__ == '__main__':
    from winapp.mainwin_themed import *

    main = MainWin(width=320, height=240, window_title='DateTimePicker')

    datetimepicker = DateTimePicker(
        main,
        left=20, top=20, width=206, height=20,
    )

    main.apply_theme(True)
    main.show()
    main.run()

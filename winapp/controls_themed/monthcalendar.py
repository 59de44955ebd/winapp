from winapp.controls.monthcalendar import *
from winapp.themes import *


########################################
# Wrapper Class
########################################
class MonthCalendar(MonthCalendar):

    ########################################
    #
    ########################################
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        bg_color = get_bgcolor(user32.GetParent(self.hwnd))
        self.send_message(MCM_SETCOLOR, MCSC_BACKGROUND, bg_color)

    ########################################
    #
    ########################################
    def apply_theme(self, is_dark):
        bg_color = get_bgcolor(user32.GetParent(self.hwnd))

        if is_dark:
            uxtheme.SetWindowTheme(self.hwnd, '', '')

            cal_border = self.send_message(MCM_GETCALENDARBORDER, 0, 0)
            mi = MCGRIDINFO()
            mi.dwPart = MCGIP_CALENDAR
            mi.dwFlags = MCGIF_RECT
            mi.iCalendar = 0
            self.send_message(MCM_GETCALENDARGRIDINFO, 0, byref(mi))
            self.cal_rect = RECT(mi.rc.left - cal_border - 1, 0, mi.rc.right + cal_border + 1, 0)

            self.send_message(MCM_SETCOLOR, MCSC_BACKGROUND, bg_color)

            self.send_message(MCM_SETCOLOR, MCSC_MONTHBK, MONTHCALENDAR_DARK_BG_COLOR)
            # Color is used for: title background, days of week, selected day background
            self.send_message(MCM_SETCOLOR, MCSC_TITLEBK, MONTHCALENDAR_DARK_TITLE_BG_COLOR)
            self.send_message(MCM_SETCOLOR, MCSC_TEXT, MONTHCALENDAR_DARK_TEXT_COLOR)
            self.send_message(MCM_SETCOLOR, MCSC_TITLETEXT, MONTHCALENDAR_DARK_TEXT_COLOR)
            self.send_message(MCM_SETCOLOR, MCSC_TRAILINGTEXT, MONTHCALENDAR_DARK_TEXT_COLOR)

            self.register_message_callback(WM_ERASEBKGND, self._on_WM_ERASEBKGND)

        else:
            uxtheme.SetWindowTheme(self.hwnd, 'Explorer', None)
            user32.SetWindowLongA(self.hwnd, GWL_STYLE, user32.GetWindowLongA(self.hwnd, GWL_STYLE) & ~WS_BORDER)
            self.send_message(MCM_SETCOLOR, MCSC_BACKGROUND, bg_color)

            self.unregister_message_callback(WM_ERASEBKGND, self._on_WM_ERASEBKGND)

        self.set_window_pos(flags=SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_FRAMECHANGED)

    ########################################
    # Paints background and border
    ########################################
    def _on_WM_ERASEBKGND(self, hwnd, wparam, lparam):
        rc = self.get_client_rect()
        user32.FillRect(wparam, byref(rc), DARK_BG_BRUSH)
        self.cal_rect.bottom = rc.bottom
        gdi32.SetDCBrushColor(wparam, MONTHCALENDAR_DARK_BORDER_COLOR)
        user32.FrameRect(wparam, byref(self.cal_rect), gdi32.GetStockObject(DC_BRUSH))
        return 1


if __name__ == '__main__':
    from winapp.mainwin_themed import *

    main = MainWin(width=234, height=240, window_title='MonthCalendar')

    monthcal = MonthCalendar(
        main,
        left = 20, top = 20, width = 180, height = 160,
    )

    main.apply_theme(True)
    main.show()
    main.run()

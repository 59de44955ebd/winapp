# https://learn.microsoft.com/en-us/windows/win32/controls/month-calendar-control-reference
from winapp.window import *

class SYSTEMTIME(Structure):
    _fields_ = [
        ("wYear",       WORD),
        ("wMonth",      WORD),
        ("wDayOfWeek",  WORD),
        ("wDay",        WORD),
        ("wHour",       WORD),
        ("wMinute",     WORD),
        ("wSecond",     WORD),
        ("wMilliseconds", WORD),
    ]

class MCGRIDINFO(Structure):
    def __init__(self, *args, **kwargs):
        super(MCGRIDINFO, self).__init__(*args, **kwargs)
        self.cbSize = sizeof(self)
    _fields_ = [
        ("cbSize",      UINT),
        ("dwPart",      DWORD),
        ("dwFlags",     DWORD),
        ("iCalendar",   INT),
        ("iRow",        INT),
        ("iCol",        INT),
        ("bSelected",   BOOL),
        ("stStart",     SYSTEMTIME),
        ("stEnd",       SYSTEMTIME),
        ("rc",          RECT),
        ("pszName",     LPWSTR),
        ("cchName",     c_size_t),
    ]


########################################
# Wrapper Class
########################################
class MonthCalendar(Window):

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
        wrap_hwnd = None,
    ):
        super().__init__(
            WC_MONTHCALENDAR,
            parent_window = parent_window,
            style = style,
            ex_style = ex_style,
            left = left, top = top, width = width, height = height,
            window_text = window_text,
            wrap_hwnd = wrap_hwnd,
        )

        # Removes the border
#        rc = RECT()
#        user32.GetClientRect(self.hwnd, byref(rc))
#        user32.SetWindowRgn(self.hwnd, gdi32.CreateRectRgn(3, 2, rc.right - 3, rc.bottom - 1), FALSE)


if __name__ == '__main__':
    from winapp.mainwin import *

    main = MainWin(width=234, height=240, window_text='MonthCalendar')

    monthcal = MonthCalendar(
        main,
        left = 20, top = 20, width = 180, height = 160,
    )

    main.show()
    main.run()

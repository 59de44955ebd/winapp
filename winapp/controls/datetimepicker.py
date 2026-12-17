# https://learn.microsoft.com/en-us/windows/win32/controls/date-and-time-picker-control-reference
from winapp.window import *

class DATETIMEPICKERINFO(Structure):
    def __init__(self, *args, **kwargs):
        super(DATETIMEPICKERINFO, self).__init__(*args, **kwargs)
        self.cbSize = sizeof(self)
    _fields_ = [
        ("cbSize", DWORD),
        ("rcCheck", RECT),
        ("stateCheck", DWORD),
        ("rcButton", RECT),
        ("stateButton", DWORD),
        ("hwndEdit", HWND),
        ("hwndUD", HWND),
        ("hwndDropDown", HWND),
    ]


########################################
# Wrapper Class
########################################
class DateTimePicker(Window):

    ########################################
    #
    ########################################
    def __init__(
        self,
        parent_window = None,
        style = WS_CHILD | WS_VISIBLE,
        ex_style = 0,
        left = 0, top = 0, width = 0, height = 0,
        window_title = None,
        wrap_hwnd = None
    ):
        super().__init__(
            WC_DATETIMEPICK,
            parent_window = parent_window,
            style = style,
            ex_style = ex_style,
            left=left, top = top, width = width, height = height,
            window_title = window_title,
            wrap_hwnd = wrap_hwnd
        )


if __name__ == '__main__':
    from winapp.mainwin import *

    main = MainWin(width=260, height=110, window_title='DateTimePicker')

    datetimepickwe = DateTimePicker(
        main,
        left=20, top=20, width=206, height=20,
    )

    main.show()
    main.run()

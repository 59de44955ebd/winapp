# https://learn.microsoft.com/en-us/windows/win32/controls/buttons
from winapp.window import *


########################################
# Wrapper Class
########################################
class Button(Window):

    ########################################
    #
    ########################################
    def __init__(
        self,
        parent_window,
        style = WS_CHILD | WS_VISIBLE,
        ex_style = 0,
        left = 0, top = 0, width = 94, height = 23,
        window_title = 'OK',
        wrap_hwnd = None,
    ):
        super().__init__(
            WC_BUTTON,
            parent_window = parent_window,
            style = style,
            ex_style = ex_style,
            left = left, top = top, width = width, height = height,
            window_title = window_title,
            wrap_hwnd = wrap_hwnd
        )


if __name__ == '__main__':
    from winapp.mainwin import *

    main = MainWin(width=240, height=240, window_title='Button')
    btn = Button(main, left=20, top=20)
    main.show()
    main.run()

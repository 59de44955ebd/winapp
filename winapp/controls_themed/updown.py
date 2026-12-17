from winapp.controls.updown import *
from winapp.themes import *

UPDOWN_DARK_BORDER_BRUSH = gdi32.CreateSolidBrush(UPDOWN_DARK_BORDER_COLOR)


########################################
# Wrapper Class
########################################
class UpDown(UpDown):

    ########################################
    #
    ########################################
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._edit = Window(wrap_hwnd = self.hwnd_buddy) if self.hwnd_buddy else None

    ########################################
    #
    ########################################
    def apply_theme(self, is_dark):
        super().apply_theme(is_dark)
        uxtheme.SetWindowTheme(self.hwnd, 'DarkMode_Explorer' if is_dark else 'Explorer', None)

    ########################################
    #
    ########################################
    def _on_WM_NCPAINT(self, hwnd, wparam, lparam):
        hdc = user32.GetDC(hwnd)
        rc = self._edit.get_client_rect()
        rc = RECT(-1, - 1, rc.right - rc.left, rc.bottom - rc.top + 1)
        user32.FrameRect(hdc, byref(rc), UPDOWN_DARK_BORDER_BRUSH)
        user32.ReleaseDC(hwnd, hdc)
        return 0


if __name__ == '__main__':
    from winapp.mainwin_themed import *
    from winapp.controls_themed.edit import *

    main = MainWin(width=240, height=240, window_title='UpDown')

    edit = Edit(
        main,
        style=WS_CHILD | WS_VISIBLE | ES_NUMBER | ES_LEFT,
        ex_style=WS_EX_CLIENTEDGE,
        left=20, top=20, width=180, height=22,
    )

    updown = UpDown(
        main,
        style=WS_CHILD | WS_VISIBLE | UDS_AUTOBUDDY | UDS_SETBUDDYINT | UDS_ALIGNRIGHT | UDS_ARROWKEYS | UDS_HOTTRACK,
    )
    updown.send_message(UDM_SETRANGE, 0, MAKELPARAM(100, 0))
    updown.send_message(UDM_SETPOS, 0, 70)

    main.apply_theme(True)
    main.show()
    main.run()
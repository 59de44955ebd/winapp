from winapp.controls.static import *
from winapp.themes import *


########################################
# Wrapper Class
########################################
class Static(Static):

    ########################################
    #
    ########################################
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.bg_color = get_bgcolor(user32.GetParent(self.hwnd))

    ########################################
    #
    ########################################
    def _on_WM_CTLCOLORSTATIC(self, hwnd, wparam, lparam):
        if lparam == self.hwnd:
            gdi32.SetTextColor(wparam, STATIC_DARK_TEXT_COLOR if self.is_dark else 0)
            gdi32.SetBkColor(wparam, self.bg_color)
            gdi32.SetDCBrushColor(wparam, self.bg_color)
            return gdi32.GetStockObject(DC_BRUSH)

    ########################################
    #
    ########################################
    def apply_theme(self, is_dark):
        super().apply_theme(is_dark)
        self.bg_color = get_bgcolor(user32.GetParent(self.hwnd))


if __name__ == '__main__':
    from winapp.mainwin_themed import *
    main = MainWin(width=240, height=240, window_title='Static')
    static = Static(
        main,
        left=20, top=20, width=180, height=20,
        window_title='Hello World!',
    )
    main.apply_theme(True)
    main.show()
    main.run()

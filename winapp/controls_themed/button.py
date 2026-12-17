from winapp.controls.button import *
from winapp.themes import *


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
        self.parent_window.register_message_callback(WM_CTLCOLORBTN, self._on_WM_CTLCOLORBTN)

    ########################################
    #
    ########################################
    def destroy_window(self):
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
    def apply_theme(self, is_dark):
        self.bg_color = get_bgcolor(self.parent_window.hwnd)
        super().apply_theme(is_dark)
        uxtheme.SetWindowTheme(self.hwnd, 'DarkMode_Explorer' if is_dark else 'Explorer', None)


if __name__ == '__main__':
    from winapp.mainwin_themed import *

    main = MainWin(width=240, height=240, window_title='Button')
    btn = Button(main, left=20, top=20)
    main.apply_theme(True)
    main.show()
    main.run()

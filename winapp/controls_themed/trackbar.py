from winapp.controls.trackbar import *
from winapp.themes import *


########################################
# Wrapper Class
########################################
class Trackbar(Trackbar):

    ########################################
    #
    ########################################
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.bg_color = get_bgcolor(user32.GetParent(self.hwnd))

    ########################################
    #
    ########################################
    def destroy_window(self):
        if self.is_dark:
            self.parent_window.unregister_message_callback(WM_CTLCOLORSTATIC, self._on_WM_CTLCOLORSTATIC)
        super().destroy_window()

    ########################################
    #
    ########################################
    def apply_theme(self, is_dark):
        super().apply_theme(is_dark)
        self.bg_color = get_bgcolor(user32.GetParent(self.hwnd))
        uxtheme.SetWindowTheme(self.hwnd, 'DarkMode_Explorer' if is_dark else 'Explorer', None)

        # Update tooltip colors
        hwnd_tooltip = self.send_message(TBM_GETTOOLTIPS, 0, 0)
        if hwnd_tooltip:
            uxtheme.SetWindowTheme(hwnd_tooltip, 'DarkMode_Explorer' if is_dark else 'Explorer', None)

        if self.is_dark:
            self.parent_window.register_message_callback(WM_CTLCOLORSTATIC, self._on_WM_CTLCOLORSTATIC)
            self.register_message_callback(WM_MOUSEMOVE, self._on_WM_MOUSEMOVE)
        else:
            self.parent_window.unregister_message_callback(WM_CTLCOLORSTATIC, self._on_WM_CTLCOLORSTATIC)
            self.unregister_message_callback(WM_MOUSEMOVE, self._on_WM_MOUSEMOVE)

    ########################################
    #
    ########################################
    def _on_WM_CTLCOLORSTATIC(self, hwnd, wparam, lparam):
        if lparam == self.hwnd:
            gdi32.SetDCBrushColor(wparam, self.bg_color)
            return gdi32.GetStockObject(DC_BRUSH)

    ########################################
    # Prevents knob getting black on rollover
    # (there seems to be no way to change the rollover color,
    # and black doesn't work in dark mode)
    ########################################
    def _on_WM_MOUSEMOVE(self, hwnd, wparam, lparam):
        if not wparam & MK_LBUTTON:
            return FALSE


if __name__ == '__main__':
    from winapp.mainwin_themed import *

    main = MainWin(width=280, height=240, window_title='Trackbar')
    trackbar = Trackbar(
        main,
        left=20, top=20, width=220, height=20,
    )
    main.apply_theme(True)
    main.show()
    main.run()

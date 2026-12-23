from winapp.controls.edit import *
from winapp.themes import *


########################################
# Wrapper Class
########################################
class Edit(Edit):

    ########################################
    #
    ########################################
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.has_client_edge = user32.GetWindowLongW(self.hwnd, GWL_EXSTYLE) & WS_EX_CLIENTEDGE
        self.is_read_only = user32.GetWindowLongW(self.hwnd, GWL_STYLE) & ES_READONLY

    ########################################
    #
    ########################################
    def destroy_window(self):
        if self.is_dark:
            self.parent_window.unregister_message_callback(WM_CTLCOLOREDIT, self._on_WM_CTLCOLOREDIT)
        super().destroy_window()

    ########################################
    #
    ########################################
    def apply_theme(self, is_dark):
        super().apply_theme(is_dark)
        uxtheme.SetWindowTheme(self.hwnd, 'DarkMode_Explorer' if is_dark else 'Explorer', None)

        if is_dark:
            self.parent_window.register_message_callback(WM_CTLCOLORSTATIC if self.is_read_only else WM_CTLCOLOREDIT, self._on_WM_CTLCOLOREDIT)
            if self.has_client_edge:
                # Replace client edge with border
                ex_style = user32.GetWindowLongW(self.hwnd, GWL_EXSTYLE)
                style = user32.GetWindowLongW(self.hwnd, GWL_STYLE)
                user32.SetWindowLongA(self.hwnd, GWL_STYLE, style | WS_BORDER)
                user32.SetWindowLongA(self.hwnd, GWL_EXSTYLE, ex_style & ~WS_EX_CLIENTEDGE)
                user32.SetWindowPos(self.hwnd, 0, 0,0, 0,0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_FRAMECHANGED)

        else:
            self.parent_window.unregister_message_callback(WM_CTLCOLORSTATIC if self.is_read_only else WM_CTLCOLOREDIT, self._on_WM_CTLCOLOREDIT)
            if self.has_client_edge:
                # Replace border with client edge
                style = user32.GetWindowLongW(self.hwnd, GWL_STYLE)
                ex_style = user32.GetWindowLongW(self.hwnd, GWL_EXSTYLE)
                user32.SetWindowLongA(self.hwnd, GWL_EXSTYLE, ex_style | WS_EX_CLIENTEDGE)
                user32.SetWindowLongA(self.hwnd, GWL_STYLE, style & ~WS_BORDER)
                user32.SetWindowPos(self.hwnd, 0, 0,0, 0,0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_FRAMECHANGED)

    ########################################
    #
    ########################################
    def _on_WM_CTLCOLOREDIT(self, hwnd, wparam, lparam):
        if lparam == self.hwnd:
            gdi32.SetTextColor(wparam, EDIT_DARK_TEXT_COLOR)
            gdi32.SetBkColor(wparam, EDIT_DARK_BG_COLOR)
            gdi32.SetDCBrushColor(wparam, EDIT_DARK_BG_COLOR)
            return gdi32.GetStockObject(DC_BRUSH)


if __name__ == '__main__':
    from winapp.mainwin_themed import *

    main = MainWin(width=240, height=240, window_text='Edit')
    edit = Edit(
        main,
        ex_style=WS_EX_CLIENTEDGE,
        left=20, top=20, width=180, height=20,
        window_text='Hello World!',
    )
    main.apply_theme(True)
    main.show()
    main.run()

from winapp.controls.combobox import *
from winapp.themes import *


########################################
# Wrapper Class
########################################
class ComboBox(ComboBox):

    ########################################
    #
    ########################################
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Find internal edit and list controls
        ci = COMBOBOXINFO()
        self.send_message(CB_GETCOMBOBOXINFO, 0, byref(ci))
        self.hwnd_edit = ci.hwndItem
        self.hwnd_listbox = ci.hwndList  # Class name is "ComboLBox"

    ########################################
    #
    ########################################
    def apply_theme(self, is_dark):
        super().apply_theme(is_dark)

        uxtheme.SetWindowTheme(self.hwnd, 'DarkMode_CFD' if is_dark else 'CFD', None)

        # Update scrollbar colors
        uxtheme.SetWindowTheme(self.hwnd_listbox, 'DarkMode_Explorer' if is_dark else 'Explorer', None)

        if is_dark:
            self.register_message_callback(WM_CTLCOLORLISTBOX, self._on_WM_CTLCOLORLISTBOX)
            self.register_message_callback(WM_CTLCOLOREDIT, self._on_WM_CTLCOLOREDIT)
        else:
            self.unregister_message_callback(WM_CTLCOLORLISTBOX, self._on_WM_CTLCOLORLISTBOX)
            self.unregister_message_callback(WM_CTLCOLOREDIT, self._on_WM_CTLCOLOREDIT)

        # Fix some strange behavior
        if self.hwnd_edit and self.hwnd_edit != user32.GetFocus():
            self.send_message(CB_SETEDITSEL, 0, -1)

#        user32.InvalidateRect(self.hwnd, None, TRUE)

    ########################################
    #
    ########################################
    def _on_WM_CTLCOLORLISTBOX(self, hwnd, wparam, lparam):
        gdi32.SetTextColor(wparam, COMBOBOX_DARK_TEXT_COLOR)
        gdi32.SetBkColor(wparam, COMBOBOX_DARK_BG_COLOR)
        gdi32.SetDCBrushColor(wparam, COMBOBOX_DARK_BG_COLOR)
        return gdi32.GetStockObject(DC_BRUSH)

    ########################################
    #
    ########################################
    def _on_WM_CTLCOLOREDIT(self, hwnd, wparam, lparam):
        gdi32.SetTextColor(wparam, COMBOBOX_DARK_TEXT_COLOR)
        gdi32.SetBkColor(wparam, COMBOBOX_DARK_BG_COLOR)
        gdi32.SetDCBrushColor(wparam, COMBOBOX_DARK_BG_COLOR)
        return gdi32.GetStockObject(DC_BRUSH)


if __name__ == '__main__':
    from winapp.mainwin_themed import *

#    COMBOBOX_DARK_TEXT_COLOR = 0x0000ff

    main = MainWin(width=280, height=240, window_title='ComboBox')

    combobox = ComboBox(
        main,
        style = WS_CHILD | WS_VISIBLE | CBS_DROPDOWN | WS_VSCROLL,
        left = 20, top = 20, width = 220, height = 20,
    )

    for i in range(200):
        combobox.send_message(CB_ADDSTRING, 0, f'Item {i + 1}')

    combobox.send_message(CB_SETCURSEL, 0, 0)

    main.apply_theme(True)
    main.show()
    main.run()

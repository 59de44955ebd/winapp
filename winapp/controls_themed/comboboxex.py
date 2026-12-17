from winapp.controls.comboboxex import *
from winapp.controls_themed.combobox import *


########################################
# Wrapper Class
########################################
class ComboBoxEx(ComboBoxEx):

    ########################################
    #
    ########################################
    def __init__(self, parent_window, *args, **kwargs):
        super().__init__(parent_window, *args, **kwargs)

        # Find internal combobox control
        self.hwnd_combobox = self.send_message(CBEM_GETCOMBOCONTROL, 0, 0)
        # Find internal ListBox (Class name is "ComboLBox")
        ci = COMBOBOXINFO()
        user32.SendMessageW(self.hwnd_combobox, CB_GETCOMBOBOXINFO, 0, byref(ci))
        self.hwnd_listbox = ci.hwndList

    ########################################
    #
    ########################################
    def apply_theme(self, is_dark):
        super().apply_theme(is_dark)

        uxtheme.SetWindowTheme(self.hwnd_combobox, 'DarkMode_CFD' if is_dark else 'CFD', None)
        uxtheme.SetWindowTheme(self.hwnd_listbox, 'DarkMode_Explorer' if is_dark else 'Explorer', None)

        if is_dark:
            self.register_message_callback(WM_CTLCOLORLISTBOX, self._on_WM_CTLCOLORLISTBOX)
            self.register_message_callback(WM_DRAWITEM, self._on_WM_DRAWITEM)
            self.register_message_callback(WM_CTLCOLOREDIT, self._on_WM_CTLCOLOREDIT)
        else:
            self.unregister_message_callback(WM_CTLCOLORLISTBOX, self._on_WM_CTLCOLORLISTBOX)
            self.unregister_message_callback(WM_DRAWITEM, self._on_WM_DRAWITEM)
            self.unregister_message_callback(WM_CTLCOLOREDIT, self._on_WM_CTLCOLOREDIT)

        user32.SetWindowPos(self.hwnd, 0, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_FRAMECHANGED)

    ########################################
    #
    ########################################
    def _on_WM_CTLCOLORLISTBOX(self, hwnd, wparam, lparam):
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

    ########################################
    # Draws popup list
    ########################################
    def _on_WM_DRAWITEM(self, hwnd, wparam, lparam):
        di = cast(lparam, POINTER(DRAWITEMSTRUCT)).contents

        if di.itemState & ODS_COMBOBOXEDIT:
            return

        cx, cy = INT(), INT()
        h_imagelist = self.send_message(CBEM_GETIMAGELIST, 0, 0)
        if h_imagelist:
            comctl32.ImageList_GetIconSize(h_imagelist, byref(cx), byref(cy))
            cx.value += 3

        buf = create_unicode_buffer(MAX_PATH)

        cbei = COMBOBOXEXITEMW()
        cbei.mask = CBEIF_TEXT | CBEIF_IMAGE
        cbei.cchTextMax = MAX_PATH
        cbei.pszText = cast(buf, LPWSTR)
        cbei.iItem = di.itemID

        self.send_message(CBEM_GETITEMW, 0, byref(cbei))

        gdi32.SetTextColor(di.hDC, COMBOBOX_DARK_TEXT_COLOR)

        gdi32.SetBkColor(di.hDC, HIGHLIGHT_COLOR if di.itemState & ODS_SELECTED else COMBOBOX_DARK_BG_COLOR)

        # Calculate the vertical and horizontal position.
        tm = TEXTMETRICW()
        gdi32.GetTextMetricsW(di.hDC, byref(tm))
        y = (di.rcItem.bottom + di.rcItem.top - tm.tmHeight) // 2

        gdi32.ExtTextOutW(
            di.hDC,
            di.rcItem.left + 4 + cx.value,
            y,
            ETO_CLIPPED | ETO_OPAQUE,
            byref(di.rcItem),
            cbei.pszText,
            len(buf.value),
            None
        )

        if h_imagelist and cbei.iImage >= 0:
            comctl32.ImageList_Draw(h_imagelist, cbei.iImage, di.hDC, di.rcItem.left + 2, di.rcItem.top, ILD_TRANSPARENT)

        # If an application processes this message, it should return TRUE.
        return TRUE


if __name__ == '__main__':
    from winapp.mainwin_themed import *

    main = MainWin(width=280, height=240, window_title='ComboBoxEx')

    comboboxex = ComboBoxEx(
        main,
        style = WS_CHILD | WS_VISIBLE | CBS_DROPDOWN,
        left = 20, top = 20, width = 220, height = 200,
    )

    cbei = COMBOBOXEXITEMW()
    cbei.mask = CBEIF_TEXT
    for i in range(5):
        cbei.pszText = f'Item {i + 1}'
        comboboxex.send_message(CBEM_INSERTITEMW, 0, byref(cbei))

    comboboxex.send_message(CB_SETCURSEL, 0, 0)

    main.apply_theme(True)
    main.show()
    main.run()

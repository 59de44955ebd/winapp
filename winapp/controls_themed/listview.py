from winapp.controls.listview import *
from winapp.themes import *

MAX_ITEM_TEXT_LEN = MAX_PATH
INDEXTOSTATEIMAGEMASK = lambda i: i << 12


########################################
# Wrapper Class
########################################
class ListView(ListView):

    ########################################
    #
    ########################################
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        uxtheme.SetWindowTheme(self.hwnd, 'Explorer', None)
        self.text_color = self.send_message(LVM_GETTEXTCOLOR, 0, 0)
        self.text_bgcolor = self.send_message(LVM_GETTEXTBKCOLOR, 0, 0)
        self.bgcolor = self.send_message(LVM_GETBKCOLOR, 0, 0)

    ########################################
    #
    ########################################
    def destroy_window(self):
        if self.is_dark:
            self.parent_window.unregister_message_callback(WM_NOTIFY, self._on_WM_NOTIFY_SELECTION)
        super().destroy_window()

    ########################################
    #
    ########################################
    def apply_theme(self, is_dark):
        uxtheme.SetWindowTheme(self.hwnd, 'DarkMode_Explorer' if is_dark else 'Explorer', None)

        hwnd_header = self.send_message(LVM_GETHEADER, 0, 0)
        if hwnd_header:
            uxtheme.SetWindowTheme(hwnd_header, 'DarkMode_ItemsView' if is_dark else 'Explorer', None)
            if is_dark:
                self.register_message_callback(WM_NOTIFY, self._on_WM_NOTIFY_HEADER)
            else:
                self.unregister_message_callback(WM_NOTIFY, self._on_WM_NOTIFY_HEADER)

        if is_dark:
            self.send_message(LVM_SETTEXTCOLOR,   0, LISTVIEW_DARK_TEXT_COLOR)
            self.send_message(LVM_SETTEXTBKCOLOR, 0, LISTVIEW_DARK_TEXT_BG_COLOR)
            self.send_message(LVM_SETBKCOLOR,     0, LISTVIEW_DARK_BG_COLOR)
        else:
            self.send_message(LVM_SETTEXTCOLOR,   0, self.text_color)
            self.send_message(LVM_SETTEXTBKCOLOR, 0, self.text_bgcolor)
            self.send_message(LVM_SETBKCOLOR,     0, self.bgcolor)

    ########################################
    #
    ########################################
    def _on_WM_NOTIFY_HEADER(self, hwnd, wparam, lparam):
        nmhdr = cast(lparam, POINTER(NMHDR)).contents
        msg = nmhdr.code
        if msg == NM_CUSTOMDRAW:
            nmcd = cast(lparam, POINTER(NMCUSTOMDRAW)).contents
            if nmcd.dwDrawStage == CDDS_PREPAINT:
                return CDRF_NOTIFYITEMDRAW
            elif nmcd.dwDrawStage == CDDS_ITEMPREPAINT:
                gdi32.SetTextColor(nmcd.hdc, LISTVIEW_DARK_TEXT_COLOR)
                return CDRF_NEWFONT
            return CDRF_DODEFAULT


if __name__ == '__main__':
    from winapp.mainwin_themed import *

    main = MainWin(width=260, height=240, window_text='ListView')
    listview = ListView(
        main,
        style=WS_CHILD | WS_VISIBLE | WS_BORDER | WS_VSCROLL | LVS_REPORT | LVS_SINGLESEL | LVS_EDITLABELS,
        left=20, top=20, width=180, height=160,
    )

    lvc = LVCOLUMNW()
    lvc.mask = LVCF_TEXT | LVCF_WIDTH
    lvc.pszText = 'Column 1'
    lvc.cx = 100
    listview.send_message(LVM_INSERTCOLUMNW, 0, byref(lvc))

    lvc.pszText = 'Column 2'
    listview.send_message(LVM_INSERTCOLUMNW, 1, byref(lvc))

    lvi = LVITEMW()
    lvi.mask = LVIF_TEXT
    for i in range(20):
        lvi.iItem = i
        lvi.pszText = f'Line {i + 1}'
        listview.send_message(LVM_INSERTITEMW, 0, byref(lvi))

#    main.apply_theme(True)
    main.show()
    main.run()

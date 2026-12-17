from winapp.controls.syslink import *
from winapp.themes import *


########################################
# Wrapper Class
########################################
class SysLink(SysLink):

    ########################################
    #
    ########################################
    def destroy_window(self):
        if self.is_dark:
            self.parent_window.unregister_message_callback(WM_NOTIFY, self._on_WM_NOTIFY)
        super().destroy_window()

    ########################################
    #
    ########################################
    def apply_theme(self, is_dark):
        super().apply_theme(is_dark)

        if self.is_dark:
            self.parent_window.register_message_callback(WM_NOTIFY, self._on_WM_NOTIFY)
        else:
            self.parent_window.unregister_message_callback(WM_NOTIFY, self._on_WM_NOTIFY)

    ########################################
    #
    ########################################
    def _on_WM_NOTIFY(self, hwnd, wparam, lparam):
        nmhdr = cast(lparam, POINTER(NMHDR)).contents
        msg = nmhdr.code
        if nmhdr.hwndFrom == self.hwnd and msg == NM_CUSTOMDRAW:
            nmcd = cast(lparam, POINTER(NMCUSTOMDRAW)).contents
            if nmcd.dwDrawStage == CDDS_PREPAINT:
                gdi32.SetDCBrushColor(nmcd.hdc, SYSLINK_DARK_BG_COLOR)
                user32.FillRect(nmcd.hdc, byref(nmcd.rc), gdi32.GetStockObject(DC_BRUSH))
                return CDRF_NOTIFYITEMDRAW
            elif nmcd.dwDrawStage == CDDS_ITEMPREPAINT:
                gdi32.SetBkColor(nmcd.hdc, SYSLINK_DARK_BG_COLOR)
                gdi32.SetTextColor(nmcd.hdc, SYSLINK_DARK_HOTLIGHT_COLOR if nmcd.dwItemSpec != DWORD_PTR(-1).value else SYSLINK_DARK_TEXT_COLOR)
                return CDRF_NEWFONT
            return CDRF_DODEFAULT


if __name__ == '__main__':
    from winapp.mainwin_themed import *

    main = MainWin(width=360, height=110, window_title='SysLink')

    syslink = SysLink(
        main,
        style=WS_BORDER | WS_CHILD | WS_VISIBLE | WS_TABSTOP,
        left=20, top=20,
        width=300, height=20,
        window_title="For more information, <a href=\"https://www.microsoft.com\">click here</a> or <a id=\"INFO\">here</a>."
    )

    main.apply_theme(True)
    main.show()
    main.run()

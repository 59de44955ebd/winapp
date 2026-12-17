from winapp.controls.header import *
from winapp.themes import *


########################################
# Wrapper Class
########################################
class Header(Header):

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
        uxtheme.SetWindowTheme(self.hwnd, 'DarkMode_ItemsView' if is_dark else 'Explorer', 'Header')
        if is_dark:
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
                # Check if we need an overflow arrow button
                rc_client = self.get_client_rect()
                rc_item = RECT()
                idx = self.send_message(HDM_ORDERTOINDEX, 8, 0)
                self.send_message(HDM_GETITEMRECT, idx, byref(rc_item))
                if rc_item.right >= rc_client.right:
                    return CDRF_NOTIFYITEMDRAW | CDRF_NOTIFYPOSTPAINT
                else:
                    return CDRF_NOTIFYITEMDRAW

            elif nmcd.dwDrawStage == CDDS_ITEMPREPAINT:
                gdi32.SetTextColor(nmcd.hdc, HEADER_DARK_TEXT_COLOR)
                return CDRF_NEWFONT

            elif nmcd.dwDrawStage == CDDS_POSTPAINT:
                rc = RECT()
                self.send_message(HDM_GETOVERFLOWRECT, 0, byref(rc))
                h_bitmap = user32.LoadBitmapW(None, MAKEINTRESOURCEW(OBM_RGARROW))
                hdc_src = gdi32.CreateCompatibleDC(nmcd.hdc)
                gdi32.SelectObject(hdc_src, h_bitmap)
                gdi32.BitBlt(
                    nmcd.hdc, rc.left, 7, rc.right, 5,
                    hdc_src, 8, 6,
                    MERGEPAINT
                )
                gdi32.DeleteObject(h_bitmap)
                gdi32.DeleteDC(hdc_src)

            return CDRF_DODEFAULT


if __name__ == '__main__':
    from winapp.mainwin_themed import *

    main = MainWin(width=480, height=240, window_title='Header')

    header = Header(
        main,
        style=WS_CHILD | WS_VISIBLE | HDS_HORZ | HDS_DRAGDROP | HDS_OVERFLOW | HDS_BUTTONS
    )

    hdi = HDITEMW()
    hdi.mask = HDI_TEXT | HDI_FORMAT | HDI_WIDTH
    hdi.cxy = 70
    hdi.fmt = HDF_LEFT | HDF_STRING #| HDF_SPLITBUTTON
    for i in range(15):
        hdi.pszText = f"Header {i + 1}"
        header.send_message(HDM_INSERTITEMW, i, byref(hdi))

    def _on_WM_SIZE(hwnd, wparam, lparam):
        width, height = lparam & 0xFFFF, (lparam >> 16) & 0xFFFF
        header.set_window_pos(width=width, height=20, flags=SWP_NOMOVE)

    main.register_message_callback(WM_SIZE, _on_WM_SIZE)

    main.apply_theme(True)
    main.show()
    main.run()

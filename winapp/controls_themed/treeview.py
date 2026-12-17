from winapp.controls.treeview import *
from winapp.themes import *


########################################
# Wrapper Class
########################################
class TreeView(TreeView):

    ########################################
    #
    ########################################
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        uxtheme.SetWindowTheme(self.hwnd, 'Explorer', None)

    ########################################
    #
    ########################################
    def destroy_window(self):
        if self.is_dark:
            self.parent_window.unregister_message_callback(WM_NOTIFY, self.on_WM_NOTIFY)
        super().destroy_window()

    ########################################
    #
    ########################################
    def apply_theme(self, is_dark):
        super().apply_theme(is_dark)

        uxtheme.SetWindowTheme(self.hwnd, 'DarkMode_Explorer' if is_dark else 'Explorer', None)

        self.send_message(TVM_SETBKCOLOR, 0, TREEVIEW_DARK_BG_COLOR if is_dark else 0xffffff)

        if self.hwnd_tooltips:
            uxtheme.SetWindowTheme(self.hwnd_tooltips, 'DarkMode_Explorer' if is_dark else 'Explorer', None)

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
        if nmhdr.hwndFrom == self.hwnd:
            if msg == NM_CUSTOMDRAW:
                nmcd = cast(lparam, POINTER(NMCUSTOMDRAW)).contents

                if nmcd.dwDrawStage == CDDS_PREPAINT:
                    return CDRF_NOTIFYITEMDRAW

                elif nmcd.dwDrawStage == CDDS_ITEMPREPAINT:
                    nmtv = cast(lparam, POINTER(NMTVCUSTOMDRAW)).contents
                    nmtv.clrText = TREEVIEW_DARK_TEXT_COLOR
                    nmtv.clrTextBk = TREEVIEW_DARK_BG_COLOR

                    # Optional: change some colors
                    if nmcd.uItemState & CDIS_SELECTED or nmcd.uItemState & CDIS_FOCUS or self.send_message(TVM_GETITEMSTATE, nmcd.dwItemSpec, TVIS_DROPHILITED) & TVIS_DROPHILITED:
                        return CDRF_NOTIFYPOSTPAINT

                elif nmcd.dwDrawStage == CDDS_ITEMPOSTPAINT:
                    rc = RECT(nmcd.dwItemSpec & 0xffffffff, nmcd.dwItemSpec >> 32, 0, 0)
                    self.send_message(TVM_GETITEMRECT, TRUE, byref(rc))
                    rc.left -= 2
                    rc.right += 2

                    gdi32.SetDCBrushColor(nmcd.hdc, TREEVIEW_DARK_SELECTION_BG_COLOR)
                    user32.FillRect(nmcd.hdc, byref(rc), gdi32.GetStockObject(DC_BRUSH))

                    gdi32.SetDCBrushColor(nmcd.hdc, TREEVIEW_DARK_SELECTION_BORDER_COLOR)
                    user32.FrameRect(nmcd.hdc, byref(rc), gdi32.GetStockObject(DC_BRUSH))

                    gdi32.SetTextColor(nmcd.hdc, TREEVIEW_DARK_TEXT_COLOR)
                    user32.DrawTextW(nmcd.hdc, self.get_item_text(nmcd.dwItemSpec), -1, rc, DT_SINGLELINE | DT_CENTER | DT_VCENTER)

                return CDRF_DODEFAULT


if __name__ == '__main__':
    from winapp.mainwin_themed import *

    main = MainWin(width=240, height=240, window_title='TreeView')
    treeview = TreeView(
        main,
        style=WS_CHILD | WS_VISIBLE | WS_VSCROLL | TVS_HASBUTTONS | TVS_HASLINES | TVS_SHOWSELALWAYS,
        ex_style=WS_EX_CLIENTEDGE,
        left=20, top=20, width=180, height=160,
    )

    treeview.send_message(TVM_SETITEMHEIGHT, 18, 0)

    h_root = treeview.insert_item("C:", TVI_ROOT, expanded=True)
    h_folder1 = treeview.insert_item("Folder 1", h_root, expanded=True)
    treeview.insert_item("Subfolder 1", h_folder1)
    treeview.insert_item("Subfolder 2", h_folder1)
    treeview.insert_item("Subfolder 3", h_folder1)
    for i in range(2, 11):
        treeview.insert_item(f"Folder {i}", h_root)

    main.apply_theme(True)
    main.show()
    main.run()

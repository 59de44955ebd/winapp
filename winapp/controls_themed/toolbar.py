from winapp.controls.toolbar import *
from winapp.themes import *

TOOLBAR_DARK_BG_BRUSH = gdi32.CreateSolidBrush(TOOLBAR_DARK_BG_COLOR)
TOOLBAR_DARK_BUTTON_CHECKED_BG_BRUSH = gdi32.CreateSolidBrush(TOOLBAR_DARK_BUTTON_CHECKED_BG_COLOR)
TOOLBAR_DARK_BUTTON_ROLLOVER_BG_BRUSH = gdi32.CreateSolidBrush(TOOLBAR_DARK_BUTTON_ROLLOVER_BG_COLOR)
TOOLBAR_DARK_BORDER_BRUSH = gdi32.CreateSolidBrush(TOOLBAR_DARK_BORDER_COLOR)
TOOLBAR_DARK_BUTTON_ROLLOVER_BORDER_PEN = gdi32.CreatePen(PS_SOLID, 1, TOOLBAR_DARK_BUTTON_ROLLOVER_BORDER_COLOR)
TOOLBAR_DARK_BUTTON_CHECKED_BORDER_PEN = gdi32.CreatePen(PS_SOLID, 1, TOOLBAR_DARK_BUTTON_CHECKED_BORDER_COLOR)

BORDER_RADIUS = 7

########################################
# Wrapper Class
########################################
class Toolbar(Toolbar):

    ########################################
    #
    ########################################
    def apply_theme(self, is_dark):
        super().apply_theme(is_dark)

        has_devider = (user32.GetWindowLongA(self.hwnd, GWL_STYLE) & CCS_NODIVIDER) == 0

        if is_dark:
            uxtheme.SetWindowTheme(self.hwnd, 'DarkMode', 'Toolbar')
            self.parent_window.register_message_callback(WM_NOTIFY, self._on_WM_NOTIFY)
            if has_devider:
                self.register_message_callback(WM_NCPAINT, self._on_WM_NCPAINT)
        else:
            uxtheme.SetWindowTheme(self.hwnd, 'Explorer', None)
            self.parent_window.unregister_message_callback(WM_NOTIFY, self._on_WM_NOTIFY)
            if has_devider:
                self.unregister_message_callback(WM_NCPAINT, self._on_WM_NCPAINT)

        # Update tooltip colors
        hwnd_tooltip = self.send_message(TB_GETTOOLTIPS, 0, 0)
        if hwnd_tooltip:
            uxtheme.SetWindowTheme(hwnd_tooltip, 'DarkMode_Explorer' if is_dark else 'Explorer', None)

#        self.send_message(TB_SETINSERTMARKCOLOR, 0, DARK_TEXT_COLOR if self.is_dark else 0)

    ########################################
    # Draw dark divider border at the top
    ########################################
    def _on_WM_NCPAINT(self, hwnd, wparam, lparam):
        hdc = user32.GetWindowDC(hwnd)
        rc = self.get_window_rect()
        user32.FillRect(hdc, byref(RECT(0, 0, rc.right - rc.left, 1)), TOOLBAR_DARK_BORDER_BRUSH)
        user32.ReleaseDC(hwnd, hdc)
        return 0

    ########################################
    #
    ########################################
    def destroy_window(self):
        if self._is_dark:
            self.parent_window.unregister_message_callback(WM_NOTIFY, self._on_WM_NOTIFY)
        super().destroy_window()

    ########################################
    #
    ########################################
    def _on_WM_NOTIFY(self, hwnd, wparam, lparam):
        nmhdr = cast(lparam, POINTER(NMHDR)).contents
        msg = nmhdr.code
        if msg == NM_CUSTOMDRAW and nmhdr.hwndFrom == self.hwnd:

            nmtb = cast(lparam, POINTER(NMTBCUSTOMDRAW)).contents
            nmcd = nmtb.nmcd

            if nmcd.dwDrawStage == CDDS_PREPAINT:
                # This is only needed for ReBars, to allow to draw band bottom borders
                nmcd.rc.bottom -= 1

                user32.FillRect(nmcd.hdc, byref(nmcd.rc), TOOLBAR_DARK_BG_BRUSH)

                return CDRF_NOTIFYITEMDRAW

            elif nmcd.dwDrawStage == CDDS_ITEMPREPAINT:
                user32.FillRect(nmcd.hdc, byref(nmcd.rc), TOOLBAR_DARK_BG_BRUSH)

                if nmcd.uItemState & CDIS_CHECKED:
                    ########################################
                    # Checked button state
                    ########################################
                    gdi32.SelectObject(nmcd.hdc, TOOLBAR_DARK_BUTTON_CHECKED_BG_BRUSH)
                    gdi32.SelectObject(nmcd.hdc, TOOLBAR_DARK_BUTTON_CHECKED_BORDER_PEN)
                    gdi32.RoundRect(nmcd.hdc, nmcd.rc.left, nmcd.rc.top, nmcd.rc.right, nmcd.rc.bottom, BORDER_RADIUS, BORDER_RADIUS)
                    return TBCDRF_NOBACKGROUND | TBCDRF_NOETCHEDEFFECT | TBCDRF_NOEDGES

                elif nmcd.uItemState & CDIS_HOT:
                    ########################################
                    # Hot (rollover) button state
                    ########################################
#                    user32.FillRect(nmcd.hdc, byref(nmcd.rc), TOOLBAR_DARK_BG_BRUSH)

                    is_pressed = nmcd.uItemState & CDIS_SELECTED
                    if is_pressed:
                        gdi32.SelectObject(nmcd.hdc, TOOLBAR_DARK_BUTTON_CHECKED_BG_BRUSH)
                        gdi32.SelectObject(nmcd.hdc, TOOLBAR_DARK_BUTTON_CHECKED_BORDER_PEN)
                    else:
                        gdi32.SelectObject(nmcd.hdc, TOOLBAR_DARK_BUTTON_ROLLOVER_BG_BRUSH)
                        gdi32.SelectObject(nmcd.hdc, TOOLBAR_DARK_BUTTON_ROLLOVER_BORDER_PEN)
                    gdi32.RoundRect(nmcd.hdc, nmcd.rc.left, nmcd.rc.top, nmcd.rc.right, nmcd.rc.bottom, BORDER_RADIUS, BORDER_RADIUS)
                    return TBCDRF_NOBACKGROUND | TBCDRF_NOETCHEDEFFECT | TBCDRF_NOEDGES

                return CDRF_DODEFAULT


if __name__ == '__main__':
    from winapp.mainwin_themed import *

    main = MainWin(width=280, height=240, window_title='Toolbar')
    toolbar = Toolbar(
        main,
        style=WS_CHILD | WS_VISIBLE | TBSTYLE_TOOLTIPS,
    )

    h_imagelist = comctl32.ImageList_Create(16, 16, ILC_COLOR32, 0, 0)
    comctl32.ImageList_ReplaceIcon(h_imagelist, -1, user32.LoadIconW(kernel32.GetModuleHandleW(None), LPCWSTR(1)))
    toolbar.send_message(TB_SETIMAGELIST, 0, h_imagelist)
#    toolbar.send_message(TB_SETMAXTEXTROWS, 0, 0)
    num_buttons = 3
    tb_buttons = (TBBUTTON * num_buttons)()
    for i in range(num_buttons):
        tb_buttons[i] = TBBUTTON(0, i, f'Button {i + 1}')
    toolbar.send_message(TB_ADDBUTTONS, num_buttons, tb_buttons)

    main.register_message_callback(WM_SIZE, lambda *args: toolbar.update_size())
    main.apply_theme(True)
    main.show()
    main.run()

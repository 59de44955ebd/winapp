from winapp.mainwin import *
from winapp.themes import *


class MainWin(MainWin):

    ########################################
    #
    ########################################
    def __init__(
        self,
        *args,
        h_brush_dark = DARK_BG_BRUSH,
        **kwargs
    ):
        self.h_brush_dark = h_brush_dark
        super().__init__(*args, **kwargs)

    ########################################
    #
    ########################################
    def apply_theme(self, is_dark):
        if self.is_dark == is_dark:
            return

        # Update colors of window titlebar
        dwm_use_dark_mode(self.hwnd, is_dark)

        # Update colors of menubar
        if self.h_menu:
            theme_menubar(self, is_dark)

        # Update window's bgcolor
        user32.SetClassLongPtrW(self.hwnd, GCL_HBRBACKGROUND, self.h_brush_dark if is_dark else self.h_brush)

        # Update child windows
        super().apply_theme(is_dark)

        # Force redraw
        self.redraw_window()

        # Update colors of menus
        uxtheme.SetPreferredAppMode(PreferredAppMode.ForceDark if is_dark else PreferredAppMode.ForceLight)
        uxtheme.FlushMenuThemes()


if __name__ == '__main__':
    from winapp.controls_themed.edit import Edit
    from winapp.controls_themed.statusbar import StatusBar
    from winapp.dialogs import show_message_box

    h_menu = user32.CreateMenu()
    hmenu_child = user32.CreateMenu()
    user32.AppendMenuW(h_menu, MF_POPUP, hmenu_child, '&File')
    user32.AppendMenuW(hmenu_child, MF_STRING, 100, 'E&xit')
    hmenu_child = user32.CreateMenu()
    user32.AppendMenuW(h_menu, MF_POPUP, hmenu_child, '&?')
    user32.AppendMenuW(hmenu_child, MF_STRING, 101, 'About')

    main = MainWin(width=480, height=320, window_title='WinApp Demo', h_menu=h_menu)
    edit = Edit(main, style=WS_CHILD | WS_VISIBLE | WS_VSCROLL | ES_MULTILINE | ES_WANTRETURN)
    edit.set_font('Consolas', 12)
    statusbar = StatusBar(main, window_title = '  Hello World!')

    def on_WM_COMMAND(hwnd, wparam, lparam):
        if wparam == 100:
            main.quit()
        elif wparam == 101:
            show_message_box_themed(main.hwnd, 'A minimal WinApp Demo', 'About', is_dark=main.is_dark)

    main.register_message_callback(WM_COMMAND, on_WM_COMMAND)

    def on_WM_SIZE(hwnd, wparam, lparam):
        statusbar.update_size()
        edit.set_window_pos(width=lparam & 0xFFFF, height=((lparam >> 16) & 0xFFFF) - statusbar.height, flags=SWP_NOMOVE)

    main.register_message_callback(WM_SIZE, on_WM_SIZE)

    main.apply_theme(True)
    main.show()
    main.run()
from winapp.controls.richedit import *
from winapp.themes import *


########################################
# Wrapper Class
########################################
class RichEdit(RichEdit):

    ########################################
    #
    ########################################
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.has_client_edge = user32.GetWindowLongW(self.hwnd, GWL_EXSTYLE) & WS_EX_CLIENTEDGE

    ########################################
    #
    ########################################
    def apply_theme(self, is_dark):
        super().apply_theme(is_dark)

        uxtheme.SetWindowTheme(self.hwnd, 'DarkMode_Explorer' if is_dark else 'Explorer', None)

        self.send_message(EM_SETBKGNDCOLOR, 0, RICHEDIT_DARK_BG_COLOR if is_dark else 0xffffff)
        self.send_message(EM_SETUNDOLIMIT, 0, 0)
        cf = CHARFORMATW()
        cf.dwMask = CFM_COLOR
        cf.crTextColor = RICHEDIT_DARK_TEXT_COLOR if is_dark else 0x000000
        self.send_message(EM_SETCHARFORMAT, SCF_ALL, byref(cf))
        self.send_message(EM_SETUNDOLIMIT, 100, 0)

        if self.has_client_edge:
            style = user32.GetWindowLongW(self.hwnd, GWL_STYLE)
            ex_style = user32.GetWindowLongW(self.hwnd, GWL_EXSTYLE)
            if is_dark:
                # Replace client edge with border
                user32.SetWindowLongA(self.hwnd, GWL_STYLE, style | WS_BORDER)
                user32.SetWindowLongA(self.hwnd, GWL_EXSTYLE, ex_style & ~WS_EX_CLIENTEDGE)
            else:
                # Replace border with client edge
                user32.SetWindowLongA(self.hwnd, GWL_STYLE, style & ~WS_BORDER)
                user32.SetWindowLongA(self.hwnd, GWL_EXSTYLE, ex_style | WS_EX_CLIENTEDGE)
            self.set_window_pos(flags=SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_FRAMECHANGED)


if __name__ == '__main__':
    from winapp.mainwin_themed import *

    main = MainWin(width=240, height=240, window_title='RichEdit')
    richedit = RichEdit(
        main,
        style = WS_CHILD | WS_VISIBLE | WS_VSCROLL | ES_MULTILINE | ES_WANTRETURN,
        ex_style=WS_EX_CLIENTEDGE,
        left=20, top=20, width=180, height=160,
        window_title='Hello World!',
    )
    main.apply_theme(True)
    main.show()
    main.run()

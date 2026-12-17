from winapp.controls.progressbar import *
from winapp.themes import *

# With Explorer theme default bar color is dark green: 0x0f7b0f = #0F7B0F
# Without theme default bar color is HIGHLIGHT_COLOR (0xff9933 = #3399ff = light blue)


########################################
# Wrapper Class
########################################
class ProgressBar(ProgressBar):

    #######################################

    #######################################
    def apply_theme(self, is_dark):
        if is_dark:
            # Otherwise background color can't be set
            uxtheme.SetWindowTheme(self.hwnd, '', '')
            # Remove WS_EX_STATICEDGE
            user32.SetWindowLongA(self.hwnd, GWL_EXSTYLE, user32.GetWindowLongW(self.hwnd, GWL_EXSTYLE) & ~WS_EX_STATICEDGE)
            self.send_message(PBM_SETBKCOLOR, 0, PROGRESS_DARK_BG_COLOR)
        else:
            uxtheme.SetWindowTheme(self.hwnd, 'Explorer', None)
            self.send_message(CCM_SETBKCOLOR, 0, CLR_DEFAULT)

        user32.SetWindowPos(self.hwnd, 0, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_FRAMECHANGED)


if __name__ == '__main__':
    from winapp.mainwin_themed import *
    main = MainWin(width=240, height=240, window_title='ProgressBar')
    progress = ProgressBar(
        main,
        left=20, top=20, width=180, height=20,
    )
    progress.send_message(PBM_SETPOS, 70, 0)
    main.apply_theme(True)
    main.show()
    main.run()

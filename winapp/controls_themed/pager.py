from winapp.controls.pager import *
from winapp.themes import *


########################################
# Wrapper Class
########################################
class Pager(Pager):

    ########################################
    #
    ########################################
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.bgcolor = self.send_message(PGM_GETBKCOLOR, 0, 0)

    ########################################
    #
    ########################################
    def apply_theme(self, is_dark):
        super().apply_theme(is_dark)
        uxtheme.SetWindowTheme(self.hwnd, 'DarkMode_Explorer' if is_dark else 'Explorer', None)
        self.send_message(PGM_SETBKCOLOR, 0, PAGER_DARK_BG_COLOR if is_dark else self.bgcolor)

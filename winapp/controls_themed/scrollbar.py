from winapp.controls.scrollbar import *
from winapp.themes import *


########################################
# Wrapper Class
########################################
class Scrollbar(Scrollbar):

    ########################################
    #
    ########################################
    def apply_theme(self, is_dark):
        uxtheme.SetWindowTheme(self.hwnd, 'DarkMode_Explorer' if is_dark else 'Explorer', None)

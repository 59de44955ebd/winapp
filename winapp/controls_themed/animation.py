# https://learn.microsoft.com/en-us/windows/win32/controls/animation-control-reference
from winapp.controls.animation import *
from winapp.themes import *


########################################
# Wrapper Class
########################################
class Animation(Animation):

    ########################################
    #
    ########################################
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.h_brush_parent = user32.GetClassLongPtrW(self.parent_window.hwnd, GCL_HBRBACKGROUND)
        self.parent_window.register_message_callback(WM_CTLCOLORSTATIC, self._on_WM_CTLCOLORSTATIC)

    ########################################
    #
    ########################################
    def destroy_window(self):
        self.parent_window.unregister_message_callback(WM_CTLCOLORSTATIC, self._on_WM_CTLCOLORSTATIC)
        super().destroy_window()

    ########################################
    #
    ########################################
    def apply_theme(self, is_dark):
        super().apply_theme(is_dark)
        self.h_brush_parent = user32.GetClassLongPtrW(self.parent_window.hwnd, GCL_HBRBACKGROUND)

    ########################################
    #
    ########################################
    def _on_WM_CTLCOLORSTATIC(self, hwnd, wparam, lparam):
        if lparam == self.hwnd:
            return self.h_brush_parent

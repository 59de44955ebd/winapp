import os
import sys

from winapp.mainwin_themed import *
from winapp.controls_themed.statusbar import *

from resources_h import *

if getattr(sys, 'frozen', False):
    HMOD_RESOURCES = kernel32.GetModuleHandleW(None)
else:
    HMOD_RESOURCES = kernel32.LoadLibraryW(os.path.join(os.path.dirname(__file__), 'resources.dll'))


class Main(MainWin):

    def __init__(self):

        # Map menu item/accelerator ids to python commands
        self.COMMAND_MESSAGE_MAP = {
            IDM_EXIT:   self.quit,
            IDM_ABOUT:  self.about
        }

        super().__init__(
            window_text = VER_PRODUCTNAME,
            h_accel = user32.LoadAcceleratorsW(HMOD_RESOURCES, MAKEINTRESOURCEW(1)),
            h_icon = user32.LoadIconW(HMOD_RESOURCES, LPCWSTR(1)),
            h_menu = user32.LoadMenuW(HMOD_RESOURCES, LPCWSTR(1)),
        )

        self.statusbar = StatusBar(self, window_text = 'Hello World!')

        # Update status bar width if window is resized
        def on_WM_SIZE(hwnd, wparam, lparam):
            self.statusbar.update_size()

        self.register_message_callback(WM_SIZE, on_WM_SIZE)

        # Handle menu and accelerator commands
        def on_WM_COMMAND(hwnd, wparam, lparam):
            if lparam == 0:
                command_id = LOWORD(wparam)
                if command_id in self.COMMAND_MESSAGE_MAP:
                    self.COMMAND_MESSAGE_MAP[command_id]()

        self.register_message_callback(WM_COMMAND, on_WM_COMMAND)

        # Use dark mode if the user has a dark theme selected
        if reg_should_use_dark_mode():
            self.apply_theme(True)

        # Switch between light/dark mode at runtime if the user
        # changes the active theme in the system settings.
        def on_WM_SETTINGCHANGE(hwnd, wparam, lparam):
            if lparam and cast(lparam, LPCWSTR).value == 'ImmersiveColorSet':
                self.apply_theme(reg_should_use_dark_mode())

        self.register_message_callback(WM_SETTINGCHANGE, on_WM_SETTINGCHANGE)

    def about(self):
        show_message_box_themed(
            self.hwnd,
            f'{VER_PRODUCTNAME} v{VER_MAJORVERSION}.{VER_MINORVERSION}\n\nA simple WinApp demo application.',
            'About',
            is_dark = self.is_dark
        )


if __name__ == '__main__':
    main = Main()
    main.show()
    main.run()

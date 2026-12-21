import os
import platform
import sys

from winapp.maindlg_themed import *
from resources_h import *

if getattr(sys, 'frozen', False):
    HMOD_RESOURCES = kernel32.GetModuleHandleW(None)
else:
    HMOD_RESOURCES = kernel32.LoadLibraryW(os.path.join(os.path.dirname(__file__), 'resources.dll'))


class Main(MainDlg):

    def __init__(self):

        # Map menu item/accelerator ids to python commands
        self.COMMAND_MESSAGE_MAP = {
            IDM_EXIT:   self.quit,
            IDM_DARK:   self.toggle_dark,
            IDM_ABOUT:  self.about,
        }

        super().__init__(
            HMOD_RESOURCES,
            h_accel = user32.LoadAcceleratorsW(HMOD_RESOURCES, MAKEINTRESOURCEW(1)),
            h_icon = user32.LoadIconW(HMOD_RESOURCES, LPCWSTR(1)),
            h_menu = user32.LoadMenuW(HMOD_RESOURCES, LPCWSTR(1)),
        )

        def on_WM_INITDIALOG(hwnd, wparam, lparam):
            center_window(self.hwnd)
            # Initialize controls here

        self.register_message_callback(WM_INITDIALOG, on_WM_INITDIALOG)

        def on_WM_COMMAND(hwnd, wparam, lparam):
            if lparam == 0:
                # Handle menu and accelerator commands
                command_id = LOWORD(wparam)
                if command_id in self.COMMAND_MESSAGE_MAP:
                    self.COMMAND_MESSAGE_MAP[command_id]()
            else:
                code, control_id = HIWORD(wparam), LOWORD(wparam)
                # Handle control commands here

        self.register_message_callback(WM_COMMAND, on_WM_COMMAND)

        # Handle control notifications
        def on_WM_NOTIFY(hwnd, wparam, lparam):
            mh = cast(lparam, POINTER(NMHDR)).contents
            # if mh.idFrom == ...:
            #    if mh.code == ...:

        self.register_message_callback(WM_NOTIFY, on_WM_NOTIFY)

        # Use dark mode if the user has a dark theme selected
        if reg_should_use_dark_mode():
            self.toggle_dark()

        # Switch between light/dark mode at runtime if the user
        # changes the active theme in the system settings.
        def on_WM_SETTINGCHANGE(hwnd, wparam, lparam):
            if lparam and cast(lparam, LPCWSTR).value == 'ImmersiveColorSet':
                if reg_should_use_dark_mode() != self.is_dark:
                    self.toggle_dark()

        self.register_message_callback(WM_SETTINGCHANGE, on_WM_SETTINGCHANGE)

    def toggle_dark(self):
        is_dark = not self.is_dark
        user32.CheckMenuItem(self.h_menu, IDM_DARK, MF_BYCOMMAND | (MF_CHECKED if is_dark else MF_UNCHECKED))
        self.apply_theme(is_dark)

    def about(self):
        from winapp import __version__
        show_message_box_themed(
            self.hwnd,
            (
                f'{VER_PRODUCTNAME} v{VER_MAJORVERSION}.{VER_MINORVERSION}\n\n'
                'A simple WinApp demo application.\n\n'
                f'WinApp version: {__version__}\n'
                f'Python version: {sys.version.split()[0]}\n'
                f'Windows version: {platform.platform()}'
            ),
            'About',
            is_dark = self.is_dark
        )


if __name__ == '__main__':
    main = Main()
    main.run()

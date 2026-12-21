import os
import platform
import sys

from winapp.maindlg_themed import *
from resources_h import *

if getattr(sys, 'frozen', False):
    HMOD_RESOURCES = kernel32.GetModuleHandleW(None)
else:
    HMOD_RESOURCES = kernel32.LoadLibraryW(os.path.join(os.path.dirname(__file__), 'resources.dll'))

# For testing some stuff
H_IMAGELIST_SYSTEM = shell32.SHGetFileInfoW('', 0, byref(SHFILEINFOW()), sizeof(SHFILEINFOW), SHGFI_SYSICONINDEX | SHGFI_ICON)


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

        # Initialize controls here
        def on_WM_INITDIALOG(hwnd, wparam, lparam):
            center_window(self.hwnd)

            # Toolbar
            user32.SendDlgItemMessageW(hwnd, IDC_TBR1, TB_SETINDENT, 7, 0)
            user32.SendDlgItemMessageW(hwnd, IDC_TBR1, TB_LOADIMAGES, IDB_VIEW_SMALL_COLOR, HINST_COMMCTRL)
            user32.SendDlgItemMessageW(hwnd, IDC_TBR1, TB_SETMAXTEXTROWS, 0, 0)
            buttons = {
                VIEW_LARGEICONS: 'Large icons view',
                VIEW_SMALLICONS: 'Small icon view',
                VIEW_LIST: 'List view',
                VIEW_DETAILS: 'Details view',
            }
            num_buttons = len(buttons.keys())
            tb_buttons = (TBBUTTON * num_buttons)()
            for i, label in buttons.items():
                tb_buttons[i] = TBBUTTON(i, i, label)
            user32.SendDlgItemMessageW(hwnd, IDC_TBR1, TB_ADDBUTTONS, num_buttons, tb_buttons)

            # ListView
            user32.SendDlgItemMessageW(hwnd, IDC_LSV1, LVM_SETIMAGELIST, LVSIL_NORMAL, H_IMAGELIST_SYSTEM)
            lvi = LVITEMW()
            lvi.mask = LVIF_IMAGE | LVIF_TEXT
            for i in range(10):
                lvi.iItem = i
                lvi.pszText = f'Item {i +1}'
                lvi.iImage = i
                user32.SendDlgItemMessageW(hwnd, IDC_LSV1, LVM_INSERTITEMW, 0, byref(lvi))

            # TreeView
            tvis = TVINSERTSTRUCTW()
            tvis.item.mask = TVIF_TEXT | TVIF_STATE
            tvis.item.stateMask = TVIS_EXPANDED
            tvis.item.state = TVIS_EXPANDED

            tvis.hParent = TVI_ROOT
            tvis.item.pszText = 'C:'
            h_root = user32.SendDlgItemMessageW(hwnd, IDC_TRV1, TVM_INSERTITEMW, 0, byref(tvis))

            tvis.hParent = h_root
            tvis.item.pszText = 'Folder'
            h_folder = user32.SendDlgItemMessageW(hwnd, IDC_TRV1, TVM_INSERTITEMW, 0, byref(tvis))

            tvis.hParent = h_folder
            for i in range(10):
                tvis.item.pszText = f'Item {i + 1}'
                user32.SendDlgItemMessageW(hwnd, IDC_TRV1, TVM_INSERTITEMW, 0, byref(tvis))

            # ComboBox
            for i in range(10):
                user32.SendDlgItemMessageW(hwnd, IDC_CBO1, CB_ADDSTRING, 0, f'Item {i +1}')
            user32.SendDlgItemMessageW(hwnd, IDC_CBO1, CB_SETCURSEL, 0, 0)

            for i in range(10):
                user32.SendDlgItemMessageW(hwnd, IDC_CBO2, CB_ADDSTRING, 0, f'Item {i +1}')
            user32.SendDlgItemMessageW(hwnd, IDC_CBO2, CB_SETCURSEL, 0, 0)

            # ComboBoxEx
            user32.SendDlgItemMessageW(hwnd, IDC_CBE1, CBEM_SETIMAGELIST, 0, H_IMAGELIST_SYSTEM)
            cbei = COMBOBOXEXITEMW()
            cbei.mask = CBEIF_TEXT | CBEIF_IMAGE | CBEIF_SELECTEDIMAGE
            cbei.iItem          = -1
            for i in range(10):
                cbei.pszText = f'Item {i +1}'
                cbei.iImage         = i
                cbei.iSelectedImage = i
                user32.SendDlgItemMessageW(hwnd, IDC_CBE1, CBEM_INSERTITEMW, 0, byref(cbei))
            user32.SendDlgItemMessageW(hwnd, IDC_CBE1, CB_SETCURSEL, 0, 0)

            # ListBox
            for i in range(10):
                user32.SendDlgItemMessageW(hwnd, IDC_LST1, LB_ADDSTRING, 0, f'Item {i +1}')

            # ProgressBar
            user32.SendDlgItemMessageW(hwnd, IDC_PGB1, PBM_SETPOS, 70, 0)

        self.register_message_callback(WM_INITDIALOG, on_WM_INITDIALOG)

        # Handle menu, accelerator and control commands
        def on_WM_COMMAND(hwnd, wparam, lparam):
            if lparam == 0:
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
            if mh.idFrom == IDC_LNK1:
                if mh.code == NM_CLICK:
                    link = cast(lparam, POINTER(NMLINK)).contents
                    os.startfile(link.item.szUrl)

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

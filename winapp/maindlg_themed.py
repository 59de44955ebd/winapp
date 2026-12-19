from winapp.maindlg import *
from winapp.themes import *

from winapp.controls_themed.animation import *
from winapp.controls_themed.button import *
from winapp.controls_themed.combobox import *
from winapp.controls_themed.comboboxex import *
from winapp.controls_themed.datetimepicker import *
from winapp.controls_themed.edit import *
from winapp.controls_themed.header import *
from winapp.controls_themed.hotkey import *
from winapp.controls_themed.ipaddress import *
from winapp.controls_themed.listbox import *
from winapp.controls_themed.listview import *
from winapp.controls_themed.monthcalendar import *
from winapp.controls_themed.pager import *
from winapp.controls_themed.progressbar import *
from winapp.controls_themed.rebar import *
from winapp.controls_themed.richedit import *
from winapp.controls_themed.scrollbar import *
from winapp.controls_themed.static import *
from winapp.controls_themed.statusbar import *
from winapp.controls_themed.syslink import *
from winapp.controls_themed.tabcontrol import *
from winapp.controls_themed.toolbar import *
from winapp.controls_themed.tooltips import *
from winapp.controls_themed.trackbar import *
from winapp.controls_themed.treeview import *
from winapp.controls_themed.updown import *

CONTROLS_CLASSES = [
    'Animation',
    'Button',
    'ComboBox',
    'ComboBoxEx',
    'DateTimePicker',
    'Edit',
    'Header',
    'HotKey',
    'IpAddress',
    'ListBox',
    'ListView',
    'MonthCalendar',
    'Pager',
    'ProgressBar',
    'Rebar',
    'RichEdit',
    'Scrollbar',
    'Static',
    'StatusBar',
    'SysLink',
    'TabControl',
    'Toolbar',
    'Tooltips',
    'Trackbar',
    'TreeView',
    'UpDown',
]

CLASS_DICT = {}
for c in CONTROLS_CLASSES:
    CLASS_DICT[eval('WC_' + c.upper())] = eval(c)


########################################
# Wrapper Class
########################################
class MainDlg(MainDlg):

    ########################################
    #
    ########################################
    def __init__(self, *args, **kwargs):
        self.init_dark = False
        self.controls = {}

        super().__init__(*args, **kwargs)

        ########################################
        #
        ########################################
        def _on_WM_CTLCOLORDLG(hwnd, wparam, lparam):
            return DARK_BG_BRUSH if self.is_dark else COLOR_3DFACE + 1

        self.register_message_callback(WM_CTLCOLORDLG, _on_WM_CTLCOLORDLG)

    ########################################
    #
    ########################################
    def init_window(self, hwnd, wparam, lparam):
        super().init_window(hwnd, wparam, lparam)

        user32.SetClassLongPtrW(self.hwnd, GCL_HBRBACKGROUND, COLOR_3DFACE + 1)

        ########################################
        #
        ########################################
        def _enum_child_func(hwnd_child, lparam):
            buf = create_unicode_buffer(32)
            user32.GetClassNameW(hwnd_child, buf, 32)
            window_class = buf.value
            if user32.GetParent(hwnd_child) == self.hwnd and window_class in CLASS_DICT:
                win = CLASS_DICT[window_class](self, wrap_hwnd=hwnd_child)
                control_id = user32.GetDlgCtrlID(hwnd_child)
                if control_id:
                    self.controls[control_id] = win
            return TRUE

        user32.EnumChildWindows(hwnd, WNDENUMPROC(_enum_child_func), 0)

        if self.init_dark:
            self.apply_theme(True)

    ########################################
    #
    ########################################
    def _on_WM_NCPAINT(self, hwnd, wparam, lparam):
        user32.DefWindowProcW(hwnd, WM_NCPAINT, wparam, lparam)
        UAHDrawMenuNCBottomLine(hwnd, wparam, lparam)
        return TRUE

    ########################################
    #
    ########################################
    def _on_WM_NCACTIVATE(self, hwnd, wparam, lparam):
        user32.SendMessageW(hwnd, WM_SETREDRAW, FALSE, 0)
        user32.PostMessageW(hwnd, WM_APP, 0, 0)
        return FALSE

    ########################################
    #
    ########################################
    def _on_WM_APP(self, hwnd, wparam, lparam):
        user32.SendMessageW(hwnd, WM_SETREDRAW, TRUE, 0)
        return TRUE

    ########################################
    #
    ########################################
    def apply_theme(self, is_dark):
        if self.hwnd:
            # Update colors of window titlebar
            dwm_use_dark_mode(self.hwnd, is_dark)

            # Update colors of menubar
            if self.h_menu:
                if is_dark:
                    self.register_message_callback(WM_UAHDRAWMENU, on_WM_UAHDRAWMENU)
                    self.register_message_callback(WM_UAHDRAWMENUITEM, on_WM_UAHDRAWMENUITEM)

                    self.register_message_callback(WM_NCPAINT, self._on_WM_NCPAINT)
                    self.register_message_callback(WM_NCACTIVATE, self._on_WM_NCACTIVATE)
                    self.register_message_callback(WM_APP, self._on_WM_APP)
                else:
                    self.unregister_message_callback(WM_UAHDRAWMENU, on_WM_UAHDRAWMENU)
                    self.unregister_message_callback(WM_UAHDRAWMENUITEM, on_WM_UAHDRAWMENUITEM)

                    self.unregister_message_callback(WM_NCPAINT, self._on_WM_NCPAINT)
                    self.unregister_message_callback(WM_NCACTIVATE, self._on_WM_NCACTIVATE)
                    self.unregister_message_callback(WM_APP, self._on_WM_APP)

            # Update window's bgcolor
            user32.SetClassLongPtrW(self.hwnd, GCL_HBRBACKGROUND, DARK_BG_BRUSH if is_dark else COLOR_3DFACE + 1)

            # Update children
            Window.apply_theme(self, is_dark)

            self.redraw_window()

            # Update colors of menus
            uxtheme.SetPreferredAppMode(PreferredAppMode.ForceDark if is_dark else PreferredAppMode.ForceLight)
            uxtheme.FlushMenuThemes()
        else:
            self.init_dark = is_dark

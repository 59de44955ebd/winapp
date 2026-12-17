from ctypes import *
from ctypes.wintypes import *

from .common_structs import *
from .common_types import LONG_PTR
from .const import *
from .dlls import *
from .menu_structs import *

########################################
# General colors
########################################
DARK_BG_COLOR = 0x202020  # 0x101010
DARK_CONTROL_BG_COLOR = 0x383838  # 0x333333
DARK_TEXT_COLOR = 0xffffff  # 0xe0e0e0
DARK_SEPARATOR_COLOR = 0x424242
DARK_BORDER_COLOR = 0x646464
DARK_MENU_HOT_BG_COLOR = 0x3e3e3e
DARK_DIALOG_BG_COLOR = 0x2a2a2a

DARK_BG_BRUSH = gdi32.CreateSolidBrush(DARK_BG_COLOR)
DARK_CONTROL_BG_BRUSH = gdi32.CreateSolidBrush(DARK_CONTROL_BG_COLOR)

HIGHLIGHT_COLOR = user32.GetSysColor(COLOR_HIGHLIGHT)
HIGHLIGHT_BRUSH = gdi32.CreateSolidBrush(HIGHLIGHT_COLOR)

########################################
# Control colors
########################################
# ComboBox
COMBOBOX_DARK_BG_COLOR = DARK_CONTROL_BG_COLOR
COMBOBOX_DARK_TEXT_COLOR = DARK_TEXT_COLOR

# ComboBoxEx
COMBOBOXEX_DARK_BORDER_COLOR = 0x808080
COMBOBOXEX_DARK_BORDER_HIGHLIGHT_COLOR = 0xd47800

# DateTimePicker
DATETIMEPICKER_DARK_BORDER_COLOR = DARK_BORDER_COLOR
DATETIMEPICKER_DARK_CONTROL_BG_COLOR = DARK_CONTROL_BG_COLOR
DATETIMEPICKER_DARK_TEXT_COLOR = DARK_TEXT_COLOR

# Edit
EDIT_DARK_BG_COLOR = DARK_CONTROL_BG_COLOR
EDIT_DARK_TEXT_COLOR = DARK_TEXT_COLOR

# Header
HEADER_DARK_TEXT_COLOR = DARK_TEXT_COLOR

# HotKey
HOTKEY_DARK_BG_COLOR = DARK_CONTROL_BG_COLOR
HOTKEY_DARK_BORDER_COLOR = DARK_BORDER_COLOR
HOTKEY_DARK_TEXT_COLOR = DARK_TEXT_COLOR

# IpAddress
IPADDRESS_DARK_TEXT_COLOR = DARK_TEXT_COLOR
IPADDRESS_DARK_CONTROL_BG_COLOR = DARK_CONTROL_BG_COLOR
IPADDRESS_DARK_BORDER_COLOR = DARK_BORDER_COLOR

# ListBox
LISTBOX_DARK_BG_COLOR = DARK_BG_COLOR #0x161616
LISTBOX_DARK_BORDER_COLOR = DARK_BORDER_COLOR
LISTBOX_DARK_TEXT_COLOR = DARK_TEXT_COLOR

# ListView
LISTVIEW_DARK_BG_COLOR = DARK_BG_COLOR
LISTVIEW_DARK_TEXT_BG_COLOR = DARK_BG_COLOR
LISTVIEW_DARK_TEXT_COLOR = DARK_TEXT_COLOR

# MonthCalendar
MONTHCALENDAR_DARK_BG_COLOR = DARK_CONTROL_BG_COLOR
MONTHCALENDAR_DARK_TITLE_BG_COLOR = 0x808080
MONTHCALENDAR_DARK_TEXT_COLOR = DARK_TEXT_COLOR
MONTHCALENDAR_DARK_BORDER_COLOR = DARK_BORDER_COLOR

# Pager
PAGER_DARK_BG_COLOR = 0x606060

# Progress
PROGRESS_DARK_BG_COLOR = DARK_CONTROL_BG_COLOR

# Rebar
REBAR_DARK_GRIP_COLOR = 0x808080
REBAR_DARK_BG_COLOR = 0x282828  # TOOLBAR_DARK_BG_COLOR
REBAR_DARK_TEXT_COLOR = DARK_TEXT_COLOR
REBAR_DARK_BORDER_COLOR = 0x565656  #0x424242

# RichEdit
RICHEDIT_DARK_BG_COLOR = DARK_CONTROL_BG_COLOR
RICHEDIT_DARK_TEXT_COLOR = DARK_TEXT_COLOR

# Static
STATIC_DARK_TEXT_COLOR = DARK_TEXT_COLOR

# StatusBar
STATUSBAR_DARK_BG_COLOR = DARK_BG_COLOR
STATUSBAR_DARK_SEPARATOR_COLOR = DARK_SEPARATOR_COLOR
STATUSBAR_DARK_TEXT_COLOR = DARK_TEXT_COLOR

# SysLink
SYSLINK_DARK_TEXT_COLOR = DARK_TEXT_COLOR
SYSLINK_DARK_HOTLIGHT_COLOR = 0xffc24c
SYSLINK_DARK_BG_COLOR = DARK_BG_COLOR

# TabControl
TABCONTROL_DARK_BG_COLOR = DARK_BG_COLOR #0x101010
TABCONTROL_DARK_TAB_BG_COLOR = DARK_BG_COLOR
TABCONTROL_DARK_TAB_BORDER_COLOR = 0x484848
TABCONTROL_DARK_TAB_ROLLOVER_BG_COLOR = 0x303030
TABCONTROL_DARK_TAB_SELECTED_BG_COLOR = 0x3b3b3b
TABCONTROL_DARK_TEXT_COLOR = DARK_TEXT_COLOR

# ToolBar
TOOLBAR_DARK_BG_COLOR = 0x282828 #0x383838 #DARK_BG_COLOR
TOOLBAR_DARK_BORDER_COLOR = DARK_SEPARATOR_COLOR
TOOLBAR_DARK_BUTTON_CHECKED_BG_COLOR = 0x545454 #0x383838
TOOLBAR_DARK_BUTTON_CHECKED_BORDER_COLOR = 0x9b9b9b #0x646464
TOOLBAR_DARK_BUTTON_ROLLOVER_BG_COLOR = 0x454545
TOOLBAR_DARK_BUTTON_ROLLOVER_BORDER_COLOR = 0x9b9b9b

# TrackBar
TRACKBAR_DARK_BG_COLOR = DARK_BG_COLOR

# TreeView
TREEVIEW_DARK_BG_COLOR = DARK_BG_COLOR #0x161616 #DARK_CONTROL_BG_COLOR
TREEVIEW_DARK_TEXT_COLOR = DARK_TEXT_COLOR
TREEVIEW_DARK_SELECTION_BG_COLOR = 0x4D361A
TREEVIEW_DARK_SELECTION_BORDER_COLOR = 0xD47800

# UpDown
UPDOWN_DARK_BORDER_COLOR = 0xb3adab

########################################
# UxTheme
########################################
uxtheme = windll.uxtheme
# using fnAllowDarkModeForWindow = bool (WINAPI*)(HWND hWnd, bool allow); // ordinal 133
uxtheme.AllowDarkModeForWindow = uxtheme[133]
uxtheme.AllowDarkModeForWindow.argtypes = (HWND, BOOL)
uxtheme.AllowDarkModeForWindow.restype = BOOL
# https://learn.microsoft.com/en-us/windows/win32/api/uxtheme/nf-uxtheme-drawthemebackground
# HTHEME, HDC
uxtheme.DrawThemeBackground.argtypes = (HANDLE, HDC, INT, INT, LPRECT, LPRECT)
uxtheme.FlushMenuThemes = uxtheme[136]
# https://learn.microsoft.com/en-us/windows/win32/api/uxtheme/nf-uxtheme-getthemepartsize
# HTHEME, THEMESIZE
uxtheme.GetThemePartSize.argtypes = (HANDLE, HDC, INT, INT, LPRECT, UINT, LPSIZE)
uxtheme.OpenThemeData.argtypes = (HWND, LPCWSTR)
uxtheme.OpenThemeData.restype = HANDLE
# SetPreferredAppMode = PreferredAppMode(WINAPI*)(PreferredAppMode appMode);
uxtheme.SetPreferredAppMode = uxtheme[135]
uxtheme.SetWindowTheme.argtypes = (HANDLE, LPCWSTR, LPCWSTR)
uxtheme.ShouldAppsUseDarkMode = uxtheme[136]
uxtheme.ShouldSystemUseDarkMode = uxtheme[138]

DWMWA_USE_IMMERSIVE_DARK_MODE = 20

# Window messages related to menu bar drawing
WM_UAHDESTROYWINDOW    = 0x0090	# handled by DefWindowProc
WM_UAHDRAWMENU         = 0x0091	# lParam is UAHMENU
WM_UAHDRAWMENUITEM     = 0x0092	# lParam is UAHDRAWMENUITEM
WM_UAHINITMENU         = 0x0093	# handled by DefWindowProc
WM_UAHMEASUREMENUITEM  = 0x0094	# lParam is UAHMEASUREMENUITEM
WM_UAHNCPAINTMENUPOPUP = 0x0095	# handled by DefWindowProc

class PreferredAppMode():
    Default = 0
    AllowDark = 1
    ForceDark = 2
    ForceLight = 3
    Max = 4

def dwm_use_dark_mode(hwnd, flag):
    value = c_int(1 if flag else 0)
    windll.dwmapi.DwmSetWindowAttribute(hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE, byref(value), sizeof(value))

UAHDarkModeWndProc = WINFUNCTYPE(BOOL, HWND, UINT, WPARAM, LPARAM, POINTER(LONG_PTR))

class _METRICS(Structure):
    _fields_ = [
        ("cx", DWORD),
        ("cy", DWORD),
    ]

# Describes the sizes of the menu bar or menu item
class UAHMENUITEMMETRICS(Structure):
    _fields_ = [
        ("rgsizeBar", _METRICS * 2),
        ("rgsizePopup", _METRICS * 4),
    ]

# Not really used in our case but part of the other structures
class UAHMENUPOPUPMETRICS(Structure):
    _fields_ = [
        ("rgcx", DWORD * 4),
        ("fUpdateMaxWidths", DWORD),
    ]

# hmenu is the main window menu; hdc is the context to draw in
class UAHMENU(Structure):
    _fields_ = [
        ("hmenu", HMENU),
        ("hdc", HDC),
        ("dwFlags", DWORD),
    ]

# Menu items are always referred to by iPosition here
class UAHMENUITEM(Structure):
    _fields_ = [
        ("iPosition", INT),
        ("umim", UAHMENUITEMMETRICS),
        ("umpm", UAHMENUPOPUPMETRICS),
    ]

# The DRAWITEMSTRUCT contains the states of the menu items, as well as
# the position index of the item in the menu, which is duplicated in
# the UAHMENUITEM's iPosition as well
class UAHDRAWMENUITEM(Structure):
    _fields_ = [
        ("dis", DRAWITEMSTRUCT),
        ("um", UAHMENU),
        ("umi", UAHMENUITEM),
    ]

# The MEASUREITEMSTRUCT is intended to be filled with the size of the item
# height appears to be ignored, but width can be modified
class UAHMEASUREMENUITEM(Structure):
    _fields_ = [
        ("mis", MEASUREITEMSTRUCT),
        ("um", UAHMENU),
        ("umi", UAHMENUITEM),
    ]

########################################
#
########################################
def reg_should_use_dark_mode(use_system = False):
    use_dark_mode = False
    hkey = HKEY()
    if advapi32.RegOpenKeyW(HKEY_CURRENT_USER, 'Software\\Microsoft\\Windows\\CurrentVersion\\Themes\\Personalize' , byref(hkey)) == ERROR_SUCCESS:
        data = (BYTE * sizeof(DWORD))()
        cbData = DWORD(sizeof(data))
        if advapi32.RegQueryValueExW(hkey, 'SystemUsesLightTheme' if use_system else 'AppsUseLightTheme', None, None, byref(data), byref(cbData)) == ERROR_SUCCESS:
            use_dark_mode = cast(data, POINTER(DWORD)).contents.value == 0
        advapi32.RegCloseKey(hkey)
    return use_dark_mode

########################################
#
########################################
def _on_WM_UAHDRAWMENU(hwnd, wparam, lparam):
    udm = cast(lparam, POINTER(UAHMENU)).contents
    mbi = MENUBARINFO()
    user32.GetMenuBarInfo(hwnd, OBJID_MENU, 0, byref(mbi))
    rc_win = RECT()
    user32.GetWindowRect(hwnd, byref(rc_win))
    user32.OffsetRect(byref(mbi.rcBar), -rc_win.left, -rc_win.top)
    gdi32.SetDCBrushColor(udm.hdc, DARK_BG_COLOR)
    user32.FillRect(udm.hdc, byref(mbi.rcBar), gdi32.GetStockObject(DC_BRUSH))
    return TRUE

########################################
#
########################################
def _on_WM_UAHDRAWMENUITEM(hwnd, wparam, lparam):
    udmi = cast(lparam, POINTER(UAHDRAWMENUITEM)).contents
    mii = MENUITEMINFOW()
    mii.fMask = MIIM_STRING
    buf = create_unicode_buffer(MAX_PATH)
    mii.dwTypeData = cast(buf, LPWSTR)
    mii.cch = MAX_PATH
    user32.GetMenuItemInfoW(udmi.um.hmenu, udmi.umi.iPosition, TRUE, byref(mii))
    if udmi.dis.itemState & ODS_HOTLIGHT or udmi.dis.itemState & ODS_SELECTED:
        gdi32.SetDCBrushColor(udmi.um.hdc, DARK_MENU_HOT_BG_COLOR)
    else:
        gdi32.SetDCBrushColor(udmi.um.hdc, DARK_BG_COLOR)
    user32.FillRect(udmi.um.hdc, byref(udmi.dis.rcItem), gdi32.GetStockObject(DC_BRUSH))
    gdi32.SetBkMode(udmi.um.hdc, TRANSPARENT)
    gdi32.SetTextColor(udmi.um.hdc, DARK_TEXT_COLOR)
    user32.DrawTextW(
        udmi.um.hdc,
        mii.dwTypeData,
        len(mii.dwTypeData),
        byref(udmi.dis.rcItem),
        DT_CENTER | DT_SINGLELINE | DT_VCENTER
    )
    return TRUE

########################################
#
########################################
def UAHDrawMenuNCBottomLine(hwnd, wparam, lparam):
    rc_client = RECT()
    user32.GetClientRect(hwnd, byref(rc_client))
    user32.MapWindowPoints(hwnd, None, byref(rc_client), 2)
    rc_win = RECT()
    user32.GetWindowRect(hwnd, byref(rc_win))
    user32.OffsetRect(byref(rc_client), -rc_win.left, -rc_win.top)
    # the rcBar is offset by the window rect
    rc_annoying_line = rc_client
    rc_annoying_line.bottom = rc_annoying_line.top
    rc_annoying_line.top -= 1
    hdc = user32.GetWindowDC(hwnd)

    # No line at all
    #user32.FillRect(hdc, byref(rc_annoying_line), DARK_BG_BRUSH)

    # Dark line
    gdi32.SetDCBrushColor(hdc, DARK_SEPARATOR_COLOR)
    user32.FillRect(hdc, byref(rc_annoying_line), gdi32.GetStockObject(DC_BRUSH))

    user32.ReleaseDC(hwnd, hdc)

########################################
#
########################################
def _on_WM_NCPAINT(hwnd, wparam, lparam):
    user32.DefWindowProcW(hwnd, WM_NCPAINT, wparam, lparam)
    UAHDrawMenuNCBottomLine(hwnd, wparam, lparam)
    return TRUE

########################################
#
########################################
def _on_WM_NCACTIVATE(hwnd, wparam, lparam):
    user32.DefWindowProcW(hwnd, WM_NCACTIVATE, wparam, lparam)
    UAHDrawMenuNCBottomLine(hwnd, wparam, lparam)
    return TRUE

########################################
# Update colors of menubar
########################################
def theme_menubar(window, is_dark):
    if is_dark:
        window.register_message_callback(WM_UAHDRAWMENU, _on_WM_UAHDRAWMENU)
        window.register_message_callback(WM_UAHDRAWMENUITEM, _on_WM_UAHDRAWMENUITEM)
        window.register_message_callback(WM_NCPAINT, _on_WM_NCPAINT)
        window.register_message_callback(WM_NCACTIVATE, _on_WM_NCACTIVATE)
    else:
        window.unregister_message_callback(WM_UAHDRAWMENU, _on_WM_UAHDRAWMENU)
        window.unregister_message_callback(WM_UAHDRAWMENUITEM, _on_WM_UAHDRAWMENUITEM)
        window.unregister_message_callback(WM_NCPAINT, _on_WM_NCPAINT)
        window.unregister_message_callback(WM_NCACTIVATE, _on_WM_NCACTIVATE)

DIALOG_FOOTER_HEIGHT = 42

########################################
# Classic MessageBox, but themed
########################################
def show_message_box_themed(parent_hwnd = None, text = '', window_title = '', utype = MB_ICONINFORMATION | MB_OK, is_dark = False):
    if is_dark:

        ########################################
        #
        ########################################
        def _msg_box_subclass_proc_callback(hwnd, msg, wparam, lparam, uidsubclass, dwrefdata):
            if msg == WM_ERASEBKGND:
                rc = RECT()
                user32.GetClientRect(hwnd, byref(rc))
                # Fill bottom part (footer)
                b = rc.bottom
                rc.bottom -= DIALOG_FOOTER_HEIGHT
                user32.FillRect(wparam, byref(rc), DARK_CONTROL_BG_BRUSH)
                # Fill rest of dialog part
                rc.top = rc.bottom
                rc.bottom = b
                user32.FillRect(wparam, byref(rc), DARK_BG_BRUSH)
                return TRUE

            elif msg == WM_CTLCOLORSTATIC:
                gdi32.SetTextColor(wparam, DARK_TEXT_COLOR)
                gdi32.SetBkColor(wparam, DARK_CONTROL_BG_COLOR)
                return DARK_CONTROL_BG_BRUSH

            elif msg == WM_CTLCOLORBTN:
                return DARK_BG_BRUSH

            elif msg == WM_PAINT:
                ps = PAINTSTRUCT()
                hdc = user32.BeginPaint(hwnd, byref(ps))
                user32.EndPaint(hwnd, byref(ps))
                return 0

            return comctl32.DefSubclassProc(hwnd, msg, wparam, lparam)

        dark_msg_box_subclass_proc = SUBCLASSPROC(_msg_box_subclass_proc_callback)

        classname_buf = create_unicode_buffer(7)

        class ctx:
            hook = None

        ########################################
        #
        ########################################
        def _hook_proc(nCode, wParam, lParam):
            if nCode < 0:
                return user32.CallNextHookEx(ctx.hook, nCode, wParam, lParam)

            msg = cast(lParam, POINTER(CWPRETSTRUCT)).contents
            user32.GetClassNameW(msg.hwnd, classname_buf, 7)
            if classname_buf.value == '#32770':
                if msg.message == WM_INITDIALOG:
                    dwm_use_dark_mode(msg.hwnd, True)
                    comctl32.SetWindowSubclass(msg.hwnd, dark_msg_box_subclass_proc, 0, 0)

                    hwnd = user32.FindWindowExW(msg.hwnd, None, WC_BUTTON, None)
                    while hwnd:
                        uxtheme.SetWindowTheme(hwnd, 'DarkMode_Explorer', None)
                        hwnd = user32.FindWindowExW(msg.hwnd, hwnd, WC_BUTTON, None)

            return user32.CallNextHookEx(ctx.hook, nCode, wParam, lParam)

        hook_proc = HOOKPROC(_hook_proc)
        ctx.hook = user32.SetWindowsHookExW(WH_CALLWNDPROCRET, hook_proc, 0, kernel32.GetCurrentThreadId())
        res = user32.MessageBoxW(parent_hwnd, text, window_title, utype)
        user32.UnhookWindowsHookEx(ctx.hook)
        return res
    else:
        return user32.MessageBoxW(parent_hwnd, text, window_title, utype)

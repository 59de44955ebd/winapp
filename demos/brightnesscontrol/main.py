import os
import sys
from winapp.mainwin_themed import *
from winapp.controls_themed.trackbar import *
from winapp.trayicon import *
from resources_h import *

if getattr(sys, 'frozen', False):
    HMOD_RESOURCES = kernel32.GetModuleHandleW(None)
else:
    HMOD_RESOURCES = kernel32.LoadLibraryW(os.path.join(os.path.dirname(__file__), 'resources.dll'))

WIDTH, HEIGHT = 200, 32

class PHYSICAL_MONITOR(Structure):
    _fields_ = [
        ("hPhysicalMonitor", HANDLE),
        ("szPhysicalMonitorDescription",  WCHAR * 128),
    ]

dxva2 = windll.Dxva2
dxva2.GetPhysicalMonitorsFromHMONITOR.argytpes = (HANDLE, DWORD, POINTER(PHYSICAL_MONITOR))
MONITORENUMPROC = WINFUNCTYPE(BOOL, HANDLE, HDC, POINTER(RECT), LPARAM)
user32.EnumDisplayMonitors.argtypes = (HDC, POINTER(RECT), MONITORENUMPROC, LPARAM)


class Main(MainWin):

    ########################################
    #
    ########################################
    def __init__(self):
        system_is_dark = reg_should_use_dark_mode(True)

        # Get taskbar rect
        rc = RECT()
        user32.SystemParametersInfoA(SPI_GETWORKAREA, NULL, byref(rc), NULL)

        super().__init__(
            VER_PRODUCTNAME,
            window_class = VER_PRODUCTNAME,
            left = rc.right - WIDTH, top = rc.bottom - HEIGHT - 2, width = WIDTH, height = HEIGHT + 2,
            style = WS_POPUP | WS_BORDER,
            ex_style = WS_EX_TOOLWINDOW,
            h_brush = COLOR_3DFACE + 1
        )

        self.trackbar = Trackbar(
            self,
            top = 6,
            width = WIDTH, height = HEIGHT,
            style = WS_CHILD | WS_VISIBLE | TBS_NOTICKS
        )

        ########################################
        #
        ########################################
        def on_WM_HSCROLL(hwnd, wparam, lparam):
            lo, hi, = wparam & 0xFFFF, (wparam >> 16) & 0xFFFF
            if lo in (TB_THUMBTRACK, TB_THUMBPOSITION):
                self.set_brightness(hi)
            elif lo in (TB_LINEDOWN, TB_LINEUP):
                self.set_brightness(self.trackbar.send_message(TBM_GETPOS, 0, 0))
            return 0

        self.register_message_callback(WM_HSCROLL, on_WM_HSCROLL)

        self.trayicon = TrayIcon(
            self,
            h_icon = user32.LoadIconW(HMOD_RESOURCES, MAKEINTRESOURCEW(IDI_DARK if system_is_dark else IDI_LIGHT)),
            tooltip = VER_PRODUCTNAME
        )

        self.h_menu_popup = user32.GetSubMenu(user32.LoadMenuW(HMOD_RESOURCES, MAKEINTRESOURCEW(1)), 0)

        ########################################
        #
        ########################################
        def _on_MSG_TRAYICON(hwnd, wparam, lparam):
            msg = LOWORD(lparam)
            if msg == WM_LBUTTONUP:
                self.show(SW_HIDE if self.visible else SW_SHOW)
                if self.visible:
                    self.set_stayontop()
                return 0
            elif msg == WM_RBUTTONUP:
                rc = RECT()
                user32.SystemParametersInfoA(SPI_GETWORKAREA, NULL, byref(rc), NULL)
                pt = POINT(GET_X_LPARAM(wparam), rc.bottom)
                self.set_foreground_window()
                item_id = user32.TrackPopupMenuEx(self.h_menu_popup, TPM_RETURNCMD | TPM_BOTTOMALIGN, pt.x, pt.y, self.hwnd, 0)
                user32.PostMessageW(self.hwnd, WM_NULL, 0, 0)
                if item_id == IDM_ABOUT:
                    show_message_box_themed(
                        self.hwnd,
                        f'{VER_PRODUCTNAME} v{VER_MAJORVERSION}.{VER_MINORVERSION}\n{VER_COPYRIGHT}',
                        f'About {VER_PRODUCTNAME}',
                        is_dark = self.is_dark
                    )
                elif item_id == IDM_EXIT:
                    self.quit()

        self.register_message_callback(MSG_TRAYICON, _on_MSG_TRAYICON)

        ########################################
        #
        ########################################
        def _monitor_enum(h_monitor, hdc, lprect, lparam):
            num_monitors = DWORD()
            dxva2.GetPhysicalMonitorsFromHMONITOR(h_monitor, 1, byref(self.physical_monitors))
            dwmin, dwmax, dwcur = DWORD(), DWORD(), DWORD()
            dxva2.GetMonitorBrightness(
                self.physical_monitors[0].hPhysicalMonitor,
                byref(dwmin), byref(dwcur), byref(dwmax)
            )
            self.val_min = dwmin.value
            self.val_max = dwmax.value
            val = int(100 * (dwcur.value - self.val_min) / (self.val_max - self.val_min))
            self.trackbar.send_message(TBM_SETPOS, 1, val)
            return FALSE  # Stop the enumeration, we only handle the first monitor

        self.physical_monitors = (PHYSICAL_MONITOR * 1)()
        user32.EnumDisplayMonitors(NULL, None, MONITORENUMPROC(_monitor_enum), 0)

        ########################################
        # Handle theme changes while app is running
        ########################################
        def _on_WM_SETTINGCHANGE(hwnd, wparam, lparam):
            if lparam and cast(lparam, LPCWSTR).value == 'ImmersiveColorSet':
                system_is_dark = reg_should_use_dark_mode(True)
                if system_is_dark != self.is_dark:
                    self.trayicon.set_icon(user32.LoadIconW(HMOD_RESOURCES, MAKEINTRESOURCEW(IDI_DARK if system_is_dark else IDI_LIGHT)))
                    self.apply_theme(system_is_dark)

        self.register_message_callback(WM_SETTINGCHANGE, _on_WM_SETTINGCHANGE)

        self.apply_theme(system_is_dark)

    ########################################
    #
    ########################################
    def set_brightness(self, val):
        dxva2.SetMonitorBrightness(
            self.physical_monitors[0].hPhysicalMonitor,
            int(self.val_min + (self.val_max - self.val_min) * val / 100)
        )


if __name__ == "__main__":
    # Simple single instance implementation
    if not user32.FindWindowW(VER_PRODUCTNAME, None):
        Main().run()

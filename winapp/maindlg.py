from winapp.mainwin import *


########################################
# Wrapper Class
########################################
class MainDlg(MainWin):

    ########################################
    #
    ########################################
    def __init__(
        self,
        h_instance,
        dialog_id = 1,

        h_accel = None,
        h_icon = None,
        h_menu = None,
    ):
        self.hwnd = None

        self.h_instance = h_instance
        self.dialog_id = dialog_id

        self.h_icon = h_icon
        self.h_menu = h_menu
        self.h_accel = h_accel

        self.timers = {}
        self.timer_id_counter = 1000
        self.init_timers = {}

        ########################################
        #
        ########################################
        def _on_WM_TIMER(hwnd, wparam, lparam):
            if wparam in self.timers:
                callback = self.timers[wparam][0]
                if self.timers[wparam][1]:
                    user32.KillTimer(self.hwnd, wparam)
                    del self.timers[wparam]
                callback()
            return 0

        # We do not call the MainWin constructor
        Window.__init__(self)

        self._message_map = {
            WM_INITDIALOG:  [self.init_window],
            WM_TIMER:       [_on_WM_TIMER],
            WM_CLOSE:       [self.quit],
        }

        ########################################
        #
        ########################################
        def _dialog_proc(hwnd, msg, wparam, lparam):
            if msg in self._message_map:
                for callback in self._message_map[msg]:
                    res = callback(hwnd, wparam, lparam)
                    if res is not None:
                        if msg == WM_NOTIFY:
                            user32.SetWindowLongA(hwnd, DWL_MSGRESULT, res)
                        return res
            return FALSE

        self.dialog_proc = DLGPROC(_dialog_proc)

    ########################################
    #
    ########################################
    def init_window(self, hwnd, wparam, lparam):
        self.hwnd = hwnd

        if self.h_icon:
            user32.SendMessageW(hwnd, WM_SETICON, 0, self.h_icon)

        if self.h_menu:
            user32.SetMenu(hwnd, self.h_menu)

        if self.h_accel:
            ########################################
            #
            ########################################
            def _hook_proc(ncode, wparam, lparam):
                if ncode == HC_ACTION and wparam == PM_REMOVE:
                    msg = cast(lparam, POINTER(MSG)).contents
                    if user32.TranslateAcceleratorW(hwnd, self.h_accel, byref(msg)):
                        return TRUE

                return user32.CallNextHookEx(self.h_hook, ncode, wparam, lparam)

            self.hook_proc = HOOKPROC(_hook_proc)
            self.h_hook = user32.SetWindowsHookExW(WH_GETMESSAGE, self.hook_proc, 0, kernel32.GetCurrentThreadId())

        for timer_id, args in self.init_timers.items():
            callback, is_singleshot, ms = args
            self.timers[timer_id] = (callback, is_singleshot)
            user32.SetTimer(self.hwnd, timer_id, ms, 0)
        del self.init_timers

    ########################################
    #
    ########################################
    def create_timer(self, callback, ms, is_singleshot=False, timer_id=None):
        if self.hwnd:
            return super().create_timer(callback, ms, is_singleshot, timer_id)
        else:
            if timer_id is None:
                timer_id = self.timer_id_counter
                self.timer_id_counter += 1
            self.init_timers[timer_id] = (callback, is_singleshot, ms)
            return timer_id

    ########################################
    #
    ########################################
    def kill_timer(self, timer_id):
        if self.hwnd:
            super().kill_timer(timer_id)
        elif timer_id in self.init_timers:
            del self.init_timers[timer_id]

    ########################################
    #
    ########################################
    def run(self):
        return user32.DialogBoxParamW(
            self.h_instance,
            MAKEINTRESOURCEW(self.dialog_id),
            None,  # hWndParent
            self.dialog_proc,
            NULL  # dwInitParam
        )

    ########################################
    #
    ########################################
    def quit(self, *args):
        user32.EndDialog(self.hwnd, 0)
        return TRUE

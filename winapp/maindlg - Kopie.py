from .window import *
from .dialogs import *


########################################
# Wrapper Class
########################################
class MainDlg(Window):

    ########################################
    #
    ########################################
    def __init__(
        self,
        h_instance,
        dialog_id = 1,

        h_icon = None,
        h_menu = None,
        h_accel = None,
    ):

        self.h_instance = h_instance
        self.dialog_id = dialog_id
        self.h_icon = h_icon
        self.h_menu = h_menu
        self.h_accel = h_accel

        self.timers = {}
        self.timer_id_counter = 1000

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
            # An application should return zero if it processes this message.
            return 0

        self._message_map = {
            WM_TIMER:        [_on_WM_TIMER],
            WM_CLOSE:        [self.quit],
        }

        super().__init__(wrap_hwnd = 0)

        ########################################
        #
        ########################################
        def _dialog_proc(hwnd, msg, wparam, lparam):

            if msg == WM_INITDIALOG:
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

                for timer_id, timer_data in self.timers.items():
                    user32.SetTimer(hwnd, timer_id, timer_data[2], 0)

            if msg in self._message_map:
                for callback in self._message_map[msg]:
                    res = callback(hwnd, wparam, lparam)
                    if res is not None:
                        return res

            elif msg == WM_CLOSE:
                user32.EndDialog(hwnd, 0)
                return TRUE

            # Typically, the dialog box procedure should return TRUE if it processed the message,
            # and FALSE if it did not. If the dialog box procedure returns FALSE, the dialog
            # manager performs the default dialog operation in response to the message.
            return FALSE

        self.dialog_proc = DLGPROC(_dialog_proc)

    ########################################
    #
    ########################################
    def create_timer(self, callback, ms, is_singleshot=False, timer_id=None):
        if timer_id is None:
            timer_id = self.timer_id_counter
            self.timer_id_counter += 1
        self.timers[timer_id] = (callback, is_singleshot, ms)
        return timer_id

    ########################################
    #
    ########################################
    def kill_timer(self, timer_id):
        if timer_id in self.timers:
            user32.KillTimer(self.hwnd, timer_id)
            del self.timers[timer_id]

    ########################################
    #
    ########################################
    def register_message_callback(self, msg, callback, overwrite=False):
        if overwrite:
            self._message_map[msg] = [callback]
        else:
            if msg not in self._message_map:
                self._message_map[msg] = []
            self._message_map[msg].append(callback)

    ########################################
    #
    ########################################
    def unregister_message_callback(self, msg, callback=None):
        if msg in self._message_map:
            if callback is None:  # was: == True
                del self._message_map[msg]
            elif callback in self._message_map[msg]:
                self._message_map[msg].remove(callback)
                if len(self._message_map[msg]) == 0:
                    del self._message_map[msg]

    ########################################
    #
    ########################################
    def run(self):
        return user32.DialogBoxParamW(
            self.h_instance,
            MAKEINTRESOURCEW(self.dialog_id),
            None,
            self.dialog_proc,
            NULL
        )

    ########################################
    #
    ########################################
    def quit(self, *args):
        user32.PostMessageW(self.hwnd, WM_QUIT, 0, 0)
#        user32.EndDialog(self.hwnd, 0)
        return TRUE

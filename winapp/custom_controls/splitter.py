from winapp.window import *
from winapp.themes import *

EVENT_SPLITTER_MOVING_STARTED = 2
EVENT_SPLITTER_MOVED = 0
EVENT_SPLITTER_MOVING = 1

SPLITTER_SIZE = 4

SPLITTER_BRUSH = COLOR_3DFACE + 1
SPLITTER_BRUSH_DARK = gdi32.CreateSolidBrush(DARK_BG_COLOR)
SPLITTER_BRUSH_MOVING = gdi32.CreateSolidBrush(0x808080)

def _window_proc_callback(hwnd, msg, wparam, lparam):
    return user32.DefWindowProcW(hwnd, msg, wparam, lparam)

_window_proc = WNDPROC(_window_proc_callback)

_newclass = WNDCLASSEXW()
_newclass.lpfnWndProc = _window_proc
_newclass.style = CS_VREDRAW | CS_HREDRAW
_newclass.lpszClassName = 'SplitterClass'
_newclass.hbrBackground = SPLITTER_BRUSH
user32.RegisterClassExW(byref(_newclass))


########################################
#
########################################
class Splitter(Window):

    def __init__(
        self,
        parent_window,
        style = WS_CHILD,
        height = 0,
        pos_min = 0, pos_max = 0xffff, initial_pos = 0,
        is_vertical = False,
        is_reversed = False,
    ):
        self.pos = initial_pos

        self.pos_min = pos_min
        self.pos_max = pos_max

        self.is_vertical = is_vertical
        self.is_reversed = is_reversed

        self.x = 0
        self.y = 0

        super().__init__(
            _newclass.lpszClassName,
            style = style,
            parent_window = parent_window,
            left = 0 if is_vertical else initial_pos,
            top = initial_pos if is_vertical else 0,
            width = 0 if is_vertical else SPLITTER_SIZE,
            height = SPLITTER_SIZE if is_vertical else 0,
        )

        h_cursor = user32.LoadCursorW(0, IDC_SIZENS if is_vertical else IDC_SIZEWE)

        ########################################
        #
        ########################################
        def _on_WM_SETCURSOR(hwnd, wparam, lparam):
            user32.SetCursor(h_cursor)
            return TRUE

        self.register_message_callback(WM_SETCURSOR, _on_WM_SETCURSOR)

        ########################################
        #
        ########################################
        def _on_WM_MOUSEMOVE(hwnd, wparam, lparam):
            if self.is_vertical:
                y = GET_Y_LPARAM(lparam) - self._click_y
                pt = POINT(0, y)
                user32.MapWindowPoints(self.hwnd, self.parent_window.hwnd, byref(pt), 1)
                if self.is_reversed:
                    self.y = max(min(pt.y, self.rc_parent.bottom - self.pos_min - SPLITTER_SIZE), self.rc_parent.bottom - self.__pos_max)
                    self.pos = self.rc_parent.bottom - self.y - SPLITTER_SIZE
                else:
                    self.y = self.pos = max(min(pt.y, self.__pos_max), self.pos_min)
            else:
                x = GET_X_LPARAM(lparam) - self._click_x
                pt = POINT(x, 0)
                user32.MapWindowPoints(self.hwnd, self.parent_window.hwnd, byref(pt), 1)
                if self.is_reversed:
                    self.x = max(min(pt.x, self.rc_parent.right - self.pos_min - SPLITTER_SIZE), self.rc_parent.right - self.__pos_max)
                    self.pos = self.rc_parent.right - self.x - SPLITTER_SIZE
                else:
                    self.x = self.pos = max(min(pt.x, self.__pos_max), self.pos_min)

            user32.SetWindowPos(self.hwnd, 0, self.x, self.y, 0, 0, SWP_NOSIZE)
            self.emit(EVENT_SPLITTER_MOVING)

        ########################################
        #
        ########################################
        def _on_WM_LBUTTONDOWN(hwnd, wparam, lparam):
            if self.is_vertical:
                self._click_y = GET_Y_LPARAM(lparam)
                if self.is_reversed:
                    self.rc_parent = self.parent_window.get_client_rect()
                self.register_message_callback(WM_MOUSEMOVE, _on_WM_MOUSEMOVE)
                user32.SetCapture(hwnd)
                user32.SetClassLongPtrW(self.hwnd, GCLP_HBRBACKGROUND, SPLITTER_BRUSH_MOVING)
                self.redraw_window()
                if type(self.pos_max) == Splitter:
                    self.__pos_max = self.rc_parent.bottom - self.pos_max.y - SPLITTER_SIZE if self.is_reversed else self.pos_max.y - SPLITTER_SIZE
                else:
                    self.__pos_max = self.pos_max
            else:
                self._click_x = GET_X_LPARAM(lparam)
                if self.is_reversed:
                    self.rc_parent = self.parent_window.get_client_rect()
                self.register_message_callback(WM_MOUSEMOVE, _on_WM_MOUSEMOVE)
                user32.SetCapture(hwnd)
                user32.SetClassLongPtrW(self.hwnd, GCLP_HBRBACKGROUND, SPLITTER_BRUSH_MOVING)
                self.redraw_window()
                if type(self.pos_max) == Splitter:
                    self.__pos_max = self.rc_parent.right - self.pos_max.x - SPLITTER_SIZE if self.is_reversed else self.pos_max.x - SPLITTER_SIZE
                else:
                    self.__pos_max = self.pos_max

            user32.SetWindowPos(self.hwnd, HWND_TOP, 0, 0, 0, 0, SWP_FRAMECHANGED | SWP_NOMOVE | SWP_NOSIZE)
            user32.SetFocus(self.hwnd)

            self.emit(EVENT_SPLITTER_MOVING_STARTED)

        ########################################
        #
        ########################################
        def _on_WM_LBUTTONUP(hwnd, wparam, lparam):
            user32.ReleaseCapture()
            self.unregister_message_callback(WM_MOUSEMOVE, _on_WM_MOUSEMOVE)
            user32.SetClassLongPtrW(self.hwnd, GCLP_HBRBACKGROUND, SPLITTER_BRUSH_DARK if self.is_dark else SPLITTER_BRUSH)
            self.redraw_window()

            self.emit(EVENT_SPLITTER_MOVED)  #, self.x)

        self.register_message_callback(WM_LBUTTONDOWN, _on_WM_LBUTTONDOWN)
        self.register_message_callback(WM_LBUTTONUP, _on_WM_LBUTTONUP)

    ########################################
    # relative to parent
    ########################################
    def apply_theme(self, is_dark):
        self.is_dark = is_dark
        user32.SetClassLongPtrW(self.hwnd, GCLP_HBRBACKGROUND, SPLITTER_BRUSH_DARK if self.is_dark else SPLITTER_BRUSH)

    ########################################
    # relative to parent
    ########################################
    def set_min(self, pos_min):
        self.pos_min = pos_min

    ########################################
    # relative to parent, from the right/bottom
    ########################################
    def set_max(self, pos_max):
        self.pos_max = pos_max

    ########################################
    #
    ########################################
    def set_window_pos(self, x=0, y=0, width=0, height=0, hwnd_insert_after=0, flags=0):
        self.x, self.y = x, y
        user32.SetWindowPos(self.hwnd, hwnd_insert_after, x, y, width, height, flags)


if __name__ == '__main__':
    from winapp.mainwin_themed import *
    from winapp.controls_themed.edit import *

    main = MainWin(width = 480, height = 320, window_title = 'Splitter')

    edit1 = Edit(
        main,
        style = WS_CHILD | WS_VISIBLE | WS_VSCROLL | ES_AUTOVSCROLL | ES_MULTILINE | ES_WANTRETURN,
        window_title = 'Top'
    )

    edit2 = Edit(
        main,
        style = WS_CHILD | WS_VISIBLE | WS_VSCROLL | ES_AUTOVSCROLL | ES_MULTILINE | ES_WANTRETURN,
        window_title = 'Bottom'
    )

    splitter = Splitter(main, style = WS_CHILD | WS_VISIBLE, is_vertical = True,  initial_pos = 130)

    def update_layout(width = None, height = None):
        if width is None:
            rc = main.get_client_rect()
            width, height = rc.right, rc.bottom

        splitter.set_window_pos(
            y = splitter.pos,
            width = width,
            height = SPLITTER_SIZE,
            flags = SWP_NOZORDER | SWP_NOACTIVATE
        )

        edit1.set_window_pos(
            width = width,
            height = splitter.pos,
            flags = SWP_NOMOVE | SWP_NOZORDER | SWP_NOACTIVATE
        )

        edit2.set_window_pos(
            y = splitter.pos + SPLITTER_SIZE,
            width = width,
            height = height - splitter.pos - SPLITTER_SIZE,
            flags = SWP_NOZORDER | SWP_NOACTIVATE
        )

        main.redraw_window()

    splitter.connect(EVENT_SPLITTER_MOVED, update_layout)

    def on_WM_SIZE(hwnd, wparam, lparam):
        width, height = lparam & 0xFFFF, (lparam >> 16) & 0xFFFF
        splitter.set_max(height - SPLITTER_SIZE)
        update_layout(width, height)

    main.register_message_callback(WM_SIZE, on_WM_SIZE)

    main.apply_theme(True)
    main.show()
    main.run()

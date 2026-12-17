""" A custum graphical slider control """

from winapp.window import *
from winapp.themes import *

EVENT_POS_CHANGED = 1

SLIDER_BG_BRUSH = COLOR_3DFACE + 1
SLIDER_DARK_BG_BRUSH = gdi32.CreateSolidBrush(0x171717)

SLIDER_BORDER_COLOR = 0xBCBCBC
SLIDER_DARK_BORDER_COLOR = DARK_BORDER_COLOR

SLIDER_DARK_TEXT_COLOR = DARK_TEXT_COLOR

SLIDER_BAR_COLOR = 0xFFD0A0
SLIDER_DARK_BAR_COLOR = DARK_CONTROL_BG_COLOR

SLIDER_KNOB_COLOR = 0xD77800

SLIDER_FOCUS_BORDER_COLOR = 0xB75F00

KNOB_SIZE = 5
KNOB_OFFSET = (KNOB_SIZE - 1) // 2

def __window_proc_callback(hwnd, msg, wparam, lparam):
    return user32.DefWindowProcW(hwnd, msg, wparam, lparam)

_windowproc = WNDPROC(__window_proc_callback)


########################################
#
########################################
class Slider(Window):

    ########################################
    #
    ########################################
    def __init__(
        self,
        parent_window,
        style = WS_CHILD | WS_VISIBLE | WS_TABSTOP | WS_BORDER,
        ex_style = WS_EX_COMPOSITED,
        left = 0, top = 0, width = 0, height = 0,
        h_font = H_FONT_SHELL,
        is_vertical = False,
        pos_min = 0, pos_max = 100,
        initial_pos = 0,
        show_text = True,
        text_format = '{:0.0f} %'
    ):
        self.is_vertical = is_vertical
        self.pos = initial_pos
        self.pos_min = pos_min
        self.pos_max = pos_max
        self.show_text = show_text
        self.text_format = text_format

        win_class = WNDCLASSEXW()
        win_class.lpfnWndProc = _windowproc
        win_class.style = CS_VREDRAW | CS_HREDRAW
        win_class.lpszClassName = 'SliderClass'
        win_class.hbrBackground = SLIDER_BG_BRUSH
        win_class.hCursor = user32.LoadCursorW(0, IDC_ARROW)
        user32.RegisterClassExW(byref(win_class))

        super().__init__(
            win_class.lpszClassName,
            style = style,
            ex_style = ex_style,
            parent_window = parent_window,
            left = left, top = top, width = width, height = height,
            h_font = h_font,
        )

        ########################################
        #
        ########################################
        def _on_WM_PAINT(hwnd, wparam, lparam):
            ps = PAINTSTRUCT()
            hdc = user32.BeginPaint(hwnd, byref(ps))

            rc = self.get_client_rect()

            if self.is_vertical:
                y = rc.bottom - round((rc.bottom - KNOB_SIZE) * self.pos / (self.pos_max - self.pos_min))

                gdi32.SetDCBrushColor(hdc, SLIDER_DARK_BAR_COLOR if self.is_dark else SLIDER_BAR_COLOR)
                user32.FillRect(hdc, byref(RECT(0, y, rc.right, rc.bottom)), gdi32.GetStockObject(DC_BRUSH))

                gdi32.SetDCBrushColor(hdc, SLIDER_KNOB_COLOR)
                user32.FillRect(hdc, byref(RECT(0, y - KNOB_SIZE, rc.right, y)), gdi32.GetStockObject(DC_BRUSH))

            else:
                x = round((rc.right - KNOB_SIZE) * self.pos / (self.pos_max - self.pos_min))

                gdi32.SetDCBrushColor(hdc, SLIDER_DARK_BAR_COLOR if self.is_dark else SLIDER_BAR_COLOR)
                user32.FillRect(hdc, byref(RECT(0, 0, x, rc.bottom)), gdi32.GetStockObject(DC_BRUSH))

                gdi32.SetDCBrushColor(hdc, SLIDER_KNOB_COLOR)
                user32.FillRect(hdc, byref(RECT(x, 0, x + KNOB_SIZE, rc.bottom)), gdi32.GetStockObject(DC_BRUSH))

            if self.show_text:
                gdi32.SetBkMode(hdc, TRANSPARENT)
                gdi32.SetTextColor(hdc, SLIDER_DARK_TEXT_COLOR if self.is_dark else 0x000000)
                gdi32.SelectObject(hdc, self.h_font)
                user32.DrawTextW(hdc, self.text_format.format(self.pos), -1, rc, DT_SINGLELINE | DT_CENTER | DT_VCENTER)

            user32.EndPaint(hwnd, byref(ps))
            return FALSE

        self.register_message_callback(WM_PAINT, _on_WM_PAINT)

        def x_to_pos(x):
            rc = self.get_client_rect()
            x -= KNOB_OFFSET
            max_w = rc.right - KNOB_SIZE
            return max(self.pos_min, min(self.pos_max, self.pos_min + x * (self.pos_max - self.pos_min) / max_w))

        def y_to_pos(y):
            rc = self.get_client_rect()
            y = rc.bottom - 1 - y - KNOB_OFFSET
            max_h = rc.bottom - KNOB_SIZE
            return max(self.pos_min, min(self.pos_max, self.pos_min + y * (self.pos_max - self.pos_min) / max_h))

        ########################################
        #
        ########################################
        def _on_WM_MOUSEMOVE(hwnd, wparam, lparam):
            if self.is_vertical:
                self.pos = y_to_pos(GET_Y_LPARAM(lparam))
            else:
                self.pos = x_to_pos(GET_X_LPARAM(lparam))
            user32.InvalidateRect(self.hwnd, None, TRUE)
            self.emit(EVENT_POS_CHANGED, self.pos)

        ########################################
        #
        ########################################
        def _on_WM_LBUTTONUP(hwnd, wparam, lparam):
            user32.ReleaseCapture()
            self.unregister_message_callback(WM_LBUTTONUP, _on_WM_LBUTTONUP)
            self.unregister_message_callback(WM_MOUSEMOVE, _on_WM_MOUSEMOVE)

        ########################################
        #
        ########################################
        def _on_WM_LBUTTONDOWN(hwnd, wparam, lparam):
            user32.SetFocus(hwnd)
            if self.is_vertical:
                self.pos = y_to_pos(GET_Y_LPARAM(lparam))
            else:
                self.pos = x_to_pos(GET_X_LPARAM(lparam))
            user32.InvalidateRect(hwnd, None, TRUE)
            self.emit(EVENT_POS_CHANGED, self.pos)

            self.register_message_callback(WM_LBUTTONUP, _on_WM_LBUTTONUP)
            self.register_message_callback(WM_MOUSEMOVE, _on_WM_MOUSEMOVE)
            user32.SetCapture(hwnd)

        self.register_message_callback(WM_LBUTTONDOWN, _on_WM_LBUTTONDOWN)

        ########################################
        #
        ########################################
        def _on_WM_GETDLGCODE(hwnd, wparam, lparam):
            if wparam in (VK_RIGHT, VK_UP):
                self.pos = min(self.pos_max, self.pos + 1)
                user32.InvalidateRect(hwnd, None, TRUE)
            elif wparam in (VK_LEFT, VK_DOWN):
                self.pos = max(self.pos_min, self.pos - 1)
                user32.InvalidateRect(hwnd, None, TRUE)
            return DLGC_WANTARROWS

        self.register_message_callback(WM_GETDLGCODE, _on_WM_GETDLGCODE)

        ########################################
        #
        ########################################
        def _on_WM_NCPAINT(hwnd, wparam, lparam):
            hdc = user32.GetWindowDC(hwnd)
            rc = self.get_window_rect()
            rc = RECT(0, 0, rc.right - rc.left, rc.bottom - rc.top)
            if user32.GetFocus() == hwnd:
                gdi32.SetDCBrushColor(hdc, SLIDER_FOCUS_BORDER_COLOR)
            else:
                gdi32.SetDCBrushColor(hdc, SLIDER_DARK_BORDER_COLOR if self.is_dark else SLIDER_BORDER_COLOR)
            user32.FrameRect(hdc, byref(rc), gdi32.GetStockObject(DC_BRUSH))
            user32.ReleaseDC(hwnd, hdc)
            return 0

        ########################################
        #
        ########################################
        def _redraw_frame(hwnd, wparam, lparam):
            self.set_window_pos(flags = SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_FRAMECHANGED)

        self.register_message_callback(WM_SETFOCUS, _redraw_frame)
        self.register_message_callback(WM_KILLFOCUS, _redraw_frame)
        self.register_message_callback(WM_NCPAINT, _on_WM_NCPAINT)

    ########################################
    #
    ########################################
    def apply_theme(self, is_dark):
        super().apply_theme(is_dark)
        user32.SetClassLongPtrW(self.hwnd, GCL_HBRBACKGROUND, SLIDER_DARK_BG_BRUSH if is_dark else SLIDER_BG_BRUSH)

    ########################################
    #
    ########################################
    def set_pos(self, pos):
        self.pos = pos
        user32.InvalidateRect(self.hwnd, None, TRUE)


if __name__ == '__main__':
    from winapp.mainwin_themed import *

    main = MainWin(width = 320, height = 320, window_title = 'Sliders')

    slider = Slider(
        main,
        left = 20, top = 20, width = 220, height=30,
        initial_pos = 30,
    )

    slider2 = Slider(
        main,
        left = 255, top = 20, width = 35, height = 220,
        is_vertical = True,
        initial_pos = 30,
    )

    main.apply_theme(True)
    main.show()
    main.run()
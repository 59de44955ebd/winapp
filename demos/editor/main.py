import locale
import os
import re
import sys

from winapp.mainwin_themed import *
from winapp.controls_themed.edit import *
from winapp.controls_themed.statusbar import *
from winapp.dialogs import *

from settings import *
from text_utils import *
from resources_h import *

APP_DIR = os.path.dirname(__file__)
LANG = locale.windows_locale[kernel32.GetUserDefaultUILanguage()]

if os.path.isfile(os.path.join(APP_DIR, f'resources_{LANG}.dll')):
    HMOD_RESOURCES = kernel32.LoadLibraryW(os.path.join(APP_DIR, f'resources_{LANG}.dll'))
elif getattr(sys, 'frozen', False):
    HMOD_RESOURCES = kernel32.GetModuleHandleW(None)
else:
    HMOD_RESOURCES = kernel32.LoadLibraryW(os.path.join(APP_DIR, 'resources.dll'))

STATUSBAR_PART_CARET = 1
STATUSBAR_PART_ZOOM = 2
STATUSBAR_PART_EOL = 3
STATUSBAR_PART_ENCODING = 4

INCHES_PER_UNIT = 1 / 2540
MAX_EDITOR_TEXT_LEN = 0x100000  # 1 MB (Edit control's default is 30.000 chars)
MAX_STRING_RES_LEN = 80

########################################
#
########################################
def _(res_id):
    buf = create_unicode_buffer(MAX_STRING_RES_LEN)
    user32.LoadStringW(HMOD_RESOURCES, res_id, buf, MAX_STRING_RES_LEN)
    return buf.value


class Main(MainWin):

    def __init__(self):
        self._filename = ''
        self._is_dirty = False
        self._is_empty = True
        self._zoom = 100
        self._can_undo = False

        self._eol_mode = EOL_CRLF
        self._encoding = ENCODING_UTF8

        self._hwnd_find = None
        self._hwnd_replace = None

        settings_dict = settings_load(VER_COMPANY, VER_PRODUCTNAME)
        self._word_wrap = bool(settings_dict.get('word_wrap', 1))
        self._show_statusbar = bool(settings_dict.get('show_statusbar', 1))
        self._theme_id = IDM_THEME_AUTO + settings_dict.get('theme', 0)

        try:
            self._font = eval(settings_dict.get('font'))
        except:
            self._font = ('Consolas', 12, 400, False, False)

        try:
            left, top, width, height = eval(settings_dict.get('rect'))
        except:
            left, top, width, height = None, None, 1024, 768

        self.COMMAND_MESSAGE_MAP = {
            IDM_NEW:        self.new_document,
            IDM_OPEN:       self.open_file,
            IDM_SAVE:       self.save_file,
            IDM_SAVE_AS:    self.save_file_as,
            IDM_PAGE_SETUP: self.page_setup,
            IDM_PRINT:      self.print_document,
            IDM_EXIT:       self.quit,

            IDM_UNDO:       self.undo,
            IDM_CUT:        self.cut,
            IDM_COPY:       self.copy,
            IDM_PASTE:      self.paste,
            IDM_DELETE:     self.delete,

            IDM_FIND:       self.find,
            IDM_FIND_NEXT:  self.find_next,
            IDM_FIND_PREVIOUS: self.find_previous,
            IDM_REPLACE:    self.replace,

            IDM_SELECT_ALL: self.select_all,

            IDM_WORD_WRAP:  self.toggle_word_wrap,
            IDM_FONT:       self.select_font,

            IDM_ZOOM_IN:    self.zoom_in,
            IDM_ZOOM_OUT:   self.zoom_out,
            IDM_ZOOM_RESET: self.zoom_reset,
            IDM_STATUSBAR:  self.toggle_statusbar,
            IDM_THEME_AUTO: lambda: self.set_theme(IDM_THEME_AUTO),
            IDM_THEME_DARK: lambda: self.set_theme(IDM_THEME_DARK),
            IDM_THEME_LIGHT: lambda: self.set_theme(IDM_THEME_LIGHT),

            IDM_ABOUT:      self.about
        }

        super().__init__(
            window_text = _(IDS_UNTITLED) + ' - ' + VER_PRODUCTNAME,
            ex_style = WS_EX_ACCEPTFILES,
            left = left, top = top, width = width, height = height,
            h_accel = user32.LoadAcceleratorsW(HMOD_RESOURCES, MAKEINTRESOURCEW(1)),
            h_icon = user32.LoadIconW(HMOD_RESOURCES, LPCWSTR(1)),
            h_menu = user32.LoadMenuW(HMOD_RESOURCES, LPCWSTR(1)),
        )

        self._create_edit()

        self.statusbar = StatusBar(
            self,
            parts = (0, 140, 50, 120, 120),
            parts_right_aligned = True,
        )
        self.statusbar.set_font('Segoe UI', -12)
        self.statusbar.set_text('100%', STATUSBAR_PART_ZOOM)
        self._reset_statusbar()

        ########################################
        #
        ########################################
        def _on_WM_SIZE(hwnd, wparam, lparam):
            width, height = lparam & 0xFFFF, (lparam >> 16) & 0xFFFF
            self.statusbar.update_size(width)
            if self.statusbar.visible:
                height -= self.statusbar.height
            self.edit.set_window_pos(width = width, height = height, flags = SWP_NOMOVE)

        self.register_message_callback(WM_SIZE, _on_WM_SIZE)

        if self._theme_id == IDM_THEME_DARK or (self._theme_id == IDM_THEME_AUTO and reg_should_use_dark_mode()):
            self.apply_theme(True)

        if len(sys.argv) > 1:
            self._load_file(sys.argv[1])

        self.show()

        ########################################
        # Handle menu and accelerator commands
        ########################################
        def _on_WM_COMMAND(hwnd, wparam, lparam):
            if lparam == 0:
                command_id = LOWORD(wparam)
                if command_id in self.COMMAND_MESSAGE_MAP:
                    self.COMMAND_MESSAGE_MAP[command_id]()
            else:
                command = HIWORD(wparam)
                if lparam == self.edit.hwnd and command == EN_CHANGE:
                    if self._filename:
                        is_dirty = True
                    else:
                        is_dirty = self.edit.send_message(WM_GETTEXTLENGTH, 0, 0) > 0
                    self._check_empty()
                    if not self._can_undo:
                        self._can_undo = True
                        user32.EnableMenuItem(self.h_menu, IDM_UNDO, MF_BYCOMMAND | MF_ENABLED)

                    if is_dirty != self._is_dirty:
                        self._is_dirty = is_dirty
                        self._update_window_text()

        self.register_message_callback(WM_COMMAND, _on_WM_COMMAND)

        ########################################
        # Switch between light/dark mode at runtime if the user
        # changes the active theme in the system settings.
        ########################################
        def _on_WM_SETTINGCHANGE(hwnd, wparam, lparam):
            if lparam and cast(lparam, LPCWSTR).value == 'ImmersiveColorSet':
                self.apply_theme(reg_should_use_dark_mode())

        self.register_message_callback(WM_SETTINGCHANGE, _on_WM_SETTINGCHANGE)

        ########################################
        # Handle dropped files
        ########################################
        def _on_WM_DROPFILES(hwnd, wparam, lparam):
            dropped_items = get_dropped_items(wparam)
            if os.path.isfile(dropped_items[0]):
                self._load_file(dropped_items[0])

        self.register_message_callback(WM_DROPFILES, _on_WM_DROPFILES)

        if self._word_wrap:
            user32.CheckMenuItem(self.h_menu, IDM_WORD_WRAP, MF_BYCOMMAND | MF_CHECKED)
        if self._show_statusbar:
            user32.CheckMenuItem(self.h_menu, IDM_STATUSBAR, MF_BYCOMMAND | MF_CHECKED)
        user32.CheckMenuItem(self.h_menu, self._theme_id, MF_BYCOMMAND | MF_CHECKED)

        FINDMSG = user32.RegisterWindowMessageW(FINDMSGSTRING)

        ########################################
        # Handle messages from find/replace dialogs
        ########################################
        def _on_FINDMSG(hwnd, wparam, lparam):
            fr = cast(lparam, POINTER(FINDREPLACEW)).contents
            if fr.Flags & FR_FINDNEXT:
                self._find()
            elif fr.Flags & FR_REPLACE:
                self._replace()
            elif fr.Flags & FR_REPLACEALL:
                self._replace_all()

        self.register_message_callback(FINDMSG, _on_FINDMSG)

        self._fr = FINDREPLACEW()
        self._fr.hwndOwner = self.hwnd
        self._fr.Flags = FR_DOWN | FR_FINDNEXT | FR_HIDEWHOLEWORD | FR_SHOWWRAPAROUND
        self._fr.lpstrFindWhat = ''
        self._fr.wFindWhatLen = MAX_PATH
        self._fr.lpstrReplaceWith = ''
        self._fr.wReplaceWithLen = MAX_PATH

        self._psd = PAGESETUPDLGW()
        self._psd.hwndOwner = self.hwnd
        self._psd.Flags = PSD_INHUNDREDTHSOFMILLIMETERS | PSD_MARGINS
        self._psd.ptPaperSize = POINT(21000, 29700)  # DIN A4, in mm/100
        self._psd.rtMargin = RECT(1000, 1500, 1000, 1500)  # in mm/100

    ########################################
    #
    ########################################
    def _create_edit(self):
        style = WS_CHILD | WS_VISIBLE | WS_VSCROLL | ES_AUTOVSCROLL | ES_MULTILINE | ES_WANTRETURN | ES_NOHIDESEL
        if not self._word_wrap:
            style |= WS_HSCROLL
        self.edit = Edit(self, style = style)
        self.edit.set_font(*self._font)
        self.edit.send_message(EM_SETLIMITTEXT, MAX_EDITOR_TEXT_LEN, 0)

        ########################################
        #
        ########################################
        def _on_WM_LBUTTONUP(hwnd, wparam, lparam):
            self._check_caret_pos()
            self._check_selection()

        self.edit.register_message_callback(WM_LBUTTONUP, _on_WM_LBUTTONUP)

        ########################################
        #
        ########################################
        def _on_WM_KEYUP(hwnd, wparam, lparam):
            self._check_caret_pos()
            self._check_selection()

        self.edit.register_message_callback(WM_KEYUP, _on_WM_KEYUP)

        ########################################
        #
        ########################################
        def _on_WM_MOUSEMOVE(hwnd, wparam, lparam):
            if wparam & MK_LBUTTON:
                self._check_caret_pos()

        self.edit.register_message_callback(WM_MOUSEMOVE, _on_WM_MOUSEMOVE)

        self.edit.set_focus()

    ########################################
    #
    ########################################
    def _find(self):
        sel_start, sel_end = DWORD(), DWORD()
        self.edit.send_message(EM_GETSEL, byref(sel_start), byref(sel_end))

        needle = self._fr.lpstrFindWhat

        hmem = self.edit.send_message(EM_GETHANDLE, 0, 0)
        data_locked = kernel32.LocalLock(hmem)
        haystack = wstring_at(data_locked)
        kernel32.LocalUnlock(data_locked)

        if not (self._fr.Flags & FR_MATCHCASE):
            haystack = haystack.lower()
            needle = needle.lower()

        if self._fr.Flags & FR_DOWN:
            pos = haystack.find(needle, sel_end.value)
        else:
            pos = haystack.rfind(needle, 0, sel_start.value)

        if pos < 0:
            if self._fr.Flags & FR_WRAPAROUND:
                if self._fr.Flags & FR_DOWN:
                    pos = haystack.find(needle, 0, sel_end.value)
                    self.statusbar.set_text(_(IDS_FOUND_FROM_TOP) if pos > -1 else '')
                else:
                    pos = haystack.rfind(needle, sel_start.value)
                    self.statusbar.set_text(_(IDS_FOUND_FROM_BOTTOM) if pos > -1 else '')
        else:
            self.statusbar.set_text()

        if pos > -1:
            self.edit.send_message(EM_SETSEL, pos, pos + len(needle))
            self._check_caret_pos()
            return True
        else:
             show_message_box(self.hwnd, _(IDS_CANNOT_FIND).format(self._fr.lpstrFindWhat), VER_PRODUCTNAME)
             return False

    ########################################
    #
    ########################################
    def _replace(self):
        if self._find():
            self.edit.send_message(EM_REPLACESEL, 1, self._fr.lpstrReplaceWith)
            if not self._is_dirty:
                self._is_dirty = True
                self._update_window_text()

    ########################################
    #
    ########################################
    def _replace_all(self):
        hmem = self.edit.send_message(EM_GETHANDLE, 0, 0)
        data_locked = kernel32.LocalLock(hmem)
        txt = wstring_at(data_locked)
        kernel32.LocalUnlock(data_locked)

        if self._fr.Flags & FR_MATCHCASE:
            txt_new = txt.replace(self._fr.lpstrFindWhat, self._fr.lpstrReplaceWith)
        else:
            txt_new = re.compile(re.escape(self._fr.lpstrFindWhat), re.IGNORECASE).sub(self._fr.lpstrReplaceWith, txt)

        if txt_new != txt:
            self.edit.send_message(EM_SETSEL, 0, -1)
            self.edit.send_message(EM_REPLACESEL, 1, txt_new)
            self.edit.send_message(EM_SETSEL, 0, 0)
            self.edit.send_message(EM_SCROLLCARET, 0, 0)
            self._check_caret_pos()
            if not self._is_dirty:
                self._is_dirty = True
                self._update_window_text()

    ########################################
    #
    ########################################
    def quit(self, *args):
        if not self._handle_dirty():
            return 1
        self.show(SW_RESTORE)
        rc = self.get_window_rect()
        settings_save(VER_COMPANY, VER_PRODUCTNAME, {
            'font': self._font,
            'word_wrap': self._word_wrap,
            'show_statusbar': self._show_statusbar,
            'theme': self._theme_id - IDM_THEME_AUTO,
            'rect': (rc.left, rc.top, rc.right - rc.left, rc.bottom - rc.top),
        })
        super().quit()

    ########################################
    #
    ########################################
    def _reset_statusbar(self):
        self.statusbar.set_text(_(IDS_LINE_COLUMN).format(1, 1), STATUSBAR_PART_CARET)
        self.statusbar.set_text('Windows (CRLF)', STATUSBAR_PART_EOL)
        self.statusbar.set_text('UTF-8', STATUSBAR_PART_ENCODING)

    ########################################
    #
    ########################################
    def _check_empty(self):
        is_empty = self.edit.send_message(WM_GETTEXTLENGTH, 0, 0) == 0
        if is_empty != self._is_empty:
            self._is_empty = is_empty
            flag = MF_BYCOMMAND | (MF_GRAYED if is_empty else MF_ENABLED)
            for item_id in (IDM_FIND, IDM_FIND_NEXT, IDM_FIND_PREVIOUS, IDM_REPLACE, IDM_SELECT_ALL):
                user32.EnableMenuItem(self.h_menu, item_id, flag)

    ########################################
    #
    ########################################
    def _check_caret_pos(self):
        pt = POINT()
        user32.GetCaretPos(byref(pt))
        pos = self.edit.send_message(EM_CHARFROMPOS, 0, MAKELONG(pt.x, pt.y))
        if pos > -1:
            line_idx = HIWORD(pos)
            col_idx = LOWORD(pos) - self.edit.send_message(EM_LINEINDEX, line_idx, 0)
            self._show_caret_pos(line_idx, col_idx)

    ########################################
    #
    ########################################
    def _check_selection(self):
        char_pos_start = DWORD()
        char_pos_end = DWORD()
        self.edit.send_message(EM_GETSEL, byref(char_pos_start), byref(char_pos_end))
        flag = MF_BYCOMMAND | (MF_ENABLED if char_pos_end.value > char_pos_start.value else MF_GRAYED)
        for item_id in (IDM_CUT, IDM_COPY, IDM_DELETE):
            user32.EnableMenuItem(self.h_menu, item_id, flag)

    ########################################
    #
    ########################################
    def _update_window_text(self):
        self.set_window_text(('*' if self._is_dirty else '') + (self._filename or _(IDS_UNTITLED)) + ' - ' + VER_PRODUCTNAME)

    ########################################
    #
    ########################################
    def _handle_dirty(self):
        if not self._is_dirty:
            return True
        res = show_message_box(
            self.hwnd,
            _(IDS_SAVE_CHANGES).format(self._filename or _(IDS_UNTITLED)),
            VER_PRODUCTNAME,
            MB_YESNOCANCEL
        )
        self.edit.set_focus()
        if res == IDCANCEL:
            return False
        elif res == IDNO:
            return True
        elif res == IDYES:
            return self.save_file()

    ########################################
    #
    ########################################
    def _show_caret_pos(self, line_idx = 0, col_idx = 0):
        self.statusbar.set_text(_(IDS_LINE_COLUMN).format(line_idx + 1, col_idx + 1), STATUSBAR_PART_CARET)

    ########################################
    #
    ########################################
    def _load_file(self, filename):
        if not self._handle_dirty():
            return
        if os.stat(filename).st_size > MAX_EDITOR_TEXT_LEN:
            return show_message_box(self.hwnd, _(IDS_FILE_TOO_BIG), APP_NAME, MB_ICONWARNING | MB_OK)
        try:
            with open(filename, 'rb') as f:
                data = f.read()

            self._filename = filename
            self._eol_mode = detect_eol(data)
            self._encoding = detect_encoding(data)
            if self._eol_mode != EOL_CRLF:
                data = data.replace(EOL_MODES[self._eol_mode].encode(), b'\r\n')
            self.edit.send_message(WM_SETTEXT, 0, data.decode(ENCODINGS[self._encoding]))

            self._is_dirty = False
            self._update_window_text()
            self.statusbar.set_text(EOL_MODE_NAMES[self._eol_mode], STATUSBAR_PART_EOL)
            self.statusbar.set_text(ENCODING_NAMES[self._encoding], STATUSBAR_PART_ENCODING)
            self._check_empty()
            self._can_undo = False
            user32.EnableMenuItem(self.h_menu, IDM_UNDO, MF_BYCOMMAND | MF_GRAYED)

        except Exception as e:
            self.statusbar.set_text(f'{e.strerror}: {e.filename}')

    ########################################
    #
    ########################################
    def _save_file(self, filename):
        hmem = self.edit.send_message(EM_GETHANDLE, 0, 0)
        data_locked = kernel32.LocalLock(hmem)
        text = wstring_at(data_locked)
        kernel32.LocalUnlock(data_locked)
        if self._eol_mode != EOL_CRLF:
            text = text.replace('\r\n', EOL_MODES[self._eol_mode])
        with open(filename, 'wb') as f:
            f.write(txt.encode(ENCODINGS[self._encoding]))

    ########################################
    #
    ########################################
    def new_document(self):
        if not self._handle_dirty():
            return
        self.edit.send_message(WM_SETTEXT, 0, '')
        self._filename = ''
        self._is_dirty = False
        self._update_window_text()
        self._can_undo = False
        user32.EnableMenuItem(self.h_menu, IDM_UNDO, MF_BYCOMMAND | MF_GRAYED)
        self._eol_mode = EOL_CRLF
        self._encoding = ENCODING_UTF8
        self._reset_statusbar()

    ########################################
    #
    ########################################
    def open_file(self):
        filename = show_open_file_dialog(
            self.hwnd,
            filter_string = f'{_(IDS_TEXT_FILES)} (*.txt)\0*.txt\0{_(IDS_ALL_FILES)} (*.*)\0*.*\0\0',
        )
        self.edit.set_focus()
        if not filename:
            return
        self._load_file(filename)

    ########################################
    #
    ########################################
    def save_file(self):
        if self._filename:
            try:
                self._save_file(self._filename)
                self._is_dirty = False
                self._update_window_text()
                return True
            except Exception as e:
                self.statusbar.set_text(f'{e.strerror}: {e.filename}')
                return False
        else:
            return self.save_file_as()

    ########################################
    #
    ########################################
    def save_file_as(self):
        filename = show_save_file_dialog(
            self.hwnd,
            default_extension = '.txt',
            filter_string = f'{_(IDS_TEXT_FILES)} (*.txt)\0*.txt\0{_(IDS_ALL_FILES)} (*.*)\0*.*\0\0',
            initial_path = self._filename or _(IDS_UNTITLED),
        )
        self.edit.set_focus()
        if not filename:
            return False
        try:
            self._save_file(filename)
            self._filename = filename
            self._is_dirty = False
            self._update_window_text()
            return True
        except Exception as e:
            self.statusbar.set_text(f'{e.strerror}: {e.filename}')
            return False

    ########################################
    #
    ########################################
    def page_setup(self):
#        comdlg32.PageSetupDlgW(byref(self._psd))
        h_global_mem = None
        if self._psd.ptPaperSize.x > self._psd.ptPaperSize.y:
            dm = DEVMODEW()
            dm.dmFields = DM_ORIENTATION
            dm.dmOrientation = DMORIENT_LANDSCAPE
            h_global_mem = kernel32.GlobalAlloc(GHND, sizeof(DEVMODEW))
            lp_global_mem = kernel32.GlobalLock(h_global_mem)
            memmove(lp_global_mem, addressof(dm), sizeof(DEVMODEW))
            kernel32.GlobalUnlock(h_global_mem)
            self._psd.hDevMode = h_global_mem
        comdlg32.PageSetupDlgW(byref(self._psd))
        if h_global_mem:
            kernel32.GlobalFree(h_global_mem)

    ########################################
    #
    ########################################
    def print_document(self):
        ok, pdlg = show_print_dialog(self.hwnd)
        if not ok:
            return False
        hdc = pdlg.hDC

        di = DOCINFOW()
        di.lpszDocName = os.path.basename(self._filename) if self._filename else _(IDS_UNTITLED)
        job_id = gdi32.StartDocW(hdc, byref(di))
        if job_id <= 0:
            return False

        # Get printer resolution
        pt_dpi = POINT()
        pt_dpi.x = gdi32.GetDeviceCaps(hdc, LOGPIXELSX)
        pt_dpi.y = gdi32.GetDeviceCaps(hdc, LOGPIXELSY)

        font_name, font_size, font_weight, font_italic = self._font
        cHeight = -kernel32.MulDiv(font_size, pt_dpi.y, 72)
        h_font = gdi32.CreateFontW(cHeight, 0, 0, 0, font_weight, int(font_italic), FALSE, FALSE, ANSI_CHARSET, OUT_TT_PRECIS,
                CLIP_DEFAULT_PRECIS, DEFAULT_QUALITY, DEFAULT_PITCH | FF_DONTCARE, font_name)
        gdi32.SelectObject(hdc, h_font)

        # Set page rect in logical units, rc_page is the rectangle {0, 0, maxX, maxY} where
        # maxX+1 and maxY+1 are the number of physically printable pixels in x and y.
        # rc is the rectangle to render the text in (which will, of course, fit within the
        # rectangle defined by rc_page).
        rc_page = RECT()
        rc_page.right = round(self._psd.ptPaperSize.x * pt_dpi.x * INCHES_PER_UNIT)
        rc_page.bottom = round(self._psd.ptPaperSize.y * pt_dpi.x * INCHES_PER_UNIT)

        rc = RECT()
        rc.left = round(self._psd.rtMargin.left * pt_dpi.x * INCHES_PER_UNIT)
        rc_top = rc.top = round(self._psd.rtMargin.top * pt_dpi.x * INCHES_PER_UNIT)
        rc.right = rc_page.right - round(self._psd.rtMargin.right * pt_dpi.x * INCHES_PER_UNIT)
        rc_bottom = rc.bottom = rc_page.bottom - round(self._psd.rtMargin.bottom * pt_dpi.x * INCHES_PER_UNIT)

        hmem = self.edit.send_message(EM_GETHANDLE, 0, 0)
        data_locked = kernel32.LocalLock(hmem)
        lines = wstring_at(data_locked).split('\r\n')
        kernel32.LocalUnlock(data_locked)

        if pdlg.Flags & PD_PAGENUMS:
            first_page, last_page = pdlg.nFromPage, pdlg.nToPage
        else:
            first_page, last_page = 1, 0xffffffff

        # print with word wrap
        success = gdi32.StartPage(hdc)
        if success:
            page = 1
            for line in lines:
                h = user32.DrawTextW(hdc, line if line else ' ', -1, byref(RECT(rc.left, 0, rc.right, 0)), DT_CALCRECT | DT_WORDBREAK)

                if rc.top + h > rc_bottom:
                    page += 1
                    if page > last_page:
                        break
                    elif page > first_page:
                        gdi32.EndPage(hdc)
                        gdi32.StartPage(hdc)
                    rc.top = rc_top

                if page < first_page:
                    rc.top += h
                    continue

                h = user32.DrawTextW(
                    hdc,
                    line if line else '\r',
                    -1,
                    byref(rc),
                    DT_WORDBREAK if line else DT_SINGLELINE
                )
                rc.top += h

            gdi32.EndPage(hdc)

        if success:
            gdi32.EndDoc(hdc)
        else:
            gdi32.AbortDoc(hdc)

        gdi32.DeleteDC(hdc)
        gdi32.DeleteObject(h_font)

    ########################################
    #
    ########################################
    def undo(self):
        self.edit.send_message(EM_UNDO, 0, 0)

    ########################################
    #
    ########################################
    def cut(self):
        self.edit.send_message(WM_CUT, 0, 0)

    ########################################
    #
    ########################################
    def copy(self):
        self.edit.send_message(WM_COPY, 0, 0)

    ########################################
    #
    ########################################
    def paste(self):
        self.edit.send_message(WM_PASTE, 0, 0)

    ########################################
    #
    ########################################
    def delete(self):
        self.edit.send_message(WM_CLEAR, 0, 0)

    ########################################
    #
    ########################################
    def find(self):
        if self._hwnd_find and user32.IsWindow(self._hwnd_find):
            user32.SetActiveWindow(self._hwnd_find)
            return

        if self._hwnd_replace and user32.IsWindow(self._hwnd_replace):
            user32.DestroyWindow(self._hwnd_replace)

        # Check if something is selected
        pos_start, pos_end = DWORD(), DWORD()
        self.edit.send_message(EM_GETSEL, byref(pos_start), byref(pos_end))
        if pos_end.value > pos_start.value:
            hmem = self.edit.send_message(EM_GETHANDLE, 0, 0)
            data_locked = kernel32.LocalLock(hmem)
            self._fr.lpstrFindWhat = wstring_at(data_locked + 2 * pos_start.value, pos_end.value - pos_start.value)
            kernel32.LocalUnlock(data_locked)

        self._hwnd_find = comdlg32.FindTextW(self._fr)

    ########################################
    #
    ########################################
    def find_next(self):
        if self._fr.lpstrFindWhat == '':
            return self.find()
        self._fr.Flags |= FR_DOWN
        self._find()

    ########################################
    #
    ########################################
    def find_previous(self):
        if self._fr.lpstrFindWhat == '':
            return self.find()
        self._fr.Flags &= ~FR_DOWN
        self._find()

    ########################################
    #
    ########################################
    def replace(self):
        if self._hwnd_replace and user32.IsWindow(self._hwnd_replace):
            user32.SetActiveWindow(self._hwnd_replace)
            return

        if self._hwnd_find and user32.IsWindow(self._hwnd_find):
            user32.DestroyWindow(self._hwnd_find)

        # Check if something is selected
        pos_start, pos_end = DWORD(), DWORD()
        self.edit.send_message(EM_GETSEL, byref(pos_start), byref(pos_end))
        if pos_end.value > pos_start.value:
            hmem = self.edit.send_message(EM_GETHANDLE, 0, 0)
            data_locked = kernel32.LocalLock(hmem)
            self._fr.lpstrFindWhat = wstring_at(data_locked + 2 * pos_start.value, pos_end.value - pos_start.value)
            kernel32.LocalUnlock(data_locked)

        self._hwnd_replace = comdlg32.ReplaceTextW(self._fr)

    ########################################
    #
    ########################################
    def select_all(self):
        self.edit.send_message(EM_SETSEL, 0, -1)
        self._check_selection()

    ########################################
    #
    ########################################
    def toggle_word_wrap(self):
        self._word_wrap = not self._word_wrap

        hmem = self.edit.send_message(EM_GETHANDLE, 0, 0)
        data_locked = kernel32.LocalLock(hmem)
        text = wstring_at(data_locked)
        kernel32.LocalUnlock(data_locked)

        sel_start, sel_end = DWORD(), DWORD()
        self.edit.send_message(EM_GETSEL, byref(sel_start), byref(sel_end))

        rc = self.edit.get_window_rect()
        user32.OffsetRect(byref(rc), -rc.left, -rc.top)

        self.edit.destroy_window()
        self._create_edit()
        self.edit.set_window_pos(width = rc.right, height = rc.bottom, flags=SWP_NOMOVE)
        if self.is_dark:
            self.edit.apply_theme(True)

        self.edit.send_message(WM_SETTEXT, 0, text)
        self.edit.send_message(EM_SETSEL, sel_start.value, sel_end.value)

        user32.CheckMenuItem(
            self.h_menu,
            IDM_WORD_WRAP,
            MF_BYCOMMAND | (MF_CHECKED if self._word_wrap else MF_UNCHECKED)
        )

    ########################################
    #
    ########################################
    def select_font(self):
        res = show_font_dialog(self.hwnd, *self._font)
        if res is None:
            return
        self._font = res
        if self._zoom != 100:
            font = list(self._font)
            font[1] = int(self._font[1] * self._zoom / 100)
            self.edit.set_font(*font)
        else:
            self.edit.set_font(*self._font)

    ########################################
    #
    ########################################
    def zoom_in(self):
        self._zoom += 10
        font = list(self._font)
        font[1] = int(self._font[1] * self._zoom / 100)
        self.edit.set_font(*font)
        self.statusbar.set_text(f'{self._zoom}%', STATUSBAR_PART_ZOOM)

    ########################################
    #
    ########################################
    def zoom_out(self):
        if self._zoom <= 10:
            return
        self._zoom -= 10
        font = list(self._font)
        font[1] = int(self._font[1] * self._zoom / 100)
        self.edit.set_font(*font)
        self.statusbar.set_text(f'{self._zoom}%', STATUSBAR_PART_ZOOM)

    ########################################
    #
    ########################################
    def zoom_reset(self):
        self._zoom = 100
        self.edit.set_font(*self._font)
        self.statusbar.set_text('100%', STATUSBAR_PART_ZOOM)

    ########################################
    #
    ########################################
    def toggle_statusbar(self):
        self._show_statusbar = not self._show_statusbar
        self.statusbar.show(int(self._show_statusbar))
        self.set_window_pos(flags = SWP_NOMOVE | SWP_NOSIZE | SWP_FRAMECHANGED)
        rc = self.get_client_rect()
        self.post_message(WM_SIZE, 0, MAKELPARAM(rc.right, rc.bottom))
        user32.CheckMenuItem(
            self.h_menu,
            IDM_STATUSBAR,
            MF_BYCOMMAND | (MF_CHECKED if self._show_statusbar else MF_UNCHECKED)
        )

    ########################################
    #
    ########################################
    def set_theme(self, theme_id):
        user32.CheckMenuItem(self.h_menu, self._theme_id, MF_BYCOMMAND | MF_UNCHECKED)
        self._theme_id = theme_id
        user32.CheckMenuItem(self.h_menu, self._theme_id, MF_BYCOMMAND | MF_CHECKED)
        if theme_id == IDM_THEME_AUTO:
            is_dark = reg_should_use_dark_mode()
        else:
            is_dark = theme_id == IDM_THEME_DARK
        if is_dark != self.is_dark:
            self.apply_theme(is_dark)

    ########################################
    #
    ########################################
    def about(self):
        show_message_box_themed(
            self.hwnd,
            _(IDS_ABOUT_TEXT).format(VER_PRODUCTNAME, VER_MAJORVERSION, VER_MINORVERSION),
            _(IDS_ABOUT_CAPTION).format(VER_PRODUCTNAME),
            is_dark = self.is_dark
        )
        self.edit.set_focus()


if __name__ == '__main__':
    main = Main()
    main.run()

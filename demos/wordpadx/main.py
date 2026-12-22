import locale
import os
import shutil
import subprocess
import sys
import time

from winapp.mainwin import *
from winapp.dialogs import *
from winapp.dlls import *
from winapp.controls.combobox import *
from winapp.controls.rebar import *
from winapp.controls.richedit import *
from winapp.controls.statusbar import *
from winapp.controls.toolbar import *

from comtypes_min.lib.picture import *

from settings import *
from text_utils import *
from resources_h import *

locale.setlocale(locale.LC_TIME, '')  # Use system locale for formatting date/time

APP_DIR = os.path.dirname(__file__)
LANG = locale.windows_locale[kernel32.GetUserDefaultUILanguage()]

if os.path.isfile(os.path.join(APP_DIR, f'resources_{LANG}.dll')):
    HMOD_RESOURCES = kernel32.LoadLibraryW(os.path.join(APP_DIR, f'resources_{LANG}.dll'))
elif getattr(sys, 'frozen', False):
    HMOD_RESOURCES = kernel32.GetModuleHandleW(None)
else:
    HMOD_RESOURCES = kernel32.LoadLibraryW(os.path.join(APP_DIR, 'resources.dll'))

TOOLBAR_ICON_SIZE = 16
TOOLBAR_HEIGHT = 24
REBAR_HEIGHT = 28

STATUSBAR_PART_ZOOM = 1

USE_REGISTRY = True

ENCODINGS = {
    ANSI:       'ansi',
    UTF_16_LE:  'utf-16-le',
    UTF_16_BE:  'utf-16-be',
    UTF_8:      'utf-8',
    UTF_8_BOM:  'utf-8-sig',
}

DOC_EXTENSIONS = ('.rtf', '.txt')
if shutil.which('pandoc.exe') is None:
    HAS_PANDOC = False
    PANDOC_EXTENSIONS = []
else:
    HAS_PANDOC = True
    PANDOC_EXTENSIONS = ('.docx', '.odt', '.md', '.htm', '.html', '.epub')

IMAGE_EXTENSIONS = ('.bmp', '.jpg', '.jpeg', '.png', '.gif')

def himetrics_to_pix(hm):
    return round(hm / 2540 * 96)

def twips_to_cm(twips):
    return twips * 0.0017605633802816902

def cm_to_twips(cm):
    return round(cm / 0.0017605633802816902)

MAX_STRING_RES_LEN = 512

_buf = create_unicode_buffer(MAX_STRING_RES_LEN)

########################################
#
########################################
def _(res_id):
    user32.LoadStringW(HMOD_RESOURCES, res_id, _buf, MAX_STRING_RES_LEN)
    return _buf.value


class App(MainWin):

    def __init__(self):
        self._hwnd_find = None
        self._hwnd_replace = None
        self._filename = None
        self._is_dirty = False
        self._zoom = 100
        self._current_tabs = []
        self._current_bullet_style = 0
        self._last_bullet_style = PFN_BULLET

        # used for alignment, indents, spacing, bullet style
        self._current_paraformat2 = PARAFORMAT2()

        left, top, width, height = self._load_state()

        self.COMMAND_MESSAGE_MAP = {
            # File
            IDM_NEW:                    self.action_new,
            IDM_OPEN:                   self.action_open,
            IDM_SAVE:                   self.action_save,
            IDM_SAVE_AS:                self.action_save_as,
            IDM_PRINT:                  self.action_print,
            IDM_PAGE_SETUP:             self.action_page_setup,
            IDM_EXIT:                   self.quit,

            # Edit
            IDM_UNDO:                   self.action_undo,
            IDM_REDO:                   self.action_redo,
            IDM_CUT:                    self.action_cut,
            IDM_COPY:                   self.action_copy,
            IDM_PASTE:                  self.action_paste,
            IDM_CLEAR:                  self.action_clear,
            IDM_SELECT_ALL:             self.action_select_all,
            IDM_FIND:                   self.action_find,
            IDM_FIND_NEXT:              self.action_find_next,
            IDM_REPLACE:                self.action_replace,

            # View
            IDM_ZOOM_IN:                self.action_zoom_in,
            IDM_ZOOM_OUT:               self.action_zoom_out,
            IDM_RESTORE_DEFAULT_ZOOM:   self.action_restore_default_zoom,
            IDM_TOOLBAR:                self.action_toggle_toolbar,
            IDM_FORMAT_BAR:             self.action_toggle_formatbar,
            IDM_STATUS_BAR:             self.action_toggle_statusbar,

            # Insert
            IDM_DATE_AND_TIME:          self.action_insert_date_time,
            IDM_IMAGE:                  self.action_insert_image,

            # Format
            IDM_WORD_WRAP:              self.action_toggle_word_wrap,
            IDM_FONT:                   self.action_font,

            IDM_LINE_SPACING_1:         lambda: self.action_set_line_spacing(IDM_LINE_SPACING_1),
            IDM_LINE_SPACING_115:       lambda: self.action_set_line_spacing(IDM_LINE_SPACING_115),
            IDM_LINE_SPACING_15:        lambda: self.action_set_line_spacing(IDM_LINE_SPACING_15),
            IDM_LINE_SPACING_2:         lambda: self.action_set_line_spacing(IDM_LINE_SPACING_2),

            IDM_BULLET_STYLE:           self.action_toggle_bullets,
            IDM_BULLET_STYLE_NONE:      lambda: self.action_set_bullet_style(0),
            IDM_BULLET_STYLE_BULLET:    lambda: self.action_set_bullet_style(1),
            IDM_BULLET_STYLE_ARABIC:    lambda: self.action_set_bullet_style(2),
            IDM_BULLET_STYLE_LCLETTER:  lambda: self.action_set_bullet_style(3),
            IDM_BULLET_STYLE_UCLETTER:  lambda: self.action_set_bullet_style(4),
            IDM_BULLET_STYLE_LCROMAN:   lambda: self.action_set_bullet_style(5),
            IDM_BULLET_STYLE_UCROMAN:   lambda: self.action_set_bullet_style(6),

            IDM_PARAGRAPH:              self.action_paragraph,
            IDM_TABS:                   self.action_tabs,

            # Help
            IDM_ABOUT:                  self.action_about,

            IDM_BOLD:                   self.action_toggle_bold,
            IDM_ITALIC:                 self.action_toggle_italic,
            IDM_UNDERLINE:              self.action_toggle_underline,
            IDM_COLOR:                  self.action_color,
            IDM_ALIGN_LEFT:             lambda: self.action_set_alignment(PFA_LEFT),
            IDM_ALIGN_CENTER:           lambda: self.action_set_alignment(PFA_CENTER),
            IDM_ALIGN_RIGHT:            lambda: self.action_set_alignment(PFA_RIGHT),
        }

        ########################################
        # create main window
        ########################################
        super().__init__(
            f'{_(IDS_UNTITLED)} - {VER_PRODUCTNAME}',
            left = left, top = top, width = width, height = height,
            h_brush = COLOR_3DFACE + 1,
            h_icon = user32.LoadIconW(HMOD_RESOURCES, MAKEINTRESOURCEW(APP_ICON)),
            h_menu = user32.LoadMenuW(HMOD_RESOURCES, MAKEINTRESOURCEW(MAIN_MENU)),
            h_accel = user32.LoadAcceleratorsW(HMOD_RESOURCES, MAKEINTRESOURCEW(1)),
        )

        self.h_menu_context = user32.CreatePopupMenu()
        user32.AppendMenuW(self.h_menu_context, MF_POPUP, user32.GetSubMenu(self.h_menu, 1), _(IDS_EDIT))
        user32.AppendMenuW(self.h_menu_context, MF_POPUP, user32.GetSubMenu(self.h_menu, 3), _(IDS_INSERT))
        user32.AppendMenuW(self.h_menu_context, MF_POPUP, user32.GetSubMenu(self.h_menu, 4), _(IDS_FORMAT))

        if self._show_toolbar:
            user32.CheckMenuItem(self.h_menu, IDM_TOOLBAR, MF_BYCOMMAND | MF_CHECKED)
        if self._show_formatbar:
            user32.CheckMenuItem(self.h_menu, IDM_FORMAT_BAR, MF_BYCOMMAND | MF_CHECKED)
        if self._show_statusbar:
            user32.CheckMenuItem(self.h_menu, IDM_STATUS_BAR, MF_BYCOMMAND | MF_CHECKED)
        if self._word_wrap:
            user32.CheckMenuItem(self.h_menu, IDM_WORD_WRAP, MF_BYCOMMAND | MF_CHECKED)

        self._create_statusbar()
        self._create_rebar()
        self._create_richedit()

        self._psd = PAGESETUPDLGW()
        self._psd.hwndOwner = self.hwnd
        self._psd.Flags = PSD_INHUNDREDTHSOFMILLIMETERS | PSD_MARGINS
        self._psd.ptPaperSize = POINT(21000, 29700)  # DIN A4, in mm/100
        self._psd.rtMargin = RECT(1000, 1500, 1000, 1500)  # in mm/100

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

        ########################################
        #
        ########################################
        def _on_WM_SIZE(hwnd, wparam, lparam):
            width, height = lparam & 0xFFFF, (lparam >> 16) & 0xFFFF
            self.statusbar.update_size(width)
            self.rich_edit.set_window_pos(
                width = width,
                height = height - self.rebar_height - (self.statusbar.height if self._show_statusbar else 0) - 2,
                flags = SWP_NOMOVE
            )
            self.rebar.update_size()
        self.register_message_callback(WM_SIZE, _on_WM_SIZE)

        ########################################
        #
        ########################################
        def _on_WM_NOTIFY(hwnd, wparam, lparam):
            nmhdr = cast(lparam, POINTER(NMHDR)).contents
            msg = nmhdr.code

            if msg == EN_SELCHANGE:
                self._update_formatting()
                self._check_if_text_selected()

            elif msg == EN_DROPFILES:
                edf = cast(lparam, POINTER(ENDROPFILES))
                for filename in get_dropped_items(edf.contents.hDrop):
                    ext = os.path.splitext(filename)[1].lower()
                    if ext in IMAGE_EXTENSIONS:
                        self.create_timer(lambda: self.action_insert_image(filename), 0, True)
                    else:
                        self.create_timer(lambda: self.action_open(filename), 0, True)
                        break
                return 1

            elif msg == RBN_HEIGHTCHANGE:
                rc = self.get_client_rect()
                width, height = rc.right, rc.bottom
                rc = self.rebar.get_window_rect()
                self.rebar_height = rc.bottom - rc.top
                self.rich_edit.set_window_pos(0, self.rebar_height + 2, width, height - self.rebar_height -
                        (self.statusbar.height if self._show_statusbar else 0) - 2, SWP_NOSIZE)

            elif msg == TBN_DROPDOWN:
                nmtb = cast(lparam, POINTER(NMTOOLBARW)).contents
                if nmtb.iItem == IDM_BULLET_STYLE:
                    hmenu_format = user32.GetSubMenu(self.h_menu, 4)
                    hmenu_numbering = user32.GetSubMenu(hmenu_format, 2)
                    user32.MapWindowPoints(self.toolbar_formatting.hwnd, None, byref(nmtb.rcButton), 2)
                    user32.TrackPopupMenuEx(hmenu_numbering, TPM_LEFTBUTTON, nmtb.rcButton.left, nmtb.rcButton.bottom, self.hwnd, 0)
                    #user32.PostMessageW(self.hwnd, WM_NULL, 0, 0)

                elif nmtb.iItem == IDM_LINE_SPACING:
                    hmenu_format = user32.GetSubMenu(self.h_menu, 4)
                    hmenu_line_spacing = user32.GetSubMenu(hmenu_format, 1)
                    user32.MapWindowPoints(self.toolbar_formatting.hwnd, None, byref(nmtb.rcButton), 2)
                    user32.TrackPopupMenuEx(hmenu_line_spacing, TPM_LEFTBUTTON, nmtb.rcButton.left, nmtb.rcButton.bottom, self.hwnd, 0)

        self.register_message_callback(WM_NOTIFY, _on_WM_NOTIFY)

        ########################################
        #
        ########################################
        def _on_WM_COMMAND(hwnd, wparam, lparam):

            if lparam == 0 or lparam == self.toolbar_standard.hwnd or lparam == self.toolbar_formatting.hwnd:
                command_id = LOWORD(wparam)
                if command_id in self.COMMAND_MESSAGE_MAP:
                    self.COMMAND_MESSAGE_MAP[command_id]()
                    return FALSE

            notification_code = HIWORD(wparam)

            if lparam == self.rich_edit.hwnd:
                if notification_code == EN_CHANGE:
                    if self._filename:
                        self._is_dirty = self.rich_edit.send_message(EM_CANUNDO, 0, 0)
                    else:
                        self._is_dirty = self.rich_edit.send_message(WM_GETTEXTLENGTH, 0, 0) > 0
                    self._update_window_text()
                    self._check_if_has_text()

            elif lparam == self.combobox_font.hwnd and notification_code == CBN_SELCHANGE:
                self.action_set_font()

            elif lparam == self.combobox_fontsize.hwnd and notification_code == CBN_SELCHANGE:
                self.action_set_fontsize()

            return FALSE
        self.register_message_callback(WM_COMMAND, _on_WM_COMMAND)

        self.show()

        # only works after show
        self.rebar.send_message(RB_MAXIMIZEBAND, 1, 1)

        # only works after show
        rc = self.rich_edit.get_client_rect()
        rc.left += 15
        rc.top += 5
        rc.right -= 15
        rc.bottom -= 5
        self.rich_edit.send_message(EM_SETRECT, 0, byref(rc))

        self.rich_edit.set_focus()

        if len(sys.argv) > 1:
            self._load_file(sys.argv[1])

    ########################################
    #
    ########################################
    def _update_formatting(self):

        cf = CHARFORMATW()
        self.rich_edit.send_message(EM_GETCHARFORMAT, SCF_SELECTION, byref(cf))
        self.toolbar_formatting.send_message(TB_SETSTATE, IDM_BOLD,
                TBSTATE_ENABLED | TBSTATE_CHECKED if cf.dwEffects & CFE_BOLD else TBSTATE_ENABLED)
        self.toolbar_formatting.send_message(TB_SETSTATE, IDM_ITALIC,
                TBSTATE_ENABLED | TBSTATE_CHECKED if cf.dwEffects & CFE_ITALIC else TBSTATE_ENABLED)
        self.toolbar_formatting.send_message(TB_SETSTATE, IDM_UNDERLINE,
                TBSTATE_ENABLED | TBSTATE_CHECKED if cf.dwEffects & CFE_UNDERLINE else TBSTATE_ENABLED)

        fn = cf.szFaceName
        self._current_font[0] = fn
        if fn in self._fonts:
            self.combobox_font.send_message(CB_SETCURSEL, self._fonts.index(fn), 0)

        fs = cf.yHeight // 20
        self._current_font[1] = fs
        if fs in self._font_sizes:
            self.combobox_fontsize.send_message(CB_SETCURSEL, self._font_sizes.index(fs), 0)

        self._current_font[2] = 700 if cf.dwEffects & CFE_BOLD else 400
        self._current_font[3] = TRUE if cf.dwEffects & CFE_ITALIC else FALSE

        pf = self._current_paraformat2
        self.rich_edit.send_message(EM_GETPARAFORMAT, 0, byref(pf))

        for id in (IDM_ALIGN_LEFT, IDM_ALIGN_CENTER, IDM_ALIGN_RIGHT):
            self.toolbar_formatting.send_message(TB_SETSTATE, id,
                    TBSTATE_ENABLED | TBSTATE_CHECKED if id - IDM_ALIGN_LEFT + 1 == pf.wAlignment else TBSTATE_ENABLED)

        if pf.bLineSpacingRule == 5 and pf.dyLineSpacing in [20, 23, 30, 40]:
            id_line_spacing = [20, 23, 30, 40].index(pf.dyLineSpacing) + IDM_LINE_SPACING_1
        elif pf.bLineSpacingRule == 0:
            id_line_spacing = IDM_LINE_SPACING_1
        elif pf.bLineSpacingRule == 1:
            id_line_spacing = IDM_LINE_SPACING_15
        elif pf.bLineSpacingRule == 2:
            id_line_spacing = IDM_LINE_SPACING_2
        else:
            id_line_spacing = IDM_LINE_SPACING_115

        for i in range(IDM_LINE_SPACING_1, IDM_LINE_SPACING_2 + 1):
            user32.CheckMenuItem(self.h_menu, i, MF_BYCOMMAND | (MF_CHECKED if id_line_spacing == i else MF_UNCHECKED))

        self._current_bullet_style = pf.wNumbering
        self.toolbar_formatting.send_message(TB_SETSTATE, IDM_BULLET_STYLE,
                TBSTATE_ENABLED | TBSTATE_CHECKED if pf.wNumbering != 0 else TBSTATE_ENABLED)
        for i in range(PFN_UCROMAN + 1):
            user32.CheckMenuItem(self.h_menu, IDM_BULLET_STYLE_NONE + i, MF_BYCOMMAND | (MF_CHECKED if pf.wNumbering == i else MF_UNCHECKED))

        self._current_tabs = pf.rgxTabs[:pf.cTabCount]

    ########################################
    #
    ########################################
    def _create_statusbar(self):
        self.statusbar = StatusBar(self, parts=(0, 60), parts_right_aligned=True)
        self.statusbar.set_text('100%', STATUSBAR_PART_ZOOM)

    ########################################
    # https://learn.microsoft.com/en-us/windows/win32/controls/rebar-control-styles
    ########################################
    def _create_rebar(self):
        self.rebar = Rebar(
            self,
            style = WS_CHILD | WS_VISIBLE | WS_CLIPSIBLINGS | WS_CLIPCHILDREN | TBSTYLE_TOOLTIPS,
        )

        uxtheme = windll.uxtheme
        uxtheme.SetWindowTheme.argtypes = (HANDLE, LPCWSTR, LPCWSTR)
        uxtheme.SetWindowTheme(self.rebar.hwnd, '', '')

        self.toolbar_standard = self._add_toolbar(
            'Standard',
            (
                (_(IDS_NEW), IDM_NEW),
                (_(IDS_OPEN), IDM_OPEN),
                (_(IDS_SAVE), IDM_SAVE),
                (_(IDS_PRINT), IDM_PRINT),
                (_(IDS_FIND), IDM_FIND),
                (_(IDS_CUT), IDM_CUT),
                (_(IDS_COPY), IDM_COPY),
                (_(IDS_PASTE), IDM_PASTE),
                (_(IDS_UNDO), IDM_UNDO),
            ),
            [STD_FILENEW, STD_FILEOPEN, STD_FILESAVE, STD_PRINT, STD_FIND, STD_CUT, STD_COPY, STD_PASTE, STD_UNDO]
        )

        self.toolbar_standard.send_message(TB_LOADIMAGES, IDB_STD_SMALL_COLOR, HINST_COMMCTRL)

        self.toolbar_formatting = self._add_toolbar(
            'Formatting',
            (
                (_(IDS_BOLD), IDM_BOLD),
                (_(IDS_ITALIC), IDM_ITALIC),
                (_(IDS_UNDERLINE), IDM_UNDERLINE),
                (_(IDS_COLOR), IDM_COLOR),
                (_(IDS_ALIGN_LEFT), IDM_ALIGN_LEFT, BTNS_BUTTON, TBSTATE_ENABLED | TBSTATE_CHECKED),
                (_(IDS_ALIGN_CENTER), IDM_ALIGN_CENTER),
                (_(IDS_ALIGN_RIGHT), IDM_ALIGN_RIGHT),
                (_(IDS_BULLET_STYLE), IDM_BULLET_STYLE, BTNS_DROPDOWN, TBSTATE_ENABLED, IDM_BULLET_STYLE),
                (_(IDS_LINE_SPACING), IDM_LINE_SPACING, BTNS_WHOLEDROPDOWN, TBSTATE_ENABLED, IDM_LINE_SPACING),
            ),
            list(range(9)),
            user32.LoadBitmapW(HMOD_RESOURCES, MAKEINTRESOURCEW(IDB_TOOLBAR_FORMAT)),
            230
        )
        self.toolbar_formatting.send_message(TB_SETEXTENDEDSTYLE, 0, TBSTYLE_EX_DRAWDDARROWS)

        fonts = []
        def _enum_fonts(lpelfe, lpntme, FontType, lParam):
            if FontType > 1:
                fonts.append(lpelfe.contents.lfFaceName)
            return 1

        proc = FONTENUMPROCW(_enum_fonts)

        hdc = user32.GetDC(None)
        lf = LOGFONTW()
        lf.lfCharSet = ANSI_CHARSET  # DEFAULT_CHARSET
        lf.lfFaceName = ''
        lf.lfPitchAndFamily = 0
        res = gdi32.EnumFontFamiliesExW(hdc, byref(lf), proc, 0, 0)
        user32.ReleaseDC(None, hdc)

        self._fonts = sorted(fonts)

        self.combobox_font = ComboBox(
            self.toolbar_formatting,
            style = CBS_DROPDOWNLIST | WS_CHILD | WS_VISIBLE | WS_VSCROLL,
            left = 4, top = 2, width = 160, height = 450
        )
        self.combobox_font.set_font()

        for f in self._fonts:
            self.combobox_font.send_message(CB_ADDSTRING, 0, f)
        if self._current_font[0] in self._fonts:
            self.combobox_font.send_message(CB_SETCURSEL, self._fonts.index(self._current_font[0]), 0)

        self.combobox_fontsize = ComboBox(
            self.toolbar_formatting,
            style=CBS_DROPDOWNLIST | WS_CHILD | WS_VISIBLE,
            left = 172, top = 2, width = 50, height = 200
        )
        self.combobox_fontsize.set_font()
        self._font_sizes = [8, 9, 10, 11, 12, 14, 16, 18, 20, 22, 24, 26, 28, 36, 48, 72]
        for s in self._font_sizes:
            self.combobox_fontsize.send_message( CB_ADDSTRING, 0, str(s))
        if self._current_font[1] in self._font_sizes:
            self.combobox_fontsize.send_message(CB_SETCURSEL, self._font_sizes.index(self._current_font[1]), 0)

        if not self._show_toolbar:
            self.rebar.send_message(RB_SHOWBAND, 0, 0)
        if not self._show_formatbar:
            self.rebar.send_message(RB_SHOWBAND, 1, 0)

        rc = self.rebar.get_window_rect()
        self.rebar_height = rc.bottom - rc.top

    ########################################
    #
    ########################################
    def _add_toolbar(self, caption, toolbar_buttons, image_ids, h_bitmap=None, indent=0):

        toolbar = Toolbar(
            self,
            window_text = caption,
            style = WS_CHILD
                | WS_VISIBLE
                | WS_CLIPSIBLINGS
                | BTNS_AUTOSIZE
                | CCS_NODIVIDER
                | CCS_NOMOVEY
                | CCS_NOPARENTALIGN
                | CCS_NORESIZE
                | CCS_TOP
                | TBSTYLE_AUTOSIZE
                | TBSTYLE_TOOLTIPS
                | TBSTYLE_WRAPABLE
#                | TBSTYLE_FLAT
#                | TBSTYLE_TRANSPARENT
            ,
            ex_style = WS_EX_COMPOSITED | TBSTYLE_EX_HIDECLIPPEDBUTTONS,
        )

        num_buttons = len(toolbar_buttons)

        if h_bitmap:
            tb = TBADDBITMAP()
            tb.hInst = 0
            tb.nID = h_bitmap
            image_list_id = toolbar.send_message(TB_ADDBITMAP, num_buttons, byref(tb))

        tb_buttons = (TBBUTTON * num_buttons)()
        for (i, btn) in enumerate(toolbar_buttons):
            tb_buttons[i] = TBBUTTON(
                image_ids[i],
                btn[1],
                iString = btn[0],
                fsState = btn[3] if len(btn) > 3 else TBSTATE_ENABLED,
                fsStyle = btn[2] if len(btn) > 2 else BTNS_BUTTON,
            )

        # Add buttons
        toolbar.send_message(TB_ADDBUTTONS, num_buttons, tb_buttons)

        # Remove text from buttons
        toolbar.send_message(TB_SETMAXTEXTROWS, 0, 0)

        # Sets the indentation for the first button in a toolbar control.
        toolbar.send_message(TB_SETINDENT, indent, 0)

        # LOWORD specifies the horizontal padding, in pixels. The HIWORD specifies the vertical padding
        toolbar.send_message(TB_SETPADDING, 0, MAKELONG(10, 0))

        # LOWORD specifies the width, HIWORD specifies the height
        toolbar.send_message(TB_SETBUTTONSIZE, 0, MAKELONG(0, 25))

        # Get ideal width (for chevron)
        sz = SIZE()
        toolbar.send_message(TB_GETIDEALSIZE, FALSE, byref(sz)) # TRUE for height, FALSE for width
        ideal_size = sz.cx + indent

        # Initialize band info used by both bands.
        rbBand = REBARBANDINFOW()
        rbBand.fMask  = (
            RBBIM_CHILD         # hwndChild is valid.
            | RBBIM_TEXT        # lpText is valid.
            | RBBIM_STYLE       # fStyle is valid.
            | RBBIM_CHILDSIZE   # child size members are valid.
            | RBBIM_SIZE
            | RBBIM_IDEALSIZE   # otherwise no chevron
#            | RBBIM_COLORS
        )

        rbBand.hwndChild = toolbar.hwnd
        rbBand.lpText = caption

        rbBand.fStyle = RBBS_HIDETITLE | RBBS_TOPALIGN # | RBBS_VARIABLEHEIGHT  # RBBS_NOGRIPPER  | RBBS_CHILDEDGE #  | RBBS_USECHEVRON

        # Length of the band, in pixels. The default width should be set to some value wider than the text.
        rbBand.cx = ideal_size

        # Ideal width of the band, in pixels. If the band is maximized to the ideal width (see RB_MAXIMIZEBAND), the rebar control will attempt to make the band this width.
        rbBand.cxIdeal = ideal_size

        # Minimum width of the child window, in pixels. The band can't be sized smaller than this value.
        rbBand.cxMinChild = ideal_size

        # Minimum height of the child window, in pixels. The band can't be sized smaller than this value.
        rbBand.cyMinChild = REBAR_HEIGHT

        #  Initial height of the band, in pixels. This member is ignored unless the RBBS_VARIABLEHEIGHT style is specified.
        rbBand.cyChild = TOOLBAR_HEIGHT

        # Maximum height of the band, in pixels. This member is ignored unless the RBBS_VARIABLEHEIGHT style is specified.
        rbBand.cyMaxChild = TOOLBAR_HEIGHT

        # Add the band to the rebar
        self.rebar.send_message(RB_INSERTBANDW, -1, byref(rbBand))  # -1

        return toolbar

    ########################################
    #
    ########################################
    def _create_richedit(self):
        self.rich_edit = RichEdit(
            self,
            left = 0,
            top = self.rebar_height + 2,
            style = WS_VISIBLE | WS_CHILD | WS_TABSTOP | WS_VSCROLL | ES_MULTILINE | ES_AUTOVSCROLL | ES_WANTRETURN | ES_NOHIDESEL | ES_NOOLEDRAGDROP | (0 if self._word_wrap else WS_HSCROLL),
            ex_style = ES_EX_ZOOMABLE | WS_EX_ACCEPTFILES
        )

        self.rich_edit.set_font(*self._current_font)

        ########################################
        #
        ########################################
        def _on_WM_RBUTTONUP(hwnd, wparam, lparam):
            pt = POINT()
            user32.GetCursorPos(byref(pt))
            user32.TrackPopupMenuEx(self.h_menu_context, TPM_LEFTBUTTON, pt.x, pt.y, self.hwnd, 0)

        self.rich_edit.register_message_callback(WM_RBUTTONUP, _on_WM_RBUTTONUP)

        self.rich_edit.send_message(EM_SETTEXTMODE, TM_RICHTEXT, 0)
        self.rich_edit.send_message(EM_SETEVENTMASK, 0, ENM_CHANGE | ENM_SELCHANGE | ENM_DROPFILES)

        ex_style = user32.GetWindowLongW(self.rich_edit.hwnd, GWL_EXSTYLE)
        user32.SetWindowLongA(self.rich_edit.hwnd, GWL_EXSTYLE, ex_style & ~WS_EX_CLIENTEDGE)
        user32.SetWindowPos(self.rich_edit.hwnd, 0, 0,0, 0,0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_FRAMECHANGED)

        self.rich_edit.send_message(EM_SETTARGETDEVICE, 0, int(not self._word_wrap))
        self.rich_edit.send_message(EM_SETMODIFY, FALSE, 0)

    ########################################
    #
    ########################################
    def _load_file(self, filename):
        ext = os.path.splitext(filename)[1].lower()
        if ext in PANDOC_EXTENSIONS:
            tmp_rtf_file = os.path.join(os.environ['TMP'], '~tmp.rtf')
            if os.path.isfile(tmp_rtf_file):
                os.unlink(tmp_rtf_file)
            args = ['pandoc.exe', '--standalone', filename, '--resource-path', os.path.dirname(filename),
                    '-o', tmp_rtf_file]
            res = subprocess.run(args, shell=True, capture_output=True)
            if res.returncode != 0 or not os.path.isfile(tmp_rtf_file):
                self.statusbar.set_text(_(IDS_UNSUPPORTED_FILE))
                print(res.stderr.decode())
                return False
            with open(tmp_rtf_file, 'rb') as f:
                data = f.read()
            os.unlink(tmp_rtf_file)
        else:
            try:
                with open(filename, 'rb') as f:
                    data = f.read()
            except:
                show_message_box(
                    self.hwnd,
                    _(IDS_FILE_NOT_FOUND),
                    VER_PRODUCTNAME
                )
                self.rich_edit.set_focus()
                return False

        if data.startswith(b'{\\rtf1\\'):
            self._encoding_id, has_bom = ANSI, False
        else:
            self._encoding_id, has_bom = detect_encoding(data)

        if has_bom and self._encoding_id in (UTF_16_LE, UTF_16_BE):
            data = data[2:]

        text_buf = create_unicode_buffer(data.decode(ENCODINGS[self._encoding_id]))
        st = SETTEXTEX(0, CP_UNICODE)
        self.rich_edit.send_message(EM_SETTEXTEX, byref(st), text_buf)

        self._update_formatting()
        self._clear_undo_buffer()
        self._is_dirty = False
        self._filename = filename

        self._update_window_text()

        self.rich_edit.set_focus()

        return True

    ########################################
    # TODO
    ########################################
    def _save_file(self, filename):
        ext = os.path.splitext(filename)[1].lower()

        if ext == '.txt' or (ext not in DOC_EXTENSIONS and ext not in PANDOC_EXTENSIONS):
            res = show_message_box(
                self.hwnd,
                _(IDS_TEXT_ONLY_FORMAT),
                VER_PRODUCTNAME,
                MB_ICONWARNING | MB_YESNO
            )
            if res != IDYES:
                return

            text_len = self.rich_edit.send_message(WM_GETTEXTLENGTH, 0, 0) + 1
            text_buf = create_unicode_buffer(text_len)
            self.rich_edit.send_message(WM_GETTEXT, text_len, text_buf)

            with open(filename, 'w', newline='') as f:
                f.write(text_buf.value)
            return True

        # get RTF
        rtf_chunks = []
        def _editstreamcallback(dwCookie, pbBuff, cb, pcb):
            rtf_chunks.append(ctypes.string_at(pbBuff, cb))
            return 0
        es = EDITSTREAM()
        es.dwError = 0
        es.pfnCallback = EDITSTREAMCALLBACK(_editstreamcallback)
        self.rich_edit.send_message(EM_STREAMOUT, SF_RTF, byref(es))
        rtf = b''.join(rtf_chunks)

        if ext in PANDOC_EXTENSIONS:
            tmp_rtf_file = os.path.join(os.environ['TMP'], '~tmp.rtf')
            with open(tmp_rtf_file, 'wb') as f:
                f.write(rtf)

            args = ['pandoc.exe', tmp_rtf_file, '-o', os.path.basename(filename)]
            if ext in ('.md', '.htm', '.html'):
                image_dir = os.path.splitext(os.path.basename(filename))[0] + '_images'
                args += ['--extract-media', f'./{image_dir}']
            else:
                args += ['--standalone']

            target_dir = os.path.dirname(os.path.abspath(filename))
            res = subprocess.run(args, cwd=target_dir, shell=True, capture_output=True)
            os.unlink(tmp_rtf_file)
            if res.returncode != 0 or not os.path.isfile(filename):
                self.statusbar.set_text(_(IDS_UNKNOWN_ERROR))
                print(res.stderr.decode())
                return False
            #return self._load_file(filename)
        else:
            with open(filename, 'wb') as f:
                f.write(rtf)
        return True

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
        self.rich_edit.set_focus()
        if res == IDCANCEL:
            return False
        elif res == IDNO:
            return True
        elif res == IDYES:
            return self.action_save()

    ########################################
    #
    ########################################
    def _update_window_text(self):
        self.set_window_text('{}{} - {}'.format(
            '*' if self._is_dirty else '',
            os.path.basename(self._filename) if self._filename else _(IDS_UNTITLED),
            VER_PRODUCTNAME
        ))

    ########################################
    # Load saved state from registry
    ########################################
    def _load_state(self):
        if USE_REGISTRY:
            settings_dict = settings_load_reg(VER_COMPANY, VER_PRODUCTNAME)
        else:
            settings_dict = settings_load_file(os.path.join(APP_DIR, f'{VER_PRODUCTNAME}.cfg'))
        try:
            left, top, width, height = eval(settings_dict.get('WinRect'))
        except:
            left, top, width, height = CW_USEDEFAULT, CW_USEDEFAULT, CW_USEDEFAULT, CW_USEDEFAULT

        self._word_wrap = bool(settings_dict.get('WordWrap', 1))
        self._show_toolbar = bool(settings_dict.get('ShowToolBar', 1))
        self._show_formatbar = bool(settings_dict.get('ShowFormatBar', 1))
        self._show_statusbar = bool(settings_dict.get('ShowStatusBar', 1))

        try:
            self._current_font = eval(settings_dict.get('Font'))
        except:
            self._current_font = ['Consolas', 11, 400, FALSE, FALSE]

        return left, top, width, height

    ########################################
    # Save state to registry
    ########################################
    def _save_state(self):
        self.show(SW_RESTORE)
        rc = self.get_window_rect()
        setttings_dict = {
            'WinRect': (rc.left, rc.top, rc.right - rc.left, rc.bottom - rc.top),
            'WordWrap': self._word_wrap,
            'ShowToolBar': self._show_toolbar,
            'ShowFormatBar': self._show_formatbar,
            'ShowStatusBar': self._show_statusbar,
            'Font': self._current_font,
        }
        if USE_REGISTRY:
            settings_save_reg(VER_COMPANY, VER_PRODUCTNAME, setttings_dict)
        else:
            settings_save_file(os.path.join(APP_DIR, f'{VER_PRODUCTNAME}.cfg'), setttings_dict)

    ########################################
    #
    ########################################
    def _find(self, silent = False):

        sel_start, sel_end = DWORD(), DWORD()
        self.rich_edit.send_message(EM_GETSEL, byref(sel_start), byref(sel_end))

        # If the cpMin and cpMax members are equal, the range is empty. The range includes everything if cpMin is 0 and cpMax is –1.
        ftw = FINDTEXTW()
        ftw.lpstrText = self._fr.lpstrFindWhat
        if self._fr.Flags & FR_DOWN:
            ftw.chrg.cpMin = sel_end.value
            ftw.chrg.cpMax = -1
        else:
            ftw.chrg.cpMin = sel_start.value
            ftw.chrg.cpMax = 0

        flags = 0
        if self._fr.Flags & FR_DOWN:
            flags |= FR_DOWN
        if self._fr.Flags & FR_MATCHCASE:
            flags |= FR_MATCHCASE
        if self._fr.Flags & FR_WHOLEWORD:
            flags |= FR_WHOLEWORD

        pos = self.rich_edit.send_message(EM_FINDTEXTW, flags, byref(ftw))  # -1 = not found

        if pos > -1:
            self.rich_edit.send_message(EM_SETSEL, pos, pos + len(self._fr.lpstrFindWhat))

        elif self._fr.Flags & FR_WRAPAROUND:
            if self._fr.Flags & FR_DOWN:
                ftw.chrg.cpMin = 0
                ftw.chrg.cpMax = sel_start.value
            else:
                ftw.chrg.cpMin = self.rich_edit.send_message(WM_GETTEXTLENGTH, 0, 0)
                ftw.chrg.cpMax = 0

            pos = self.rich_edit.send_message(EM_FINDTEXTW, flags, byref(ftw))
            if pos > -1:
                self.rich_edit.send_message(EM_SETSEL, pos, pos + len(self._fr.lpstrFindWhat))
        if pos < 0 and not silent:
            show_message_box(self.hwnd, _(IDS_SEARCH_FINISHED).format(VER_PRODUCTNAME), VER_PRODUCTNAME)
            # show_message_box(self.hwnd, _(IDS_CANNOT_FIND).format(self._fr.lpstrFindWhat), VER_PRODUCTNAME)
        return pos > -1

    ########################################
    # if current selection is search term, replace and find next result.
    # otherwise just find next result.
    ########################################
    def _replace(self):
        sel_start, sel_end = DWORD(), DWORD()
        self.rich_edit.send_message(EM_GETSEL, byref(sel_start), byref(sel_end))
        buf = create_unicode_buffer(sel_end.value - sel_start.value)
        self.rich_edit.send_message(EM_GETSELTEXT, 0, buf)
        if buf.value == self._fr.lpstrFindWhat:
            self.rich_edit.send_message(EM_REPLACESEL, TRUE, self._fr.lpstrReplaceWith)
        self._find()

    ########################################
    #
    ########################################
    def _replace_all(self):
        while self._find(silent = True):
            self.rich_edit.send_message(EM_REPLACESEL, TRUE, self._fr.lpstrReplaceWith)

    ########################################
    #
    ########################################
    def _check_if_has_text(self):
        text_len = self.rich_edit.send_message(WM_GETTEXTLENGTH, 0, 0)
        # enable/disable menu items
        flag = MF_BYCOMMAND | (MF_ENABLED if text_len > 0 else MF_GRAYED)
        for item_id in (IDM_FIND, IDM_FIND_NEXT, IDM_REPLACE):
            user32.EnableMenuItem(self.h_menu, item_id, flag)

    ########################################
    #
    ########################################
    def _check_if_text_selected(self):
        char_pos_start, char_pos_end = DWORD(), DWORD()
        self.rich_edit.send_message(EM_GETSEL, byref(char_pos_start), byref(char_pos_end))
        # enable/disable menu items
        flag = MF_BYCOMMAND | (MF_ENABLED if char_pos_end.value > char_pos_start.value else MF_GRAYED)
        for item_id in (IDM_CUT, IDM_COPY, IDM_CLEAR):
            user32.EnableMenuItem(self.h_menu, item_id, flag)

    ########################################
    #
    ########################################
    def _clear_undo_buffer(self):
        self.rich_edit.send_message(EM_SETUNDOLIMIT, 0, 0)
        self.rich_edit.send_message(EM_SETUNDOLIMIT, 100, 0)

    ########################################
    #
    ########################################
    def _apply_bullet_style(self):
        pf = PARAFORMAT2()
        pf.dwMask = PFM_NUMBERING | PFM_NUMBERINGSTART
        pf.wNumbering = self._current_bullet_style
        pf.wNumberingStart = 1
        self.rich_edit.send_message(EM_SETPARAFORMAT, 0, byref(pf))
        # update toolbar button
        self.toolbar_formatting.send_message(TB_SETSTATE, IDM_BULLET_STYLE,
                TBSTATE_ENABLED | TBSTATE_CHECKED if self._current_bullet_style else TBSTATE_ENABLED)
        # update menu
        for i in range(PFN_UCROMAN + 1):
            check_state = MF_CHECKED if i == self._current_bullet_style else MF_UNCHECKED
            user32.CheckMenuItem(self.h_menu, IDM_BULLET_STYLE_NONE + i, MF_BYCOMMAND | check_state)

    ########################################
    #
    ########################################
    def action_new(self):
        if not self._handle_dirty():
            return
        self._filename = None
        self._is_dirty = False
        self.rich_edit.send_message(WM_SETTEXT, 0, create_unicode_buffer(''))
        self._update_window_text()
        self.rich_edit.set_focus()

    ########################################
    #
    ########################################
    def action_open(self, filename=None):
        if not self._handle_dirty():
            return
        if filename is None:
            if HAS_PANDOC:
                filename = show_open_file_dialog(
                    self.hwnd,
                    default_extension = '.rtf',
                    filter_string = (
                        f'{_(IDS_ALL_DOCUMENTS)}\0*.rtf;*.txt;*.md;*.docx;*.odt;*.htm;*.html;*.epub\0'
                        'RTF (*.rtf)\0*.rtf\0'
                        'TXT (*.txt)\0*.txt\0'
                        'Markdown (*.md)\0*.md\0'
                        'DOCX (*.docx)\0*.docx\0'
                        'ODT (*.odt)\0*.odt\0'
                        'HTML (*.htm;*html)\0*.htm;*.html\0'
                        'EPUB (*.epub)\0*.epub\0'
                        f'{_(IDS_ALL_FILES)} (*.*)\0*.*\0'
                        '\0'
                    )
                )
            else:
                filename = show_open_file_dialog(
                    self.hwnd,
                    default_extension = '.rtf',
                    filter_string = (
                        f'{_(IDS_ALL_DOCUMENTS)}\0*.rtf;*.txt\0'
                        'RTF (*.rtf)\0*.rtf\0'
                        'TXT (*.txt)\0*.txt\0'
                        f'{_(IDS_ALL_FILES)} (*.*)\0*.*\0'
                        '\0'
                    )
                )
        if filename:
            self._load_file(filename)

    ########################################
    #
    ########################################
    def action_save(self):
        if not self._filename:
            return self.action_save_as()
        if not self._save_file(self._filename):
            return False
        self._is_dirty = False
        self._update_window_text()
        return True

    ########################################
    #
    ########################################
    def action_save_as(self):
        if HAS_PANDOC:
            filename = show_save_file_dialog(
                self.hwnd,
                default_extension = '.rtf',
                filter_string = (
                    'RTF (*.rtf)\0*.rtf\0'
                    'TXT (*.txt)\0*.txt\0'
                    'Markdown (*.md)\0*.md\0'
                    'DOCX (*.docx)\0*.docx\0'
                    'ODT (*.odt)\0*.odt\0'
                    'HTML (*.htm;*html)\0*.htm;*.html\0'
                    'EPUB (*.epub)\0*.epub\0'
                    f'{_(IDS_ALL_FILES)} (*.*)\0*.*\0'
                    '\0'
                ),
                initial_path = self._filename if self._filename else ''
            )
        else:
            filename = show_save_file_dialog(
                self.hwnd,
                default_extension = '.rtf',
                filter_string = (
                    'RTF (*.rtf)\0*.rtf\0'
                    'TXT (*.txt)\0*.txt\0'
                    f'{_(IDS_ALL_FILES)} (*.*)\0*.*\0'
                    '\0'
                ),
                initial_path = self._filename if self._filename else ''
            )

        if not filename or not self._save_file(filename):
            return False
        self._filename = filename
        self._is_dirty = False
        self._update_window_text()
        return True

    ########################################
    #
    ########################################
    def action_print(self):
        pd = PRINTDLGW()
        pd.Flags = PD_RETURNDC
        ok = comdlg32.PrintDlgW(byref(pd))
        if not ok:
            return False

        hdc = pd.hDC
        di = DOCINFOW()

        di.lpszDocName = self._filename or _(IDS_UNTITLED)

        job_id = gdi32.StartDocW(hdc, byref(di))
        if job_id <= 0:
            return False

        fr = FORMATRANGE()
        fr.hdc       = hdc
        fr.hdcTarget = hdc

        # Set page rect to physical page size in twips.
        fr.rcPage.right = cm_to_twips(self._psd.ptPaperSize.x / 1000)
        fr.rcPage.bottom = cm_to_twips(self._psd.ptPaperSize.y / 1000)

        fr.rc.left = cm_to_twips(self._psd.rtMargin.left / 1000)
        fr.rc.right = fr.rcPage.right - cm_to_twips(self._psd.rtMargin.right / 1000)
        fr.rc.top = cm_to_twips(self._psd.rtMargin.top / 1000)
        fr.rc.bottom = fr.rcPage.bottom - cm_to_twips(self._psd.rtMargin.bottom / 1000)

        # Select the entire contents.
        self.rich_edit.send_message(EM_SETSEL, 0, -1)
        # Get the selection into a CHARRANGE.
        self.rich_edit.send_message(EM_EXGETSEL, 0, byref(fr.chrg))

        fSuccess = True

        # Print successive pages.
        while fr.chrg.cpMin < fr.chrg.cpMax and fSuccess:
            fSuccess = gdi32.StartPage(hdc) > 0
            if not fSuccess:
                break
            cpMin = self.rich_edit.send_message(EM_FORMATRANGE, TRUE, byref(fr))
            if cpMin <= fr.chrg.cpMin:
                fSuccess = False
                break
            fr.chrg.cpMin = cpMin
            fSuccess = gdi32.EndPage(hdc) > 0

        self.rich_edit.send_message(EM_FORMATRANGE, FALSE, 0)

        if fSuccess:
            gdi32.EndDoc(hdc)
        else:
            gdi32.AbortDoc(hdc)

        return fSuccess

    ########################################
    #
    ########################################
    def action_page_setup(self):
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
    def quit(self, *args):
        if not self._handle_dirty():
            return 1
        self._save_state()
        super().quit()

    ########################################
    #
    ########################################
    def action_undo(self):
        self.rich_edit.send_message(EM_UNDO, 0, 0)

    ########################################
    #
    ########################################
    def action_redo(self):
        self.rich_edit.send_message(EM_REDO, 0, 0)

    ########################################
    #
    ########################################
    def action_cut(self):
        self.rich_edit.send_message(WM_CUT, 0, 0)

    ########################################
    #
    ########################################
    def action_copy(self):
        self.rich_edit.send_message(WM_COPY, 0, 0)

    ########################################
    #
    ########################################
    def action_paste(self):
        self.rich_edit.send_message(WM_PASTE, 0, 0)

    ########################################
    #
    ########################################
    def action_clear(self):
        self.rich_edit.send_message(WM_CLEAR, 0, 0)

    ########################################
    #
    ########################################
    def action_select_all(self):
        self.rich_edit.send_message(EM_SETSEL, 0, -1)

    ########################################
    # WS_HSCROLL can't be changed after edit control was created, so the control needs to be replaced.
    # (MS Notepad does the same thing).
    ########################################
    def action_toggle_word_wrap(self):
        self._word_wrap = not self._word_wrap
        user32.CheckMenuItem(self.h_menu, IDM_WORD_WRAP,
            MF_BYCOMMAND | (MF_CHECKED if self._word_wrap else MF_UNCHECKED))
        style = user32.GetWindowLongA(self.rich_edit.hwnd, GWL_STYLE)
        if self._word_wrap:
            style &= ~WS_HSCROLL
        else:
            style |= WS_HSCROLL
        user32.SetWindowLongA(self.rich_edit.hwnd, GWL_STYLE, style)
        self.rich_edit.set_window_pos(flags = SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_FRAMECHANGED)
        self.rich_edit.send_message(EM_SETTARGETDEVICE, 0, int(not self._word_wrap))

    ########################################
    #
    ########################################
    def action_toggle_toolbar(self):
        self._show_toolbar = not self._show_toolbar
        user32.CheckMenuItem(self.h_menu, IDM_TOOLBAR, MF_BYCOMMAND | (MF_CHECKED if self._show_toolbar else MF_UNCHECKED))
        self.rebar.send_message(RB_SHOWBAND, 0, int(self._show_toolbar))

    ########################################
    #
    ########################################
    def action_toggle_formatbar(self):
        self._show_formatbar = not self._show_formatbar
        user32.CheckMenuItem(self.h_menu, IDM_FORMAT_BAR, MF_BYCOMMAND | (MF_CHECKED if self._show_formatbar else MF_UNCHECKED))
        self.rebar.send_message(RB_SHOWBAND, 1, int(self._show_formatbar))

    ########################################
    #
    ########################################
    def action_toggle_statusbar(self):
        self._show_statusbar = not self._show_statusbar
        user32.CheckMenuItem(self.h_menu, IDM_STATUS_BAR, MF_BYCOMMAND | (MF_CHECKED if self._show_statusbar else MF_UNCHECKED))
        self.statusbar.show(SW_SHOW if self._show_statusbar else SW_HIDE)
        rc = self.get_client_rect()
        width, height = rc.right - rc.left, rc.bottom - rc.top
        self.rich_edit.set_window_pos(0, self.rebar_height + 2, width, height - self.rebar_height -
                (self.statusbar.height if self._show_statusbar else 0) - 2)

    ########################################
    #
    ########################################
    def action_insert_date_time(self):
        date_str = time.strftime('%X %x')
        self.rich_edit.send_message(EM_REPLACESEL, 1, create_unicode_buffer(date_str))

    ########################################
    #
    ########################################
    def action_font(self):
        font = show_font_dialog(self.hwnd, *self._current_font)
        self.rich_edit.set_focus()
        if font is None:
            return
        self._current_font = font
        cf = CHARFORMATW()
        cf.dwMask = CFM_FACE | CFM_SIZE | CFM_BOLD | CFM_ITALIC #| CFM_UNDERLINE
        cf.szFaceName = font[0]
        cf.yHeight = font[1] * 20  # Character height, in twips (1/1440 of an inch or 1/20 of a printer's point).
        cf.dwEffects = (CFE_BOLD if font[2] > 400 else 0) | (CFE_ITALIC if font[3] else 0) #| (CFE_UNDERLINE if font[4] else 0)

        self.rich_edit.send_message(EM_SETCHARFORMAT, SCF_SELECTION, byref(cf))
        self.combobox_font.send_message(CB_SETCURSEL, self._fonts.index(font[0]), 0)
        if font[1] in self._font_sizes:
            self.combobox_fontsize.send_message(CB_SETCURSEL, self._font_sizes.index(font[1]), 0)
        else:
            idx = sorted(self._font_sizes + [font[1]]).index(font[1])
            self.combobox_fontsize.send_message(CB_INSERTSTRING, idx, str(font[1]))
            self.combobox_fontsize.send_message(CB_SETCURSEL, idx, 0)

    ########################################
    #
    ########################################
    def action_color(self):
        cf = CHARFORMATW()
        cf.dwMask = CFM_COLOR
        self.rich_edit.send_message(EM_GETCHARFORMAT, SCF_SELECTION, byref(cf))
        cr = show_color_dialog(self.hwnd, initial_color = cf.crTextColor)
        self.rich_edit.set_focus()
        if cr is None:
            return
        cf = CHARFORMATW()
        cf.dwMask = CFM_COLOR
        cf.crTextColor = cr
        self.rich_edit.send_message(EM_SETCHARFORMAT, SCF_SELECTION, byref(cf))

    ########################################
    #
    ########################################
    def action_zoom_in(self):
        self._zoom += 10
        self.rich_edit.send_message(EM_SETZOOM, self._zoom, 100)
        self.statusbar.set_text(f'{self._zoom}%', STATUSBAR_PART_ZOOM)

    ########################################
    #
    ########################################
    def action_zoom_out(self):
        if self._zoom <= 10:
            return
        self._zoom -= 10
        self.rich_edit.send_message(EM_SETZOOM, self._zoom, 100)
        self.statusbar.set_text(f'{self._zoom}%', STATUSBAR_PART_ZOOM)

    ########################################
    #
    ########################################
    def action_restore_default_zoom(self):
        self._zoom = 100
        self.rich_edit.send_message(EM_SETZOOM, 1, 1)
        self.statusbar.set_text('100%', STATUSBAR_PART_ZOOM)

    ########################################
    #
    ########################################
    def action_about(self):
        show_message_box(
            self.hwnd,
            _(IDS_ABOUT_TEXT).format(VER_PRODUCTNAME, VER_MAJORVERSION, VER_MINORVERSION),
            _(IDS_ABOUT_CAPTION).format(VER_PRODUCTNAME)
        )
        self.rich_edit.set_focus()

    ########################################
    #
    ########################################
    def action_set_font(self):
        idx = self.combobox_font.send_message(CB_GETCURSEL, 0, 0)
        fn = self._fonts[idx]
        cf = CHARFORMATW()
        cf.dwMask = CFM_FACE
        cf.szFaceName = fn
        self.rich_edit.send_message(EM_SETCHARFORMAT, SCF_SELECTION, byref(cf))
        self.rich_edit.set_focus()

    ########################################
    #
    ########################################
    def action_set_fontsize(self):
        idx = self.combobox_fontsize.send_message(CB_GETCURSEL, 0, 0)
        fs = self._font_sizes[idx]
        cf = CHARFORMATW()
        cf.dwMask = CFM_SIZE
        cf.yHeight = fs * 20
        self.rich_edit.send_message(EM_SETCHARFORMAT, SCF_SELECTION, byref(cf))
        self.rich_edit.set_focus()

    ########################################
    #
    ########################################
    def action_toggle_bold(self):
        cf = CHARFORMATW()
        cf.dwMask = CFM_BOLD
        s = self.toolbar_formatting.send_message(TB_GETSTATE, IDM_BOLD, 0)
        if s & TBSTATE_CHECKED:
            s &= ~TBSTATE_CHECKED
            cf.dwEffects = 0
        else:
            s |= TBSTATE_CHECKED
            cf.dwEffects = CFE_BOLD
        self.toolbar_formatting.send_message(TB_SETSTATE, IDM_BOLD, s)
        self.rich_edit.send_message(EM_SETCHARFORMAT, SCF_SELECTION, byref(cf))
        self.rich_edit.set_focus()

    ########################################
    #
    ########################################
    def action_toggle_italic(self):
        cf = CHARFORMATW()
        cf.dwMask = CFM_ITALIC
        s = self.toolbar_formatting.send_message(TB_GETSTATE, IDM_ITALIC, 0)
        if s & TBSTATE_CHECKED:
            s &= ~TBSTATE_CHECKED
            cf.dwEffects = 0
        else:
            s |= TBSTATE_CHECKED
            cf.dwEffects = CFE_ITALIC
        self.toolbar_formatting.send_message(TB_SETSTATE, IDM_ITALIC, s)
        self.rich_edit.send_message(EM_SETCHARFORMAT, SCF_SELECTION, byref(cf))
        self.rich_edit.set_focus()

    ########################################
    #
    ########################################
    def action_toggle_underline(self):
        cf = CHARFORMATW()
        cf.dwMask = CFM_UNDERLINE
        s = self.toolbar_formatting.send_message(TB_GETSTATE, IDM_UNDERLINE, 0)
        if s & TBSTATE_CHECKED:
            s &= ~TBSTATE_CHECKED
            cf.dwEffects = 0
        else:
            s |= TBSTATE_CHECKED
            cf.dwEffects = CFE_UNDERLINE
        self.toolbar_formatting.send_message(TB_SETSTATE, IDM_UNDERLINE, s)
        self.rich_edit.send_message(EM_SETCHARFORMAT, SCF_SELECTION, byref(cf))
        self.rich_edit.set_focus()

    ########################################
    #
    ########################################
    def action_set_alignment(self, alignment):
        for id in (IDM_ALIGN_LEFT, IDM_ALIGN_CENTER, IDM_ALIGN_RIGHT):
            self.toolbar_formatting.send_message(TB_SETSTATE, id,
                    TBSTATE_ENABLED | TBSTATE_CHECKED if id - IDM_ALIGN_LEFT + 1 == alignment else TBSTATE_ENABLED)
        pf = PARAFORMAT()
        pf.dwMask = PFM_ALIGNMENT
        pf.wAlignment = alignment
        self._current_paraformat2.wAlignment = alignment
        self.rich_edit.send_message(EM_SETPARAFORMAT, 0, byref(pf))
        self.rich_edit.set_focus()

    ########################################
    #
    ########################################
    def action_set_line_spacing(self, line_spacing):
        pf = PARAFORMAT2()
        pf.dwMask = PFM_LINESPACING
        pf.bLineSpacingRule = 5
        pf.dyLineSpacing = [20, 23, 30, 40][line_spacing - IDM_LINE_SPACING_1]
        self.rich_edit.send_message(EM_SETPARAFORMAT, 0, byref(pf))
        # Update menus
        for i in range(PFN_UCROMAN + 1):
            user32.CheckMenuItem(self.h_menu, IDM_LINE_SPACING_1 + i, MF_BYCOMMAND | (MF_CHECKED if i == line_spacing else MF_UNCHECKED))
        self.rich_edit.set_focus()

    ########################################
    #
    ########################################
    def action_toggle_bullets(self):
        self._current_bullet_style = 0 if self._current_bullet_style else self._last_bullet_style
        self._apply_bullet_style()

    ########################################
    #
    ########################################
    def action_set_bullet_style(self, bullet_style):
        self._current_bullet_style = bullet_style
        if bullet_style:
            self._last_bullet_style = bullet_style
        self._apply_bullet_style()

    ########################################
    #
    ########################################
    def action_paragraph(self):

        def _dialog_proc_paragraph(hwnd, msg, wparam, lparam):

            if msg == WM_INITDIALOG:
                pf = self._current_paraformat2

                hwnd_edit = user32.GetDlgItem(hwnd, ID_LEFT)
                user32.SetWindowTextW(hwnd_edit, f'{round(twips_to_cm(pf.dxOffset + pf.dxStartIndent), 2)} cm')

                hwnd_edit = user32.GetDlgItem(hwnd, ID_RIGHT)
                user32.SetWindowTextW(hwnd_edit, f'{round(twips_to_cm(pf.dxRightIndent), 2)} cm')

                hwnd_edit = user32.GetDlgItem(hwnd, ID_FIRST_LINE)
                user32.SetWindowTextW(hwnd_edit, f'{round(-twips_to_cm(pf.dxOffset), 2)} cm')

                hwnd_edit = user32.GetDlgItem(hwnd, ID_SPACING_ABOVE)
                user32.SetWindowTextW(hwnd_edit, f'{round(twips_to_cm(pf.dySpaceBefore), 2)} cm')

                hwnd_edit = user32.GetDlgItem(hwnd, ID_SPACING_BELOW)
                user32.SetWindowTextW(hwnd_edit, f'{round(twips_to_cm(pf.dySpaceAfter), 2)} cm')

                hwnd_combo = user32.GetDlgItem(hwnd, ID_ALIGNMENT)
                user32.SendMessageW(hwnd_combo, CB_ADDSTRING, 0, _(IDS_LEFT))
                user32.SendMessageW(hwnd_combo, CB_ADDSTRING, 0, _(IDS_RIGHT))
                user32.SendMessageW(hwnd_combo, CB_ADDSTRING, 0, _(IDS_CENTER))
                user32.SendMessageW(hwnd_combo, CB_SETCURSEL, self._current_paraformat2.wAlignment - 1, 0)

            elif msg == WM_COMMAND:
                control_id = LOWORD(wparam)
                command = HIWORD(wparam)

                if command == BN_CLICKED:
                    if control_id == IDOK:
                        pf = self._current_paraformat2  # PARAFORMAT2()

                        pf.dwMask = PFM_OFFSET | PFM_RIGHTINDENT | PFM_STARTINDENT | PFM_ALIGNMENT | PFM_SPACEBEFORE | PFM_SPACEAFTER

                        buf = create_unicode_buffer(32)

                        hwnd_edit = user32.GetDlgItem(hwnd, ID_LEFT)
                        user32.GetWindowTextW(hwnd_edit, buf, 32)
                        v_left = float(buf.value.split(' ')[0])

                        hwnd_edit = user32.GetDlgItem(hwnd, ID_RIGHT)
                        user32.GetWindowTextW(hwnd_edit, buf, 32)
                        v_right = float(buf.value.split(' ')[0])

                        hwnd_edit = user32.GetDlgItem(hwnd, ID_FIRST_LINE)
                        user32.GetWindowTextW(hwnd_edit, buf, 32)
                        v_first = float(buf.value.split(' ')[0])

                        pf.dxOffset = -cm_to_twips(v_first)
                        pf.dxRightIndent = cm_to_twips(v_right)
                        pf.dxStartIndent = cm_to_twips(v_left + v_first)

                        hwnd_edit = user32.GetDlgItem(hwnd, ID_SPACING_ABOVE)
                        user32.GetWindowTextW(hwnd_edit, buf, 32)
                        v_before = float(buf.value.split(' ')[0])

                        hwnd_edit = user32.GetDlgItem(hwnd, ID_SPACING_BELOW)
                        user32.GetWindowTextW(hwnd_edit, buf, 32)
                        v_after = float(buf.value.split(' ')[0])

                        pf.dySpaceBefore = cm_to_twips(v_before)
                        pf.dySpaceAfter = cm_to_twips(v_after)

                        hwnd_combo = user32.GetDlgItem(hwnd, ID_ALIGNMENT)
                        idx = user32.SendMessageW(hwnd_combo, CB_GETCURSEL, 0, 0)
                        pf.wAlignment = idx + 1

                        self.rich_edit.send_message(EM_SETPARAFORMAT, 0, byref(pf))

                        # For some reason pure alignment change does not trigger EN_CHANGE,
                        # so we have to update the toolbar buttons manually
                        for id in (IDM_ALIGN_LEFT, IDM_ALIGN_CENTER, IDM_ALIGN_RIGHT):
                            self.toolbar_formatting.send_message(TB_SETSTATE, id,
                                    TBSTATE_ENABLED | TBSTATE_CHECKED if id - IDM_ALIGN_LEFT + 1 == pf.wAlignment else TBSTATE_ENABLED)

                        user32.EndDialog(hwnd, IDOK)

                    elif control_id == IDCANCEL:
                        user32.EndDialog(hwnd, IDCANCEL)

            elif msg == WM_CLOSE:
                self.rich_edit.set_focus()

            return FALSE

        user32.DialogBoxParamW(
            HMOD_RESOURCES,
            MAKEINTRESOURCEW(IDD_PARAGRAPH),
            self.hwnd,
            WNDPROC(_dialog_proc_paragraph),
            0
        )

    ########################################
    #
    ########################################
    def action_tabs(self):

        def _dialog_proc_tabs(hwnd, msg, wparam, lparam):

            if msg == WM_INITDIALOG:
                hwnd_combo = user32.GetDlgItem(hwnd, ID_TAB_STOP_POSITION)
                for t in self._current_tabs:
                    user32.SendMessageW(hwnd_combo, CB_ADDSTRING, 0, f'{round(twips_to_cm(t), 2)} cm')

                hwnd_btn_set = user32.GetDlgItem(hwnd, ID_SET)
                user32.EnableWindow(hwnd_btn_set, 0)

                hwnd_btn_clear = user32.GetDlgItem(hwnd, ID_CLEAR)
                user32.EnableWindow(hwnd_btn_clear, 0)

                hwnd_btn_clear_all = user32.GetDlgItem(hwnd, ID_CLEAR_ALL)
                user32.EnableWindow(hwnd_btn_clear_all, int(len(self._current_tabs) > 0))

            elif msg == WM_COMMAND:
                control_id = LOWORD(wparam)
                command = HIWORD(wparam)

                if command == BN_CLICKED:
                    if control_id == IDOK:
                        hwnd_combo = user32.GetDlgItem(hwnd, ID_TAB_STOP_POSITION)
                        cnt = user32.SendMessageW(hwnd_combo, CB_GETCOUNT, 0, 0)
                        buf = create_unicode_buffer(16)
                        self._current_tabs = []
                        for i in range(cnt):
                            user32.SendMessageW(hwnd_combo, CB_GETLBTEXT, i, buf)
                            v = float(buf.value.split(' ')[0])
                            self._current_tabs.append(cm_to_twips(v))

                        tabs = self._current_tabs + [0] * (MAX_TAB_STOPS - len(self._current_tabs))
                        pf = PARAFORMAT()
                        pf.dwMask = PFM_TABSTOPS
                        pf.cTabCount = cnt
                        pf.rgxTabs = (LONG * MAX_TAB_STOPS)(*tabs) # LONG * MAX_TAB_STOPS
                        self.rich_edit.send_message(EM_SETPARAFORMAT, 0, byref(pf))
                        user32.EndDialog(hwnd, IDOK)

                    elif control_id == IDCANCEL:
                        user32.EndDialog(hwnd, IDCANCEL)

                    elif control_id == ID_SET:
                        hwnd_combo = user32.GetDlgItem(hwnd, ID_TAB_STOP_POSITION)
                        buf = create_unicode_buffer(32)
                        user32.GetWindowTextW(hwnd_combo, buf, 32)

                        # TODO: check if its numeric

                        user32.SendMessageW(hwnd_combo, CB_ADDSTRING, 0, buf.value)

                    elif control_id == ID_CLEAR_ALL:
                        hwnd_combo = user32.GetDlgItem(hwnd, ID_TAB_STOP_POSITION)
                        user32.SendMessageW(hwnd_combo, CB_RESETCONTENT, 0, 0)
                        hwnd_btn_set = user32.GetDlgItem(hwnd, ID_SET)
                        user32.EnableWindow(hwnd_btn_set, 0)

                        hwnd_btn_clear = user32.GetDlgItem(hwnd, ID_CLEAR)
                        user32.EnableWindow(hwnd_btn_clear, 0)

                    elif control_id == ID_CLEAR:
                        hwnd_combo = user32.GetDlgItem(hwnd, ID_TAB_STOP_POSITION)
                        idx = user32.SendMessageW(hwnd_combo, CB_GETCURSEL, 0, 0)
                        user32.SendMessageW(hwnd_combo, CB_DELETESTRING, idx, 0)

                        if user32.SendMessageW(hwnd_combo, CB_GETCOUNT, 0, 0) == 0:
                            user32.SetWindowTextW(hwnd_combo, '')
                            hwnd_btn_set = user32.GetDlgItem(hwnd, ID_SET)
                            user32.EnableWindow(hwnd_btn_set, 0)
                            hwnd_btn_clear = user32.GetDlgItem(hwnd, ID_CLEAR)
                            user32.EnableWindow(hwnd_btn_clear, 0)
                            hwnd_btn_clear_all = user32.GetDlgItem(hwnd, ID_CLEAR_ALL)
                            user32.EnableWindow(hwnd_btn_clear_all, 0)

                elif command == CBN_EDITCHANGE:
                    buf = create_unicode_buffer(32)
                    user32.GetWindowTextW(lparam, buf, 32)
                    hwnd_btn_set = user32.GetDlgItem(hwnd, ID_SET)
                    user32.EnableWindow(hwnd_btn_set, int(len(buf.value) > 0))

                elif command == CBN_SELCHANGE:
                    hwnd_btn_clear = user32.GetDlgItem(hwnd, ID_CLEAR)
                    user32.EnableWindow(hwnd_btn_clear, 1)

            elif msg == WM_CLOSE:
                self.rich_edit.set_focus()

            return FALSE

        user32.DialogBoxParamW(
            HMOD_RESOURCES,
            MAKEINTRESOURCEW(IDD_TABS),
            self.hwnd,
            WNDPROC(_dialog_proc_tabs),
            0
        )

    ########################################
    #
    ########################################
    def action_find(self):
        if self._hwnd_find and user32.IsWindow(self._hwnd_find):
            user32.SetActiveWindow(self._hwnd_find)
            return

        if self._hwnd_replace and user32.IsWindow(self._hwnd_replace):
            user32.DestroyWindow(self._hwnd_replace)

        # Check if something is selected
        pos_start, pos_end = DWORD(), DWORD()
        self.rich_edit.send_message(EM_GETSEL, byref(pos_start), byref(pos_end))
        if pos_end.value > pos_start.value:
            text_len = self.rich_edit.send_message(WM_GETTEXTLENGTH, 0, 0) + 1
            text_buf = create_unicode_buffer(text_len)
            self.rich_edit.send_message(WM_GETTEXT, text_len, text_buf)
            self._fr.lpstrFindWhat = text_buf.value[pos_start.value:pos_end.value][:127]

        self._hwnd_find = comdlg32.FindTextW(self._fr)

    ########################################
    #
    ########################################
    def action_find_next(self):
        if self._fr.lpstrFindWhat == '':
            return self.action_find()
        self._fr.Flags |= FR_DOWN
        self._find()

    ########################################
    #
    ########################################
    def action_replace(self):
        if self._hwnd_replace and user32.IsWindow(self._hwnd_replace):
            user32.SetActiveWindow(self._hwnd_replace)
            return

        if self._hwnd_find and user32.IsWindow(self._hwnd_find):
            user32.DestroyWindow(self._hwnd_find)

        # Check if something is selected
        pos_start, pos_end = DWORD(), DWORD()
        self.rich_edit.send_message(EM_GETSEL, byref(pos_start), byref(pos_end))
        if pos_end.value > pos_start.value:
            text_len = self.rich_edit.send_message(WM_GETTEXTLENGTH, 0, 0) + 1
            text_buf = create_unicode_buffer(text_len)
            self.rich_edit.send_message(WM_GETTEXT, text_len, text_buf)
            self._fr.lpstrFindWhat = text_buf.value[pos_start.value:pos_end.value][:127]

        self._hwnd_replace = comdlg32.ReplaceTextW(self._fr)

    ########################################
    # https://learn.microsoft.com/en-us/windows/win32/controls/em-insertimage
    # https://learn.microsoft.com/en-us/windows/win32/api/richedit/ns-richedit-richedit_image_parameters
    ########################################
    def action_insert_image(self, img_file = None):
        if img_file is None:
            img_file = show_open_file_dialog(
                self.hwnd,
                default_extension = '.bmp',
                filter_string = (
                    f'{_(IDS_ALL_IMAGES)}\0*.bmp;*.jpg;*.jpeg;*.png;*.gif\0'
                    'BMP (*.bmp)\0*.bmp\0'
                    'JPEG (*.jpg;*jpeg)\0*.jpg;*.jpeg\0'
                    'PNG (*.png)\0*.png\0'
                    'GIF (*.gif)\0*.gif\0'
                    '\0'
                )
            )

            if not img_file:
                return

        hbitmap = load_image_file(img_file)

        if not hbitmap:
            self.statusbar.set_text(_(IDS_UNSUPPORTED_FILE))
            return

        # Force new paragraph
        self.rich_edit.send_message(EM_REPLACESEL, TRUE, create_unicode_buffer('\r\n'))

        # Put bitmap into clipboard
        user32.OpenClipboard(self.hwnd)
        user32.EmptyClipboard()
        user32.SetClipboardData(CF_BITMAP, hbitmap)
        user32.CloseClipboard()

        # Paste bitmap
        self.rich_edit.send_message(WM_PASTE, 0, 0)

        # Move cursor after image
        pos_from, pos_to = DWORD(), DWORD()
        self.rich_edit.send_message(EM_GETSEL, byref(pos_from), byref(pos_to))
        self.rich_edit.send_message(EM_SETSEL, pos_to.value + 1, pos_to.value + 1)

        # Force new paragraph
        self.rich_edit.send_message(EM_REPLACESEL, TRUE, create_unicode_buffer('\r\n'))

        # Clear clipboard
        user32.OpenClipboard(self.hwnd)
        user32.EmptyClipboard()
        user32.CloseClipboard()

        self.rich_edit.set_focus()


if __name__ == "__main__":
    import traceback
    sys.excepthook = traceback.print_exception
    sys.exit(App().run())

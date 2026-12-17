from winapp.window import *

########################################
# ChooseColor
########################################

class CHOOSECOLORW(Structure):
    def __init__(self, *args, **kwargs):
        super(CHOOSECOLORW, self).__init__(*args, **kwargs)
        self.lStructSize = sizeof(self)
    _fields_ = [
        ("lStructSize",                 DWORD),
        ("hwndOwner",                   HWND),
        ("hInstance",                   HWND),
        ("rgbResult",                   COLORREF),
        ("lpCustColors",                POINTER(COLORREF)),
        ("Flags",                       DWORD),
        ("lCustData",                   LPARAM),
        ("lpfnHook",                    DLGHOOKPROC),
        ("lpTemplateName",              LPCWSTR),
    ]

comdlg32.ChooseColorW.argtypes = (POINTER(CHOOSECOLORW),)

########################################
# ChooseFont
########################################

class CHOOSEFONTW(Structure):
    def __init__(self, *args, **kwargs):
        super(CHOOSEFONTW, self).__init__(*args, **kwargs)
        self.lStructSize = sizeof(self)
    _fields_ = [
        ('lStructSize',                 DWORD),
        ('hwndOwner',                   HWND),
        ('hDC',                         HDC),
        ('lpLogFont',                   POINTER(LOGFONTW)),
        ('iPointSize',                  INT),
        ('Flags',                       DWORD),
        ('rgbColors',                   COLORREF),
        ('lCustData',                   LPARAM),
        ('lpfnHook',                    DLGHOOKPROC),
        ('lpTemplateName',              LPCWSTR),
        ('hInstance',                   HINSTANCE),
        ('lpszStyle',                   LPWSTR),
        ('nFontType',                   WORD),
        ('___MISSING_ALIGNMENT__',      WORD),
        ('nSizeMin',                    INT),
        ('nSizeMax',                    INT),
    ]

########################################
# Open/Save Filename
########################################

class OPENFILENAMEW(Structure):
    def __init__(self, *args, **kwargs):
        super(OPENFILENAMEW, self).__init__(*args, **kwargs)
        self.lStructSize = sizeof(self)
    _fields_ = (
        ('lStructSize', DWORD),
        ('hwndOwner', HWND),
        ('hInstance', HINSTANCE),
        ('lpstrFilter', LPWSTR),
        ('lpstrCustomFilter', LPWSTR),
        ('nMaxCustFilter', DWORD),
        ('nFilterIndex', DWORD),
        ('lpstrFile', LPWSTR),
        ('nMaxFile', DWORD),
        ('lpstrFileTitle', LPWSTR),
        ('nMaxFileTitle', DWORD),
        ('lpstrInitialDir', LPCWSTR),
        ('lpstrTitle', LPCWSTR),
        ('Flags', DWORD),
        ('nFileOffset', WORD),
        ('nFileExtension', WORD),
        ('lpstrDefExt', LPCWSTR),
        ('lCustData', LPARAM),
        ('lpfnHook', DLGHOOKPROC),
        ('lpTemplateName', LPCWSTR),
        ('pvReserved', LPVOID),
        ('dwReserved', DWORD),
        ('FlagsEx', DWORD),
    )

#class OFNOTIFYW(Structure):
#    _fields_ = (
#        ('hdr', NMHDR),
#        ('lpOFN', POINTER(OPENFILENAMEW)),
#        ('pszFile', LPWSTR),
#    )

########################################
# PageSetup
########################################

class PAGESETUPDLGW(Structure):
    def __init__(self, *args, **kwargs):
        super(PAGESETUPDLGW, self).__init__(*args, **kwargs)
        self.lStructSize = sizeof(self)
    _fields_ = [
        ('lStructSize',                 DWORD),
        ('hwndOwner',                   HWND),
        ('hDevMode',                    HGLOBAL),
        ('hDevNames',                   HGLOBAL),
        ('Flags',                       DWORD),
        ('ptPaperSize',                 POINT),
        ('rtMinMargin',                 RECT),
        ('rtMargin',                    RECT),
        ('hInstance',                   HINSTANCE),
        ('lCustData',                   LPARAM),
        ('lpfnPageSetupHook',           DLGHOOKPROC),  # LPPAGESETUPHOOK
        ('lpfnPagePaintHook',           LPVOID),  # LPPAGEPAINTHOOK
        ('lpPageSetupTemplateName',     LPCWSTR),
        ('hPageSetupTemplate',          HGLOBAL),
    ]

comdlg32.PageSetupDlgW.argtypes = (POINTER(PAGESETUPDLGW),)

########################################
# Print
########################################

class PRINTDLGW(Structure):
    def __init__(self, *args, **kwargs):
        super(PRINTDLGW, self).__init__(*args, **kwargs)
        self.lStructSize = sizeof(self)
    _fields_ = [
        ('lStructSize',                 DWORD),
        ('hwndOwner',                   HWND),
        ('hDevMode',                    HGLOBAL),
        ('hDevNames',                   HGLOBAL),
        ('hDC',                         HDC),
        ('Flags',                       DWORD),
        ('nFromPage',                   WORD),
        ('nToPage',                     WORD),
        ('nMinPage',                    WORD),
        ('nMaxPage',                    WORD),
        ('nCopies',                     WORD),
        ('hInstance',                   HINSTANCE),
        ('lCustData',                   LPARAM),
        ('lpfnPrintHook',               DLGHOOKPROC),  # LPPRINTHOOKPROC
        ('lpfnSetupHook',               LPVOID),  # LPSETUPHOOKPROC
        ('lpPrintTemplateName',         LPCWSTR),
        ('lpSetupTemplateName',         LPCWSTR),
        ('hPrintTemplate',              HGLOBAL),
        ('hSetupTemplate',              HGLOBAL),
    ]

comdlg32.PrintDlgW.argtypes = (POINTER(PRINTDLGW),)

class DOCINFOW(Structure):
    def __init__(self, *args, **kwargs):
        super(DOCINFOW, self).__init__(*args, **kwargs)
        self.cbSize = sizeof(self)
    _fields_ = [
        ('cbSize', INT),
        ('lpszDocName', LPCWSTR),
        ('lpszOutput', LPCWSTR),
        ('lpszDatatype', LPCWSTR),
        ('fwType', DWORD),
    ]

gdi32.StartDocW.argtypes = (HDC, POINTER(DOCINFOW))

gdi32.EndDoc.argtypes = (HDC,)
gdi32.AbortDoc.argtypes = (HDC,)

gdi32.StartPage.argtypes = (HDC,)
gdi32.EndPage.argtypes = (HDC,)

########################################
# Find/Replace
########################################

class FINDREPLACEW(Structure):
    def __init__(self, *args, **kwargs):
        super(FINDREPLACEW, self).__init__(*args, **kwargs)
        self.lStructSize = sizeof(self)
    _fields_ = [
        ('lStructSize',                 DWORD),
        ('hwndOwner',                   HWND),
        ('hInstance',                   HINSTANCE),
        ('Flags',                       DWORD),
        ('lpstrFindWhat',               LPWSTR),
        ('lpstrReplaceWith',            LPWSTR),
        ('wFindWhatLen',                WORD),
        ('wReplaceWithLen',             WORD),
        ('lCustData',                   LPARAM),
        ('lpfnHook',                    DLGHOOKPROC),
        ('lpTemplateName',              LPCWSTR),
    ]

comdlg32.FindTextW.argtypes = (POINTER(FINDREPLACEW),)
comdlg32.FindTextW.restype = HWND

comdlg32.FindTextW.argtypes = (POINTER(FINDREPLACEW),)
comdlg32.FindTextW.restype = HWND

comdlg32.ReplaceTextW.argtypes = (POINTER(FINDREPLACEW),)
comdlg32.ReplaceTextW.restype = HWND

# Returned FINDREPLACEW *must* be saved to prevent garbage collection
fr = None

########################################
#
########################################
def show_about_windows(parent_hwnd = None):
    shell32.ShellAboutW(parent_hwnd, create_unicode_buffer('Windows'), None, None)

########################################
#
########################################
def show_color_dialog(parent_hwnd = None, initial_color = 0, custom_colors = []):
    cc = CHOOSECOLORW()
    cc.hwndOwner = parent_hwnd
    cc.Flags = CC_SOLIDCOLOR | CC_FULLOPEN | CC_RGBINIT
    cc.lpCustColors = (COLORREF * 16)()
    for i, c in enumerate(custom_colors[:16]):
        cc.lpCustColors[i] = c
    cc.rgbResult = initial_color
    if comdlg32.ChooseColorW(byref(cc)):
        return cc.rgbResult

########################################
#
########################################
def show_font_dialog(
    parent_hwnd = None,
    font_name = None,
    font_size = 0,
    font_weight = FW_DONTCARE,
    font_italic = False,
    font_underline = False
):
    if font_name:
        lf = LOGFONTW(
            lfFaceName = font_name,
            lfHeight = -kernel32.MulDiv(font_size, DPI_Y, 72),
            lfCharSet = ANSI_CHARSET,
            lfWeight = font_weight,
            lfItalic = int(font_italic),
            lfUnderline = int(font_underline)
        )
    else:
        lf = LOGFONTW()
    cf = CHOOSEFONTW(
        hwndOwner = parent_hwnd,
        lpLogFont = pointer(lf),
        Flags = (CF_INITTOLOGFONTSTRUCT if font_name is not None else 0) | CF_NOSCRIPTSEL | CF_EFFECTS  #| CF_ENABLEHOOK
    )
    if comdlg32.ChooseFontW(byref(cf)):
        return (
            lf.lfFaceName,
            kernel32.MulDiv(-lf.lfHeight, 72, DPI_Y) if lf.lfHeight < 0 else lf.lfHeight,
            lf.lfWeight,
            lf.lfItalic,
            lf.lfUnderline
        )

########################################
# Classic MessageBox
########################################
def show_message_box(parent_hwnd = None, text = '', window_title = '', utype = MB_ICONINFORMATION | MB_OK, is_dark = False):
    return user32.MessageBoxW(parent_hwnd, text, window_title, utype)

########################################
# Modern UWP MessageBox - if content contains \n\n, the text before is used as instruction
########################################
def show_message_box_modern(parent_hwnd = None, text = '', window_title = '', common_buttons = TDCBF_OK_BUTTON, icon = TD_INFORMATION_ICON):
    parts = text.split('\n\n', 1)
    if len(parts) > 1:
        instruction, text = parts
    else:
        instruction = None
    button_pressed = INT(0)
    comctl32.TaskDialog(
        parent_hwnd,
        None,
        window_title,
        instruction,
        text,
        common_buttons,
        cast(c_void_p(icon & 0xFFFF), LPCWSTR),
        byref(button_pressed)
    )
    return button_pressed.value

########################################
#
########################################
def show_open_file_dialog(
    parent_hwnd = None,
    title = 'Open...',
    default_extension = '',
    filter_string = 'All Files (*.*)\0*.*\0\0',
    initial_path = ''
):
    file_buffer = create_unicode_buffer(initial_path, MAX_PATH)
    ofn = OPENFILENAMEW()
    ofn.hwndOwner = parent_hwnd
    ofn.lStructSize = sizeof(OPENFILENAMEW)
    ofn.lpstrTitle = title
    ofn.lpstrFile = cast(file_buffer, LPWSTR)
    ofn.nMaxFile = MAX_PATH
    ofn.lpstrDefExt = default_extension
    ofn.lpstrFilter = cast(create_unicode_buffer(filter_string), c_wchar_p)
    ofn.Flags = OFN_ENABLESIZING | OFN_PATHMUSTEXIST
    ok = comdlg32.GetOpenFileNameW(byref(ofn))
    return file_buffer[:].split('\0', 1)[0] if ok else None

########################################
#
########################################
def show_save_file_dialog(
    parent_hwnd = None,
    title = 'Save...',
    default_extension = '',
    filter_string = 'All Files (*.*)\0*.*\0\0',
    initial_path = '',
    flags = OFN_ENABLESIZING | OFN_OVERWRITEPROMPT,

    hinstance = None,
    lpTemplateName = None,
    lpfnHook = None,
    nFilterIndex = 0,
):
    file_buffer = create_unicode_buffer(initial_path, MAX_PATH)
    ofn = OPENFILENAMEW()
    ofn.hwndOwner = parent_hwnd
    ofn.lStructSize = sizeof(OPENFILENAMEW)
    ofn.lpstrTitle = title
    ofn.lpstrFile = cast(file_buffer, LPWSTR)
    ofn.nMaxFile = MAX_PATH
    ofn.lpstrDefExt = default_extension
    ofn.lpstrFilter = cast(create_unicode_buffer(filter_string), c_wchar_p)
    ofn.Flags = flags
    ofn.hInstance = hinstance
    ofn.nFilterIndex = nFilterIndex
    if lpTemplateName:
        ofn.lpTemplateName = lpTemplateName
    if lpfnHook:
        ofn.lpfnHook = lpfnHook
    ok = comdlg32.GetSaveFileNameW(byref(ofn))
    return file_buffer[:].split('\0', 1)[0] if ok else None

########################################
#
########################################
def show_page_setup_dialog(parent_hwnd = None, pt_print_paper_size = None, rc_print_margins = None):
    psd = PAGESETUPDLGW()
    psd.hwndOwner = parent_hwnd
    psd.Flags = PSD_INHUNDREDTHSOFMILLIMETERS | PSD_MARGINS
    if pt_print_paper_size:
        psd.ptPaperSize = pt_print_paper_size
    if rc_print_margins:
        psd.rtMargin = rc_print_margins
    ok = comdlg32.PageSetupDlgW(byref(psd))
    return bool(ok), psd #.ptPaperSize, psd.rtMargin

########################################
# | PD_PRINTSETUP
########################################
def show_print_dialog(parent_hwnd = None, flags = PD_RETURNDC | PD_USEDEVMODECOPIES | PD_NOSELECTION):
    pdlg = PRINTDLGW()
    # hwndOwner = 0 : legacy dialog
    # hwndOwner = desktop hwnd: slightly more modern dialog (non-UWP)
    # hwndOwner = parent_hwnd: modern UWP dialog, but dialog only shown for the first time
    pdlg.hwndOwner = 0
    pdlg.Flags = flags
    pdlg.nFromPage = 1
    pdlg.nToPage = 1
    pdlg.nMinPage = 1
    pdlg.nMaxPage = 0xffff
    pdlg.nStartPage = 0XFFFFFFFF  # START_PAGE_GENERAL
    ok = comdlg32.PrintDlgW(byref(pdlg))
    return bool(ok), pdlg

########################################
#
########################################
def show_find_dialog(parent_hwnd, dialog_proc = None, find_what = '', max_len = MAX_PATH):
    global fr
    fr = FINDREPLACEW()
    fr.hwndOwner = parent_hwnd
    fr.Flags = FR_DOWN | FR_FINDNEXT | (FR_ENABLEHOOK if dialog_proc else 0)
    fr.lpstrFindWhat = cast(create_unicode_buffer(find_what, max_len), c_wchar_p)
    fr.wFindWhatLen = max_len
    if dialog_proc:
        fr.lpfnHook = dialog_proc
    hwnd = comdlg32.FindTextW(fr)
    user32.ShowWindow(hwnd, SW_SHOW)
    return fr, hwnd

########################################
#
########################################
def show_replace_dialog(parent_hwnd, dialog_proc = None, find_what = '', replace_with = '', max_len = MAX_PATH):
    global fr
    fr = FINDREPLACEW()
    fr.hwndOwner = parent_hwnd
    fr.Flags = FR_DOWN | FR_FINDNEXT | FR_HIDEWHOLEWORD | (FR_ENABLEHOOK if dialog_proc else 0)
    fr.lpstrFindWhat = cast(create_unicode_buffer(find_what, max_len), c_wchar_p)
    fr.wFindWhatLen = max_len
    fr.lpstrReplaceWith = cast(create_unicode_buffer(replace_with, max_len), c_wchar_p)
    fr.wReplaceWithLen = max_len
    if dialog_proc:
        fr.lpfnHook = dialog_proc
    hwnd = comdlg32.ReplaceTextW(fr)
    user32.ShowWindow(hwnd, SW_SHOW)
    return fr, hwnd

#if __name__ == '__main__':
#    show_about_windows()
#    print(show_color_dialog())
#    print(show_font_dialog())
#    show_message_box(None, 'Hello World!', is_dark = True)
#    show_message_box_modern(None, 'Hello World!\n\nHow are you?')
#    print(show_open_file_dialog())
#    print(show_save_file_dialog())
#    print(show_page_setup_dialog())
#    print(show_print_dialog())

#    from winapp.mainwin import *
#    main = MainWin(width=240, height=240, window_title='Find')
#    main.show()
#    show_find_dialog(main.hwnd, find_what = 'Hello')
#    show_replace_dialog(main.hwnd, find_what = 'Hello', replace_with = 'World')
#    main.run()

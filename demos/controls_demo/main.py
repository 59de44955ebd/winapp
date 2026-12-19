import os
import platform
import sys

from winapp.mainwin_themed import *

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

from resources import *

DEFAULT_WIDTH = 150
LISTBOX_WIDTH = 135
PAGER_BTN_WIDTH = 10
WC_CONTAINER = 'ContainerClass'

APP_DIR = os.path.dirname(os.path.abspath(__file__))
IS_FROZEN = getattr(sys, 'frozen', False)
if IS_FROZEN:
    HMOD_RESOURCES = kernel32.GetModuleHandleW(None)
else:
    HMOD_RESOURCES = kernel32.LoadLibraryW(os.path.join(APP_DIR, 'resources.dll'))

PLANETS = ['Mercury', 'Venus', 'Earth', 'Mars', 'Jupiter', 'Saturn', 'Uranus', 'Neptune', 'Pluto']
H_IMAGELIST_PLANETS = comctl32.ImageList_LoadImageW(
    HMOD_RESOURCES,
    LPCWSTR(IDB_PLANETS),
    32,
    0,
    CLR_DEFAULT,
    IMAGE_BITMAP,
    LR_LOADTRANSPARENT | LR_CREATEDIBSECTION
)
H_IMAGELIST_PLANETS_SMALL = comctl32.ImageList_LoadImageW(
    HMOD_RESOURCES,
    LPCWSTR(IDB_PLANETS_SMALL),
    16,
    0,
    CLR_DEFAULT,
    IMAGE_BITMAP,
    LR_LOADTRANSPARENT | LR_CREATEDIBSECTION
)


########################################
#
########################################
class Container(Window):

    ########################################
    #
    ########################################
    def __init__(self, parent_window):

        self._container_proc = WNDPROC(user32.DefWindowProcW)
        win_class = WNDCLASSEXW()
        win_class.lpfnWndProc = self._container_proc
        win_class.style = CS_VREDRAW | CS_HREDRAW
        win_class.lpszClassName = WC_CONTAINER
        win_class.hbrBackground = COLOR_3DFACE + 1
        win_class.hCursor = user32.LoadCursorW(None, IDC_ARROW)
        user32.RegisterClassExW(byref(win_class))

        super().__init__(
            WC_CONTAINER,
            parent_window = parent_window,
            style = WS_CHILD | WS_VISIBLE | WS_BORDER,
            left = LISTBOX_WIDTH + 20, top = 10,
        )

        # Optional: use border colors that match the listbox border colors
        self.register_message_callback(WM_NCPAINT, self._on_WM_NCPAINT)

    ########################################
    #
    ########################################
    def _on_WM_NCPAINT(self, hwnd, wparam, lparam):
        hdc = user32.GetWindowDC(hwnd)
        rc = self.get_window_rect()
        user32.OffsetRect(byref(rc), -rc.left, -rc.top)
        gdi32.SetDCBrushColor(hdc, LISTBOX_DARK_BORDER_COLOR if self.is_dark else 0x908782)
        user32.FrameRect(hdc, byref(rc), gdi32.GetStockObject(DC_BRUSH))
        user32.ReleaseDC(hwnd, hdc)
        return 0

    ########################################
    #
    ########################################
    def apply_theme(self, is_dark):
        user32.SetClassLongPtrW(self.hwnd, GCL_HBRBACKGROUND, DARK_BG_BRUSH if is_dark else COLOR_3DFACE + 1)
        super().apply_theme(is_dark)


########################################
#
########################################
class Main(MainWin):

    ########################################
    #
    ########################################
    def __init__(self):

        self.COMMAND_MESSAGE_MAP = {
            IDM_EXIT:   self.quit,
            IDM_DARK:   self.toggle_dark,
            IDM_ABOUT:  self.about
        }

        super().__init__(
            window_text = VER_PRODUCTNAME,
            width = 640, height = 480,
            h_accel = user32.LoadAcceleratorsW(HMOD_RESOURCES, MAKEINTRESOURCEW(1)),
            h_icon = user32.LoadIconW(HMOD_RESOURCES, LPCWSTR(1)),
            h_menu = user32.LoadMenuW(HMOD_RESOURCES, LPCWSTR(1)),
        )

        listbox_controls = ListBox(
            self,
            style = WS_CHILD | WS_VISIBLE | WS_VSCROLL | LBS_NOTIFY | LBS_NOINTEGRALHEIGHT,
            ex_style = WS_EX_CLIENTEDGE,
            left = 10, top = 10,
        )

        container = Container(self)

        x, y = 10, 10

        CONTROLS = []

        ########################################
        # Animate
        ########################################
        animation = Animation(
            container,
            style = WS_CHILD | ACS_AUTOPLAY | ACS_CENTER | ACS_TRANSPARENT,
            left = x, top = y,
            width = 80, height = 48,
        )

        animation.send_message(ACM_OPEN, HMOD_RESOURCES, LPCWSTR(IDA1))

        CONTROLS.append(animation)

        ########################################
        # Button
        ########################################
        button = Button(
            container,
            style = WS_CHILD | BS_PUSHBUTTON,
            left = x, top = y
        )
        button.label = 'Button (PushButton)'
        CONTROLS.append(button)

        ########################################
        # Button
        ########################################
        button = Button(
            container,
            style = WS_CHILD | BS_AUTOCHECKBOX,
            left = x, top = y,
            width = DEFAULT_WIDTH, height = 20,
            window_text = 'Hello World!',
        )
        button.label = 'Button (CheckBox)'
        CONTROLS.append(button)

        ########################################
        # Button
        ########################################
        button = Button(
            container,
            style = WS_CHILD | BS_GROUPBOX,
            left = x, top = y,
            width = DEFAULT_WIDTH, height = DEFAULT_WIDTH,
            window_text = 'Hello World!',
        )
        button.label = 'Button (GroupBox)'
        CONTROLS.append(button)

        ########################################
        # ComboBox
        ########################################
        combobox = ComboBox(
            container,
            style = CBS_DROPDOWN | WS_CHILD | WS_VSCROLL,
            left = x, top = y,
            width = DEFAULT_WIDTH, height = 20,
        )

        for name in PLANETS * 4:
            combobox.send_message(CB_ADDSTRING, 0, name)

        combobox.send_message(CB_SETCURSEL, 0, 0)

        CONTROLS.append(combobox)

        ########################################
        # ComboBoxEx
        ########################################
        comboboxex = ComboBoxEx(
            container,
            style = WS_CHILD | CBS_DROPDOWN,
            left = x, top = y,
            width = DEFAULT_WIDTH, height = 200,
        )

        comboboxex.send_message(CBEM_SETIMAGELIST, 0, H_IMAGELIST_PLANETS)

        for i, name in enumerate(PLANETS):
            cbei = COMBOBOXEXITEMW()
            cbei.mask = CBEIF_TEXT | CBEIF_IMAGE | CBEIF_SELECTEDIMAGE
            cbei.iItem          = -1
            cbei.pszText        = name
            cbei.cchTextMax     = MAX_PATH
            cbei.iImage         = i
            cbei.iSelectedImage = i
            comboboxex.send_message(CBEM_INSERTITEMW, 0, byref(cbei))

        comboboxex.send_message(CB_SETCURSEL, 0, 0)

        CONTROLS.append(comboboxex)

        ########################################
        # DateTimePicker
        ########################################
        datetimepick = DateTimePicker(
            container,
            style = WS_CHILD,
            left = x, top = y,
            width = DEFAULT_WIDTH + 50, height = 20,
        )
        CONTROLS.append(datetimepick)

        ########################################
        # Edit
        ########################################
        edit = Edit(
            container,
            style = WS_CHILD,
            ex_style = WS_EX_CLIENTEDGE,
            left = x, top = y,
            width = DEFAULT_WIDTH, height = 20,
            window_text = 'Hello World!',
        )
        CONTROLS.append(edit)

        ########################################
        # Header
        ########################################
        header = Header(
            container,
            style = WS_CHILD | HDS_HORZ | HDS_BUTTONS | HDS_DRAGDROP | HDS_OVERFLOW
        )

        hdi = HDITEMW()
        hdi.mask = HDI_TEXT | HDI_FORMAT | HDI_WIDTH
        hdi.cxy = 70
        hdi.fmt = HDF_LEFT | HDF_STRING
        for i, name in enumerate(PLANETS):
            hdi.pszText = name
            header.send_message(HDM_INSERTITEMW, i, byref(hdi))

        CONTROLS.append(header)

        ########################################
        # HotKey
        ########################################
        hotkey = HotKey(
            container,
            style = WS_CHILD,
            left = x, top = y,
            width = DEFAULT_WIDTH, height = 20,
        )
        CONTROLS.append(hotkey)

        ########################################
        # IpAddress
        ########################################
        ipaddress = IpAddress(
            container,
            style = WS_CHILD,
            left = x, top = y,
            width = DEFAULT_WIDTH, height = 20,
        )
        CONTROLS.append(ipaddress)

        ########################################
        # ListBox
        ########################################
        listbox = ListBox(
            container,
            style = WS_CHILD | WS_VSCROLL | LBS_NOINTEGRALHEIGHT,
            ex_style = WS_EX_CLIENTEDGE,
            left = x, top = y,
            width = DEFAULT_WIDTH, height = 106,
        )
        for i, name in enumerate(PLANETS):
            listbox.send_message(LB_ADDSTRING, 0, name)
        CONTROLS.append(listbox)

        ########################################
        # ListView
        ########################################
        listview = ListView(
            container,
            style = WS_CHILD | WS_VISIBLE | WS_BORDER | WS_VSCROLL | LVS_ICON | LVS_SHAREIMAGELISTS,
            left = x, top = y,
            width = DEFAULT_WIDTH, height = 150,
        )

        listview.send_message(LVM_SETIMAGELIST, LVSIL_NORMAL, H_IMAGELIST_PLANETS)

        lvi = LVITEMW()
        lvi.mask = LVIF_TEXT | LVIF_IMAGE
        for i, name in enumerate(PLANETS):
            lvi.iItem = i
            lvi.pszText = name
            lvi.iImage = i
            listview.send_message(LVM_INSERTITEMW, 0, byref(lvi))

        listview.show(SW_HIDE)
        listview.label = 'ListView (Icons)'

        CONTROLS.append(listview)

        ########################################
        # ListView
        ########################################
        listview = ListView(
            container,
            style=WS_CHILD | WS_BORDER | WS_VSCROLL | LVS_REPORT | LVS_SINGLESEL | LVS_EDITLABELS,
            left = x, top = y,
            width = DEFAULT_WIDTH, height = DEFAULT_WIDTH,
        )

        lvc = LVCOLUMNW()
        lvc.mask = LVCF_TEXT | LVCF_WIDTH
        lvc.pszText = 'Column 1'
        lvc.cx = 100
        listview.send_message(LVM_INSERTCOLUMNW, 0, byref(lvc))

#        lvc.pszText = 'Column 2'
#        listview.send_message(LVM_INSERTCOLUMNW, 1, byref(lvc))

        lvi = LVITEMW()
        lvi.mask = LVIF_TEXT
        for i, name in enumerate(PLANETS):
            lvi.iItem = i
            lvi.pszText = name
            listview.send_message(LVM_INSERTITEMW, 0, byref(lvi))

        listview.label = 'ListView (Report)'

        CONTROLS.append(listview)

        ########################################
        # MonthCalendar
        ########################################
        monthcal = MonthCalendar(
            container,
            style = WS_CHILD, # | MCS_DAYSTATE,
            left = x, top = y,
            width = 180 + 50, height = 160,
        )
        CONTROLS.append(monthcal)

        ########################################
        # Pager
        ########################################
        pager = Pager(
            container,
            style = WS_CHILD| PGS_HORZ,
        )

        toolbar_pager = Toolbar(
            pager,
            style = WS_CHILD | WS_VISIBLE | TBSTYLE_TOOLTIPS | TBSTYLE_FLAT | CCS_NODIVIDER | CCS_TOP, #| CCS_NOMOVEX | CCS_NORESIZE,
            left = x, top = y,
        )

        toolbar_pager.send_message(TB_SETINDENT, PAGER_BTN_WIDTH, 0)

        toolbar_pager.send_message(TB_SETIMAGELIST, 0, H_IMAGELIST_PLANETS)

        # Hide text
        #toolbar_pager.send_message(TB_SETMAXTEXTROWS, 0, 0)

        num_buttons = len(PLANETS)
        tb_buttons = (TBBUTTON * num_buttons)()
        for i in range(num_buttons):
            tb_buttons[i] = TBBUTTON(i, i, PLANETS[i])

        toolbar_pager.send_message(TB_ADDBUTTONS, num_buttons, tb_buttons)

        toolbar_pager.send_message(TB_SETSTYLE, 0, toolbar_pager.send_message(TB_GETSTYLE, 0, 0) | CCS_NORESIZE)

        pager.send_message(PGM_SETCHILD, 0, toolbar_pager.hwnd)
        pager.send_message(PGM_SETBUTTONSIZE, 0, PAGER_BTN_WIDTH)

        CONTROLS.append(pager)

        ########################################
        # ProgressBar
        ########################################
        progress = ProgressBar(
            container,
            style = WS_CHILD,
            left = x, top = y,
            width = DEFAULT_WIDTH, height = 20,
        )
        progress.send_message(PBM_SETPOS, 70, 0)

        CONTROLS.append(progress)

        ########################################
        # ReBar
        ########################################
        rebar = Rebar(
            container,
            style = WS_CHILD | WS_CLIPSIBLINGS | WS_CLIPCHILDREN | RBS_BANDBORDERS #| CCS_NODIVIDER
        )

        # Initialize band info
        rb_info = REBARBANDINFOW()
        rb_info.fMask  = (
            RBBIM_CHILD         # hwndChild is valid.
            | RBBIM_TEXT        # lpText is valid.
            | RBBIM_STYLE       # fStyle is valid.
            | RBBIM_CHILDSIZE   # child size members are valid.
            | RBBIM_SIZE
            | RBBIM_IDEALSIZE   # otherwise no chevron
        )
        rb_info.fStyle = RBBS_TOPALIGN | RBBS_HIDETITLE #| RBBS_VARIABLEHEIGHT #| RBBS_NOGRIPPER #| RBBS_USECHEVRON #| RBBS_FIXEDSIZE # | RBBS_CHILDEDGE

        # Minimum height of the child window, in pixels. The band can't be sized smaller than this value.
        rb_info.cyMinChild = 42

        offset = 0
        for i in range(2):

            tb_rebar = Toolbar(
                container,
                style = WS_CHILD | WS_VISIBLE | TBSTYLE_TOOLTIPS | TBSTYLE_FLAT| CCS_TOP | CCS_NORESIZE | CCS_NODIVIDER,
            )

            tb_rebar.send_message(TB_SETIMAGELIST, 0, H_IMAGELIST_PLANETS)
            tb_rebar.send_message(TB_SETMAXTEXTROWS, 0, 0)

            num_buttons = 5 if i == 0 else 4
            tb_buttons = (TBBUTTON * num_buttons)()

            for j in range(num_buttons):
                tb_buttons[j] = TBBUTTON(offset + j, offset + j, PLANETS[offset + j])  #, fsStyle = BTNS_AUTOSIZE)

            tb_rebar.send_message(TB_ADDBUTTONS, num_buttons, tb_buttons)

            rb_info.hwndChild = tb_rebar.hwnd
            rb_info.lpText = f'ToolBar {i + 1}'

            size = SIZE()
            tb_rebar.send_message(TB_GETIDEALSIZE, FALSE, byref(size))
            rb_info.cxIdeal = rb_info.cxMinChild = size.cx

            rebar.send_message(RB_INSERTBANDW, -1, byref(rb_info))
            offset += num_buttons

        CONTROLS.append(rebar)

        ########################################
        # RichEdit
        ########################################
        richedit = RichEdit(
            container,
            style = WS_CHILD | WS_VSCROLL | ES_WANTRETURN | ES_MULTILINE | ES_AUTOVSCROLL,
            left = x, top = y,
            width = DEFAULT_WIDTH, height = 160,
            ex_style = WS_EX_CLIENTEDGE,
        )

        richedit.send_message(
            EM_SETTEXTEX,
            byref(SETTEXTEX(0, CP_UNICODE)),
            r'{\rtf1\ansi\ansicpg1252\deff0\nouicompat\deflang1031{\fonttbl{\f0\fnil\fcharset0 Calibri;}}\uc1\pard\sa200\sl276\slmult1\ul\f0\fs22\lang7 Hello\ulnone  \b World!}'
        )

        CONTROLS.append(richedit)

        ########################################
        # Scrollbar
        ########################################
        scrollbar = Scrollbar(
            container,
            style = WS_CHILD,
            left = x, top = y,
            width = DEFAULT_WIDTH, height = 20,
        )
        CONTROLS.append(scrollbar)

        ########################################
        # Static
        ########################################
        static = Static(
            container,
            style = WS_CHILD,
            left = x, top = y,
            width = DEFAULT_WIDTH, height = 20,
            window_text = 'Hello World!',
        )
        CONTROLS.append(static)

        ########################################
        #
        ########################################
        statusbar = StatusBar(
            self,
            window_text = '  Hello World!'
        )

        ########################################
        # SysLink
        ########################################
        syslink = SysLink(
            container,
            style = WS_CHILD | LWS_TRANSPARENT,
            left = x, top = y,
            width = 220, height = 20,
            window_text = "For more information, <a href=\"https://www.microsoft.com/\">click here</a> or <a href=\"https://python.org/\">here</a>."
        )
        CONTROLS.append(syslink)

        ########################################
        # TabControl
        ########################################
        tabcontrol = TabControl(
            container,
            style = WS_CHILD,
        )

        tabcontrol.send_message(TCM_SETIMAGELIST, 0, H_IMAGELIST_PLANETS_SMALL)

        tci = TCITEMW()
        tci.mask = TCIF_TEXT | TCIF_IMAGE
        for i, name in enumerate(PLANETS):
            tci.pszText = cast(create_unicode_buffer(name), LPWSTR)
            tci.cchTextMax = len(name)
            tci.iImage = i
            tabcontrol.send_message(TCM_INSERTITEMW, i, byref(tci))

        CONTROLS.append(tabcontrol)

        ########################################
        # Toolbar
        ########################################
        toolbar = Toolbar(
            container,
            style = WS_CHILD | TBSTYLE_TOOLTIPS | TBSTYLE_FLAT| CCS_TOP,  # | CCS_NODIVIDER
        )

        toolbar.send_message(TB_SETIMAGELIST, 0, H_IMAGELIST_PLANETS)
        toolbar.send_message(TB_SETMAXTEXTROWS, 0, 0)

        buttons = []
        styles = [BTNS_CHECKGROUP] * 3 + [BTNS_WHOLEDROPDOWN, BTNS_DROPDOWN] + [BTNS_BUTTON] * 4
        for i, name in enumerate(PLANETS):
            buttons.append(TBBUTTON(i, i, name, fsStyle = styles[i]))

        buttons.insert(3, TBBUTTON(fsStyle = BTNS_SEP))
        buttons.insert(7, TBBUTTON(fsStyle = BTNS_SEP))

        num_buttons = len(buttons)
        tb_buttons = (TBBUTTON * num_buttons)(*buttons)
        toolbar.send_message(TB_ADDBUTTONS, num_buttons, tb_buttons)

        CONTROLS.append(toolbar)

        ########################################
        # Trackbar
        ########################################
        trackbar = Trackbar(
            container,
            style = WS_CHILD | TBS_NOTICKS,
            left = x, top = y,
            width = DEFAULT_WIDTH, height = 20,
        )

        CONTROLS.append(trackbar)

        ########################################
        # TreeView
        ########################################
        treeview = TreeView(
            container,
            style = WS_CHILD | WS_VSCROLL | TVS_HASBUTTONS | TVS_HASLINES | TVS_SHOWSELALWAYS,
            ex_style = WS_EX_CLIENTEDGE,
            left = x, top = y,
            width = DEFAULT_WIDTH, height = 160,
        )

        treeview.send_message(TVM_SETITEMHEIGHT, 18, 0)

        h_root = treeview.insert_item("C:", TVI_ROOT, expanded=True)
        h_folder1 = treeview.insert_item("Folder 1", h_root, expanded=True)
        treeview.insert_item("Subfolder 1", h_folder1)
        treeview.insert_item("Subfolder 2", h_folder1)
        treeview.insert_item("Subfolder 3", h_folder1)
        for i in range(2, 11):
            treeview.insert_item(f"Folder {i}", h_root)

        CONTROLS.append(treeview)

        ########################################
        # UpDown
        ########################################
        edit_updown = Edit(
            container,
            style = WS_CHILD | ES_NUMBER | ES_LEFT,
            ex_style = WS_EX_CLIENTEDGE,
            left = x, top = y,
            width = 50, height = 20,
        )

        updown = UpDown(
            container,
            style = WS_CHILD | UDS_SETBUDDYINT | UDS_ARROWKEYS | UDS_AUTOBUDDY | UDS_HOTTRACK,
            left = x + 50, top = y - 1,
            width = 17, height = 22
        )
        updown.send_message(UDM_SETRANGE, 0, MAKELPARAM(100, 0))
        updown.send_message(UDM_SETPOS, 0, 70)

        updown.send_message(UDM_SETBUDDY, edit_updown.hwnd, 0)

        CONTROLS.append(updown)

        for control in CONTROLS:
            listbox_controls.send_message(LB_ADDSTRING, 0, getattr(control, 'label', control.__class__.__name__))

        listbox_controls.send_message(LB_SETCURSEL, 0, 0)

        self.idx = 0

        CONTROLS[0].show()

        ########################################
        #
        ########################################
        def on_WM_SIZE(hwnd, wparam, lparam):
            width, height = lparam & 0xFFFF, ((lparam >> 16) & 0xFFFF)

            statusbar.update_size()
            toolbar.update_size()

            height -=  statusbar.height + 20
            listbox_controls.set_window_pos(width=LISTBOX_WIDTH, height=height, flags=SWP_NOMOVE)

            width -= LISTBOX_WIDTH + 30
            container.set_window_pos(width=width, height=height, flags=SWP_NOMOVE)
            rebar.update_size()

            header.set_window_pos(width=width, height=20, flags=SWP_NOMOVE)
            pager.set_window_pos(width=width, height=60, flags=SWP_NOMOVE)
            tabcontrol.set_window_pos(width=width, height=21, flags=SWP_NOMOVE)

        self.register_message_callback(WM_SIZE, on_WM_SIZE)

        ########################################
        #
        ########################################
        def on_WM_COMMAND(hwnd, wparam, lparam):
            if lparam == 0:
                command_id = LOWORD(wparam)
                if command_id in self.COMMAND_MESSAGE_MAP:
                    self.COMMAND_MESSAGE_MAP[command_id]()

            elif lparam == listbox_controls.hwnd:
                code = HIWORD(wparam)
                if code == LBN_SELCHANGE:
                    idx = listbox_controls.send_message(LB_GETCURSEL, 0, 0)
                    CONTROLS[self.idx].show(SW_HIDE)
                    CONTROLS[idx].show()
                    self.idx = idx

        self.register_message_callback(WM_COMMAND, on_WM_COMMAND)

        ########################################
        #
        ########################################
        def on_WM_NOTIFY(hwnd, wparam, lparam):
            mh = cast(lparam, POINTER(NMHDR)).contents
            msg = mh.code

            if mh.hwndFrom == header.hwnd:
                if msg == HDN_OVERFLOWCLICK:
                    h = cast(lparam, POINTER(NMHEADERW)).contents
                    h_menu_popup = user32.CreatePopupMenu()
                    for i, name in enumerate(PLANETS[h.iItem:]):
                        user32.AppendMenuW(h_menu_popup, MF_STRING, i, name)
                    rc = RECT()
                    header.send_message(HDM_GETOVERFLOWRECT, 0, byref(rc))
                    user32.MapWindowPoints(header.hwnd, None, byref(rc), 2)
                    user32.TrackPopupMenuEx(h_menu_popup, TPM_LEFTBUTTON | TPM_RETURNCMD, rc.left, rc.bottom, self.hwnd, 0)

            elif mh.hwndFrom == pager.hwnd:
                if msg == PGN_CALCSIZE:
                    cs = cast(lparam, POINTER(NMPGCALCSIZE)).contents
                    tb_size = SIZE()
                    toolbar_pager.send_message(TB_GETIDEALSIZE, FALSE, byref(tb_size))
                    cs.iWidth = tb_size.cx + 2 * PAGER_BTN_WIDTH

            elif mh.hwndFrom == syslink.hwnd:
                if msg == NM_CLICK:
                    link = cast(lparam, POINTER(NMLINK)).contents
                    os.startfile(link.item.szUrl)

            elif mh.hwndFrom == toolbar.hwnd:
                if msg == TBN_DROPDOWN:
                    nmtb = cast(lparam, POINTER(NMTOOLBARW)).contents
                    user32.MapWindowPoints(toolbar.hwnd, None, byref(nmtb.rcButton), 2)
                    h_menu_popup = user32.CreatePopupMenu()
                    for i, name in enumerate(PLANETS):
                        user32.AppendMenuW(h_menu_popup, MF_STRING, i, name)
                    user32.TrackPopupMenuEx(h_menu_popup, TPM_LEFTBUTTON, nmtb.rcButton.left, nmtb.rcButton.bottom, self.hwnd, 0)

        container.register_message_callback(WM_NOTIFY, on_WM_NOTIFY)

        ########################################
        # Switch between light/dark mode at runtime if the user
        # changes the active theme in the system settings.
        ########################################
        def on_WM_SETTINGCHANGE(hwnd, wparam, lparam):
            if lparam and cast(lparam, LPCWSTR).value == 'ImmersiveColorSet':
                if reg_should_use_dark_mode() != self.is_dark:
                    self.toggle_dark()

        self.register_message_callback(WM_SETTINGCHANGE, on_WM_SETTINGCHANGE)

        if reg_should_use_dark_mode():
            self.toggle_dark()

        self.show()

        toolbar.update_size()

    ########################################
    #
    ########################################
    def toggle_dark(self):
        is_dark = not self.is_dark
        user32.CheckMenuItem(self.h_menu, IDM_DARK, MF_BYCOMMAND | (MF_CHECKED if is_dark else MF_UNCHECKED))
        self.apply_theme(is_dark)

    ########################################
    #
    ########################################
    def about(self):
        from winapp import __version__
        show_message_box_themed(
            self.hwnd,
            (
                f'{VER_PRODUCTNAME} v{VER_MAJORVERSION}.{VER_MINORVERSION}\n\n'
                'A simple WinApp demo application.\n\n'
                f'WinApp version: {__version__}\n'
                f'Python version: {sys.version.split()[0]}\n'
                f'Windows version: {platform.platform()}'
            ),
            'About',
            is_dark = self.is_dark
        )


if __name__ == '__main__':
    main = Main()
    main.run()

// NOT real Windows.h, only some stuff for compiling .rc files

#include "CommCtrl.h"

// Makro for converting version numbers to strings
#define _STR_INDIR(x) #x
#define STR(x) _STR_INDIR(x)

#define IDOK 1
#define IDCANCEL 2

#define VK_LBUTTON 1
#define VK_RBUTTON 2
#define VK_CANCEL 3
#define VK_MBUTTON 4
#define VK_BACK 8
#define VK_TAB 9
#define VK_CLEAR 12
#define VK_RETURN 13
#define VK_SHIFT 16
#define VK_CONTROL 17
#define VK_MENU 18
#define VK_PAUSE 19
#define VK_CAPITAL 20
#define VK_KANA 21
#define VK_HANGUL 21
#define VK_JUNJA 23
#define VK_FINAL 24
#define VK_HANJA 25
#define VK_KANJI 25
#define VK_ESCAPE 27
#define VK_CONVERT 28
#define VK_NONCONVERT 29
#define VK_ACCEPT 30
#define VK_MODECHANGE 31
#define VK_SPACE 32
#define VK_PRIOR 33
#define VK_NEXT 34
#define VK_END 35
#define VK_HOME 36
#define VK_LEFT 37
#define VK_UP 38
#define VK_RIGHT 39
#define VK_DOWN 40
#define VK_SELECT 41
#define VK_PRINT 42
#define VK_EXECUTE 43
#define VK_SNAPSHOT 44
#define VK_INSERT 45
#define VK_DELETE 46
#define VK_HELP 47
#define VK_LWIN 91
#define VK_RWIN 92
#define VK_APPS 93
#define VK_NUMPAD0 96
#define VK_NUMPAD1 97
#define VK_NUMPAD2 98
#define VK_NUMPAD3 99
#define VK_NUMPAD4 100
#define VK_NUMPAD5 101
#define VK_NUMPAD6 102
#define VK_NUMPAD7 103
#define VK_NUMPAD8 104
#define VK_NUMPAD9 105
#define VK_MULTIPLY 106
#define VK_ADD 107
#define VK_SEPARATOR 108
#define VK_SUBTRACT 109
#define VK_DECIMAL 110
#define VK_DIVIDE 111
#define VK_F1 112
#define VK_F2 113
#define VK_F3 114
#define VK_F4 115
#define VK_F5 116
#define VK_F6 117
#define VK_F7 118
#define VK_F8 119
#define VK_F9 120
#define VK_F10 121
#define VK_F11 122
#define VK_F12 123
#define VK_F13 124
#define VK_F14 125
#define VK_F15 126
#define VK_F16 127
#define VK_F17 128
#define VK_F18 129
#define VK_F19 130
#define VK_F20 131
#define VK_F21 132
#define VK_F22 133
#define VK_F23 134
#define VK_F24 135
#define VK_NUMLOCK 144
#define VK_SCROLL 145
#define VK_LSHIFT 160
#define VK_RSHIFT 161
#define VK_LCONTROL 162
#define VK_RCONTROL 163
#define VK_LMENU 164
#define VK_RMENU 165
#define VK_PROCESSKEY 229
#define VK_ATTN 246
#define VK_CRSEL 247
#define VK_EXSEL 248
#define VK_EREOF 249
#define VK_PLAY 250
#define VK_ZOOM 251
#define VK_NONAME 252
#define VK_PA1 253
#define VK_OEM_CLEAR 254
#define VK_OEM_PLUS 0xBB
#define VK_OEM_MINUS 0xBD

#define WS_OVERLAPPED = 0
#define WS_POPUP = -2147483648
#define WS_CHILD = 1073741824
#define WS_MINIMIZE = 536870912
#define WS_VISIBLE = 268435456
#define WS_DISABLED = 134217728
#define WS_CLIPSIBLINGS = 67108864
#define WS_CLIPCHILDREN = 33554432
#define WS_MAXIMIZE = 16777216
#define WS_CAPTION = 12582912
#define WS_BORDER = 8388608
#define WS_DLGFRAME = 4194304
#define WS_VSCROLL = 2097152
#define WS_HSCROLL = 1048576
#define WS_SYSMENU = 524288
#define WS_THICKFRAME = 262144
#define WS_GROUP = 131072
#define WS_TABSTOP = 65536
#define WS_MINIMIZEBOX = 131072
#define WS_MAXIMIZEBOX = 65536
#define WS_TILED = WS_OVERLAPPED
#define WS_ICONIC = WS_MINIMIZE
#define WS_SIZEBOX = WS_THICKFRAME
#define WS_POPUPWINDOW = WS_POPUP | WS_BORDER | WS_SYSMENU
#define WS_CHILDWINDOW = WS_CHILD
#define WS_TILEDWINDOW = WS_OVERLAPPEDWINDOW
#define WS_EX_DLGMODALFRAME = 1
#define WS_EX_NOPARENTNOTIFY = 4
#define WS_EX_TOPMOST = 8
#define WS_EX_ACCEPTFILES = 16
#define WS_EX_TRANSPARENT = 32
#define WS_EX_MDICHILD = 64
#define WS_EX_TOOLWINDOW = 128
#define WS_EX_WINDOWEDGE = 256
#define WS_EX_CLIENTEDGE = 512
#define WS_EX_CONTEXTHELP = 1024
#define WS_EX_RIGHT = 4096
#define WS_EX_LEFT = 0
#define WS_EX_RTLREADING = 8192
#define WS_EX_LTRREADING = 0
#define WS_EX_LEFTSCROLLBAR = 16384
#define WS_EX_RIGHTSCROLLBAR = 0
#define WS_EX_CONTROLPARENT = 65536
#define WS_EX_STATICEDGE = 131072
#define WS_EX_APPWINDOW = 262144
#define WS_EX_OVERLAPPEDWINDOW = WS_EX_WINDOWEDGE | WS_EX_CLIENTEDGE
#define WS_EX_PALETTEWINDOW = WS_EX_WINDOWEDGE | WS_EX_TOOLWINDOW | WS_EX_TOPMOST
#define WS_EX_LAYERED = 0x00080000
#define WS_EX_NOINHERITLAYOUT = 0x00100000
#define WS_EX_LAYOUTRTL = 0x00400000
#define WS_EX_COMPOSITED = 0x02000000
#define WS_EX_NOACTIVATE = 0x08000000
#define WS_EX_NOREDIRECTIONBITMAP = 0x00200000

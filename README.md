# WinApp

WinApp is a simple Python GUI toolkit and WinAPI wrapper for Windows without any external dependancies, other then Python and Windows itself.

The idea is to allow to create relatively small and fast Windows applications (`.exes`) using Python, applications that are based on the classic [Windows API](https://en.wikipedia.org/wiki/Windows_API) and basically written in a [Petzold](https://en.wikipedia.org/wiki/Charles_Petzold) C style, with some syntactic OOP sugar added on top.

## Setup

```
pip install git+https://github.com/59de44955ebd/winapp.git
```

## Hello World Examples

```python
from winapp.mainwin import *

main = MainWin(
    window_title = 'Hello World!',
    width = 320, height = 240,
)
main.show()
main.run()
```
![](screenshots/hello_win11.png)

Same as above, but this time using dark mode:
```python
from winapp.mainwin_themed import *

main = MainWin(
    window_title = 'Hello World!',
    width = 320, height = 240,
)
main.apply_theme(True)
main.show()
main.run()
```
![](screenshots/hello_win11_dark.png)

Same as above, but this time using the user's current theme, and switching dark/light mode at runtime when the user changes the theme in the system settings:
```python
from winapp.mainwin_themed import *

main = MainWin(
    window_title = 'Hello World!',
    width = 320, height = 240,
)

if reg_should_use_dark_mode():
    main.apply_theme(True)

def on_WM_SETTINGCHANGE(hwnd, wparam, lparam):
    if lparam and cast(lparam, LPCWSTR).value == 'ImmersiveColorSet':
        main.apply_theme(reg_should_use_dark_mode())

main.register_message_callback(WM_SETTINGCHANGE, on_WM_SETTINGCHANGE)

main.show()
main.run()
```

## Controls

For the following 16 native [Windows controls](https://learn.microsoft.com/en-us/windows/win32/controls/window-controls) Python [wrapper classes](src/winapp/controls/) are provided that optionally also support [theming](src/winapp/controls_themed/) (light/dark mode):

* [Button](https://learn.microsoft.com/en-us/windows/win32/controls/buttons)
* [ComboBox](https://learn.microsoft.com/en-us/windows/win32/controls/combo-boxes)
* [ComboBoxEx](https://learn.microsoft.com/en-us/windows/win32/controls/comboboxex-control-reference)
* [Edit](https://learn.microsoft.com/en-us/windows/win32/controls/edit-controls)
* [ListBox](https://learn.microsoft.com/en-us/windows/win32/controls/list-boxes)
* [ListView](https://learn.microsoft.com/en-us/windows/win32/controls/list-view-control-reference)
* [Progress](https://learn.microsoft.com/en-us/windows/win32/controls/progress-bar-control-reference) (aka progress bar)
* [RichEdit](https://learn.microsoft.com/en-us/windows/win32/controls/rich-edit-controls)
* [Static](https://learn.microsoft.com/en-us/windows/win32/controls/static-controls)
* [StatusBar](https://learn.microsoft.com/en-us/windows/win32/controls/status-bar-reference)
* [TabControl](https://learn.microsoft.com/en-us/windows/win32/controls/tab-control-reference)
* [ToolBar](https://learn.microsoft.com/en-us/windows/win32/controls/toolbar-control-reference)
* [Tooltips](https://learn.microsoft.com/en-us/windows/win32/controls/tooltip-control-reference)
* [TrackBar](https://learn.microsoft.com/en-us/windows/win32/controls/trackbar-control-reference) (aka slider)
* [TreeView](https://learn.microsoft.com/en-us/windows/win32/controls/tree-view-control-reference)
* [UpDown](https://learn.microsoft.com/en-us/windows/win32/controls/up-down-control-reference) (aka spin box)

Note: Windows provides some more native controls, like [DateTime](https://learn.microsoft.com/en-us/windows/win32/controls/date-and-time-picker-control-reference), [Header](https://learn.microsoft.com/en-us/windows/win32/controls/header-control-reference), [MonthCal](https://learn.microsoft.com/en-us/windows/win32/controls/month-calendar-control-reference), [Pager](https://learn.microsoft.com/en-us/windows/win32/controls/pager-control-reference) or [SysLink](https://learn.microsoft.com/en-us/windows/win32/controls/syslink-control-entry), but those are a) rarely used and b) very difficult to theme, which is why no wrappers are provided for now.

## Concepts

### Inheritance, parent-child relationship and theming

Both main windows (`MainWin`) and controls inherit from a simple base class called `Window`. A window may or may not have a parent, and may or may not have children. When controls are embedded into a main window (or a custom container window with a custom window procedure), they are internally added to its children list. If dark/light mode is changed for the main window, this is (recursively) propagated to all children, which allows switching between dark and light mode even for complex GUIs with a single command.

### Window messages and subclassing

All windows, which includes wrapped controls, provide a method called `register_message_callback` (as well as `unregister_message_callback`) that allows to specify callback functions for received [window messages](https://learn.microsoft.com/en-us/windows/win32/learnwin32/window-messages). For controls this is implemented by overwriting the internally used [window procedure](https://en.wikipedia.org/wiki/WindowProc) (WindowProc) with a new one, which then also calls the original procedure. This technique is called [subclassing](https://learn.microsoft.com/en-us/windows/win32/Controls/subclassing-overview) in the Windows world.

### Custom events

For the interaction of windows/controls that are under your code control, instead of sending window messages back and forth there is also a simpler mechanism, every window provides the methods `connect`, `disconnect` and `emit`, which allow to specify callbacks for arbitrary events (=numbers), and arbitrary arguments can be passed when sending the event with `emit` to all current listeners. The wording is adopted from Qt's signal-slot-mechanism.

### Application resources and freezing executables

Folder [tools/rc_compile](tools/rc_compile/) contains some binaries needed for compiling plain-text `.rc` recources files into a `resources.dll` file that contains all resources your application needs, e.g. menus, accelerator tables, dialogs, bitmaps, icons, a version resource, a manifest etc. See [tools/make_resources_dll.cmd](tools/make_resources_dll.cmd) for usage.

While developing you can then load this compiled `resources.dll` as external module.

When freezing with `pyinstaller`, then contents of `resources.dll` can be added to the final `.exe` file itself, so the frozen application does not depend on this `.dll` anymore.

Here a minimal demo app that loads an application menu (i.e. the main window's menubar), an accelerator table and the application's window icon either from an external `resources.dll` (at dev time) or from the frozen `.exe` itself:

```python
import os
import sys
from winapp.mainwin import *

IS_FROZEN = getattr(sys, 'frozen', False)
if IS_FROZEN:
    HMOD_RESOURCES = kernel32.GetModuleHandleW(None)  # The frozen .exe itself
else:
    APP_DIR = os.path.dirname(__file__)
    HMOD_RESOURCES = kernel32.LoadLibraryW(os.path.join(APP_DIR, 'resources.dll'))

main = MainWin(
    window_title = 'MyApp',
    h_accel = user32.LoadAcceleratorsW(HMOD_RESOURCES, LPCWSTR(1)),
    h_icon = user32.LoadIconW(HMOD_RESOURCES, LPCWSTR(1)),
    h_menu = user32.LoadMenuW(HMOD_RESOURCES, LPCWSTR(1)),
)

def on_WM_COMMAND(hwnd, wparam, lparam):
    menu_item_id = LOWORD(wparam)
    # Handle the different menu_item_ids here

main.register_message_callback(WM_COMMAND, on_WM_COMMAND)

main.show()
main.run()
```

And here how the contents of `resources.dll` can be added to the frozen `.exe` when running `pyinstaller`:

```
set APP_NAME=MyApp
set APP_DIR=src\my_app

pyinstaller --noupx -w -n "%APP_NAME%" -i NONE -r "%APP_DIR%\resources.dll" -D "%APP_DIR%\main.py"
```
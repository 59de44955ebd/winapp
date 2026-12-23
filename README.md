# WinApp

WinApp is a simple Python GUI toolkit and WinAPI wrapper for Windows without any external dependancies, other then Python and Windows itself. It's a lightweight alternative to [pywin32](https://pypi.org/project/pywin32/), with dark mode support built in and easier to freeze.

Its purpose is the creation of relatively small and fast Windows applications (`.exes`) using Python, applications that are based on the classic [Windows API](https://en.wikipedia.org/wiki/Windows_API) and basically written in a [Petzold](https://en.wikipedia.org/wiki/Charles_Petzold) C style, with some syntactic OOP sugar added on top.

Demo application [controls_demo](demos/controls_demo/) allows to see various controls and switch between light and dark mode (via `Ctrl+D`). 

![](screenshots/controls_demo_win11_dark.png)

## Setup

```
pip install git+https://github.com/59de44955ebd/winapp.git
```
or
```
git clone https://github.com/59de44955ebd/winapp.git
cd winapp
pip install .
```
To check if everything works fine you might then run e.g. this:
```
python -m winapp.mainwin_themed
```

For quick testing most controls also implement `__main__`, so you could alternatively e.g. also run this:
```
python -m winapp.controls_themed.tabcontrol
```

## Hello World Examples

```python
from winapp.mainwin import *

main = MainWin(
    window_text = 'Hello World!',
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
    window_text = 'Hello World!',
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
    window_text = 'Hello World!',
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

## Dialog Apps

An alternative to apps based on `MainWin` and a programmatically created GUI are apps where the main window is a preconfigured dialog that is loaded as resource at runtime (similar to using `.ui` files for the main window in Qt).

This can be done with wrapper class `MainDlg`. Here a minimal example:
```python
import os
import sys

from winapp.maindlg import *

if getattr(sys, 'frozen', False):
    HMOD_RESOURCES = kernel32.GetModuleHandleW(None)
else:
    HMOD_RESOURCES = kernel32.LoadLibraryW(os.path.join(os.path.dirname(__file__), 'resources.dll'))

main = MainDlg(HMOD_RESOURCES, dialog_id = 1)
main.run()
```

Folder [demos](demos/) contains a more advanced [example](demos/dialog_app_demo/), here a screenshot of it in light and dark mode:

![](screenshots/dialog_app.png)

A nice little tool for creating and editing such dialogs - as well as dealing with resources in `.rc` files in general - is `ResEd`. It's small (391 KB), portable, [open source](https://sourceforge.net/p/fbedit/code/HEAD/tree/ResEd22/), written in Assembler and part of the [FbEdit](https://sourceforge.net/projects/fbedit/) project. It's way easier and faster to use than Visual Studio or similar.

<img src="screenshots/resed.png" alt="drawing" width="400"/>

A copy of ResEd can be found in the [utilities folder](/utilities/ResEd). This folder also contains copies of the following development tools: 

* [Resource Hacker](https://www.angusj.com/resourcehacker/) - tool for inspecting and editing resources in binaries
* [Control Spy](https://learn.microsoft.com/en-us/windows/win32/controls/control-spy) - tool for inspecting received messages and sent notifications of various Windows controls
* [DropViewer](https://github.com/59de44955ebd/DropViewer) - tool based on Python and WinApp for inspecting Windows drop and clipboard data

## Controls

Python [wrapper classes](winapp/controls/) are provided for the following 26 native [Windows controls](https://learn.microsoft.com/en-us/windows/win32/controls/window-controls):

* [Animation](https://learn.microsoft.com/en-us/windows/win32/controls/animation-control-reference)
* [Button](https://learn.microsoft.com/en-us/windows/win32/controls/buttons)
* [ComboBox](https://learn.microsoft.com/en-us/windows/win32/controls/combo-boxes)
* [ComboBoxEx](https://learn.microsoft.com/en-us/windows/win32/controls/comboboxex-control-reference) (ComboBox with images)
* [DateTimePicker](https://learn.microsoft.com/en-us/windows/win32/controls/date-and-time-picker-control-reference)
* [Edit](https://learn.microsoft.com/en-us/windows/win32/controls/edit-controls)
* [Header](https://learn.microsoft.com/en-us/windows/win32/controls/header-control-reference)
* [HotKey](https://learn.microsoft.com/en-us/windows/win32/controls/hot-key-control-reference) (input for key shortcuts)
* [IpAddress](https://learn.microsoft.com/en-us/windows/win32/controls/ip-address-control-reference) (input for IPv4 addresses)
* [ListBox](https://learn.microsoft.com/en-us/windows/win32/controls/list-boxes)
* [ListView](https://learn.microsoft.com/en-us/windows/win32/controls/list-view-control-reference)
* [MonthCalendar](https://learn.microsoft.com/en-us/windows/win32/controls/month-calendar-control-reference)
* [Pager](https://learn.microsoft.com/en-us/windows/win32/controls/pager-control-reference)
* [ProgressBar](https://learn.microsoft.com/en-us/windows/win32/controls/progress-bar-control-reference)
* [Rebar](https://learn.microsoft.com/en-us/windows/win32/controls/rebar-control-reference)
* [RichEdit](https://learn.microsoft.com/en-us/windows/win32/controls/rich-edit-controls)
* [Scrollbar](https://learn.microsoft.com/en-us/windows/win32/controls/scroll-bars)
* [Static](https://learn.microsoft.com/en-us/windows/win32/controls/static-controls) (non-editable text)
* [StatusBar](https://learn.microsoft.com/en-us/windows/win32/controls/status-bar-reference)
* [SysLink](https://learn.microsoft.com/en-us/windows/win32/controls/syslink-control-entry) (text with hyperlinks)
* [TabControl](https://learn.microsoft.com/en-us/windows/win32/controls/tab-control-reference)
* [Toolbar](https://learn.microsoft.com/en-us/windows/win32/controls/toolbar-control-reference)
* [Tooltips](https://learn.microsoft.com/en-us/windows/win32/controls/tooltip-control-reference)
* [Trackbar](https://learn.microsoft.com/en-us/windows/win32/controls/trackbar-control-reference) (aka slider)
* [TreeView](https://learn.microsoft.com/en-us/windows/win32/controls/tree-view-control-reference)
* [UpDown](https://learn.microsoft.com/en-us/windows/win32/controls/up-down-control-reference) (aka spin box)

All controls optionally also support [theming](winapp/controls_themed/) (light/dark mode).

## Custom Controls

Mainly for demonstration purposes, to show how custom controls can be written, two [custom controls](winapp/custom_controls) are provided:

* [Slider](winapp/custom_controls/slider.py)
* [Splitter](winapp/custom_controls/splitter.py)

## Concepts

### Inheritance, parent-child relationship and theming

Both main windows (`MainWin`) and controls inherit from a simple base class called `Window`. A window may or may not have a parent, and may or may not have children. When controls are embedded into a main window (or a custom container window with a custom window procedure), they are internally added to its children list. If dark/light mode is changed for the main window, this is (recursively) propagated to all children, which allows switching between dark and light mode even for complex GUIs with a single command.

### Window messages and subclassing

All windows, which includes wrapped controls, provide a method called `register_message_callback` (as well as `unregister_message_callback`) that allows to specify callback functions for received [window messages](https://learn.microsoft.com/en-us/windows/win32/learnwin32/window-messages). For controls this is implemented by overwriting the internally used [window procedure](https://en.wikipedia.org/wiki/WindowProc) (WindowProc) with a new one, which then also calls the original procedure. This technique is called [subclassing](https://learn.microsoft.com/en-us/windows/win32/Controls/subclassing-overview) in the Windows world.

### Custom events

For the interaction of windows/controls that are under your code control, instead of sending window messages back and forth there is also a simpler mechanism, every window provides the methods `connect`, `disconnect` and `emit`, which allow to specify callbacks for arbitrary events (=numbers), and arbitrary arguments can be passed when sending the event with `emit` to all current listeners. The wording is adopted from Qt's signal-slot-mechanism.

### Application resources and freezing executables

Folder [tools](winapp/tools/) contains a script called [rc_compile.py](winapp/tools/rc_compile.py) as well as a minimal set of binaries needed for compiling plain-text `.rc` recources files into a `resources.dll` file that contains all resources your application needs, e.g. menus, accelerator tables, dialogs, bitmaps, icons, a version resource, a manifest etc.

Executing the following commands inside a resources folder would compile `resources.rc` and save both a `resources.dll` and a `resources_h.py` in the parent folder:
```
python -m winapp.tools.rc_compile resources.rc ..\resources.dll
python -m winapp.tools.make_resources_h . ..
```

While developing you can then load this compiled `resources.dll` as external module.

When freezing with `pyinstaller`, then contents of `resources.dll` can be added to the final `.exe` file itself, so the frozen application does not depend on this `.dll` anymore.

Here a minimal demo app that loads an application menu (i.e. the main window's menubar), an accelerator table and the application's window icon either from an external `resources.dll` (at dev time) or from the frozen `.exe` itself:

```python
import os
import sys
from winapp.mainwin import *
from resources_h import *

IS_FROZEN = getattr(sys, 'frozen', False)
if IS_FROZEN:
    HMOD_RESOURCES = kernel32.GetModuleHandleW(None)  # The frozen .exe itself
else:
    APP_DIR = os.path.dirname(__file__)
    HMOD_RESOURCES = kernel32.LoadLibraryW(os.path.join(APP_DIR, 'resources.dll'))

main = MainWin(
    window_text = 'MyApp',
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

## Demos

In addition to `controls_demo` and `dialog_app_demo` the [demos folder](demos/) also contains the following demos:

### Editor

[Editor](demos/editor/) is basically a clone/rewrite of classic [Windows Notepad](https://en.wikipedia.org/wiki/Windows_Notepad), but with dark mode support. It demonstrates various dialog types (open/save file, page setup, print, search, replace, font select), printing on a printer and how localisation can be implemented via (optional) external `resources_<locale>.dll` files. The core application is english localized, but if a `resources_<locale>.dll` matching the user's locale (e.g. `resources_de_DE.dll` or `resources_fr_FR.dll`) is found at runtime (in the app's companion folder `data`), this will be used instead.

![](screenshots/editor_dark.png)

### WordPadX

[WordPadX](demos/wordpadx/) is a clone of classic (pre Win 7) [Windows WordPad](https://en.wikipedia.org/wiki/WordPad) written in pure Python.

Differences to original WordPad:
* No tab stop ruler (but tab stops can be edited per paragraph via tabs dialog)
* No print preview
* No support for embedded OLE objects (pointless), only images. Images can be embedded either by dropping them into the editor, via menu or via clipboard.
* Dropping a document into the editor loads the document (instead of embedding it).
* Natively supported document formats: .rtf and .txt. If [pandoc.exe](https://github.com/jgm/pandoc/releases) is found in the system path, the following document formats are also supported: .docx .odt .md .htm .epub
* Localized only for english and german (more languages can be added by duplicating and editing .json files in the resources folder)

![](screenshots/wordpadx.png)

### Brightness Control

[Brightness Control](demos/brightnesscontrol/) demonstrates how to write system tray apps. While running (in the background, i.e. without visible window and taskbar entry), it adds an icon to the system tray. If you click on this icon, a slider (trackbar) is shown that allows to adjust the brightness of the (first) display/monitor.

![](screenshots/brightnesscontrol.png)

# WinApp

WinApp is a simple Python GUI toolkit and WinAPI wrapper for Windows without any external dependancies.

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

Same as above, but using dark mode:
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

Same as above, but using the user's current theme, and switching dark/light mode at runtime when the user changes the theme in the system settings:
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

For the following 16 native Windows controls [wrappers](src/winapp/controls/) are provided that optionally also support [theming](src/winapp/controls_themed/) (light/dark mode):

* button
* combobox
* comboboxex
* edit
* listbox
* listview
* progress
* richedit
* static
* statusbar
* tabcontrol
* toolbar
* tooltips
* trackbar
* treeview
* updown

## Concepts

### Inheritance, parent-child relationship and theming

Both main windows (`MainWin`) and controls inherit from a simple base class called `Window`. A window may or may not have a parent, and may or may not have children. When controls are embedded into a main window (or a custom container window with a custom windows procedure), they are internally added to its children list. If dark/light mode is changed for the main window, this is (recursively) propagated to all children, which allows switching between dark and light mode even for complex GUIs with a single command.

### Windows messages and subclassing

All windows, which includes controls, provide a method called `register_message_callback` (as well as `unregister_message_callback`) that allows to specify callback functions for received native Windows messages. For controls this is implemented by overwriting the internally used Windows procedure with a new one (which then automatically also calls the original procedure), a technique called [subclassing](https://learn.microsoft.com/en-us/windows/win32/Controls/subclassing-overview) in the Windows world.

### Custom events

For the interaction of windows/controls that are under your code control, instead of sending Windows messages back and forth there is also a simpler mechanism, every window provides the methods `connect`, `disconnect` and `emit`, which allow to specify callbacks for arbitrary events (=integers), and arbitrary arguments can be passed when sending the event with `emit` to all current listeners. The wording is adopted from Qt's signal-slot-mechanism.

### Application resources and freezing executables

Folder [tools/rc_compile](tools/rc_compile/) contains some binaries needed for compiling plain-text `.rc` recources files into a `resources.dll` file that contains all resources your application needs, e.g. menus, accelerator tables, dialogs, bitmaps, icons, a version resource, a manifest etc. See [tools/make_resources_dll.cmd](tools/make_resources_dll.cmd) for usage.

While developing you can then load this compiled `resources.dll` as external module.

When freezing with `pyinstaller`, then contents of `resources.dll` can be added to the final `.exe` file itself, so the frozen application does not depend on this `.dll` anymore.

Here a minimal demo app that loads an application menu (i.e. the main window's menubar), an accelerator table and the application's icon either from an external resources.dll (at dev time) or from the frozen .exe itself:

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

And here how the contents of `resources.dll` caan be added to the frozen `.exe` when running `pyinstaller`:

```
set APP_NAME=MyApp
set APP_DIR=src\my_app

pyinstaller --noupx -w -n "%APP_NAME%" -i NONE -r "%APP_DIR%\resources.dll" -D "%APP_DIR%\main.py"
```
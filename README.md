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

### Inheritance, Parent-Child Relationship and Theming

Both main windows (`MainWin`) and controls inherit from a simple base class called `Window`. A window may or may not have a parent, and may or may not have children. When controls are embedded into a main window (or a custom container window with a custom windows procedure), they are internally added to its children list. If dark/light mode is changed for the main window, this is (recursively) propagated to all children, which allows switching between dark and light mode even for complex GUIs with a single command.

### Windows messages and subclassing

All windows, which includes controls, provide a method called `register_message_callback` (as well as `unregister_message_callback`) that allows to specify callback functions for received native Windows messages. For controls this is implemented by overwriting the internally used Windows procedure with a new one (which then automatically also calls the original procedure), a technique called [subclassing](https://learn.microsoft.com/en-us/windows/win32/Controls/subclassing-overview) in the Windows world.

### Custom events

For the interaction of windows/controls that are under your code control, instead of sending Windows messages back and forth there is also a simpler mechanism, every window provides the methods `connect`, `disconnect` and `emit`, which allow to specify callbacks for arbitrary events (=integers), and arbitrary arguments can be passed when sending the event with `emit` to all current listeners. The wording is adopted from Qt's signal-slot-mechanism.

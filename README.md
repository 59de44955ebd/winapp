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

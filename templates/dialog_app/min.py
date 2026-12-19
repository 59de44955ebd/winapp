import os
import sys

from winapp.maindlg import *

if getattr(sys, 'frozen', False):
    HMOD_RESOURCES = kernel32.GetModuleHandleW(None)
else:
    HMOD_RESOURCES = kernel32.LoadLibraryW(os.path.join(os.path.dirname(__file__), 'resources.dll'))

main = MainDlg(HMOD_RESOURCES, dialog_id = 1)
main.run()

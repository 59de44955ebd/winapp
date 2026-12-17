"""
This script (heuristically) extracts the actually used Windows API constants
from the rather big script const.py and then overwrites it with a reduced version.

It should only be applied to a local copy of the winapp package.
"""
import glob
import os
import sys
import winapp.const as c

if __name__ == '__main__':

    if len(sys.argv) < 3:
        print('Usage: python compile_const.py "<path-to-copy-of-winapp>" "<path-to-your-project-sources>" [<additional-source-dirs>...]')
        sys.exit()

    winapp_dir = sys.argv[1]

    total_code = ''

    ########################################
    # Step 1: create a large string with all non-module python code used by the app.
    ########################################
    for fn in glob.glob(f'{winapp_dir}/**/*.py', recursive=True):
        if fn.endswith('winapp\\const.py'):
            continue
        with open(fn, 'r') as f:
            total_code += f.read()
    for src_dir in sys.argv[2:]:
        for fn in glob.glob(f'{src_dir}/**/*.py', recursive=True):
            with open(fn, 'r') as f:
                total_code += f.read() + ' '

    ########################################
    # Step 2: check all constants from const.py if they appear as string somewhere in the code,
    # and only save those in const_c.py that do.
    # (we don't care about false positives, the goal here is to reduce the file/memory size in total)
    ########################################
    with open(f'{winapp_dir}\\const.py', 'w') as f:
        f.write('""" This is a "compiled" version containing only those constants that are actually used by the application """\n\n')
        d = c.__dict__
        for k in sorted(d.keys()):
            if k.startswith('__'):
                continue
            if k in total_code:
                v = d[k]
                f.write(f'{k} = "{v}"\n' if type(v) == str else f'{k} = {v}\n')

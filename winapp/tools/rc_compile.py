import os
import sys

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('Usage: rc_compile.py <rc-file> [output-dir]')
        sys.exit()

    APP_DIR = os.getcwd()
    BIN_DIR = os.path.realpath(os.path.join(os.path.dirname(__file__), 'bin'))

    RC_FILE = sys.argv[1]
    OUT_DIR = sys.argv[2] if len(sys.argv) > 2 else os.path.join(APP_DIR, '..')

    DLL_FILE = os.path.join(OUT_DIR, os.path.splitext(os.path.basename(RC_FILE))[0] + '.dll')

    with open(os.path.join(APP_DIR, 'resources.h'), 'r') as f:
        lines = f.read().split('\n')

    lines_py = []
    for line in lines:
        if line.startswith('#define '):
            parts = line[8:].strip().split(' ')
            lines_py.append(parts[0] + ' = ' + parts[1])
    with open(os.path.join(OUT_DIR, 'resources.py'), 'w') as f:
        f.write('\n'.join(lines_py))

    os.environ['PATH'] = BIN_DIR
    os.environ['INCLUDE'] = BIN_DIR

    exit_code = os.system(f'rc /nologo /fo {RC_FILE}.res {RC_FILE}')
    if exit_code != 0:
        sys.exit(exit_code)
    exit_code = os.system(f'link /nologo /dll /NOENTRY /MACHINE:X86 {RC_FILE}.res /OUT:{DLL_FILE}')
    os.system('del /Q *.res 2>nul')
    sys.exit(exit_code)

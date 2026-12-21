import os
import sys

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print(f'Usage: {os.path.basename(__file__)} <rc-file> <dll-file>')
        sys.exit()

    bin_dir = os.path.realpath(os.path.join(os.path.dirname(__file__), 'bin'))

    rc_file = sys.argv[1]
    dll_file = sys.argv[2]

    os.environ['PATH'] = bin_dir
    os.environ['INCLUDE'] = bin_dir

    exit_code = os.system(f'rc /nologo /fo {rc_file}.res {rc_file}')
    if exit_code != 0:
        sys.exit(exit_code)
    exit_code = os.system(f'link /nologo /dll /NOENTRY /MACHINE:X86 {rc_file}.res /OUT:{dll_file}')
    os.system('del /Q *.res 2>nul')
    sys.exit(exit_code)

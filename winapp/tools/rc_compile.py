import os
import sys

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('Usage: rc_compile.py <rc-file> [output-dir]')
        sys.exit()

    bin_dir = os.path.realpath(os.path.join(os.path.dirname(__file__), 'bin'))

    rc_file = sys.argv[1]
    rc_dir = os.path.realpath(os.path.dirname(rc_file))
    out_dir = sys.argv[2] if len(sys.argv) > 2 else rc_dir

    dll_file = os.path.join(out_dir, os.path.splitext(os.path.basename(rc_file))[0] + '.dll')

    include_files = [f for f in os.listdir(rc_dir) if f.lower().endswith('.h')]
    if include_files:
        lines_py = []
        for filename in include_files:
            with open(os.path.join(rc_dir, filename), 'r') as f:
                lines = f.read().split('\n')
            for line in lines:
                if line.startswith('#define '):
                    parts = line[8:].strip().split(' ', 1)
                    lines_py.append(parts[0] + ' = ' + parts[1])

        with open(os.path.join(out_dir, 'resources.py'), 'w') as f:
            f.write('\n'.join(lines_py))

    os.environ['PATH'] = bin_dir
    os.environ['INCLUDE'] = bin_dir

    exit_code = os.system(f'rc /nologo /fo {rc_file}.res {rc_file}')
    if exit_code != 0:
        sys.exit(exit_code)
    exit_code = os.system(f'link /nologo /dll /NOENTRY /MACHINE:X86 {rc_file}.res /OUT:{dll_file}')
    os.system('del /Q *.res 2>nul')
    sys.exit(exit_code)

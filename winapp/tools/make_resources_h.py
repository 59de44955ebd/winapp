import os
import sys

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print(f'Usage: {os.path.basename(__file__)} <resources-dir> <dest-dir>')
        sys.exit()

    res_dir = sys.argv[1]
    dest_dir = sys.argv[2]

    include_files = [f for f in os.listdir(res_dir) if f.lower().endswith('.h')]
    if include_files:
        lines_py = []
        for filename in include_files:
            with open(os.path.join(res_dir, filename), 'r') as f:
                lines = f.read().split('\n')
            for line in lines:
                if line.startswith('#define '):
                    parts = line[8:].strip().split(' ', 1)
                    lines_py.append(parts[0] + ' = ' + parts[1])

        with open(os.path.join(dest_dir, 'resources_h.py'), 'w') as f:
            f.write('\n'.join(lines_py))

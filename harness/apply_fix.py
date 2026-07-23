"""Apply a trusted release patch to its exact source snapshot using Python alone."""
from pathlib import Path
import re
import sys


def apply(root, patch):
    changes = {}
    for section in re.split(r'(?=^--- (?:a/|/dev/null))', patch.read_text(), flags=re.M)[1:]:
        lines = section.splitlines(keepends=True)
        dest = root / lines[1].strip().removeprefix('+++ b/')
        if not dest.resolve().is_relative_to(root.resolve()):
            raise ValueError('Patch path outside repository')
        old = dest.read_text().splitlines(keepends=True) if dest.exists() else []
        result = []
        at = 0
        for line in lines[2:]:
            if line.startswith('@@'):
                start = max(0, int(re.match(r'@@ -(\d+)', line)[1])-1)
                result.extend(old[at:start])
                at = start
                continue
            if line.startswith((' ', '-')):
                if old[at] != line[1:]:
                    raise ValueError(f'Unexpected base in {dest}, line {at+1}')
                at += 1
            if line.startswith((' ', '+')):
                result.append(line[1:])
        changes[dest] = ''.join(result + old[at:])
    if not changes:
        raise ValueError('Empty patch')
    for path, content in changes.items():
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(content)


if __name__ == '__main__':
    apply(Path.cwd(), Path(sys.argv[1]))

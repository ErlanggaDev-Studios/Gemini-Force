#!/usr/bin/env python3
"""Build the plaintext mirror of every skill file.

Some native assistants accept only .txt attachments. This script copies each
skill byte for byte into plaintext/<name>.txt so the mirror can never drift from
the markdown source. Run from the repository root:

    python3 tools/build-plaintext.py
"""
import glob
import os
import shutil

SKILLS = ['base-rule.md', 'notebook-source-guide-v4.6.md'] + sorted(glob.glob('Gemini-split-force/*.md'))
OUT = 'plaintext'

HEADER = """Gemini-Force — plaintext mirror
================================

Every .txt file here is a byte-for-byte copy of its markdown source one folder up,
made for assistants that refuse .md attachments. Do not edit these files by hand:
edit the .md and run `python3 tools/build-plaintext.py`.

Order of installation: base-rule.txt first, then the module you need, then (if you
use routing) 00-skill-router.txt. One module per session is the intended use.
"""


def main():
    os.makedirs(OUT, exist_ok=True)
    for path in SKILLS:
        target = os.path.join(OUT, os.path.basename(path)[:-3] + '.txt')
        shutil.copyfile(path, target)
        print(f'{path} -> {target}')
    with open(os.path.join(OUT, 'README.txt'), 'w', encoding='utf-8', newline='\n') as handle:
        handle.write(HEADER)
    print(f'{len(SKILLS)} files mirrored into {OUT}/')


if __name__ == '__main__':
    main()

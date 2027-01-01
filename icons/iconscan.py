#!/usr/bin/env python3
"""List menu apps whose icon a theme does not have itself. Usage: iconscan.py THEME_DIR"""
import configparser, os, sys
from pathlib import Path

H = Path.home()
DIRS = [H/'.local/share/applications', H/'.local/share/flatpak/exports/share/applications',
        Path('/var/lib/flatpak/exports/share/applications'), Path('/usr/local/share/applications'), Path('/usr/share/applications')]

def apps():
    """Visible launchers, the user's copy winning over the system one: {id: (name, icon)}"""
    seen = {}
    for d in DIRS:
        for f in sorted(d.rglob('*.desktop')) if d.is_dir() else []:
            i = str(f.relative_to(d)).replace('/', '-')
            if i in seen or not f.exists(): continue  # a dead link is not an app
            c = configparser.RawConfigParser(strict=False, interpolation=None); c.optionxform = str
            try: c.read(f, encoding='utf-8')
            except (configparser.Error, UnicodeDecodeError): continue
            e = c['Desktop Entry'] if c.has_section('Desktop Entry') else {}
            hide = e.get('NoDisplay', '').lower() == 'true' or e.get('Hidden', '').lower() == 'true'
            seen[i] = None if hide or e.get('Type', 'Application') != 'Application' else (e.get('Name', i), e.get('Icon', ''))
    return {k: v for k, v in seen.items() if v}

def names(theme):
    return {p.stem if p.suffix in ('.svg', '.png') else p.name for p in Path(theme).rglob('*') if p.suffix in ('.svg', '.png') and p.exists()}

if __name__ == '__main__':
    have = names(sys.argv[1]); a = apps(); miss = {k: v for k, v in a.items() if v[1] not in have}
    print(f'{len(a)} apps, {len(miss)} missing')
    for k, (n, i) in miss.items(): print(f'{k} | {n} | {i}')

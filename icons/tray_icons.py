#!/usr/bin/env python3
"""Make Panel Colorizer swap the tray icons that apps draw themselves for ones from your icon theme.
  tray_icons.py        turn on
  tray_icons.py off    turn off and put the old settings back"""
import json, subprocess, sys
from pathlib import Path

# app id or title (regex) -> icon name in the theme
ICONS = {'^Claude_status_icon': 'claude', '^discord_status_icon': 'discord-tray', '^clipguin$': 'clipguin',
         '^heroic_status_icon': 'heroic', '^spotify': 'spotify'}
SAVED = Path.home() / '.config/panel-colorizer.before-blissnight.json'
KEYS = {'isEnabled': True, 'globalSettings': '{}', 'systemTrayIconsReplacementEnabled': False,
        'systemTrayIconUserReplacements': '[]', 'systemTrayIconBuiltinReplacementsEnabled': True}

def shell(js):
    # shortcut: only the first panel with both a tray and Panel Colorizer, loop over panels if someone has more
    r = subprocess.run(['qdbus6', 'org.kde.plasmashell', '/PlasmaShell', 'evaluateScript',
        "var w = panels().filter(p => p.widgets('org.kde.plasma.systemtray').length)"
        ".map(p => p.widgets('luisbocanegra.panel.colorizer')[0]).filter(w => w)[0];"
        "if (w) { w.currentConfigGroup = ['General'];" + js + "print('ok'); }"], capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr.strip() or 'Plasma did not answer')
    if not r.stdout.strip().endswith('ok'): sys.exit('Add the Panel Colorizer widget to the panel that has the tray. ' + r.stdout.strip())
    return r.stdout.strip()[:-2]

def write(kv):
    shell(''.join(f'w.writeConfig({json.dumps(k)}, {json.dumps(v)});' for k, v in kv.items()) + 'w.reloadConfig();')

def plain(g):
    """Switch off every look, so the Plasma style alone draws the panel."""
    for part in ('panel', 'widgets', 'trayWidgets'):
        for state in g.setdefault(part, {}).values():
            if isinstance(state, dict) and 'enabled' in state: state['enabled'] = False
    for part in ('panel', 'widgets', 'trayWidgets'): g[part].setdefault('normal', {})['enabled'] = False
    g['nativePanel'] = {**g.get('nativePanel', {}), 'background': {'enabled': True, 'opacity': 1, 'shadow': True},
                        'floatingDialogs': False, 'floatingDialogsAllowOverride': False, 'fillAreaOnDeFloat': False}
    return g

def turned_on(old):
    """New settings. Someone who already uses Panel Colorizer keeps their look and their own rules."""
    own = [r for r in json.loads(old['systemTrayIconUserReplacements']) if r.get('match') not in ICONS]
    new = {'systemTrayIconUserReplacements': json.dumps(own + [{'description': i, 'match': m, 'icon': i, 'enabled': True} for m, i in ICONS.items()]),
           'systemTrayIconsReplacementEnabled': True, 'isEnabled': True}
    if not old['systemTrayIconsReplacementEnabled']: new['systemTrayIconBuiltinReplacementsEnabled'] = False
    if not old['isEnabled']: new['globalSettings'] = json.dumps(plain(json.loads(old['globalSettings'])))
    return new

def test():
    look = json.dumps({'widgets': {'normal': {'enabled': True}}})
    old = {**KEYS, 'globalSettings': look, 'systemTrayIconUserReplacements': '[{"match": "mine"}]'}
    new = turned_on(old)
    assert 'globalSettings' not in new and '"mine"' in new['systemTrayIconUserReplacements']
    off = json.loads(turned_on({**old, 'isEnabled': False})['globalSettings'])
    assert not off['widgets']['normal']['enabled'] and off['nativePanel']['background']['opacity'] == 1
    assert turned_on({**old, **new})['systemTrayIconUserReplacements'] == new['systemTrayIconUserReplacements']

if __name__ == '__main__':
    if sys.argv[1:] == ['test']: test()
    elif sys.argv[1:] == ['off']:
        write(json.loads(SAVED.read_text()) if SAVED.exists() else {'systemTrayIconsReplacementEnabled': False})
        SAVED.unlink(missing_ok=True)
    elif not sys.argv[1:]:
        reads = ','.join(f'{json.dumps(k)}: w.readConfig({json.dumps(k)}, {json.dumps(v)})' for k, v in KEYS.items())
        old = json.loads(shell('print(JSON.stringify({' + reads + '}));'))
        new = turned_on(old)
        if not SAVED.exists(): SAVED.write_text(json.dumps(old))
        write(new)
    else: sys.exit(__doc__)

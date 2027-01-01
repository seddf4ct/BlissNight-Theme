"""Glyphs for apps YAMIS lacks, on a 64x64 grid: solid shape, details cut out (even-odd)."""
from math import cos, radians, sin

def disc(x, y, r, ry=None):
    ry = ry or r
    return f'M{x-r},{y} a{r},{ry} 0 1 0 {2*r},0 a{r},{ry} 0 1 0 {-2*r},0 Z '

def box(x, y, w, h, r=2):
    return (f'M{x+r},{y} h{w-2*r} a{r},{r} 0 0 1 {r},{r} v{h-2*r} a{r},{r} 0 0 1 {-r},{r} '
            f'h{-(w-2*r)} a{r},{r} 0 0 1 {-r},{-r} v{-(h-2*r)} a{r},{r} 0 0 1 {r},{-r} Z ')

def gear(x, y, ro, ri, teeth=8):
    p = []
    for i in range(teeth):
        for off, r in ((-.32, ri), (-.2, ro), (.2, ro), (.32, ri)):
            a = radians((i + off) * 360 / teeth - 90); p.append(f'{x+r*cos(a):.2f},{y+r*sin(a):.2f}')
    return 'M' + ' L'.join(p) + ' Z '

def tilted(x, y, rx, ry, deg):
    dx, dy = rx * cos(radians(deg)), rx * sin(radians(deg))
    return (f'M{x-dx:.2f},{y-dy:.2f} A{rx},{ry} {deg} 1 0 {x+dx:.2f},{y+dy:.2f} '
            f'A{rx},{ry} {deg} 1 0 {x-dx:.2f},{y-dy:.2f} Z ')

OTTER = ('M32,3 C39,3 43,5 45.5,8 A4.5,4.5 0 1 1 50,15 C51,24 43,30 32,30 C21,30 13,24 14,15 A4.5,4.5 0 1 1 18.5,8 C21,5 25,3 32,3 Z '
         + disc(24.5, 14, 2.6) + disc(39.5, 14, 2.6) + 'M28,18.5 h8 l-4,5 Z ')

GLYPHS = {
    'org.vanillaos.ApxGUI': box(5, 8, 54, 48, 6) + 'M14,20 L19,17 L33,32 L19,47 L14,44 L25,32 Z ' + 'M34,41 h16 v6 h-16 Z',
    'steam_icon_244210': 'M4,49 L34,17 V43 L27,47 V39 L20,43 L12,50 Z M23,35.5 L27,31 V33.5 Z M37,27 L60,12 V20 L44,31 V38 L60,28 V36 L37,51 Z',
    'clipguin': 'M47.9,16.6 A24,24 0 1 0 47.9,47.4 L38.4,39.2 A11.5,11.5 0 1 1 38.4,24.8 Z ' + disc(29.5, 32, 4) + 'M43,24.5 L60,32 L43,39.5 Z',
    'gg.clippy.Clippy': 'M26,7 H57 L53,20 H32 L24.5,44 H45 L41,57 H17 L8,48 L17,15 Z M35,24 L47,32 L30,40 Z',
    'com.pikaos.falcondgui': 'M12,59 C8,38 10,6 35,6 C49,6 58,16 59,28 C59,34 57,38 53,41 C53,36 50,33 44,33 C43,43 48,50 52,59 Z ' + disc(41, 19, 4) + 'M30,27 C33,35 32,42 27,49 C26,42 26,34 30,27 Z',
    'kgpg': 'M14,27 V21 C14,10 22,4 32,4 C42,4 50,10 50,21 V27 H52 A4,4 0 0 1 56,31 V56 A4,4 0 0 1 52,60 H12 A4,4 0 0 1 8,56 V31 A4,4 0 0 1 12,27 Z M22,27 H42 V21 C42,15 37,12 32,12 C27,12 22,15 22,21 Z '
            'M32,35 a5,5 0 0 1 2.8,9.1 L37,53 H27 L29.2,44.1 A5,5 0 0 1 32,35 Z',
    'org.indii.mendingwall': box(4, 7, 12, 24) + box(19, 7, 26, 24) + box(48, 7, 12, 24) + box(4, 34, 27, 24) + box(34, 34, 26, 24)
            + 'M27,11 L39,21 L33.5,21.8 L36.5,27.5 L33.5,29 L30.6,23.2 L27,27 Z ' + ''.join(box(x, y, 6, 6, 1) for x in (40, 48) for y in (39, 47)) + 'M9,42 h17 v3 h-17 Z M9,48 h11 v3 h-11 Z',
    'com.tenzen.photon': ('stroke', 'M38,16 L27,48 C24,57 15,57 13,50 M18,29 C18,15 31,7 42,8 C56,9 56,31 38,35 C35,35.6 33,35 31,34'),
    'com.pikaos.owler': 'M9,5 C14,11 20,12 26,12 H38 C44,12 50,11 55,5 C57,14 56,24 56,34 C56,50 46,60 32,60 C18,60 8,50 8,34 C8,24 7,14 9,5 Z '
            + disc(21.5, 28, 9) + disc(42.5, 28, 9) + disc(21.5, 28, 4) + disc(42.5, 28, 4) + 'M28,38 h8 l-4,8 Z',
    'morphy': 'M4,18 L20,6 L34.5,22 L21,58 L4,46 Z M46,9 L60,17 V46 L45,58 L27,51 L39,23 Z',
    'display-im7.q16': 'M6,53 L36,23 L42,29 L12,59 Z M39,20 L43,16 L49,22 L45,26 Z '
            'M20,5 L22.5,12.5 L30,15 L22.5,17.5 L20,25 L17.5,17.5 L10,15 L17.5,12.5 Z M52,33 L54,39 L60,41 L54,43 L52,49 L50,43 L44,41 L50,39 Z M55,4 L56.5,8.5 L61,10 L56.5,11.5 L55,16 L53.5,11.5 L49,10 L53.5,8.5 Z',
    'otter-device-manager': box(17, 5, 30, 13) + 'M9,21 H55 a3,3 0 0 1 3,3 V37 A15,15 0 0 0 31.13,44 H9 a3,3 0 0 1 -3,-3 V24 a3,3 0 0 1 3,-3 Z ' + disc(14, 28, 2.5)
            + 'M16,47 H31.03 A15,15 0 0 0 37,58 H16 Z ' + disc(46, 46, 12) + 'M43.5,38 h5 v5.5 h5.5 v5 h-5.5 v5.5 h-5 v-5.5 h-5.5 v-5 h5.5 Z',
    'otter-kernel-manager': 'M32,4 C23,4 20,11 21,19 C22,27 11,34 10,47 C10,55 20,60 32,60 C44,60 54,55 54,47 C53,34 42,27 43,19 C44,11 41,4 32,4 Z '
            + disc(28, 14, 2.5) + disc(36, 14, 2.5) + 'M28,19 h8 l-4,5 Z ' + disc(32, 43, 13) + gear(32, 43, 10, 7.3) + disc(32, 43, 3.3),
    'otter-logs': OTTER + box(10, 34, 44, 26, 3) + 'M17,40 h30 v3.5 h-30 Z M17,46 h30 v3.5 h-30 Z M17,52 h18 v3.5 h-18 Z',
    'otter-pkg': OTTER + 'M8,34 H56 V41 H8 Z M11,44 H53 V57 a3,3 0 0 1 -3,3 H14 a3,3 0 0 1 -3,-3 Z M29.5,45.5 h5 v5 h4.5 l-7,7.5 l-7,-7.5 h4.5 Z',
    'otter-settings': OTTER + gear(32, 47, 14, 10.5) + disc(32, 47, 4.5),
    'pika-logo': 'M3,33 L17,32 C19,18 28,9 40,9 C47,9 52,13 54,19 L61,22 L54,27 C54,44 44,54 30,54 C16,54 8,45 3,33 Z ' + disc(44, 20, 3.2) + 'M16,38 C23,38 30,36 35,31 C36,41 27,48 18,45 Z',
    'pulsar-mouse': disc(32, 32, 19) + tilted(32, 32, 31, 12, -45) + tilted(32, 32, 27, 8, -45) + disc(32, 32, 4),
}
# Names YAMIS lacks -> icon it already draws (apps/scalable unless a folder is given)
LINKS = {'claude-desktop': 'claude', 'latte-dock-ng': 'latte-dock', 'kde-frameworks': 'kde',
         'preferences-desktop-animations': 'preferences/scalable/preferences-desktop-effects', 'preferences-desktop-font-installer': 'preferences/scalable/preferences-desktop-font',
         'preferences-system-tabbox': 'preferences/scalable/preferences-system-windows', 'preferences-system-network-connection': 'preferences/scalable/preferences-system-network',
         'media-optical-audio': 'devices/scalable/media-optical', 'input-keyboard-virtual': 'devices/scalable/input-keyboard',
         'network-wireless-symbolic': 'devices/scalable/network-wireless', 'network-wired-symbolic': 'devices/scalable/network-wired',
         'applications-system-symbolic': 'categories/scalable/applications-system', 'plasma-symbolic': 'preferences/scalable/plasma',
         'plasma-browser-integration': 'preferences/scalable/plasma', 'system-user-prompt': 'dialog-password', 'get-hot-new-stuff': 'muondiscover',
         # system tray
         'otter-pkg-updates': 'otter-pkg', 'kdeconnectindicator': 'status/scalable/kdeconnectindicatordark',
         'com.dec05eba.gpu_screen_recorder.tray-idle': 'status/scalable/simplescreenrecorder-idle',
         'com.dec05eba.gpu_screen_recorder.tray-paused': 'status/scalable/simplescreenrecorder-paused',
         'com.dec05eba.gpu_screen_recorder.tray-recording': 'status/scalable/simplescreenrecorder-recording',
         'audio-input-microphone-symbolic': 'devices/scalable/audio-input-microphone',
         'input-caps-on-symbolic': 'status/scalable/input-caps-on', 'brightness-high': 'status/scalable/brightness-high-symbolic'}

def svg(d):
    kind, d = d if isinstance(d, tuple) else ('fill', d)
    paint = ('fill:currentColor;fill-rule:evenodd' if kind == 'fill' else
             'fill:none;stroke:currentColor;stroke-width:7;stroke-linecap:round;stroke-linejoin:round')
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">'
            '<defs><style id="current-color-scheme" type="text/css">.ColorScheme-Text {color:#d8dee9}</style></defs>'
            f'<path class="ColorScheme-Text" style="{paint}" d="{d.strip()}"/></svg>\n')

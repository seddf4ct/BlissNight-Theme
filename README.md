# BlissNight Theme

A dark, square, see-through theme for KDE Plasma 6, with colors taken from the dark version of Microsoft's new Bliss wallpaper: deep blue sky, green hills.

It grew out of [Mystical Blue Theme](https://github.com/juxtopposed/Mystical-Blue-Theme) by [Juxtopposed](https://github.com/juxtopposed). The Plasma style, window frame, color scheme and Rofi layout are changed versions of that work. Everyone else whose work is in here is listed in [CREDITS.md](CREDITS.md).

> [!NOTE]
> **AI disclaimer:** this project contains AI-generated code.

![Desktop with Ghostty, Dolphin and System Settings](images/desktop.jpg)
![Rofi](images/rofi.jpg)
![Login screen](images/login.jpg)
![App icons in all 19 colors](images/icons.png)

*The desktop pictures show the real theme and apps on a demo desktop with made-up files.*

**What is different from Mystical Blue:** new colors, no rounded corners, one matching blur tint across apps, and added parts for icons, GTK, Zen Browser, Ghostty and the SDDM login screen.

## How to Install

```bash
git clone https://github.com/seddf4ct/BlissNight-Theme.git
cd BlissNight-Theme
./install.sh
```

The script copies the colors, Plasma style, window frame, Kvantum, Ghostty and Rofi files into your home folder. It does not use sudo or download anything. A file it has to replace is kept next to the new one as `*.before-blissnight`.

Then apply each part as described below. To install by hand, copy the files to the folders listed.

### Font
Install [JetBrainsMono Nerd Font](https://www.nerdfonts.com/font-downloads).

Then set it as the **Window title** font, size 10, in System Settings → Text & Fonts. The title bar is short, so taller fonts get the bottom of their letters cut off.

### Colors
- File: `BlissNight.colors` → `~/.local/share/color-schemes/`
- Apply: System Settings → Colors & Themes → Colors

### Plasma Style
- Folder: `plasma/BlissNight` → `~/.local/share/plasma/desktoptheme/`
- Apply: System Settings → Colors & Themes → Plasma Style

### Window Decorations
- Folder: `aurorae/BlissNight` → `~/.local/share/aurorae/themes/`
- Apply: System Settings → Colors & Themes → Window Decorations

### Kvantum
1. Install [Kvantum](https://github.com/tsujan/Kvantum), with its Qt 6 style.
2. Folder: `kvantum/BlissNight` → `~/.config/Kvantum/`
3. Select BlissNight in Kvantum Manager, then set the Application Style to `kvantum` in System Settings.

### Icons
The icons are [Yet Another Monochrome Icon Set](https://store.kde.org/p/2303161) (YAMIS) by Dirn, painted in one color, plus 18 extra app icons drawn for this theme. YAMIS itself is not in this repo; the script makes the colored versions from your copy.

1. Install YAMIS to `~/.local/share/icons/YAMIS`.
2. Install `python3-lxml`.
3. Make the icons:

```bash
python3 icons/build.py                     # all 19 colors, about 380 MB
python3 icons/build.py BlissGreen '#01c574'  # only the green one
python3 icons/build.py Gold '#d4af37'        # any color of your own
```

`python3 icons/iconscan.py ~/.local/share/icons/YAMIS-BlissGreen` lists installed apps that still have no icon.

### Tray Icons
Some apps draw their own tray icon and ignore the icon theme. [Panel Colorizer](https://github.com/luisbocanegra/plasma-panel-colorizer) can swap those for themed ones.

1. Add the Panel Colorizer widget to the panel that has the tray.
2. Run the script:

```bash
python3 icons/tray_icons.py      # on
python3 icons/tray_icons.py off  # off, with your old settings back
```

It covers Claude, Discord, Clipguin, Heroic and Spotify. Add more in `ICONS` at the top of the script. If Panel Colorizer was off, it is turned on with all its looks off, so only the icons change.

Two limits: the swap does not reach icons hidden behind the tray arrow, and a swapped icon no longer shows unread dots.

### Rofi
- File: `rofi/config.rasi` → `~/.config/rofi/`
- Needs [Rofi](https://github.com/davatorium/rofi).

### Ghostty
- File: `ghostty/BlissNight` → `~/.config/ghostty/themes/`
- Add to your Ghostty config:

```
theme = BlissNight
background-opacity = 0.7
background-blur = true
# Ghostty fades in linear light; this makes it match the other apps at 0.7
background = #081024
```

### GTK apps
1. Copy `gtk/gtk3-blur.css` to `~/.config/gtk-3.0/` and `gtk/gtk4-blur.css` to `~/.config/gtk-4.0/`.
2. Add `@import 'gtk3-blur.css';` (or `gtk4-blur.css`) at the top of `gtk.css` in the same folder.
3. Optional: [GTK-NoCSD](https://codeberg.org/MorsMortium/GTK-NoCSD) gives GTK apps the same window frame as the rest.

### Zen Browser
1. Copy `zen/userChrome.css` into the `chrome` folder of your Zen profile.
2. In `about:config`, set `zen.widget.linux.transparency` and `toolkit.legacyUserProfileCustomizations.stylesheets` to `true` and `zen.view.grey-out-inactive-windows` to `false`.
3. Restart Zen.

### Login Screen (SDDM)
A BlissNight version of [sddm-astronaut-theme](https://github.com/Keyitdev/sddm-astronaut-theme). Needs the Qt 6 version of SDDM, with Qt SVG and Qt Multimedia. Give it the wallpaper you want:

```bash
sudo bash sddm/install.sh /path/to/wallpaper.jpg
```

To go back:

```bash
sudo bash sddm/install.sh undo
```

Try it in a window before you log out: `sddm-greeter-qt6 --test-mode --theme /usr/share/sddm/themes/BlissAstronaut`

### Window Blurring
1. Install [Better Blur DX](https://github.com/xarblu/kwin-effects-better-blur-dx) and turn off KWin's own Blur effect.
2. Add the window classes you want blurred. The ones used here:

```
dolphin
systemsettings
plasmashell
kvantummanager
org.kde.spectacle
org.kde.plasma-systemmonitor
org.kde.ark
kate
rofi
ghostty
zen
app.zen_browser.zen
```

### Dynamic Tiling
Install [Krohnkite](https://codeberg.org/anametologin/Krohnkite) and enable it in System Settings → Window Management → KWin Scripts.

## Wallpaper

The wallpaper in the pictures is the dark version of the [Bliss remake by Microsoft](https://www.pcgamer.com/software/windows/microsoft-has-dropped-two-new-bliss-inspired-wallpapers-to-thank-windows-11-insiders-but-you-can-download-them-as-themes-too/). It belongs to Microsoft, so it is not in this repo. I used [this 4K copy](https://4kwallpapers.com/abstract/bliss-dark-mode-29075.html).

## How It Was Made

`tools/` has the scripts that made the theme. You don't need them to install it.

- `squarify.py` turns rounded corners in theme SVGs into square ones.
- `recolor.py` maps the Mystical Blue colors to BlissNight.
- `kvantum_theme.py` builds the Kvantum style from KvArcDark.

Made with help from [Claude Code](https://claude.com/claude-code).

## License

GPL-3.0, because most of the parts it builds on are. See [LICENSE](LICENSE) and [CREDITS.md](CREDITS.md).

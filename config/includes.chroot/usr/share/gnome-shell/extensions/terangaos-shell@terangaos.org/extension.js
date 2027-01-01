// TérangaOS Shell — interface de TérangaOS pour GNOME Shell 46 à 48
//
//  - barre du haut en trois pastilles : menu Applications, date, réglages rapides
//  - dock flottant en bas avec le nom sous chaque icône ; au choix, barre des
//    tâches comme sous Windows, ou dock à gauche (Accueil ou menu Applications)
//  - carte « heure, processeur, mémoire, disque, réseau » sur le bureau
//  - nom et photo de l'utilisateur en tête du menu rapide
//  - bureau et fenêtres clairs ou sombres selon le mode choisi
//  - ouverture de session directement sur le bureau (pas sur la vue d'ensemble)

import AccountsService from 'gi://AccountsService';
import Clutter from 'gi://Clutter';
import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import GObject from 'gi://GObject';
import Shell from 'gi://Shell';
import St from 'gi://St';

import * as AppFavorites from 'resource:///org/gnome/shell/ui/appFavorites.js';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import * as PanelMenu from 'resource:///org/gnome/shell/ui/panelMenu.js';
import * as PopupMenu from 'resource:///org/gnome/shell/ui/popupMenu.js';
import {UserWidget} from 'resource:///org/gnome/shell/ui/userWidget.js';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';

const LOGO_PATH = '/usr/share/terangaos/branding/terangaos-emblem-light.png';
const METER_WIDTH = 118;

// Libellés courts sous les icônes du dock (comme sur la maquette)
const DOCK_LABELS = {
    'org.terangaos.Welcome.desktop': 'Accueil',
    'firefox-esr.desktop': 'Navigateur',
    'firefox.desktop': 'Navigateur',
    'org.gnome.Nautilus.desktop': 'Fichiers',
    'org.gnome.Console.desktop': 'Terminal',
    'org.gnome.Terminal.desktop': 'Terminal',
    'org.gnome.Settings.desktop': 'Paramètres',
    'org.gnome.Software.desktop': 'Logiciels',
    'org.terangaos.Guide.desktop': 'Aide',
    'yelp.desktop': 'Aide GNOME',
    'teranga-services.desktop': 'Services',
    'install-terangaos.desktop': 'Installer',
    'org.gnome.TextEditor.desktop': 'Éditeur',
    'org.terangaos.Atelier.desktop': 'Atelier',
};

const CATEGORIES = [
    ['Office', 'Bureautique', 'x-office-document-symbolic'],
    ['Development', 'Développement', 'applications-engineering-symbolic'],
    ['X-TerangaOS-Cyber', 'Cybersécurité', 'security-high-symbolic'],
    ['X-TerangaOS-IA', 'Intelligence artificielle', 'applications-science-symbolic'],
    ['Graphics', 'Graphisme', 'applications-graphics-symbolic'],
    ['Network', 'Internet', 'applications-internet-symbolic'],
    ['AudioVideo', 'Multimédia', 'applications-multimedia-symbolic'],
    ['Education', 'Éducation', 'applications-science-symbolic'],
    ['Game', 'Jeux', 'applications-games-symbolic'],
    ['Utility', 'Accessoires', 'applications-utilities-symbolic'],
    ['Settings', 'Paramètres', 'preferences-system-symbolic'],
    ['System', 'Outils du système', 'applications-system-symbolic'],
];

function logoIcon(size) {
    const file = Gio.File.new_for_path(LOGO_PATH);
    return new St.Icon({
        gicon: file.query_exists(null) ? new Gio.FileIcon({file}) : new Gio.ThemedIcon({name: 'start-here-symbolic'}),
        icon_size: size,
    });
}

// Place du dock : « flottant » (par défaut), « bas » comme sous Windows, ou « gauche »
const LAYOUT_FILE = GLib.build_filenamev([GLib.get_user_config_dir(), 'terangaos', 'disposition']);
const LAYOUTS = [
    ['flottant', 'Dock en bas'],
    ['bas', 'Barre comme Windows'],
    ['gauche', 'Dock à gauche'],
];

function readLayout() {
    try {
        const [, bytes] = GLib.file_get_contents(LAYOUT_FILE);
        const value = new TextDecoder().decode(bytes).trim();
        return LAYOUTS.some(([name]) => name === value) ? value : 'flottant';
    } catch {
        return 'flottant';
    }
}

function writeLayout(value) {
    GLib.mkdir_with_parents(GLib.path_get_dirname(LAYOUT_FILE), 0o755);
    GLib.file_set_contents(LAYOUT_FILE, value);
}

function launchApp(id) {
    const app = Shell.AppSystem.get_default().lookup_app(id);
    if (app)
        app.activate();
}

function spawn(argv) {
    try {
        GLib.spawn_async(null, argv, null, GLib.SpawnFlags.SEARCH_PATH, null);
    } catch (e) {
        logError(e, 'TérangaOS: impossible de lancer ' + argv.join(' '));
    }
}

// ---------------------------------------------------------------------------
// Barre du haut
// ---------------------------------------------------------------------------
function applicationsButton() {
    const button = new PanelMenu.Button(0.0, 'Applications', false);
    const box = new St.BoxLayout({style_class: 'teranga-menu-box'});
    box.add_child(new St.Icon({
        gicon: new Gio.ThemedIcon({name: 'terangaos-logo'}), icon_size: 22, y_align: Clutter.ActorAlign.CENTER,
    }));
    box.add_child(new St.Label({text: 'Applications', y_align: Clutter.ActorAlign.CENTER}));
    button.add_child(box);
    return button;
}

function addItem(menu, label, icon, callback) {
    const item = new PopupMenu.PopupImageMenuItem(label, icon);
    item.connect('activate', callback);
    menu.addMenuItem(item);
    return item;
}

function buildApplicationsMenu(button) {
    const menu = button.menu;
    menu.removeAll();
    const apps = Shell.AppSystem.get_default().get_installed()
        .filter(info => info.should_show())
        .sort((a, b) => a.get_name().localeCompare(b.get_name(), 'fr'));
    for (const [cat, label, icon] of CATEGORIES) {
        const inCat = apps.filter(info => (info.get_categories() || '').split(';').includes(cat));
        if (inCat.length === 0)
            continue;
        const sub = new PopupMenu.PopupSubMenuMenuItem(label, true);
        sub.icon.icon_name = icon;
        for (const info of inCat) {
            const item = new PopupMenu.PopupImageMenuItem(info.get_name(), info.get_icon());
            item.connect('activate', () => launchApp(info.get_id()));
            sub.menu.addMenuItem(item);
        }
        menu.addMenuItem(sub);
    }
    menu.addMenuItem(new PopupMenu.PopupSeparatorMenuItem());
    for (const [label, icon, build] of [
        ['Mes dossiers', 'folder-symbolic', buildShortcutsMenu],
        ['Système', 'preferences-system-symbolic', buildSystemMenu],
        ['Place du dock', 'view-dual-symbolic', buildLayoutMenu],
    ]) {
        const sub = new PopupMenu.PopupSubMenuMenuItem(label, true);
        sub.icon.icon_name = icon;
        build(sub.menu);
        menu.addMenuItem(sub);
    }
    menu.addMenuItem(new PopupMenu.PopupSeparatorMenuItem());
    addItem(menu, 'Toutes les applications', 'view-app-grid-symbolic', () => Main.overview.showApps());
}

function openUri(uri) {
    try {
        Gio.AppInfo.launch_default_for_uri(uri, global.create_app_launch_context(0, -1));
    } catch (e) {
        logError(e, 'TérangaOS: impossible d\'ouvrir ' + uri);
    }
}

function buildShortcutsMenu(menu) {
    const home = GLib.get_home_dir();
    const special = [
        ['Dossier personnel', 'user-home-symbolic', home],
        ['Bureau', 'user-desktop-symbolic', GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_DESKTOP)],
        ['Documents', 'folder-documents-symbolic', GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_DOCUMENTS)],
        ['Téléchargements', 'folder-download-symbolic', GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_DOWNLOAD)],
        ['Images', 'folder-pictures-symbolic', GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_PICTURES)],
        ['Musique', 'folder-music-symbolic', GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_MUSIC)],
        ['Vidéos', 'folder-videos-symbolic', GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_VIDEOS)],
    ];
    for (const [label, icon, path] of special) {
        if (!path)
            continue;
        addItem(menu, label, icon, () => openUri(Gio.File.new_for_path(path).get_uri()));
    }
    menu.addMenuItem(new PopupMenu.PopupSeparatorMenuItem());
    addItem(menu, 'Corbeille', 'user-trash-symbolic', () => openUri('trash:///'));
    addItem(menu, 'Autres emplacements', 'computer-symbolic', () => openUri('computer:///'));
}

function buildSystemMenu(menu) {
    addItem(menu, 'Paramètres', 'preferences-system-symbolic', () => launchApp('org.gnome.Settings.desktop'));
    addItem(menu, 'Logiciels', 'system-software-install-symbolic', () => launchApp('org.gnome.Software.desktop'));
    addItem(menu, 'Mettre à jour TérangaOS', 'software-update-available-symbolic', () => launchApp('org.terangaos.MiseAJour.desktop'));
    addItem(menu, 'Moniteur système', 'utilities-system-monitor-symbolic', () => launchApp('org.gnome.SystemMonitor.desktop'));
    addItem(menu, 'Terminal', 'utilities-terminal-symbolic', () => launchApp('org.gnome.Console.desktop'));
    addItem(menu, 'Atelier', 'applications-engineering-symbolic', () => launchApp('org.terangaos.Atelier.desktop'));
    addItem(menu, 'Services Sénégal', 'mark-location-symbolic', () => spawn(['teranga-services']));
    addItem(menu, 'Économie de données', 'network-cellular-signal-weak-symbolic', () => spawn(['teranga-data-saver', 'toggle']));
    menu.addMenuItem(new PopupMenu.PopupSeparatorMenuItem());
    addItem(menu, 'Guide (sans Internet)', 'help-browser-symbolic', () => launchApp('org.terangaos.Guide.desktop'));
    addItem(menu, 'À propos de TérangaOS', 'help-about-symbolic', () => spawn(['teranga-welcome', '--a-propos']));
}

function buildLayoutMenu(menu) {
    const current = readLayout();
    for (const [name, label] of LAYOUTS) {
        const item = new PopupMenu.PopupMenuItem(label);
        item.setOrnament(name === current ? PopupMenu.Ornament.DOT : PopupMenu.Ornament.NONE);
        item.connect('activate', () => writeLayout(name));
        menu.addMenuItem(item);
    }
}

// ---------------------------------------------------------------------------
// Dock
// ---------------------------------------------------------------------------
const DOCK_WIDTH = 96;
const BAR_HEIGHT = 60;
const FLOAT_GAP = 12;

const Dock = GObject.registerClass(
class Dock extends St.BoxLayout {
    _init(layout, dark) {
        const bottom = layout !== 'gauche';
        const floating = layout === 'flottant';
        super._init({
            name: 'terangaDock',
            style_class: `teranga-dock teranga-dock-${layout}`,
            vertical: !bottom,
            reactive: true,
            track_hover: true,
        });
        this.setDark(dark);
        this._bottom = bottom;
        this._floating = floating;
        this._length = 0;
        this._large = true;
        this._appsBox = new St.BoxLayout({
            vertical: !bottom, style_class: 'teranga-dock-apps', y_expand: !bottom, x_expand: bottom && !floating,
        });

        const grid = new St.Button({style_class: 'teranga-dock-item teranga-dock-grid', can_focus: true});
        grid.accessible_name = 'Toutes les applications';
        this._grid = grid;
        grid.set_child(new St.Icon({icon_name: 'view-app-grid-symbolic', icon_size: 28}));
        grid.connect('notify::hover', () => this._showTip(grid, 'Toutes les applications'));
        grid.connect('clicked', () => {
            if (Main.overview.visible)
                Main.overview.hide();
            else
                Main.overview.showApps();
        });
        // Barre comme Windows : le bouton des applications est à la place du menu Démarrer
        for (const child of layout === 'bas' ? [grid, this._appsBox] : [this._appsBox, grid])
            this.add_child(child);

        this._launching = new Map();
        this._appSystem = Shell.AppSystem.get_default();
        this._signals = [
            [AppFavorites.getAppFavorites(), AppFavorites.getAppFavorites().connect('changed', () => this._redisplay())],
            [this._appSystem, this._appSystem.connect('app-state-changed', () => this._redisplay())],
            [global.display, global.display.connect('notify::focus-window', () => this._updateFocus())],
        ];
        this._redisplay();
    }

    _apps() {
        const favs = AppFavorites.getAppFavorites().getFavorites();
        const running = this._appSystem.get_running().filter(a => !favs.includes(a));
        return [...favs, ...running];
    }

    // Longueur disponible : les icônes grandissent sur un grand écran, et
    // rapetissent (puis perdent leur nom) quand beaucoup d'applications sont ouvertes
    setLength(length, large = true) {
        this._length = length;
        this._large = large;
        this._redisplay();
    }

    setDark(dark) {
        if (dark)
            this.remove_style_class_name('teranga-clair');
        else
            this.add_style_class_name('teranga-clair');
    }

    // Nom de l'application au survol, quand il n'est pas écrit sous l'icône
    _showTip(button, text) {
        this._hideTip();
        if (!text || !button.hover)
            return;
        this._tipTimer = GLib.timeout_add(GLib.PRIORITY_DEFAULT, 2500, () => {
            this._tipTimer = 0;
            this._hideTip();
            return GLib.SOURCE_REMOVE;
        });
        this._tip = new St.Label({text, style_class: 'teranga-dock-tip'});
        Main.uiGroup.add_child(this._tip);
        const [x, y] = button.get_transformed_position();
        const [w, h] = button.get_transformed_size();
        const [, width] = this._tip.get_preferred_width(-1);
        const [, height] = this._tip.get_preferred_height(-1);
        if (this._bottom)
            this._tip.set_position(Math.round(Math.max(4, x + (w - width) / 2)), Math.round(y - height - 8));
        else
            this._tip.set_position(Math.round(x + w + 12), Math.round(y + (h - height) / 2));
    }

    _hideTip() {
        if (this._tipTimer)
            GLib.source_remove(this._tipTimer);
        this._tipTimer = 0;
        this._tip?.destroy();
        this._tip = null;
    }

    _measure(count) {
        const room = this._length / Math.max(count, 1);
        // Dock flottant : le nom sous l'icône, sauf sur un petit écran ou s'il est plein
        if (this._floating) {
            if (this._large && room >= 82)
                return [44, true];
            return [Math.round(Math.max(24, Math.min(this._large ? 48 : 38, room - 18))), false];
        }
        if (this._bottom)
            return [Math.round(Math.max(24, Math.min(40, room - 22))), false];
        if (room - 45 >= 32)
            return [Math.round(Math.min(52, room - 45)), true];
        return [Math.round(Math.max(22, Math.min(52, room - 22))), false];
    }

    _redisplay() {
        this._hideTip();
        this._appsBox.destroy_all_children();
        this._items = [];
        if (!this._length)
            return;
        const apps = this._apps();
        const [iconSize, labels] = this._measure(apps.length);
        for (const app of apps) {
            if (app.state === Shell.AppState.RUNNING)
                this._launchEnded(app);
            const launching = this._launching.has(app);
            const button = new St.Button({style_class: 'teranga-dock-item', can_focus: true, reactive: true});
            const box = new St.BoxLayout({vertical: true, x_align: Clutter.ActorAlign.CENTER});
            box.add_child(app.create_icon_texture(iconSize));
            const label = new St.Label({
                text: launching ? 'Ouverture…' : DOCK_LABELS[app.get_id()] || app.get_name(),
                style_class: 'teranga-dock-label',
                x_align: Clutter.ActorAlign.CENTER,
            });
            label.clutter_text.ellipsize = 3; // Pango.EllipsizeMode.END
            button.accessible_name = app.get_name();
            if (labels)
                box.add_child(label);
            else
                label.destroy();
            const dot = new St.Widget({style_class: 'teranga-dock-dot', x_align: Clutter.ActorAlign.CENTER});
            dot.visible = app.state === Shell.AppState.RUNNING;
            box.add_child(dot);
            button.set_child(box);
            if (launching)
                button.add_style_class_name('teranga-dock-launching');
            button.connect('clicked', () => this._activate(app));
            button.connect('notify::hover', () => this._showTip(button, labels ? '' : DOCK_LABELS[app.get_id()] || app.get_name()));
            this._appsBox.add_child(button);
            this._items.push([app, button]);
        }
        this._updateFocus();
    }

    // Un ordinateur lent met plusieurs secondes à ouvrir une application : le dock
    // montre que le clic est pris en compte, et un second clic ne la relance pas.
    _launchStarted(app) {
        this._launching.set(app, GLib.timeout_add_seconds(GLib.PRIORITY_DEFAULT, 20, () => {
            this._launching.delete(app);
            this._redisplay();
            return GLib.SOURCE_REMOVE;
        }));
        this._redisplay();
    }

    _launchEnded(app) {
        const timer = this._launching.get(app);
        if (timer)
            GLib.source_remove(timer);
        this._launching.delete(app);
    }

    _activate(app) {
        if (this._launching.has(app))
            return;
        const windows = app.get_windows();
        const focus = global.display.focus_window;
        if (windows.length > 0 && focus && windows.includes(focus))
            focus.minimize();
        else
            app.activate();
        if (app.state !== Shell.AppState.RUNNING)
            this._launchStarted(app);
        Main.overview.hide();
    }

    _updateFocus() {
        const tracker = Shell.WindowTracker.get_default();
        const focusApp = tracker.focus_app;
        for (const [app, button] of this._items || []) {
            if (app === focusApp)
                button.add_style_pseudo_class('active');
            else
                button.remove_style_pseudo_class('active');
        }
    }

    destroy() {
        for (const [obj, id] of this._signals)
            obj.disconnect(id);
        this._signals = [];
        for (const timer of this._launching.values())
            GLib.source_remove(timer);
        this._launching.clear();
        this._hideTip();
        super.destroy();
    }
});

// ---------------------------------------------------------------------------
// Widgets du bureau : Système et Réseau
// ---------------------------------------------------------------------------
function readText(path) {
    try {
        const [ok, bytes] = GLib.file_get_contents(path);
        return ok ? new TextDecoder().decode(bytes) : '';
    } catch {
        return '';
    }
}

function cpuTimes() {
    const line = readText('/proc/stat').split('\n')[0].trim().split(/\s+/).slice(1).map(Number);
    const idle = line[3] + (line[4] || 0);
    const total = line.reduce((a, b) => a + b, 0);
    return {idle, total};
}

function memoryPercent() {
    const txt = readText('/proc/meminfo');
    const get = k => Number((txt.match(new RegExp('^' + k + ':\\s+(\\d+)', 'm')) || [0, 0])[1]);
    const total = get('MemTotal');
    return total ? Math.round(100 * (1 - get('MemAvailable') / total)) : 0;
}

function diskPercent() {
    try {
        const info = Gio.File.new_for_path('/').query_filesystem_info('filesystem::size,filesystem::free', null);
        const size = info.get_attribute_uint64('filesystem::size');
        const free = info.get_attribute_uint64('filesystem::free');
        return size ? Math.round(100 * (1 - free / size)) : 0;
    } catch {
        return 0;
    }
}

// Vraies cartes réseau seulement : le trafic de Docker ou d'un VPN passe aussi
// par elles et serait compté deux fois. « ppp » : certaines clés 4G.
function isRealInterface(name) {
    return name.startsWith('ppp') || GLib.file_test(`/sys/class/net/${name}/device`, GLib.FileTest.EXISTS);
}

function netBytes() {
    let rx = 0, tx = 0;
    for (const line of readText('/proc/net/dev').split('\n').slice(2)) {
        const [name, rest] = line.split(':');
        if (!rest || !isRealInterface(name.trim()))
            continue;
        const f = rest.trim().split(/\s+/).map(Number);
        rx += f[0];
        tx += f[8];
    }
    return {rx, tx};
}

function speed(bytesPerSec) {
    if (bytesPerSec >= 1024 * 1024)
        return (bytesPerSec / 1024 / 1024).toFixed(1).replace('.', ',') + ' Mo/s';
    if (bytesPerSec >= 1024)
        return Math.round(bytesPerSec / 1024) + ' Ko/s';
    return Math.round(bytesPerSec) + ' o/s';
}

function meterRow(title) {
    const row = new St.BoxLayout({style_class: 'teranga-meter'});
    row.add_child(new St.Label({text: title, style_class: 'teranga-meter-title', y_align: Clutter.ActorAlign.CENTER}));
    const track = new St.BoxLayout({style_class: 'teranga-meter-track', width: METER_WIDTH, y_align: Clutter.ActorAlign.CENTER});
    const fill = new St.Widget({style_class: 'teranga-meter-fill'});
    track.add_child(fill);
    row.add_child(track);
    const value = new St.Label({text: '0 %', style_class: 'teranga-meter-value', x_expand: true, y_align: Clutter.ActorAlign.CENTER});
    row.add_child(value);
    return {row, value, track, fill};
}

const Widgets = GObject.registerClass(
class Widgets extends St.BoxLayout {
    _init(dark) {
        super._init({vertical: true, style_class: 'teranga-card'});
        this.setDark(dark);
        this._time = new St.Label({style_class: 'teranga-card-time'});
        this._date = new St.Label({style_class: 'teranga-card-date'});
        this.add_child(this._time);
        this.add_child(this._date);
        this._cpu = meterRow('Processeur');
        this._mem = meterRow('Mémoire');
        this._disk = meterRow('Disque');
        for (const m of [this._cpu, this._mem, this._disk])
            this.add_child(m.row);

        const net = new St.BoxLayout({style_class: 'teranga-net'});
        net.add_child(new St.Label({text: 'Réseau', style_class: 'teranga-meter-title'}));
        this._down = new St.Label({text: '↓ 0 o/s', style_class: 'teranga-net-speed', x_expand: true});
        this._up = new St.Label({text: '↑ 0 o/s', style_class: 'teranga-net-speed'});
        net.add_child(this._down);
        net.add_child(this._up);
        this.add_child(net);

        this._prevCpu = cpuTimes();
        this._prevNet = netBytes();
        this._prevTime = GLib.get_monotonic_time();
        this._update();
        this._timer = GLib.timeout_add_seconds(GLib.PRIORITY_LOW, 3, () => {
            this._update();
            return GLib.SOURCE_CONTINUE;
        });
    }

    setDark(dark) {
        if (dark)
            this.remove_style_class_name('teranga-clair');
        else
            this.add_style_class_name('teranga-clair');
    }

    setTime(now) {
        this._time.text = now.format('%H:%M');
        const date = now.format('%A %-d %B');
        this._date.text = date.charAt(0).toUpperCase() + date.slice(1);
    }

    _setMeter(m, pct) {
        pct = Math.max(0, Math.min(100, pct));
        m.value.text = `${pct} %`;
        m.fill.width = Math.max(6, Math.round(METER_WIDTH * pct / 100));
    }

    _update() {
        const cpu = cpuTimes();
        const dt = cpu.total - this._prevCpu.total;
        const cpuPct = dt > 0 ? Math.round(100 * (1 - (cpu.idle - this._prevCpu.idle) / dt)) : 0;
        this._prevCpu = cpu;
        this._setMeter(this._cpu, cpuPct);
        this._setMeter(this._mem, memoryPercent());
        this._setMeter(this._disk, diskPercent());

        const now = GLib.get_monotonic_time();
        const secs = Math.max((now - this._prevTime) / 1e6, 0.001);
        const net = netBytes();
        const up = Math.max(0, (net.tx - this._prevNet.tx) / secs);
        const down = Math.max(0, (net.rx - this._prevNet.rx) / secs);
        this._prevNet = net;
        this._prevTime = now;
        this._up.text = '↑ ' + speed(up);
        this._down.text = '↓ ' + speed(down);
    }

    destroy() {
        if (this._timer) {
            GLib.source_remove(this._timer);
            this._timer = 0;
        }
        super.destroy();
    }
});

// ---------------------------------------------------------------------------
// Couleurs des fenêtres
// ---------------------------------------------------------------------------
const GTK_DIR = '/usr/share/terangaos/gtk';

// Relie ~/.config/gtk-N.0/gtk.css aux couleurs de TérangaOS. Un gtk.css écrit
// par l'utilisateur n'est jamais remplacé.
function linkWindowColors(dark) {
    for (const version of ['3', '4']) {
        // Le fichier GTK 4 contient les deux modes : les fenêtres ouvertes suivent
        const name = version === '4' ? 'gtk4' : `gtk3-${dark ? 'sombre' : 'clair'}`;
        const source = `${GTK_DIR}/${name}.css`;
        const dir = Gio.File.new_for_path(`${GLib.get_user_config_dir()}/gtk-${version}.0`);
        const link = dir.get_child('gtk.css');
        try {
            if (!GLib.file_test(source, GLib.FileTest.EXISTS))
                continue;
            if (GLib.file_test(link.get_path(), GLib.FileTest.IS_SYMLINK)) {
                const target = GLib.file_read_link(link.get_path());
                if (!target.startsWith(GTK_DIR) || target === source)
                    continue;
                link.delete(null);
            } else if (link.query_exists(null)) {
                continue;
            }
            GLib.mkdir_with_parents(dir.get_path(), 0o755);
            link.make_symbolic_link(source, null);
        } catch (e) {
            logError(e, 'TérangaOS: couleurs des fenêtres');
        }
    }
}

// ---------------------------------------------------------------------------
// Extension
// ---------------------------------------------------------------------------
export default class TerangaShellExtension extends Extension {
    enable() {
        const panel = Main.panel;

        // Bouton Activités masqué : le menu Applications prend sa place
        this._activities = panel.statusArea.activities;
        this._activities?.container.hide();

        this._appsButton = applicationsButton();
        this._appsButton.menu.connect('open-state-changed', (_m, open) => {
            if (open)
                buildApplicationsMenu(this._appsButton);
        });
        buildApplicationsMenu(this._appsButton);
        panel.addToStatusArea('terangaos-apps', this._appsButton, 0, 'left');

        // Date courte : « jeu. 31 déc.  18:46 »
        this._dateMenu = panel.statusArea.dateMenu;
        this._clockLabel = this._dateMenu?._clockDisplay;
        if (this._clockLabel) {
            this._clockSignal = this._dateMenu._clock.connect('notify::clock', () => this._updateClock());
            this._updateClock();
        }

        // Couleurs des fenêtres, mises à jour avec le bouton « Style sombre »
        this._interface = new Gio.Settings({schema_id: 'org.gnome.desktop.interface'});
        this._schemeSignal = this._interface.connect('changed::color-scheme', () => this._updateColors());
        this._updateColors();

        // Nom et photo en tête du menu rapide
        this._addUserRow();

        // Dock, reconstruit quand l'utilisateur change sa place
        this._buildDock();
        GLib.mkdir_with_parents(GLib.path_get_dirname(LAYOUT_FILE), 0o755);
        this._layoutMonitor = Gio.File.new_for_path(LAYOUT_FILE).monitor_file(Gio.FileMonitorFlags.NONE, null);
        this._layoutMonitor.connect('changed', () => {
            if (this._layout === readLayout())
                return;
            this._destroyDock();
            this._buildDock();
            this._placeDock();
        });
        this._monitorsSignal = Main.layoutManager.connect('monitors-changed', () => {
            this._placeDock();
            this._placeWidgets();
        });
        this._placeDock();
        this._overviewSignals = [
            Main.overview.connect('showing', () => this._dock?.hide()),
            Main.overview.connect('hidden', () => this._dock?.show()),
        ];

        // Widgets du bureau (derrière les fenêtres)
        this._widgets = new Widgets(this._dark);
        this._widgets.setTime(GLib.DateTime.new_now_local());
        Main.layoutManager._backgroundGroup.add_child(this._widgets);
        this._placeWidgets();

        if (Main.sessionMode.currentMode === 'user') {
            this._slowTimer = GLib.timeout_add_seconds(GLib.PRIORITY_LOW, 20, () => {
                this._warnSlowDisplay();
                return GLib.SOURCE_REMOVE;
            });
        }

        // Ouvrir la session sur le bureau, comme Ubuntu
        if (Main.layoutManager._startingUp) {
            this._startupSignal = Main.layoutManager.connect('startup-complete', () => {
                Main.overview.hide();
                this._placeDock();
                this._placeWidgets();
            });
        }
    }

    // Sans carte graphique, le processeur dessine tout : le bureau et les vidéos
    // sont lents. C'est surtout un réglage oublié de VMware ou VirtualBox.
    _warnSlowDisplay() {
        this._slowTimer = 0;
        const seen = GLib.build_filenamev([GLib.get_user_config_dir(), 'terangaos', 'affichage-lent']);
        if (global.backend?.is_rendering_hardware_accelerated?.() !== false ||
            GLib.file_test(seen, GLib.FileTest.EXISTS))
            return;
        GLib.mkdir_with_parents(GLib.path_get_dirname(seen), 0o755);
        GLib.file_set_contents(seen, '');
        Main.notify('Affichage lent : accélération 3D absente',
            'Machine virtuelle : éteignez-la, puis activez l’accélération 3D dans ses réglages d’affichage. ' +
            'Voir « lent » dans le Guide.');
    }

    _updateColors() {
        const dark = this._interface.get_string('color-scheme') === 'prefer-dark';
        this._dark = dark;
        linkWindowColors(dark);
        this._dock?.setDark(dark);
        this._widgets?.setDark(dark);
        this._updateShellTheme(dark);
        const theme = this._interface.get_string('gtk-theme');
        if (theme === 'Yaru' || theme === 'Yaru-dark')
            this._interface.set_string('gtk-theme', dark ? 'Yaru-dark' : 'Yaru');
    }

    // Barre du haut et menus clairs ou sombres. Un autre thème choisi par
    // l'utilisateur n'est jamais remplacé.
    _updateShellTheme(dark) {
        try {
            const name = 'org.gnome.shell.extensions.user-theme';
            let source = Gio.SettingsSchemaSource.get_default();
            let schema = source.lookup(name, true);
            if (!schema) {
                const dir = Main.extensionManager.lookup('user-theme@gnome-shell-extensions.gcampax.github.com')?.dir.get_child('schemas');
                if (!dir?.query_exists(null))
                    return;
                source = Gio.SettingsSchemaSource.new_from_directory(dir.get_path(), source, false);
                schema = source.lookup(name, true);
            }
            if (!schema)
                return;
            const settings = new Gio.Settings({settings_schema: schema});
            const theme = dark ? 'TerangaOS' : 'TerangaOS-Clair';
            const current = settings.get_string('name');
            if (current !== theme && ['TerangaOS', 'TerangaOS-Clair'].includes(current))
                settings.set_string('name', theme);
        } catch (e) {
            logError(e, 'TérangaOS: thème clair ou sombre');
        }
    }

    _addUserRow() {
        try {
            const menu = Main.panel.statusArea.quickSettings.menu;
            const user = AccountsService.UserManager.get_default().get_user(GLib.get_user_name());
            const row = new St.Button({style_class: 'teranga-user-row', can_focus: true, x_expand: true});
            const widget = new UserWidget(user, Clutter.Orientation.HORIZONTAL);
            widget.x_align = Clutter.ActorAlign.START;
            widget.x_expand = true;
            row.set_child(widget);
            row.connect('clicked', () => {
                menu.close();
                spawn(['gnome-control-center', 'system', 'users']);
            });
            menu.addItem(row, 2);
            this._userRow = row;
            // GNOME remplit ce menu après coup : remettre la ligne en tête à l'ouverture
            this._userRowSignal = menu.connect('open-state-changed', (_m, open) => {
                const parent = this._userRow?.get_parent();
                if (open && parent && parent.get_first_child() !== this._userRow)
                    parent.set_child_at_index(this._userRow, 0);
            });
        } catch (e) {
            logError(e, 'TérangaOS: menu rapide');
        }
    }

    _buildDock() {
        this._layout = readLayout();
        this._dock = new Dock(this._layout, this._dark);
        if (this._layout === 'flottant') {
            // Le dock se centre dans une bande invisible qui laisse passer les clics
            this._dockFrame = new St.Bin({x_align: Clutter.ActorAlign.CENTER, reactive: false, child: this._dock});
            Main.layoutManager.addChrome(this._dockFrame, {
                affectsStruts: false, affectsInputRegion: false, trackFullscreen: true,
            });
            Main.layoutManager.trackChrome(this._dock, {affectsStruts: false, affectsInputRegion: true});
        } else {
            Main.layoutManager.addChrome(this._dock, {affectsStruts: false, trackFullscreen: true});
        }
        // GNOME ne réserve de place qu'aux éléments collés au bord de l'écran, et le
        // dock en est écarté : sans cette zone invisible, une fenêtre agrandie
        // passerait dessous.
        this._dockSpace = new St.Widget({name: 'terangaDockSpace', opacity: 0, reactive: false});
        Main.layoutManager.addChrome(this._dockSpace, {
            affectsStruts: true, affectsInputRegion: false, trackFullscreen: true,
        });
        if (Main.overview.visible)
            this._dock.hide();
    }

    _destroyDock() {
        if (this._dockFrame)
            Main.layoutManager.untrackChrome(this._dock);
        for (const actor of [this._dockFrame ?? this._dock, this._dockSpace]) {
            if (!actor)
                continue;
            Main.layoutManager.removeChrome(actor);
            if (actor === this._dockFrame)
                this._dock.destroy();
            actor.destroy();
        }
        this._dock = this._dockFrame = this._dockSpace = null;
    }

    _updateClock() {
        const now = GLib.DateTime.new_now_local();
        this._clockLabel.text = now.format('%a %-d %b  %H:%M');
        this._widgets?.setTime(now);
    }

    _placeDock() {
        const m = Main.layoutManager.primaryMonitor;
        if (!m || !this._dock)
            return;
        if (this._layout === 'flottant') {
            const large = m.height >= 900;
            const height = large ? 88 : 58;
            this._dockFrame.set_position(m.x, m.y + m.height - height - FLOAT_GAP);
            this._dockFrame.set_size(m.width, height);
            this._dock.setLength(m.width - 160, large);
            this._dockSpace.set_position(m.x, m.y + m.height - height - 2 * FLOAT_GAP);
            this._dockSpace.set_size(m.width, height + 2 * FLOAT_GAP);
            return;
        }
        if (this._layout === 'bas') {
            for (const actor of [this._dock, this._dockSpace]) {
                actor.set_position(m.x, m.y + m.height - BAR_HEIGHT);
                actor.set_size(m.width, BAR_HEIGHT);
            }
            this._dock.setLength(m.width - 90);
            return;
        }
        const top = Main.panel.height + 10;
        this._dock.set_position(m.x + 10, m.y + top);
        this._dock.set_size(DOCK_WIDTH, m.height - top - 10);
        this._dock.setLength(m.height - top - 10 - 74);
        this._dockSpace.set_position(m.x, m.y + top);
        this._dockSpace.set_size(DOCK_WIDTH + 20, m.height - top);
    }

    _placeWidgets() {
        const m = Main.layoutManager.primaryMonitor;
        if (!m || !this._widgets)
            return;
        const width = 300;
        this._widgets.set_width(width);
        this._widgets.set_position(m.x + m.width - width - 22, m.y + Main.panel.height + 18);
    }

    disable() {
        if (this._slowTimer)
            GLib.source_remove(this._slowTimer);
        this._slowTimer = 0;
        if (this._startupSignal)
            Main.layoutManager.disconnect(this._startupSignal);
        if (this._monitorsSignal)
            Main.layoutManager.disconnect(this._monitorsSignal);
        for (const id of this._overviewSignals || [])
            Main.overview.disconnect(id);
        this._startupSignal = this._monitorsSignal = null;
        this._overviewSignals = [];

        if (this._clockSignal) {
            this._dateMenu._clock.disconnect(this._clockSignal);
            this._clockSignal = null;
            this._clockLabel.text = this._dateMenu._clock.clock;
        }
        if (this._schemeSignal)
            this._interface.disconnect(this._schemeSignal);
        this._schemeSignal = 0;
        this._interface = null;
        if (this._userRowSignal)
            Main.panel.statusArea.quickSettings.menu.disconnect(this._userRowSignal);
        this._userRowSignal = 0;
        this._userRow?.destroy();
        this._userRow = null;

        this._widgets?.destroy();
        this._widgets = null;
        this._layoutMonitor?.cancel();
        this._layoutMonitor = null;
        this._destroyDock();
        for (const b of [this._appsButton])
            b?.destroy();
        this._appsButton = null;
        this._activities?.container.show();
        this._activities = null;
    }
}

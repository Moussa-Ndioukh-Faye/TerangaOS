#!/usr/bin/env python3
"""Génère les deux thèmes GNOME Shell de TérangaOS : sombre et clair.

Le thème de GNOME ne connaît pas les variables CSS : un modèle, deux palettes.
L'extension terangaos-shell passe de l'un à l'autre avec « Style sombre ».

Usage : tools/branding/theme_shell.py
"""
import pathlib
import re

THEMES = pathlib.Path(__file__).parents[2] / "config/includes.chroot/usr/share/themes"
PALETTES = {
    "TerangaOS": {
        "nom": "sombre", "base": "dark", "verre": "rgba(26, 22, 24, 0.74)", "bord": "rgba(255, 255, 255, 0.10)",
        "fond": "#2a2527", "carte": "#383235", "survol": "#463f42", "texte": "#f3eee9", "doux": "#b9afa9",
        "pale": "rgba(243, 238, 233, 0.45)", "accent": "#c25d0c", "accent2": "#d2660f", "rail": "#4a4346",
    },
    "TerangaOS-Clair": {
        "nom": "clair", "base": "light", "verre": "rgba(255, 250, 244, 0.80)", "bord": "rgba(255, 255, 255, 0.35)",
        "fond": "#ffffff", "carte": "#f4f1ec", "survol": "#e9e4dc", "texte": "#201a16", "doux": "#6a5f57",
        "pale": "rgba(32, 26, 22, 0.45)", "accent": "#c25d0c", "accent2": "#a94f08", "rail": "#ddd6cc",
    },
}

MODELE = """/* TérangaOS — thème GNOME Shell {nom}
 * Généré par tools/branding/theme_shell.py : ne pas modifier à la main.
 * Reprend le thème officiel de GNOME Shell et ne change que ses couleurs. */
@import url("resource:///org/gnome/shell/theme/gnome-shell-{base}.css");

/* Barre du haut : trois pastilles posées sur le fond d'écran */
#panel { background-color: transparent; box-shadow: none; height: 46px; font-weight: 600; font-size: 11pt; }
#panel #panelLeft, #panel #panelCenter, #panel #panelRight {
  background-color: {verre};
  border: 1px solid {bord};
  border-radius: 13px;
  margin-top: 8px;
}
#panel #panelLeft { margin-left: 12px; }
#panel #panelRight { margin-right: 12px; }
#panel .panel-corner { -panel-corner-radius: 0; }
#panel .panel-button, #panel .panel-button.clock-display .clock { color: {texte}; }
#panel .panel-button { border-radius: 12px; }
#panel .panel-button.clock-display:hover .clock, #panel .panel-button.clock-display:active .clock,
#panel .panel-button.clock-display:checked .clock, #panel .panel-button.clock-display:focus .clock {
  box-shadow: none;
  background-color: transparent;
}
#panel .panel-button:hover, #panel .panel-button:active,
#panel .panel-button:checked, #panel .panel-button:focus {
  box-shadow: inset 0 0 0 100px rgba(232, 121, 26, 0.22);
}
#panel.unlock-screen #panelLeft, #panel.unlock-screen #panelCenter, #panel.unlock-screen #panelRight,
#panel.login-screen #panelLeft, #panel.login-screen #panelCenter, #panel.login-screen #panelRight,
#panel:overview #panelLeft, #panel:overview #panelCenter, #panel:overview #panelRight {
  background-color: transparent;
  border-color: transparent;
}
#panel.unlock-screen .panel-button, #panel.login-screen .panel-button,
#panel:overview .panel-button, #panel:overview .panel-button.clock-display .clock { color: #ffffff; }

/* Menus, réglages rapides, calendrier, notifications */
.popup-menu-content, .quick-settings, .quick-toggle-menu, .candidate-popup-content, .osd-window, .modal-dialog {
  background-color: {fond};
  color: {texte};
  border: 1px solid {bord};
}
.popup-menu-content, .quick-settings { border-radius: 20px; }
.quick-toggle-menu, .popup-sub-menu { background-color: {carte}; color: {texte}; }
.popup-menu-item, .popup-menu-item:insensitive { color: {texte}; }
.popup-menu-item:insensitive { color: {pale}; }
.popup-menu-item:hover, .popup-menu-item:focus, .popup-menu-item:selected {
  background-color: rgba(232, 121, 26, 0.20);
  color: {texte};
}
.message, .events-button, .world-clocks-button, .weather-button, .notification-banner {
  background-color: {carte};
  color: {texte};
}
.message:hover, .message:focus, .events-button:hover, .world-clocks-button:hover, .weather-button:hover { background-color: {survol}; }
.quick-toggle, .quick-menu-toggle .quick-toggle, .quick-menu-toggle .quick-toggle-arrow, .quick-settings .icon-button {
  background-color: {carte};
  color: {texte};
}
.quick-toggle:hover, .quick-menu-toggle .quick-toggle:hover, .quick-menu-toggle .quick-toggle-arrow:hover,
.quick-settings .icon-button:hover { background-color: {survol}; }
.quick-toggle:checked, .quick-menu-toggle .quick-toggle:checked, .quick-menu-toggle .quick-toggle-arrow:checked {
  background-color: {accent};
  color: #ffffff;
}
.quick-toggle:checked:hover, .quick-menu-toggle .quick-toggle:checked:hover { background-color: {accent2}; color: #ffffff; }
.calendar .calendar-day, .calendar .calendar-day-heading,
.calendar .calendar-month-header .calendar-month-label { background-color: transparent; color: {texte}; }
.calendar .calendar-day-heading { color: {doux}; }
.calendar .calendar-day.calendar-other-month { color: {pale}; }
.calendar .calendar-month-header .pager-button, .message-list .button, .message-list-clear-button,
.message-list-controls .button, .message .message-header .message-close-button,
.message .message-header .message-expand-button, .modal-dialog-linked-button { background-color: {carte}; color: {texte}; }
.datemenu-today-button, .datemenu-today-button .day-label, .datemenu-today-button .date-label { color: {texte}; }
.calendar .calendar-day.calendar-today, .calendar .calendar-day.calendar-today:hover { background-color: {accent}; color: #ffffff; }
.calendar .calendar-day:hover { background-color: rgba(232, 121, 26, 0.22); }
.slider { -barlevel-active-background-color: #e8791a; -barlevel-background-color: {rail}; color: #e8791a; }
.toggle-switch:checked { background-color: {accent}; }

/* Vue d'ensemble et lanceur d'applications */
.search-entry:focus { border-color: #e8791a; }
.app-well-app:hover .overview-icon, .grid-search-result:hover .overview-icon { background-color: rgba(232, 121, 26, 0.18); }
"""

for theme, palette in PALETTES.items():
    dossier = THEMES / theme / "gnome-shell"
    dossier.mkdir(parents=True, exist_ok=True)
    css = re.sub(r"\{(\w+)\}", lambda m: palette[m.group(1)], MODELE)
    (dossier / "gnome-shell.css").write_text(css, encoding="utf-8")
    print(dossier / "gnome-shell.css")

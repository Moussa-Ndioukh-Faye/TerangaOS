#!/usr/bin/python3

import platform
import subprocess

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Adw, Gtk


def read_os_release():
    values = {}
    try:
        with open("/etc/os-release", encoding="utf-8") as source:
            for raw_line in source:
                line = raw_line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, value = line.split("=", 1)
                values[key] = value.strip("\"'")
    except OSError:
        pass
    return values


def read_memory():
    try:
        with open("/proc/meminfo", encoding="ascii") as source:
            for line in source:
                if line.startswith("MemTotal:"):
                    kib = int(line.split()[1])
                    return f"{kib / 1024 / 1024:.1f} Go"
    except (OSError, ValueError):
        pass
    return "Information indisponible"


def run_command(command):
    try:
        return subprocess.run(
            command,
            check=False,
            capture_output=True,
            text=True,
            timeout=3,
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def make_row(title, value):
    row = Adw.ActionRow(title=title)
    row.add_suffix(Gtk.Label(label=value, css_classes=["dim-label"], selectable=True))
    return row


class TerangaAboutApplication(Adw.Application):
    def __init__(self):
        super().__init__(application_id="org.terangaos.About")

    def do_activate(self):
        window = self.get_active_window()
        if window is not None:
            window.present()
            return

        os_release = read_os_release()
        cpu_model = run_command(
            [
                "awk",
                "-F:",
                "/model name|Hardware/ {gsub(/^ +/, \"\", $2); print $2; exit}",
                "/proc/cpuinfo",
            ]
        )
        if not cpu_model:
            cpu_model = platform.processor() or "Information indisponible"

        window = Adw.ApplicationWindow(application=self)
        window.set_title("À propos de TérangaOS")
        window.set_default_size(760, 620)

        toolbar = Adw.ToolbarView()
        header = Adw.HeaderBar()
        toolbar.add_top_bar(header)
        window.set_content(toolbar)

        page = Adw.PreferencesPage()
        toolbar.set_content(page)

        hero = Adw.PreferencesGroup()
        hero_row = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=8,
            halign=Gtk.Align.CENTER,
            margin_top=24,
            margin_bottom=24,
        )

        icon = Gtk.Image.new_from_icon_name("terangaos")
        icon.set_pixel_size(96)
        title = Gtk.Label(label=os_release.get("NAME", "TérangaOS"))
        title.add_css_class("title-1")
        tagline = Gtk.Label(label=os_release.get("VERSION", "1.0"))
        tagline.add_css_class("dim-label")

        hero_row.append(icon)
        hero_row.append(title)
        hero_row.append(tagline)
        hero.add(hero_row)
        page.add(hero)

        identity = Adw.PreferencesGroup(title="Système")
        identity.add(make_row("Distribution", os_release.get("PRETTY_NAME", "TérangaOS")))
        identity.add(make_row("Architecture", platform.machine()))
        identity.add(make_row("Noyau", platform.release()))
        identity.add(make_row("Mémoire", read_memory()))
        identity.add(make_row("Processeur", cpu_model))
        page.add(identity)

        project = Adw.PreferencesGroup(title="Projet")
        project.add(
            make_row(
                "Édition",
                os_release.get("VERSION_CODENAME", "Djolof").capitalize(),
            )
        )
        project.add(make_row("Signature", "Innover. Partager. Avancer."))
        project.add(make_row("Projet", "ESP / UCAD — Dakar, Sénégal"))
        project.add(
            make_row(
                "Site",
                os_release.get(
                    "HOME_URL",
                    "https://github.com/Moussa-Ndioukh-Faye/TerangaOS",
                ),
            )
        )
        page.add(project)
        window.present()


def main():
    application = TerangaAboutApplication()
    return application.run([])


if __name__ == "__main__":
    raise SystemExit(main())

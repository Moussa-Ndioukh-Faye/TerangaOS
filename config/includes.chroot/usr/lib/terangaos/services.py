#!/usr/bin/python3

from urllib.parse import urlparse

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Adw, Gio, GLib, Gtk


SERVICES = (
    (
        "Services publics",
        (
            ("Service public", "Portail des démarches administratives", "https://www.service-public.gouv.sn"),
            ("TéléDac", "Démarches administratives de Dakar", "https://www.teledac.sn"),
        ),
    ),
    (
        "Services du quotidien",
        (
            ("Senelec", "Services et informations sur l’électricité", "https://www.senelec.sn"),
            ("Sen’Eau", "Services et informations sur l’eau", "https://www.seneau.sn"),
            ("Wave", "Services Wave", "https://www.wave.com"),
        ),
    ),
    (
        "Éducation et médias",
        (
            ("ESP / UCAD", "École supérieure polytechnique et Université Cheikh Anta Diop", "https://esp.sn"),
            ("Radio Télévision Sénégalaise", "Actualités et programmes de la RTS", "https://www.rts.sn"),
        ),
    ),
)


def valid_service_url(url):
    parsed = urlparse(url)
    return parsed.scheme == "https" and bool(parsed.netloc)


class TerangaServicesApplication(Adw.Application):
    def __init__(self):
        super().__init__(application_id="org.terangaos.Services")
        self.toast_overlay = None

    def do_activate(self):
        window = self.get_active_window()
        if window is not None:
            window.present()
            return

        window = Adw.ApplicationWindow(application=self)
        window.set_title("Services Sénégal")
        window.set_default_size(620, 680)

        self.toast_overlay = Adw.ToastOverlay()
        toolbar = Adw.ToolbarView()
        header = Adw.HeaderBar()
        toolbar.add_top_bar(header)
        self.toast_overlay.set_child(toolbar)
        window.set_content(self.toast_overlay)

        content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18)
        content.set_margin_top(20)
        content.set_margin_bottom(28)
        content.set_margin_start(20)
        content.set_margin_end(20)

        intro = Adw.StatusPage(
            title="Services Sénégal",
            description="Accédez rapidement aux services publics, aux ressources locales et aux médias.",
            icon_name="network-transmit-receive-symbolic",
        )
        intro.set_vexpand(False)
        content.append(intro)

        for category, entries in SERVICES:
            group = Adw.PreferencesGroup(title=category)
            for name, description, url in entries:
                row = Adw.ActionRow(title=name, subtitle=f"{description}\n{url}")
                button = Gtk.Button(label="Ouvrir")
                button.add_css_class("suggested-action")
                button.set_valign(Gtk.Align.CENTER)
                button.set_sensitive(valid_service_url(url))
                button.connect("clicked", self.open_service, url)
                row.add_suffix(button)
                row.set_activatable_widget(button)
                group.add(row)
            content.append(group)

        scrolled = Gtk.ScrolledWindow()
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scrolled.set_child(content)
        toolbar.set_content(scrolled)
        window.present()

    def open_service(self, _button, url):
        if not valid_service_url(url):
            self.toast_overlay.add_toast(Adw.Toast.new("Adresse de service invalide."))
            return

        try:
            Gio.AppInfo.launch_default_for_uri(url, None)
        except GLib.Error as error:
            self.toast_overlay.add_toast(
                Adw.Toast.new(f"Impossible d’ouvrir le lien : {error.message}")
            )


def main():
    application = TerangaServicesApplication()
    return application.run([])


if __name__ == "__main__":
    raise SystemExit(main())

// TérangaOS Connexion — même apparence pour l'écran de connexion (GDM) et
// l'écran de verrouillage, pour GNOME Shell 46 à 48.
//
// L'extension n'intervient jamais dans la vérification du mot de passe : le
// bouton « Se connecter » fait exactement ce que fait la touche Entrée. Si un
// élément de GNOME change de nom, il est ignoré et l'écran standard reste
// utilisable.

import Clutter from 'gi://Clutter';
import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import GObject from 'gi://GObject';
import St from 'gi://St';

import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import * as SystemActions from 'resource:///org/gnome/shell/misc/systemActions.js';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';

const LOGO_PATH = '/usr/share/terangaos/branding/terangaos-emblem-light.png';

function essayer(quoi, fonction) {
    try {
        fonction();
    } catch (e) {
        logError(e, `TérangaOS Connexion : ${quoi}`);
    }
}

export default class TerangaConnexionExtension extends Extension {
    enable() {
        this._ajouts = [];
        this._signaux = [];
        this._groupe = Main.screenShield?._lockDialogGroup ?? null;
        if (!this._groupe)
            return;

        this._logo = this._creerLogo();
        this._groupe.add_child(this._logo);
        this._ajouts.push(this._logo);
        essayer('boutons', () => {
            this._boutons = this._creerBoutons();
            this._groupe.add_child(this._boutons);
            this._ajouts.push(this._boutons);
            this._ecouter(this._boutons, 'notify::width', () => this._placer());
        });
        this._ecouter(Main.layoutManager, 'monitors-changed', () => this._placer());
        this._ecouter(this._logo, 'notify::height', () => this._placer());
        this._placer();

        // L'écran est recréé à chaque verrouillage : l'habiller une fois construit
        this._ecouter(this._groupe, 'child-added', () => this._programmer());
        this._programmer();
    }

    disable() {
        if (this._attente) {
            GLib.source_remove(this._attente);
            this._attente = 0;
        }
        for (const [objet, id] of this._signaux ?? [])
            essayer('déconnexion', () => objet.disconnect(id));
        for (const acteur of this._ajouts ?? [])
            essayer('retrait', () => acteur.destroy());
        this._logoGdm?.show();
        this._logoGdm = null;
        this._signaux = [];
        this._ajouts = [];
        this._logo = this._boutons = this._groupe = this._dialogue = null;
    }

    _ecouter(objet, signal, fonction) {
        const id = objet.connect(signal, fonction);
        this._signaux.push([objet, id]);
        // un acteur détruit n'a plus rien à déconnecter
        if (objet instanceof Clutter.Actor && objet !== this._groupe) {
            objet.connect('destroy', () => {
                this._signaux = this._signaux.filter(([o]) => o !== objet);
                this._ajouts = this._ajouts.filter(a => a !== objet);
            });
        }
    }

    _programmer() {
        if (this._attente)
            return;
        this._attente = GLib.idle_add(GLib.PRIORITY_HIGH_IDLE, () => {
            this._attente = 0;
            const dialogue = Main.screenShield?._dialog;
            if (dialogue && dialogue !== this._dialogue) {
                this._dialogue = dialogue;
                this._habiller(dialogue);
            }
            return GLib.SOURCE_REMOVE;
        });
    }

    _habiller(dialogue) {
        // Verrouillage : GNOME y met le fond du bureau ; on montre à la place le fond
        // de l'écran de connexion (feuille de style, #lockDialogGroup)
        essayer('fond', () => dialogue._backgroundGroup?.hide());

        // Connexion : le logo de GDM (au centre, en bas) laisse la place au nôtre
        essayer('logo', () => {
            this._logoGdm = dialogue._logoBin ?? null;
            this._logoGdm?.hide();
            this._logoGdm?.connect('destroy', () => {
                this._logoGdm = null;
            });
        });

        // Le nouvel écran vient de se placer au-dessus : remettre logo et boutons devant
        for (const acteur of [this._logo, this._boutons]) {
            if (acteur)
                this._groupe.set_child_above_sibling(acteur, null);
        }

        essayer('mot de passe', () => {
            if (dialogue._authPrompt)
                this._ajouterValidation(dialogue._authPrompt);
            if (dialogue._promptBox) {
                this._ecouter(dialogue._promptBox, 'child-added',
                    (_b, invite) => essayer('mot de passe', () => this._ajouterValidation(invite)));
            }
        });
    }

    // « Se connecter » : équivaut à la touche Entrée dans le champ du mot de passe
    _ajouterValidation(invite) {
        if (!invite._mainBox || invite._terangaValider)
            return;
        const bouton = new St.Button({
            style_class: 'teranga-connexion-valider',
            label: 'Se connecter',
            can_focus: true,
            x_align: Clutter.ActorAlign.CENTER,
        });
        bouton.connect('clicked', () => {
            const champ = invite._entry;
            if (champ?.reactive && champ.visible)
                champ.clutter_text.activate();
        });
        invite._terangaValider = bouton;
        const suivant = invite._mainBox.get_next_sibling();
        if (suivant)
            invite.insert_child_below(bouton, suivant);
        else
            invite.add_child(bouton);
        this._ajouts.push(bouton);
        bouton.connect('destroy', () => {
            this._ajouts = this._ajouts.filter(a => a !== bouton);
        });
    }

    _creerBoutons() {
        const boite = new St.BoxLayout({style_class: 'teranga-connexion-boutons'});
        const actions = SystemActions.getDefault();
        const creer = (icone, nom, propriete, action) => {
            const bouton = new St.Button({
                style_class: 'teranga-connexion-bouton',
                icon_name: icone,
                accessible_name: nom,
                can_focus: true,
            });
            if (propriete)
                actions.bind_property(propriete, bouton, 'visible', GObject.BindingFlags.SYNC_CREATE);
            bouton.connect('clicked', () => essayer(nom, action));
            boite.add_child(bouton);
        };
        actions.forceUpdate?.();
        creer('system-shutdown-symbolic', 'Éteindre', 'can-power-off', () => actions.activatePowerOff());
        creer('system-reboot-symbolic', 'Redémarrer', 'can-restart', () => actions.activateRestart());
        const acces = Main.panel.statusArea.a11y;
        if (acces)
            creer('org.gnome.Settings-accessibility-symbolic', 'Accessibilité', null, () => acces.menu.toggle());
        return boite;
    }

    _creerLogo() {
        const boite = new St.BoxLayout({style_class: 'teranga-connexion-logo', reactive: false});
        const fichier = Gio.File.new_for_path(LOGO_PATH);
        if (fichier.query_exists(null))
            boite.add_child(new St.Icon({gicon: new Gio.FileIcon({file: fichier}), icon_size: 44}));
        const nom = new St.Label({style_class: 'teranga-connexion-nom', y_align: Clutter.ActorAlign.CENTER});
        nom.clutter_text.set_markup('Teranga<span foreground="#f5a030">OS</span>');
        boite.add_child(nom);
        return boite;
    }

    _placer() {
        const ecran = Main.layoutManager.primaryMonitor;
        if (!ecran)
            return;
        const bas = ecran.y + ecran.height - 28;
        if (this._logo) {
            const [, hauteur] = this._logo.get_preferred_height(-1);
            this._logo.set_position(ecran.x + 32, bas - hauteur);
        }
        if (this._boutons) {
            const [, largeur] = this._boutons.get_preferred_width(-1);
            const [, hauteur] = this._boutons.get_preferred_height(-1);
            this._boutons.set_position(ecran.x + ecran.width - 32 - largeur, bas - hauteur);
        }
    }
}

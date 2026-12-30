// Débit du widget Réseau : le trafic de Docker et d'un VPN n'est compté qu'une fois.
// Usage : node tests/test-debit.js   (depuis la racine du dépôt)
const fs = require('fs');
const assert = require('assert');

const source = fs.readFileSync('config/includes.chroot/usr/share/gnome-shell/extensions/' +
    'terangaos-shell@terangaos.org/extension.js', 'utf8');
const fonction = nom => (source.match(new RegExp(`^function ${nom}\\([^]*?^}`, 'm')) || [''])[0];

const ligne = (nom, recu, envoye) => `${nom}: ${recu} 0 0 0 0 0 0 0 ${envoye} 0 0 0 0 0 0 0`;
const mesurer = (cartes, lignes) => new Function('GLib', 'readText',
    `${fonction('isRealInterface')}\n${fonction('netBytes')}\nreturn netBytes();`)(
    {FileTest: {EXISTS: 1}, file_test: chemin => cartes.some(c => chemin === `/sys/class/net/${c}/device`)},
    () => ['Inter-|', ' face |', ...lignes, ''].join('\n'));

const wifi = ligne(' wlan0', 1000000, 1000);
const cas = [
    ['Wi-Fi seul', ['wlan0'], [ligne('    lo', 500, 500), wifi]],
    ['Wi-Fi et Docker', ['wlan0'], [wifi, ligne('docker0', 1000, 1000000), ligne('veth1a2b', 1000, 1000000)]],
    ['Wi-Fi et VPN', ['wlan0'], [wifi, ligne('  tun0', 900000, 900), ligne('   wg0', 900000, 900)]],
    ['clé 4G en ppp', [], [ligne('  ppp0', 1000000, 1000)]],
];
for (const [nom, cartes, lignes] of cas)
    assert.deepStrictEqual(mesurer(cartes, lignes), {rx: 1000000, tx: 1000}, nom);
console.log(`OK : débit réseau, ${cas.length} cas`);

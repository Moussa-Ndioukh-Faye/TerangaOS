#!/usr/bin/env python3
"""Extrait les textes à traduire des applications TérangaOS vers po/terangaos.pot.
Usage : python3 tools/i18n/extraire.py   (depuis la racine du dépôt)"""
import ast, re, pathlib, polib, datetime

BIN = pathlib.Path("config/includes.chroot/usr/local/bin")
textes = {}
for f in sorted(BIN.glob("teranga-*")):
    src = f.read_text(encoding="utf-8")
    if src.startswith("#!/usr/bin/env python3"):
        for node in ast.walk(ast.parse(src)):
            if isinstance(node, ast.Call) and getattr(node.func, "id", None) == "_" \
               and node.args and isinstance(node.args[0], ast.Constant):
                textes.setdefault(node.args[0].value, []).append((str(f), node.lineno))
    else:
        for n, ligne in enumerate(src.splitlines(), 1):
            for m in re.finditer(r'\$?\(?_ "((?:[^"\\]|\\.)*)"', ligne):
                textes.setdefault(m.group(1), []).append((str(f), n))

pot = polib.POFile()
pot.metadata = {
    "Project-Id-Version": "TérangaOS 1.1",
    "Report-Msgid-Bugs-To": "https://github.com/Moussa-Ndioukh-Faye/TerangaOS/issues",
    "POT-Creation-Date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M+0000"),
    "MIME-Version": "1.0",
    "Content-Type": "text/plain; charset=UTF-8",
    "Content-Transfer-Encoding": "8bit",
}
for msgid, occ in textes.items():
    pot.append(polib.POEntry(msgid=msgid, msgstr="", occurrences=occ))
pot.save("po/terangaos.pot")
print(len(textes), "textes")

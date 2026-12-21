"""Pilote la console d'une VM du lab par le VNC de VMware (127.0.0.1 seulement).

Usage :
  vnc.py <port> shot <fichier.png>
  vnc.py <port> type "<texte>"          (\\n = Entrée)
  vnc.py <port> key <touche> [<touche>...]  (enter, esc, tab, up, down, left, right, space, bsp, f1..f12, y, n...)
Le mot de passe est lu dans secrets/.env (VNC_<NOM>_PASSWORD, nom passé par HB_VNC_VAR,
VNC_PFSENSE_PASSWORD par défaut).
"""
import os
import sys
import time
from pathlib import Path

from vncdotool import api

ROOT = Path(__file__).resolve().parent.parent


def password() -> str:
    var = os.environ.get("HB_VNC_VAR", "VNC_PFSENSE_PASSWORD")
    for line in (ROOT / "secrets" / ".env").read_text(encoding="utf-8").splitlines():
        if line.startswith(var + "="):
            return line.split("=", 1)[1].strip()
    sys.exit(f"{var} absent de secrets/.env")


# Seuls ces caractères ont un nom de touche ; tout autre caractère part en keysym brut
# (vncdotool fait ord(ch)), et VMware le traduit selon le layout de la VM.
SPECIAL = {" ": "space", "\n": "enter", "\t": "tab"}

# HB_VNC_AZERTY=1 : la VM a un clavier fr-AZERTY mais VMware envoie des scancodes
# de position US-QWERTY. On envoie donc la touche US dont la POSITION donne le
# caractère voulu sur AZERTY. Minuscules -> touche US ; chiffres et '.' -> shift.
AZERTY = {
    "a": "q", "b": "b", "c": "c", "d": "d", "e": "e", "f": "f", "g": "g", "h": "h",
    "i": "i", "j": "j", "k": "k", "l": "l", "m": ";", "n": "n", "o": "o", "p": "p",
    "q": "a", "r": "r", "s": "s", "t": "t", "u": "u", "v": "v", "w": "z", "x": "x",
    "y": "y", "z": "w",
    " ": "space",
    "0": "shift-0", "1": "shift-1", "2": "shift-2", "3": "shift-3", "4": "shift-4",
    "5": "shift-5", "6": "shift-6", "7": "shift-7", "8": "shift-8", "9": "shift-9",
    ":": ".", "!": "/", ",": "m", ";": ",", ".": "shift-,", "-": "6", "_": "shift-8",
}


def press_char(client, ch: str) -> None:
    """Envoie un caractère ; les majuscules passent par Shift+lettre (fiable sur Windows)."""
    if os.environ.get("HB_VNC_AZERTY") == "1":
        if ch in SPECIAL:
            client.keyPress(SPECIAL[ch])
        elif ch.isalpha() and ch.isupper():
            base = AZERTY.get(ch.lower(), ch.lower())
            client.keyPress("shift-" + base)
        elif ch in AZERTY:
            client.keyPress(AZERTY[ch])
        else:
            client.keyPress(ch)
        return
    if ch in SPECIAL:
        client.keyPress(SPECIAL[ch])
    elif ch.isalpha() and ch.isupper():
        client.keyPress("shift-" + ch.lower())
    else:
        client.keyPress(ch)


def main() -> None:

    port, cmd, *args = sys.argv[1:]
    client = api.connect(f"127.0.0.1::{port}", password=password(), timeout=20)
    try:
        if cmd == "shot":
            client.captureScreen(args[0])
        elif cmd == "type":
            text = args[0].replace("\\n", "\n")
            for ch in text:
                press_char(client, ch)
                time.sleep(0.05)
        elif cmd == "key":
            for k in args:
                client.keyPress(k)
                time.sleep(0.15)
        elif cmd == "click":
            x, y = int(args[0]), int(args[1])
            client.mouseMove(x, y)
            time.sleep(0.3)
            client.mousePress(1)
            time.sleep(0.2)
        else:
            sys.exit("commande inconnue")
    finally:
        client.disconnect()
        api.shutdown()


if __name__ == "__main__":
    main()

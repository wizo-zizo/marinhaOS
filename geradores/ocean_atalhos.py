#!/usr/bin/env python3
"""Passa Alt+Espaço, Alt+F2 e a tecla de busca do KRunner para o lançador do tema. --desfazer devolve."""
import subprocess
import sys

TECLAS = ("Alt+Space", "Alt+F2", "Search")
CODIGOS = (0x08000000 | 0x20, 0x08000000 | 0x01000031, 0x01000092)
KRUNNER, MENU = ("org.kde.krunner.desktop", "KRunner"), ("ocean-menu.desktop", "Lançador do Ocean Edition")


def dbus(metodo, *args):
    subprocess.run(["gdbus", "call", "--session", "--dest", "org.kde.kglobalaccel", "--object-path", "/kglobalaccel", "--method", f"org.kde.KGlobalAccel.{metodo}", *args], capture_output=True)


def por(alvo, ligado):
    arq, nome = alvo
    valor = "\t".join(TECLAS) if ligado else "none"
    subprocess.run(["kwriteconfig6", "--file", "kglobalshortcutsrc", "--group", "services", "--group", arq, "--key", "_launch", valor])
    ident = f"['{arq}', '_launch', '{nome}', '{nome}']"
    dbus("doRegister", ident)
    dbus("setForeignShortcutKeys", ident, "[" + ", ".join(f"([{c}, 0, 0, 0],)" for c in CODIGOS) + "]" if ligado else "@a(ai) []")


if sys.argv[1:] == ["--desfazer"]:
    por(MENU, False)
    subprocess.run(["kwriteconfig6", "--file", "kglobalshortcutsrc", "--group", "services", "--group", MENU[0], "--key", "_launch", "--delete", ""])
    dbus("unregister", MENU[0], "_launch")
    por(KRUNNER, True)
else:
    por(KRUNNER, False)
    por(MENU, True)

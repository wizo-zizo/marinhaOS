#!/usr/bin/env python3
"""Gera o tema inteiro na pasta do usuário, nas quatro paletas. Não usar sudo."""
import importlib
import os
import sys

if os.geteuid() == 0:
    sys.exit("Rode sem sudo: tudo vai para a sua pasta pessoal.")
sys.dont_write_bytecode = True
for modulo in ("ocean_edition", "ocean_moldura", "ocean_plasma", "ocean_icones", "ocean_terminal", "ocean_externos", "ocean_rofi"):
    importlib.import_module(modulo).gerar()

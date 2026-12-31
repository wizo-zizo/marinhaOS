#!/usr/bin/env python3
"""Gera o tema inteiro na pasta do usuário, nas três paletas. Não usar sudo."""
import importlib
import os
import sys

if os.geteuid() == 0:
    sys.exit("Rode sem sudo: tudo vai para a sua pasta pessoal.")
sys.dont_write_bytecode = True
for modulo in ("ocean_edition", "ocean_moldura", "ocean_apps", "ocean_plasma", "ocean_icones", "ocean_terminal"):
    importlib.import_module(modulo).gerar()

# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""
SyncLocal360 - ustawienia dodatku (plik synclocal_settings.json obok dodatku).

Część dodatku SyncLocal360 (Cyryl Sochacki).
Moduł nie importuje adsk, więc da się go używać i testować poza Fusion.
"""

import os
import json

HERE = os.path.dirname(os.path.realpath(__file__))
PATH = os.path.join(HERE, 'synclocal_settings.json')

# Klucze zostają takie jak dotąd, żeby działały istniejące pliki ustawień.
DEFAULTS = {
    'vault_dir': os.path.join(os.path.expanduser('~'), 'SyncLocal360'),  # folder kopii
    'sync_on_save': True,            # po zapisie w Fusion aktualizuj kopię
    'backup_step': False,            # eksportuj też .step (kopia z chmury i aktualizacja)
    'autosave_enabled': False,       # autozapis niezapisanych zmian
    'autosave_interval_min': 10,
    'versioning_enabled': False,     # przed nadpisaniem .f3d zachowaj poprzedni w versions/
    'ask_name_enabled': False,       # Szybki Zapis pliku bez nazwy pyta o nazwę
    'notify_on_save': True,          # komunikat po Szybkim Zapisie
}


def load():
    """Ustawienia z pliku uzupełnione wartościami domyślnymi."""
    values = dict(DEFAULTS)
    try:
        with open(PATH, 'r', encoding='utf-8') as f:
            stored = json.load(f)
        if isinstance(stored, dict):
            values.update(stored)
    except (OSError, ValueError):
        pass
    return values


def update(changes):
    """Zapisuje zmienione klucze (pozostałe zostają). Zwraca nowe ustawienia."""
    values = load()
    values.update(changes or {})
    tmp = PATH + '.tmp'
    try:
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump(values, f, indent=2, ensure_ascii=False)
        os.replace(tmp, PATH)
    except OSError:
        pass
    return values


def vault_dir():
    """Folder kopii (tworzony, jeśli go nie ma)."""
    path = load().get('vault_dir') or DEFAULTS['vault_dir']
    os.makedirs(path, exist_ok=True)
    return path

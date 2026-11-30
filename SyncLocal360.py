# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""
SyncLocal360 - lokalne kopie projektów Autodesk Fusion.

Dodatek Cyryla Sochackiego. Panel „SyncLocal360” na karcie Bryła:
  * Szybki Zapis          - aktywny projekt do folderu kopii (.f3d + miniatura),
  * Kopia z chmury        - wybrane projekty i pliki z chmury (.f3d, opcjonalnie .step),
  * Przywróć do chmury    - kopie .f3d z dysku z powrotem do chmury,
  * Galeria               - przeglądanie i porządkowanie kopii w przeglądarce,
  * Ustawienia            - folder kopii, aktualizacja po zapisie, autozapis.

Fusion uruchamia run() przy starcie dodatku i stop() przy jego zatrzymaniu.
"""

import os
import sys
import importlib
import traceback

_HERE = os.path.dirname(os.path.realpath(__file__))
if _HERE not in sys.path:
    sys.path.append(_HERE)

# Wszystkie dodatki Fusion dzielą jeden interpreter: po „Stop -> Uruchom” moduły
# trzeba przeładować, inaczej działałaby stara wersja kodu.
_MODULES = ['synclocal_settings', 'synclocal_files', 'synclocal_fusion', 'synclocal_backup',
            'synclocal_restore', 'synclocal_gallery', 'synclocal_ui']
for _name in _MODULES:
    importlib.reload(importlib.import_module(_name))

import adsk.core
import synclocal_ui


def run(context):
    try:
        synclocal_ui.install()
    except Exception:
        adsk.core.Application.get().userInterface.messageBox(
            'SyncLocal360 nie wystartował:\n\n' + traceback.format_exc())


def stop(context):
    try:
        synclocal_ui.uninstall()
    except Exception:
        pass

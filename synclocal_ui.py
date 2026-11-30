# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""
SyncLocal360 - przyciski w Fusion i okna Szybkiego Zapisu oraz Ustawień.

Część dodatku SyncLocal360 (Cyryl Sochacki).

Przyciski trafiają do własnego panelu „SyncLocal360” na karcie Bryła (Design);
gdyby panelu nie dało się utworzyć - do panelu „Utwórz”.
"""

import traceback

import adsk.core
import adsk.fusion

import synclocal_settings
import synclocal_fusion
import synclocal_backup
import synclocal_restore
import synclocal_gallery

WORKSPACE = 'FusionSolidEnvironment'
TAB = 'SolidTab'
PANEL = 'SyncLocal360_Panel'
PANEL_TITLE = 'SyncLocal360'
SPARE_PANEL = 'SolidCreatePanel'

_keep = []   # handlery muszą żyć tak długo jak dodatek


def _ui():
    return adsk.core.Application.get().userInterface


def _report(title, exc_text):
    _ui().messageBox(f'{title}\n\n{exc_text}', 'SyncLocal360')


def _on(event, handler):
    event.add(handler)
    _keep.append(handler)


# ---------------------------------------------------------------------------
# SZYBKI ZAPIS
# ---------------------------------------------------------------------------
class _QuickSaveCreated(adsk.core.CommandCreatedEventHandler):
    def notify(self, args):
        args.command.isRepeatable = False
        try:
            settings = synclocal_settings.load()
            design = synclocal_fusion.active_design()
            if design is not None and settings.get('ask_name_enabled') and not _has_name(design.parentDocument):
                if not _ask_name(design.parentDocument):
                    return
            ok, info = synclocal_fusion.save_active('manual')
            if not ok:
                _ui().messageBox(f'Nie zapisano kopii:\n{info}', 'SyncLocal360 – Szybki Zapis')
            elif settings.get('notify_on_save', True):
                _ui().messageBox(f'Zapisano kopię: {info}', 'SyncLocal360 – Szybki Zapis')
        except Exception:
            _report('Błąd Szybkiego Zapisu:', traceback.format_exc())


def _has_name(doc):
    name = synclocal_fusion.display_name(doc)
    return bool(name) and name not in synclocal_fusion.UNNAMED


def _ask_name(doc):
    """Pyta o nazwę nienazwanego projektu. False = użytkownik zrezygnował."""
    value, cancelled = _ui().inputBox('Nazwa projektu dla kopii:', 'SyncLocal360 – Szybki Zapis',
                                      synclocal_fusion.display_name(doc))
    value = (value or '').strip()
    if cancelled or not value:
        _ui().messageBox('Nie zapisano: brak nazwy projektu.', 'SyncLocal360 – Szybki Zapis')
        return False
    try:
        doc.name = value
    except Exception:
        pass
    return True


# ---------------------------------------------------------------------------
# GALERIA
# ---------------------------------------------------------------------------
class _GalleryCreated(adsk.core.CommandCreatedEventHandler):
    def notify(self, args):
        args.command.isRepeatable = False
        try:
            synclocal_gallery.start_in_fusion()
        except Exception:
            _report('Nie udało się otworzyć galerii:', traceback.format_exc())


# ---------------------------------------------------------------------------
# USTAWIENIA
# ---------------------------------------------------------------------------
# (klucz ustawień, podpis) - przełączniki w oknie, w tej kolejności.
SWITCHES = [
    ('sync_on_save', 'Po zapisie w Fusion aktualizuj kopię w folderze'),
    ('backup_step', 'Eksportuj też STEP (kopia i aktualizacja)'),
    ('autosave_enabled', 'Autozapis niezapisanych zmian'),
    ('versioning_enabled', 'Zachowuj poprzednie .f3d w versions/ (Szybki Zapis i autozapis)'),
    ('ask_name_enabled', 'Pytaj o nazwę, gdy projekt jest bez nazwy'),
    ('notify_on_save', 'Komunikat po Szybkim Zapisie'),
]


class _SettingsCreated(adsk.core.CommandCreatedEventHandler):
    def notify(self, args):
        try:
            cmd = args.command
            cmd.setDialogMinimumSize(460, 360)
            settings = synclocal_settings.load()
            inputs = cmd.commandInputs
            folder = inputs.addStringValueInput('slFolder', 'Folder kopii', settings['vault_dir'])
            folder.isReadOnly = True
            inputs.addBoolValueInput('slPick', 'Zmień folder…', False, '', False)
            for key, label in SWITCHES:
                inputs.addBoolValueInput('sl_' + key, label, True, '', bool(settings.get(key)))
            inputs.addIntegerSpinnerCommandInput('slInterval', 'Autozapis co (min)', 1, 240, 1,
                                                 int(settings.get('autosave_interval_min') or 10))
            inputs.addTextBoxCommandInput(
                'slNote', '',
                'Pliki zmienione poza Fusion (np. na Linuksie) nie są nadpisywane – wersja z chmury '
                'trafia obok jako „nazwa (chmura vN).f3d”, a w galerii wybierasz, którą zostawić.',
                3, True)
            _on(cmd.inputChanged, _SettingsChanged())
            _on(cmd.execute, _SettingsExecute())
        except Exception:
            _report('Błąd okna ustawień:', traceback.format_exc())


class _SettingsChanged(adsk.core.InputChangedEventHandler):
    def notify(self, args):
        if args.input.id != 'slPick':
            return
        dialog = _ui().createFolderDialog()
        dialog.title = 'Folder kopii SyncLocal360'
        if dialog.showDialog() == adsk.core.DialogResults.DialogOK:
            args.inputs.itemById('slFolder').value = dialog.folder


class _SettingsExecute(adsk.core.CommandEventHandler):
    def notify(self, args):
        try:
            inputs = args.command.commandInputs
            changes = {key: bool(inputs.itemById('sl_' + key).value) for key, _ in SWITCHES}
            changes['autosave_interval_min'] = max(1, int(inputs.itemById('slInterval').value))
            folder = inputs.itemById('slFolder').value
            if folder:
                changes['vault_dir'] = folder
            synclocal_settings.update(changes)
            synclocal_fusion.restart_autosave()
        except Exception:
            _report('Nie udało się zapisać ustawień:', traceback.format_exc())


# ---------------------------------------------------------------------------
# PRZYCISKI
# ---------------------------------------------------------------------------
# (id, nazwa, opis, ikona, handler okna, moduł z własnym start()/stop() albo None)
COMMANDS = [
    ('SyncLocal360_Save', 'Szybki Zapis',
     'Zapisuje aktywny projekt w folderze kopii (.f3d + miniatura)',
     'resources/icons/save', _QuickSaveCreated, None),
    (synclocal_backup.CMD_ID, 'Kopia z chmury',
     'Zapisuje lokalnie zaznaczone projekty z chmury Fusion (opcjonalnie także STEP)',
     'resources/icons/backup', synclocal_backup.BackupCommandCreatedHandler, synclocal_backup),
    (synclocal_restore.CMD_ID, 'Przywróć do chmury',
     'Wgrywa zaznaczone pliki .f3d z dysku do chmury Fusion, odtwarzając projekty i foldery',
     'resources/icons/restore', synclocal_restore.RestoreCommandCreatedHandler, synclocal_restore),
    ('SyncLocal360_Gallery', 'Galeria',
     'Otwiera w przeglądarce galerię kopii: kategorie, etykiety, notatki, otwieranie i wstawianie projektów',
     'resources/icons/gallery', _GalleryCreated, None),
    ('SyncLocal360_Settings', 'Ustawienia SyncLocal360',
     'Folder kopii, aktualizacja po zapisie w Fusion, autozapis, wersje',
     'resources/icons/gear', _SettingsCreated, None),
]


def _panel(create):
    workspace = _ui().workspaces.itemById(WORKSPACE)
    if workspace is None:
        return None
    tab = workspace.toolbarTabs.itemById(TAB)
    if tab is not None:
        panel = tab.toolbarPanels.itemById(PANEL)
        if panel is None and create:
            try:
                panel = tab.toolbarPanels.add(PANEL, PANEL_TITLE)
            except Exception:
                panel = None
        if panel is not None:
            return panel
    return workspace.toolbarPanels.itemById(SPARE_PANEL) if create else None


def install():
    panel = _panel(create=True)
    if panel is None:
        _ui().messageBox('SyncLocal360: nie znaleziono przestrzeni roboczej Bryła (Design).')
        return
    definitions = _ui().commandDefinitions
    for cmd_id, name, tip, icon, handler_cls, module in COMMANDS:
        try:
            if module is not None:
                module.start()
            old = definitions.itemById(cmd_id)
            if old:
                old.deleteMe()
            definition = definitions.addButtonDefinition(cmd_id, name, tip, icon)
            _on(definition.commandCreated, handler_cls())
            control = panel.controls.itemById(cmd_id) or panel.controls.addCommand(definition)
            control.isPromoted = True
            control.isPromotedByDefault = True
        except Exception:
            _report(f'Nie udało się dodać przycisku „{name}”:', traceback.format_exc())
    synclocal_fusion.start()


def uninstall():
    synclocal_fusion.stop()
    for _, _, _, _, _, module in COMMANDS:
        if module is not None:
            try:
                module.stop()
            except Exception:
                pass
    synclocal_gallery.stop()
    ui = _ui()
    workspace = ui.workspaces.itemById(WORKSPACE)
    spare = workspace.toolbarPanels.itemById(SPARE_PANEL) if workspace else None
    panels = [p for p in (_panel(create=False), spare) if p]
    for cmd_id, *_ in COMMANDS:
        for panel in panels:
            control = panel.controls.itemById(cmd_id)
            if control:
                control.deleteMe()
        definition = ui.commandDefinitions.itemById(cmd_id)
        if definition:
            definition.deleteMe()
    own = _panel(create=False)
    if own is not None and own.id == PANEL:
        own.deleteMe()
    _keep.clear()

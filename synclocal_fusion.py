# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""
SyncLocal360 - operacje na dokumentach otwartych w Fusion.

Część dodatku SyncLocal360 (Cyryl Sochacki).

  * save_active()      - Szybki Zapis aktywnego projektu do folderu kopii,
  * load_copy()        - otwarcie kopii jako nowego dokumentu albo wstawienie jej
                         do aktywnego projektu (z galerii),
  * autozapis          - co N minut zapis projektu z niezapisanymi zmianami,
  * aktualizacja       - po zapisie w Fusion kopia aktualizuje się sama.

Pliki z chmury idą przez synclocal_backup (ten sam folder co „Kopia z chmury”,
rozpoznawany po id pliku), pliki lokalne (bez chmury) - przez _save_local().
"""

import os
import uuid
import shutil
import datetime
import threading

import adsk.core
import adsk.fusion

import synclocal_files
import synclocal_settings

# Nazwy, które Fusion nadaje nowym, nienazwanym projektom.
UNNAMED = ('Unnamed', 'Bez nazwy', 'Bez tytułu', 'Untitled')

# Identyfikator lokalnego projektu zapisany w pliku Fusion (atrybut). Projekty zapisane
# wcześniej mają go w grupie „NoCloud” - odczytujemy ją, żeby trafiały do swoich folderów.
ID_GROUP = 'SyncLocal360'
LEGACY_ID_GROUP = 'NoCloud'
ID_NAME = 'doc_id'

_keep = []   # handlery zdarzeń muszą żyć tak długo jak dodatek


def _app():
    return adsk.core.Application.get()


def active_design():
    return adsk.fusion.Design.cast(_app().activeProduct)


def display_name(doc):
    name = (doc.name or '').strip()
    return name[:-4] if name.lower().endswith('.f3d') else name


# ---------------------------------------------------------------------------
# SZYBKI ZAPIS
# ---------------------------------------------------------------------------
def save_active(reason='manual'):
    """Zapisuje aktywny projekt do folderu kopii. Zwraca (ok, opis)."""
    design = active_design()
    if design is None:
        return False, 'Brak aktywnego projektu Fusion (Design).'
    doc = design.parentDocument
    settings = synclocal_settings.load()
    try:
        import synclocal_backup
        result = synclocal_backup.sync_open_document(
            _app(), doc, reason, keep_previous=bool(settings.get('versioning_enabled')))
        if result is None:                      # dokument nie jest w chmurze
            return _save_local(design, doc, reason, settings)
        status, info = result
        return status != 'conflict', info
    except Exception as e:
        return False, str(e)


def _document_id(design):
    """Identyfikator projektu z atrybutu (nowy, gdy go brak)."""
    attrs = design.attributes
    for group in (ID_GROUP, LEGACY_ID_GROUP):
        found = attrs.itemByName(group, ID_NAME)
        if found and found.value:
            return found.value
    new_id = str(uuid.uuid4())
    attrs.add(ID_GROUP, ID_NAME, new_id)
    return new_id


def _capture_view(path):
    """Zrzut aktywnego widoku 400x400 (z przezroczystym tłem, gdy się da)."""
    viewport = _app().activeViewport

    def shoot(target):
        try:
            options = adsk.core.SaveImageFileOptions.create(target)
            options.width = options.height = 400
            options.isBackgroundTransparent = True
            if viewport.saveAsImageFileWithOptions(options):
                return
        except Exception:
            pass
        viewport.saveAsImageFile(target, 400, 400)

    synclocal_files.save_via_ascii_path(path, shoot)


def _save_local(design, doc, reason, settings):
    """Projekt spoza chmury: .f3d i miniatura do folderu wskazanego przez atrybut projektu."""
    vault = synclocal_settings.vault_dir()
    name = display_name(doc) or 'Unnamed'
    doc_id = _document_id(design)
    folder = synclocal_files.find_project_folder(vault, synclocal_files.safe_name(name), [doc_id])
    target = os.path.join(vault, folder)
    os.makedirs(target, exist_ok=True)
    meta = synclocal_files.read_config(target)
    f3d_name = synclocal_files.main_file(meta, folder, 'f3d')
    f3d_path = os.path.join(target, f3d_name)
    stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    version = int(meta.get('version') or 0) + 1

    if os.path.isfile(f3d_path):
        if synclocal_files.changed_locally(target, meta, [f3d_name]):
            # Ktoś zmienił kopię poza Fusion - nie ginie, trafia do versions/.
            _to_versions(target, f3d_path, f'{folder}_lokalna_{stamp}.f3d', move=True)
        elif settings.get('versioning_enabled'):
            _to_versions(target, f3d_path, f'{folder}_v{version - 1}.f3d', move=False)

    exporter = design.exportManager
    exporter.execute(exporter.createFusionArchiveExportOptions(f3d_path, design.rootComponent))
    if not os.path.isfile(f3d_path):
        return False, 'Eksport .f3d nie powiódł się.'
    png_name = f'{folder}.png'
    _capture_view(os.path.join(target, png_name))

    meta.update({
        'folder': folder,
        'doc_id': doc_id,
        'displayname': name,
        'file': f3d_name,
        'thumbnail': png_name if os.path.isfile(os.path.join(target, png_name)) else '',
        'last_saved': datetime.datetime.now().isoformat(timespec='seconds'),
        'version': version,
        'versioning_enabled': bool(settings.get('versioning_enabled')),
        'last_save_reason': reason,
    })
    meta['tag'] = str(meta.get('tag') or '').strip() or 'unassigned'
    synclocal_files.record_synced(target, meta, [f3d_name])
    synclocal_files.write_config(target, meta)
    return True, folder


def _to_versions(target, src, name, move):
    versions = os.path.join(target, 'versions')
    os.makedirs(versions, exist_ok=True)
    dest = os.path.join(versions, name)
    (shutil.move if move else shutil.copyfile)(src, dest)


# ---------------------------------------------------------------------------
# KOPIA -> FUSION (galeria)
# ---------------------------------------------------------------------------
def load_copy(folder, into_active):
    """Otwiera kopię .f3d jako nowy dokument albo (into_active) wstawia ją jako
    komponent do aktywnego projektu. Zwraca (ok, opis)."""
    try:
        vault = synclocal_settings.vault_dir()
        path = os.path.join(vault, folder)
        f3d = os.path.join(path, synclocal_files.main_file(synclocal_files.read_config(path), folder, 'f3d'))
        if not os.path.isfile(f3d):
            return False, 'Plik .f3d nie istnieje na dysku.'
        importer = _app().importManager
        options = importer.createFusionArchiveImportOptions(f3d)
        if not into_active:
            importer.importToNewDocument(options)
            return True, folder
        design = active_design()
        if design is None:
            return False, 'Brak aktywnego projektu.'
        root = design.rootComponent
        before = {occ.entityToken for occ in root.occurrences}
        importer.importToTarget2(options, root)
        for occ in root.occurrences:
            if occ.entityToken not in before:
                occ.component.name = folder
                break
        return True, folder
    except Exception as e:
        return False, str(e)


# ---------------------------------------------------------------------------
# AUTOZAPIS
# Wątek tylko odmierza czas i wywołuje custom event; zapis dzieje się w wątku
# głównym Fusion (API Fusion nie jest bezpieczne wątkowo).
# ---------------------------------------------------------------------------
AUTOSAVE_EVENT_ID = 'SyncLocal360_AutosaveEvent'


class _Ticker(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)
        self.stopped = threading.Event()
        self.reset = threading.Event()

    def run(self):
        while not self.stopped.is_set():
            minutes = synclocal_settings.load().get('autosave_interval_min') or 10
            self.reset.clear()
            # Czekamy pełny interwał; zmiana ustawień (reset) zaczyna odliczanie od nowa.
            woke = self.reset.wait(max(1.0, float(minutes)) * 60)
            if self.stopped.is_set():
                break
            if not woke:
                try:
                    _app().fireCustomEvent(AUTOSAVE_EVENT_ID, '')
                except Exception:
                    pass


_ticker = None


class _AutosaveHandler(adsk.core.CustomEventHandler):
    def notify(self, args):
        try:
            if not synclocal_settings.load().get('autosave_enabled'):
                return
            design = active_design()
            # Tylko niezapisane zmiany; zapisany projekt aktualizuje się sam po zapisie.
            if design is not None and design.parentDocument.isModified:
                save_active('autosave')
        except Exception:
            pass


def restart_autosave():
    """Po zmianie ustawień - odliczanie interwału od nowa."""
    if _ticker is not None:
        _ticker.reset.set()


# ---------------------------------------------------------------------------
# AKTUALIZACJA PO ZAPISIE W FUSION
# documentSaved tylko zapamiętuje dokument; eksport robi custom event chwilę
# później, gdy Fusion skończy zapis.
# ---------------------------------------------------------------------------
SYNC_EVENT_ID = 'SyncLocal360_SyncEvent'
_sync_pending = []
_sync_conflicts_shown = set()


class _DocumentSavedHandler(adsk.core.DocumentEventHandler):
    def notify(self, args):
        try:
            if not synclocal_settings.load().get('sync_on_save', True):
                return
            doc = args.document
            if doc is not None and doc not in _sync_pending:
                _sync_pending.append(doc)
                _app().fireCustomEvent(SYNC_EVENT_ID, '')
        except Exception:
            pass


class _SyncHandler(adsk.core.CustomEventHandler):
    def notify(self, args):
        import synclocal_backup
        app = _app()
        while _sync_pending:
            doc = _sync_pending.pop(0)
            try:
                if not doc.isValid:
                    continue
                result = synclocal_backup.sync_open_document(app, doc, 'fusion_save')
            except Exception as e:
                synclocal_backup._sync_log(synclocal_settings.vault_dir(), 'err',
                                           f"{getattr(doc, 'name', '?')}: {e}")
                continue
            if result and result[0] == 'conflict' and result[1] not in _sync_conflicts_shown:
                _sync_conflicts_shown.add(result[1])
                app.userInterface.messageBox(
                    'Kopia na dysku była zmieniona poza Fusion (np. na Linuksie), więc jej nie nadpisano.\n\n'
                    + result[1] + '\n\nW galerii wybierz, którą wersję zostawić.',
                    'SyncLocal360 – aktualizacja kopii')


# ---------------------------------------------------------------------------
# START / STOP
# ---------------------------------------------------------------------------
def _register(event_id, handler):
    app = _app()
    try:
        app.unregisterCustomEvent(event_id)
    except Exception:
        pass
    app.registerCustomEvent(event_id).add(handler)
    _keep.append(handler)


def start():
    global _ticker
    _register(AUTOSAVE_EVENT_ID, _AutosaveHandler())
    _register(SYNC_EVENT_ID, _SyncHandler())
    saved = _DocumentSavedHandler()
    _app().documentSaved.add(saved)
    _keep.append(saved)
    _ticker = _Ticker()
    _ticker.start()


def stop():
    global _ticker
    if _ticker is not None:
        _ticker.stopped.set()
        _ticker.reset.set()
        _ticker = None
    app = _app()
    for handler in _keep:
        if isinstance(handler, _DocumentSavedHandler):
            try:
                app.documentSaved.remove(handler)
            except Exception:
                pass
    for event_id in (AUTOSAVE_EVENT_ID, SYNC_EVENT_ID):
        try:
            app.unregisterCustomEvent(event_id)
        except Exception:
            pass
    _keep.clear()
    _sync_pending.clear()

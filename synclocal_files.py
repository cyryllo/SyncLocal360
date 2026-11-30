# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""
SyncLocal360 - pliki w folderze kopii: nazwy folderów projektów, zapis przez
ścieżkę ASCII i ochrona plików zmienionych poza Fusion.

Część dodatku SyncLocal360 (Cyryl Sochacki).

Po każdym zapisie kopii dodatek zapamiętuje w config.json rozmiar i datę
zapisanych plików (pole "synced_files"). Jeśli przy następnej aktualizacji
plik na dysku wygląda inaczej, to znaczy, że ktoś go zmienił poza Fusion
(np. na Linuksie w MitCad) - wtedy kopia NIE jest nadpisywana, a nowa wersja
z chmury trafia obok jako "<nazwa> (chmura vN).f3d" (pole "conflict").
Użytkownik wybiera w galerii, którą wersję zostawić (resolve_conflict).

Moduł nie importuje adsk - używa go też galeria uruchamiana bez Fusion.
Ten sam format obsługuje aplikacja na Linuksa (linux/src-tauri/src/lib.rs).
"""

import os
import re
import json
import uuid
import shutil
import datetime
import tempfile

SYNCED_KEY = 'synced_files'
CONFLICT_KEY = 'conflict'
KEPT_KEY = 'conflict_kept_version'   # wersja z chmury, przy której użytkownik zostawił swoją
MTIME_TOLERANCE = 2                  # s (różne systemy plików zaokrąglają czas)
LEGACY_MARGIN = 120                  # s - kopie bez odcisków: plik nowszy niż last_saved + margines


# ---------------------------------------------------------------------------
# FOLDERY PROJEKTÓW
# ---------------------------------------------------------------------------
_NOT_ALLOWED = re.compile(r'[^\w. -]')


def safe_name(text):
    """Nazwa folderu/pliku z nazwy projektu: litery, cyfry, podkreślenie, kropka,
    myślnik i spacja (reszta wypada). Takie same nazwy dawały poprzednie wersje,
    więc istniejące foldery kopii pasują."""
    return _NOT_ALLOWED.sub('', str(text or '').strip()) or 'Unnamed'


def read_config(folder_path):
    try:
        with open(os.path.join(folder_path, 'config.json'), 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def write_config(folder_path, meta):
    _write_json(os.path.join(folder_path, 'config.json'), meta)


def folder_index(vault):
    """{identyfikator: folder} dla wszystkich projektów w folderze kopii
    (doc_id i cloud_id z config.json; cloud_id ma pierwszeństwo)."""
    index = {}
    try:
        entries = os.listdir(vault)
    except OSError:
        return index
    for entry in entries:
        meta = read_config(os.path.join(vault, entry))
        for key in ('doc_id', 'cloud_id'):
            if meta.get(key):
                index[meta[key]] = entry
    return index


def free_folder_name(vault, base):
    """Pierwsza wolna nazwa: base, base_1, base_2… Pusty folder (np. po przerwanym
    zapisie) też jest wolny."""
    n = 0
    while True:
        name = base if n == 0 else f'{base}_{n}'
        path = os.path.join(vault, name)
        try:
            if not os.path.exists(path) or (os.path.isdir(path) and not os.listdir(path)):
                return name
        except OSError:
            pass
        n += 1


def find_project_folder(vault, base, ids, index=None):
    """Folder projektu o jednym z identyfikatorów ids (doc_id / cloud_id);
    gdy go nie ma - nowa, wolna nazwa z base."""
    if index is None:
        index = folder_index(vault)
    for ident in ids:
        folder = index.get(ident) if ident else None
        if folder and os.path.isdir(os.path.join(vault, folder)):
            return folder
    return free_folder_name(vault, base)


# ---------------------------------------------------------------------------
# ZAPIS PRZEZ ŚCIEŻKĘ ASCII
# ---------------------------------------------------------------------------
def _ascii_temp_root():
    """Katalog tymczasowy, którego ścieżka ma tylko znaki ASCII (albo None)."""
    for base in (tempfile.gettempdir(), os.environ.get('PUBLIC', ''), 'C:\\Users\\Public'):
        if base and base.isascii() and os.path.isdir(base):
            return base
    return None


def save_via_ascii_path(final_path, save_func):
    """Zapisuje plik funkcją API Fusion, omijając problem polskich znaków w ścieżce.

    Część funkcji Fusion (np. DataObject.saveToFile dla miniatur z chmury) po cichu
    nic nie zapisuje, gdy ścieżka zawiera znaki spoza ASCII (ł, ę, ó, Å, cyrylica…).
    Wtedy zapisujemy pod tymczasową nazwą ASCII i przenosimy plik na miejsce.
    save_func(path) ma zapisać plik pod podaną ścieżką. Zwraca True, jeśli plik powstał."""
    if final_path.isascii():
        try:
            save_func(final_path)
        except Exception:
            pass
        return os.path.isfile(final_path)

    root = _ascii_temp_root()
    if root:
        tmp = os.path.join(root, f'synclocal360_{uuid.uuid4().hex}{os.path.splitext(final_path)[1]}')
        try:
            save_func(tmp)
            if os.path.isfile(tmp) and os.path.getsize(tmp) > 0:
                shutil.move(tmp, final_path)
                return True
        except Exception:
            pass
        finally:
            try:
                if os.path.exists(tmp):
                    os.remove(tmp)
            except OSError:
                pass
    try:
        save_func(final_path)          # ostatnia próba wprost
    except Exception:
        pass
    return os.path.isfile(final_path)


# ---------------------------------------------------------------------------
# OCHRONA PLIKÓW ZMIENIONYCH POZA FUSION
# ---------------------------------------------------------------------------
def fingerprint(path):
    st = os.stat(path)
    return [int(st.st_size), int(st.st_mtime)]


def record_synced(target_dir, meta, names):
    """Zapamiętuje odciski plików, które właśnie zapisał dodatek."""
    synced = meta.get(SYNCED_KEY)
    if not isinstance(synced, dict):
        synced = {}
    for name in names:
        path = os.path.join(target_dir, name)
        if os.path.isfile(path):
            synced[name] = fingerprint(path)
    meta[SYNCED_KEY] = synced


def _parse_time(value):
    try:
        return datetime.datetime.fromisoformat(str(value)).timestamp()
    except Exception:
        return None


def changed_locally(target_dir, meta, names):
    """Lista plików (z names), które zmieniono poza dodatkiem od jego ostatniego zapisu."""
    synced = meta.get(SYNCED_KEY)
    legacy_time = _parse_time(meta.get('last_saved'))
    out = []
    for name in names:
        path = os.path.join(target_dir, name)
        if not os.path.isfile(path):
            continue
        size, mtime = fingerprint(path)
        old = synced.get(name) if isinstance(synced, dict) else None
        if isinstance(old, list) and len(old) == 2:
            if old[0] != size or abs(int(old[1]) - mtime) > MTIME_TOLERANCE:
                out.append(name)
        elif isinstance(synced, dict) and synced:
            # Ten plik nie był zapisany przez dodatek (np. ktoś go dołożył) - nie nadpisujemy.
            out.append(name)
        elif legacy_time is not None and mtime > legacy_time + LEGACY_MARGIN:
            # Starsza kopia bez odcisków: plik zmieniony wyraźnie po ostatnim zapisie.
            out.append(name)
    return out


def conflict_name(folder, version, ext):
    return f'{folder} (chmura v{version}).{ext}'


def main_file(meta, folder, ext):
    """Nazwa głównego pliku danego typu w folderze projektu."""
    key = 'file' if ext == 'f3d' else 'step_file'
    name = os.path.basename(str(meta.get(key) or ''))
    return name or f'{folder}.{ext}'


def _versions_path(project_dir, base):
    versions = os.path.join(project_dir, 'versions')
    os.makedirs(versions, exist_ok=True)
    stem, ext = os.path.splitext(base)
    path = os.path.join(versions, base)
    n = 1
    while os.path.exists(path):
        path = os.path.join(versions, f'{stem}_{n}{ext}')
        n += 1
    return path


def _write_json(path, data):
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    os.replace(tmp, path)


def resolve_conflict(project_dir, use):
    """Rozwiązuje konflikt w folderze projektu i zwraca nowy config.json.

    use == 'cloud': wersja z chmury staje się główną, zmieniony lokalnie plik
                    trafia do versions/<folder>_lokalna_<data>.<ext>,
    use == 'local': zostaje plik zmieniony lokalnie, wersja z chmury trafia do
                    versions/<folder>_chmura_v<N>.<ext>; kolejne aktualizacje z chmury
                    nadal go nie nadpiszą (nowa wersja z chmury znów pojawi się obok).
    Nic nie jest kasowane."""
    if use not in ('cloud', 'local'):
        raise ValueError('Nieznany wybór (cloud albo local).')
    config_path = os.path.join(project_dir, 'config.json')
    with open(config_path, 'r', encoding='utf-8') as f:
        meta = json.load(f)
    conflict = meta.get(CONFLICT_KEY)
    if not isinstance(conflict, dict):
        raise ValueError('Ten projekt nie ma konfliktu wersji.')
    folder = os.path.basename(project_dir.rstrip('/\\'))
    version = int(conflict.get('cloud_version') or 0)
    stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M')
    written = []
    for name in conflict.get('files') or []:
        name = os.path.basename(str(name))
        src = os.path.join(project_dir, name)
        if not name or not os.path.isfile(src):
            continue
        ext = name.rsplit('.', 1)[-1].lower()
        main = main_file(meta, folder, ext)
        main_path = os.path.join(project_dir, main)
        if use == 'cloud':
            if os.path.isfile(main_path):
                shutil.move(main_path, _versions_path(project_dir, f'{folder}_lokalna_{stamp}.{ext}'))
            os.replace(src, main_path)
            written.append(main)
            if ext == 'step':
                meta['step_file'] = main
        else:
            shutil.move(src, _versions_path(project_dir, f'{folder}_chmura_v{version}.{ext}'))
    if use == 'cloud':
        record_synced(project_dir, meta, written)
        meta['cloud_version'] = version
        meta['version'] = max(int(meta.get('version') or 0), version)
        meta.pop(KEPT_KEY, None)
    else:
        meta[KEPT_KEY] = version
    meta.pop(CONFLICT_KEY, None)
    _write_json(config_path, meta)
    return meta

# SyncLocal360 – autor i historia projektu

## Licencja

SyncLocal360 jest udostępniony na licencji GNU General Public License w wersji 3 lub
(według uznania) dowolnej nowszej – GPL-3.0-or-later. Pełny tekst: plik `LICENSE`.

## Autor

**Cyryl Sochacki** – dodatek do Autodesk Fusion (kopia z chmury, przywracanie do chmury,
Szybki Zapis, aktualizacja kopii po zapisie, ochrona zmian poza Fusion), galeria
i aplikacja na Linuksa.

## Historia

SyncLocal360 powstał 11.11.2026 jako fork dodatku **NoCloud2** Kamila Sokalskiego
(https://modelowanie3d.org), udostępnionego na licencji otwartej z wymogiem uznania autorstwa.
Z NoCloud2 pochodziły: zapis aktywnego projektu do folderu (Szybki Zapis), ustawienia,
autozapis, dodawanie przycisków do panelu oraz ikony Szybkiego Zapisu i Ustawień.

W wersji **1.1.0** (30.11.2026) te części zostały napisane od nowa (`synclocal_settings.py`,
`synclocal_fusion.py`, `synclocal_ui.py`, `synclocal_files.py`), a ikony narysowane od nowa
(`tools/make_icons.py`). Kopia z chmury, przywracanie, galeria i aplikacja na Linuksa były
od początku napisane w ramach SyncLocal360.

Zgodny z NoCloud2 pozostaje format danych, żeby istniejące kopie dalej działały:
układ folderu kopii (`<Nazwa>/<Nazwa>.f3d`, `.png`, `config.json`, `versions/`), nazwy pól
`config.json` (`folder`, `doc_id`, `displayname`, `file`, `thumbnail`, `version`, `tag` …)
oraz odczyt identyfikatora projektu z atrybutu `NoCloud`/`doc_id` w plikach Fusion.

Wydania 1.0.0–1.0.6 zawierają kod NoCloud2; obowiązuje w nich uznanie autorstwa
Kamila Sokalskiego opisane w ich pliku NOTICE.md.

## Znaki towarowe

SyncLocal360 nie jest związany z Autodesk, Inc. „Autodesk Fusion” i „Fusion 360”
są znakami towarowymi Autodesk, Inc.

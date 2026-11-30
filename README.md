# SyncLocal360

**Zabierz swoje projekty z Fusion 360 na dysk – i na Linuksa.**

SyncLocal360 pomaga wyjść z chmury Autodesk Fusion bez utraty dorobku. Pobiera całą bazę
projektów na Twój dysk (`.f3d` + `.step` + miniatury), pozwala ją uporządkować w galerii
i otwierać modele w programach dostępnych na Linuksie – MitCad, FreeCAD, SolidCraft i innych.

> **Pliki Fusion `.f3d` na Linuksie.** Otwarty CAD [MitCad](https://mitcad.org/) potrafi
> zaimportować `.f3d` razem z historią projektu (szkice, operacje, parametry). Na co dzień galeria
> otwiera dwuklikiem pracę zapisaną w programie na Linuksie (np. `.mitcad`, `.FCStd`) albo `.step`.

![Galeria SyncLocal360 na Linuksie](docs/img/galeria.png)

Projekt składa się z dwóch części:

| Część | Gdzie działa | Do czego |
|---|---|---|
| **Dodatek do Fusion** | Windows / macOS (tam, gdzie jest Fusion) | pobiera projekty z chmury na dysk, eksportuje STEP, przywraca kopie do chmury |
| **Galeria SyncLocal360** | Linux (AppImage), a także przeglądarka z poziomu Fusion | przegląda kopie, porządkuje je w kategorie, otwiera pliki w wybranych programach |

> SyncLocal360 to niezależny projekt społecznościowy. Nie jest związany z Autodesk ani przez
> Autodesk wspierany. „Autodesk Fusion” i „Fusion 360” są znakami towarowymi Autodesk, Inc.

---

## Spis treści

- [Dla kogo](#dla-kogo)
- [Przejście z Fusion na Linuksa krok po kroku](#przejście-z-fusion-na-linuksa-krok-po-kroku)
- [Gdzie trzymać kopie – Windows i Linux razem](#gdzie-trzymać-kopie--windows-i-linux-razem)
- [Dodatek do Fusion](#dodatek-do-fusion)
- [Galeria na Linuksie](#galeria-na-linuksie)
- [Układ folderu kopii](#układ-folderu-kopii)
- [Ograniczenia – przeczytaj przed migracją](#ograniczenia--przeczytaj-przed-migracją)
- [Częste pytania](#częste-pytania)
- [Budowanie ze źródeł](#budowanie-ze-źródeł)
- [Autorzy i licencja](#autorzy-i-licencja)

## Dla kogo

- Masz kilkaset projektów w chmurze Fusion i chcesz mieć je **u siebie**, w zwykłych plikach.
- Przechodzisz na **Linuksa** i potrzebujesz modeli w formacie, który otworzą tamtejsze programy CAD.
- Zmieniasz konto lub licencję Fusion i chcesz **przenieść projekty** na nowe konto.
- Chcesz po prostu mieć **kopię zapasową** niezależną od chmury.

## Przejście z Fusion na Linuksa krok po kroku

1. **Na komputerze z Fusion** (Windows / macOS) zainstaluj dodatek SyncLocal360
   ([instrukcja niżej](#instalacja)).
2. W **Ustawieniach** dodatku wskaż folder na kopie. Najlepiej taki, który widać z obu
   systemów: **udostępniony katalog na NAS-ie** albo folder **Nextcloud** – zob.
   [Gdzie trzymać kopie](#gdzie-trzymać-kopie--windows-i-linux-razem).
3. Kliknij **Kopia z chmury**, zaznacz projekty i włącz **„Dodatkowo eksportuj do STEP”**.
   Plik `.f3d` otworzysz na Linuksie w [MitCad](https://mitcad.org/) z historią projektu.
   `.step` przyda się do FreeCAD, SolidCraft i innych programów. Warto mieć oba.
4. Poczekaj. Kopia idzie plik po pliku, a postęp widać w okienku.
   Duże bazy (setki plików, kilka GB) trwają godzinami – można przerwać i wznowić.

   ![Postęp kopii](docs/img/kopia-postep.png)

5. **Na Linuksie** uruchom Galerię (AppImage), wskaż ten sam folder i gotowe:
   wyszukiwanie, kategorie, etykiety, notatki i otwieranie plików w wybranym programie:
   `.f3d` w MitCad, `.step` w FreeCAD, SolidCraft lub innym.

   ![Model ze STEP otwarty z galerii w SolidCraft](docs/img/galeria-solidcraft.png)

## Gdzie trzymać kopie – Windows i Linux razem

Najwygodniej trzymać folder kopii w miejscu, do którego mają dostęp **oba systemy**: Windows
(lub macOS) z Fusion zapisuje tam kopie, a Linux od razu je widzi w galerii. Kategorie, etykiety
i notatki też są w tym folderze, więc porządek zrobiony na jednym systemie widać na drugim.

| Sposób | Jak | Zalety | Na co uważać |
|---|---|---|---|
| **Udostępniony katalog na NAS-ie** (SMB) | Windows: mapuj dysk sieciowy (np. `Z:\SyncLocal360`). Linux: zamontuj ten sam udział (Dolphin/Nautilus → „Sieć”, albo wpis w `/etc/fstab` z `cifs`) | jedna kopia plików, bez czekania na synchronizację, oszczędza miejsce na laptopach | kopia z chmury zapisuje przez sieć (wolniej niż na dysk lokalny); NAS musi być dostępny przy pracy |
| **Nextcloud** (lub inna chmura z klientem na oba systemy) | ten sam folder synchronizowany na Windowsie i Linuksie, np. `Nextcloud/SyncLocal360` | pliki są lokalnie na obu komputerach – działa też bez sieci | przed otwarciem na Linuksie poczekaj, aż klient skończy synchronizację; przy dużej bazie (kilka–kilkanaście GB) pierwsza synchronizacja trwa długo |
| **Syncthing** | folder współdzielony między komputerami bez serwera | bez chmury i bez NAS-a | oba komputery muszą być włączone jednocześnie, żeby się zsynchronizować |
| Dysk USB | skopiuj folder po skończonej kopii | najprostsze przy jednorazowej migracji | brak bieżącej synchronizacji – kolejne kopie trzeba przenosić ręcznie |

Wskazówki:

- **Nextcloud:** jeśli po kopii w galerii na Linuksie brakuje jakiejś miniatury lub pliku,
  sprawdź w kliencie Nextcloud na Windowsie, czy wszystko zostało wysłane (lista
  „Nie zsynchronizowano” / aktywność). Zdarza się, że klient pominie plik, który Fusion
  akurat trzymał otwarty – pomaga „Synchronizuj teraz” albo odświeżenie pliku.
- **Nie edytuj kategorii jednocześnie na obu systemach** w tym samym projekcie – przy
  synchronizacji (Nextcloud, Syncthing) może powstać plik konfliktu `config.json`.
  Na NAS-ie tego problemu nie ma.
- Ścieżki mogą się różnić (np. `E:\Nextcloud\SyncLocal360` na Windowsie i
  `~/Nextcloud/SyncLocal360` na Linuksie) – to nie przeszkadza, każdy system wskazuje folder
  u siebie.

## Dodatek do Fusion

![Panel SyncLocal360 w Fusion](docs/ikony.png)

| Przycisk | Co robi |
|---|---|
| **Szybki Zapis** | zapisuje aktywny projekt na dysk (`.f3d` + miniatura); plik z chmury trafia do tego samego folderu co „Kopia z chmury” |
| **Kopia z chmury** | zapisuje zaznaczone projekty lub pojedyncze pliki z chmury (najnowsza wersja, `.f3d`, opcjonalnie `.step`) |
| **Przywróć do chmury** | wgrywa pliki `.f3d` z dysku do chmury, odtwarzając projekty i foldery (np. na nowe konto) |
| **Galeria** | otwiera galerię kopii w przeglądarce (kategorie, etykiety, „Otwórz w Fusion”, „Wstaw do projektu”) |
| **Ustawienia** | folder kopii, aktualizacja po zapisie w Fusion, STEP, autozapis, wersjonowanie |

### Automatyczna aktualizacja kopii

Po każdym zapisie projektu w Fusion (Ctrl+S) dodatek sam aktualizuje jego kopię w folderze
kopii: `.f3d`, miniaturę i – jeśli włączone – `.step`. Kopia trafia do tego samego folderu
co z „Kopii z chmury”, więc nie powstają duplikaty. Można to wyłączyć w Ustawieniach.
Folder kopii ustawia się w Ustawieniach albo w oknie „Kopia z chmury” (ostatnio użyty
folder kopii jest zapamiętywany). Krótki log: `sync_log.txt` w folderze kopii.

**Autozapis** (opcjonalny, co N minut) zapisuje już tylko projekty z niezapisanymi zmianami.
Z włączonym wersjonowaniem poprzedni `.f3d` trafia do `versions/`.

**Pliki zmienione poza Fusion nie są nadpisywane.** Jeśli `.f3d` albo `.step` w kopii
zmieniono np. na Linuksie, ani aktualizacja po zapisie, ani „Kopia z chmury” go nie nadpisze –
nowa wersja z chmury trafia obok jako `Nazwa (chmura v12).f3d`, a projekt dostaje w galerii
oznaczenie **⚠ zmiany lokalne**. W panelu projektu wybierasz **Użyj wersji z chmury** albo
**Zostaw moją**; odrzucona wersja trafia do `versions/`, nic nie jest kasowane.
Dodatek rozpoznaje zmiany po rozmiarze i dacie pliku zapamiętanych przy zapisie.

<p>
  <img src="docs/img/fusion-kopia.png" width="300" alt="Okno Kopia z chmury">
  <img src="docs/img/fusion-przywracanie.png" width="250" alt="Okno Przywróć do chmury">
</p>

Galeria uruchomiona z Fusion (Windows, ciemny motyw):

![Galeria w Fusion](docs/img/galeria-fusion.png)

### Instalacja

1. Pobierz `SyncLocal360_<wersja>.zip` z zakładki [Releases](../../releases) i rozpakuj.
   W środku jest folder `SyncLocal360` – jego nazwa musi tak zostać.
2. W Fusion: **Shift+S → Dodatki → „+”** → wskaż folder `SyncLocal360` → **Uruchom**
   (opcjonalnie „Uruchamiaj przy starcie”).
3. Na karcie **Bryła** pojawi się panel **SyncLocal360**.

Aktualizacja: rozpakuj nową wersję na starą i w Fusion zrób **Stop → Uruchom**.
Twoje ustawienia zostają.

### Kopia z chmury – szczegóły

- Zapisuje **najnowszą wersję** każdego pliku. Pliki otwierają się w tle, a te, które
  miałeś już otwarte, nie są zamykane.
- **„Pomiń pliki już zapisane”** – pobiera tylko nowe i zmienione pliki. Dzięki temu po
  przerwaniu (albo awarii Fusion) wystarczy uruchomić kopię jeszcze raz. Brakujący `.step`
  lub brakująca miniatura są dociągane bez ponownego zapisu `.f3d`.
- Pod każdym projektem można rozwinąć **„Pliki: …”** i wybrać pojedyncze pliki.
- Log `backup_log_<data>.txt` w folderze docelowym jest dopisywany na bieżąco.
- Miniatura pochodzi z chmury Fusion. Nazwy z polskimi znakami są obsługiwane.
- „Standard Components” to biblioteka części Autodesku, nie Twój projekt – jest na końcu
  listy i „Zaznacz wszystkie” go pomija.

### Przywróć do chmury

Wskaż katalog z kopią, wybierz tryb (**projekty jak w kopii** albo **wszystko do jednego
projektu**), zaznacz pliki i kliknij **Wyślij do chmury**. Brakujące projekty i foldery
zostaną założone, a pliki o tej samej nazwie – pominięte.

> **Funkcja eksperymentalna.** Przywracanie nie zostało jeszcze sprawdzone na dużej bazie.
> Przetestuj je najpierw na jednym małym projekcie.

## Galeria na Linuksie

Samodzielna aplikacja – nie potrzebuje Fusion ani przeglądarki.

### Instalacja z repozytorium (Debian, Ubuntu i pochodne)

    curl -fsSLo /tmp/cyryllo-archive-keyring.deb https://deb.cyryllo.pl/cyryllo-archive-keyring.deb
    sudo apt install /tmp/cyryllo-archive-keyring.deb
    sudo apt update && sudo apt install synclocal360-galeria

Kolejne wersje przychodzą ze zwykłą aktualizacją systemu. Pozostałe programy: https://deb.cyryllo.pl

Można też pobrać sam plik `synclocal360-galeria_<wersja>_amd64.deb` z [Releases](../../releases)
i zainstalować go poleceniem `sudo apt install ./synclocal360-galeria_*.deb`
(Debian 12, Ubuntu 22.04 i nowsze).

### AppImage (dowolna dystrybucja)

1. Pobierz `SyncLocal360-Galeria-<wersja>-x86_64.AppImage` z [Releases](../../releases).
2. `chmod +x SyncLocal360*.AppImage` i uruchom (albo „Właściwości → Uprawnienia → Wykonywanie”).
   Po pierwszym uruchomieniu galeria jest w **menu programów** (Grafika, „SyncLocal360 Galeria”).
   Po pobraniu nowszej wersji wystarczy ją raz uruchomić, a wpis w menu wskaże nowy plik.
3. Kliknij **Folder…** i wskaż folder z kopiami.

Co potrafi:

- **Szukanie** po nazwie, folderze w chmurze, etykietach i notatkach (klawisz `/`).
- **Kategorie** z kolorami i **podkategoriami** (dowolnie głęboko, np. Meble › Krzesła),
  **etykiety**, **notatki**, **ulubione**. Podkategorię dodasz przyciskiem **+** przy kategorii
  po lewej (widać go po najechaniu myszą i przy wybranej kategorii) albo przyciskiem
  **+ Podkategoria w …** w panelu projektu. W oknie edycji możesz przenieść kategorię pod inną. Kliknięcie
  kategorii pokazuje też projekty z jej podkategorii.
- **Porządkowanie wielu projektów naraz**: Ctrl/Shift+klik, potem skrót kategorii
  przypisuje kategorię, **0** ją usuwa – albo przeciągnij projekty na kategorię.
  Skrót widać przy kategorii po lewej. Domyślnie kategorie dostają po kolei cyfry 1–9,
  a w edycji kategorii (✎) możesz wybrać inną cyfrę, literę (oprócz F i R) albo brak skrótu.
- **Drzewo projektów i folderów z chmury Fusion** po lewej (Prywatne › Fablab › Drukarki 3D…):
  kliknięcie pokazuje projekty z folderu razem z podfolderami.

  ![Zaznaczanie wielu projektów](docs/img/zaznaczanie.png)

- **Otwieranie plików w wybranych programach.** W ustawieniach (zębatka) dodajesz programy
  i decydujesz, który uruchamia się po **dwukliku** na miniaturze.
- **Pliki programów z Linuksa.** Zapisz pracę z programu w folderze projektu we własnym formacie
  programu (np. `Obudowa.mitcad`, `Obudowa.FCStd`) – galeria pokaże go w „Plikach” obok `.step`
  i `.f3d`. Dwuklik otwiera najpierw taki plik (w programie, do którego należy rozszerzenie),
  a gdy go nie ma – `.step`. `.f3d` to format Fusion: inne programy go tylko importują,
  więc dostają go dopiero, gdy nie ma `.step` (przycisk „MitCad (import)”).

  ![Ustawienia programów](docs/img/ustawienia.png)

  Przykładowe polecenia (`%f` = ścieżka pliku):

  | Program | Polecenie |
  |---|---|
  | MitCad (AppImage, importuje też `.f3d`) | `~/Pulpit/Mitcad-0.70.0-x86_64.AppImage %f` |
  | FreeCAD (Flatpak) | `flatpak run org.freecad.FreeCAD %f` |
  | FreeCAD (pakiet) | `freecad %f` |
  | Dowolny AppImage | `~/Aplikacje/Program.AppImage %f` |

  MitCad i FreeCAD galeria znajduje i dopisuje sama, razem z ich własnymi formatami
  (`mitcad`, `fcstd`). Rozszerzenia spoza formatów wymiany (STEP, IGES, STL, 3MF, `.f3d`…)
  galeria traktuje jako własny format programu. Gdy AppImage zaktualizujesz do nowszej wersji,
  galeria sama znajdzie nowy plik w tym samym folderze.

  FreeCAD otwierany z wiersza poleceń nie dopasowuje widoku do modelu (modele z Fusion bywają
  niewidoczne albo mocno przybliżone). Galeria sama to naprawia: przekazuje mu małe makro,
  które otwiera plik i ustawia widok izometryczny z „dopasuj wszystko”.

Kategorie i etykiety zapisują się w plikach kopii (`config.json`), więc galeria na Linuksie
i galeria w Fusion widzą to samo – także przez synchronizację folderu.

Galerię można też uruchomić bez budowania aplikacji (wymaga tylko Pythona 3):

```
python3 synclocal_gallery.py ~/Nextcloud/SyncLocal360
```

## Układ folderu kopii

Zwykłe pliki i foldery – nic nie jest zamknięte w bazie danych:

```
<folder kopii>/
  synclocal_gallery.json        lista kategorii (nazwy i kolory; podkategoria to np. „Meble/Krzesła”)
  backup_log_<data>.txt         logi kopii
  <Nazwa projektu>/
    <Nazwa>.f3d                 archiwum Fusion (pełny projekt z historią)
    <Nazwa>.step                geometria do innych programów CAD
    <Nazwa>.png                 miniatura
    config.json                 opis: projekt i folder w chmurze, wersja, data, kategoria, etykiety, notatka
```

Gdy w chmurze są dwa różne pliki o tej samej nazwie, dostają foldery `<Nazwa>` i `<Nazwa>_1`.

## Ograniczenia – przeczytaj przed migracją

- **`.f3d` otwierają Fusion i MitCad.** [MitCad](https://mitcad.org/) wczytuje projekt z historią
  (szkice, operacje, parametry). Nie każda operacja z Fusion musi mieć w nim odpowiednik, więc
  ważne projekty sprawdź po otwarciu i zachowaj też `.step`.
- **STEP to sama geometria** – bez historii operacji, parametrów, szkiców i ograniczeń z Fusion.
  W FreeCAD i innych programach model jest „bryłą”, którą można dalej obrabiać, ale nie
  edytować tak jak w Fusion. Zachowaj `.f3d` na wypadek powrotu do Fusion.
- **Do pobrania potrzebny jest Fusion** (Windows lub macOS, dowolna licencja z dostępem do
  chmury). Dodatek działa w ramach Fusion i jego API – na Linuksie samego Fusion nie ma.
- Kopia i przywracanie działają na **aktywnym hubie** (zespole) w Fusion. Przy kilku hubach
  przełącz hub i powtórz kopię.
- Zapisywana jest tylko **najnowsza wersja** każdego pliku, bez historii wersji z chmury.
- Rysunki techniczne (`.f2d`), symulacje i pliki elektroniki nie są obsługiwane – tylko projekty 3D.
- Galeria na Linuksie była testowana na Debianie z KDE; AppImage powinien działać na
  współczesnych dystrybucjach x86-64.

## Częste pytania

**Ile to trwa?** Każdy plik jest otwierany i eksportowany przez Fusion, więc zależy od
rozmiaru modeli. Przykładowo ok. 700 plików (ok. 11 GB razem ze STEP) zajęło kilka godzin.

**Fusion się zawiesił w trakcie kopii.** Uruchom go ponownie i puść kopię jeszcze raz
z zaznaczonym „Pomiń pliki już zapisane”. Każdy plik jest zapisywany od razu, więc nic
nie przepadnie.

**Niektóre projekty nie mają miniatury.** Kopia z „Pomiń” dociągnie brakujące miniatury.
Jeśli folder synchronizujesz (np. Nextcloud), sprawdź też, czy klient wysłał pliki `.png`.

**Czym otworzę pliki `.f3d` na Linuksie?** Programem [MitCad](https://mitcad.org/) (otwarty,
licencja MIT, AppImage). Otwiera `.f3d` z historią projektu. Galeria SyncLocal360 sama go wykrywa,
jeśli plik `Mitcad-*.AppImage` leży np. na Pulpicie albo w `~/Aplikacje`, i dodaje przycisk „MitCad”
przy pliku `.f3d`.

**Czy mogę wrócić do Fusion?** Tak – `.f3d` zawiera cały projekt. „Przywróć do chmury”
wgra kopie z powrotem, także na inne konto.

## Budowanie ze źródeł

Paczka dodatku dla Fusion (powstaje `dist/SyncLocal360_<wersja>.zip`):

```
python3 tools/build_fusion_zip.py
```

Aplikacja na Linuksa (Tauri 2 + Rust) – szczegóły w [linux/README.md](linux/README.md):

```
sudo apt install libwebkit2gtk-4.1-dev libgtk-3-dev librsvg2-dev \
  libayatana-appindicator3-dev patchelf build-essential file
cd linux && npm install && npm run build
```

Galeria w Fusion i aplikacja na Linuksa używają tej samej strony:
[`resources/gallery/index.html`](resources/gallery/index.html).

## Autorzy i licencja

Autor: **Cyryl Sochacki**. Licencja: **GNU GPL w wersji 3 lub nowszej** (GPL-3.0-or-later) –
pełny tekst w pliku [LICENSE](LICENSE). Możesz używać, zmieniać i rozpowszechniać SyncLocal360,
także zmienione wersje, pod warunkiem udostępnienia ich na tej samej licencji wraz z kodem źródłowym.

SyncLocal360 zaczynał (11.11.2026) jako fork dodatku **NoCloud2** Kamila Sokalskiego
([modelowanie3d.org](https://modelowanie3d.org)). Od wersji **1.1.0** części pochodzące z NoCloud2
(Szybki Zapis, ustawienia, autozapis, przyciski i ich ikony) są napisane i narysowane od nowa.
Z dawnym dodatkiem zgodny pozostaje tylko format danych – układ folderu kopii i pola `config.json` –
żeby istniejące kopie dalej działały. Wydania do 1.0.6 zawierają kod NoCloud2 i obowiązuje w nich
uznanie autorstwa opisane w ich pliku NOTICE. Szczegóły: [NOTICE.md](NOTICE.md).

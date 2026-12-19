# Open Local 2.0 - szybki start

**Aktualizacja 2.0.0-rc.6:** poprawiono otwieranie i pobieranie większych plików
zdalnych. Limit odpowiedzi hc (8 MiB) ucinał dane i powodował błąd JSON
„Unterminated string”. Transfer jest teraz dzielony na części i sprawdzany
sumą SHA-256. Limit pliku/pakietu pozostaje 25 MB. Katalog bieżącej sesji ma
oznaczenie „KATALOG” i pozwala skopiować ścieżkę; do otwarcia wybierz plik.

Plugin nie aktualizuje się automatycznie. Jeśli masz wcześniejszą wersję,
pobierz [nową paczkę ZIP](https://github.com/netruner/herdr-open-local/releases/download/v2.0.0-rc.6/Open-Local-2.0.0-rc.6.zip)
i rozpakuj ją do nowego folderu. Przy uruchomionym Herdr zamknij panel Open Local
i wykonaj z katalogu `herdr-open-local`:

    python3 install.py
    python3 install.py --apply

Na Windows użyj `py -3`. Pierwsze polecenie pokazuje plan, drugie tworzy kopię
zapasową i aktualizuje pliki pluginu. Zapisane pliki, filtry, wybrany język,
historia, menu i skróty pozostają w profilu Herdr. Następnie otwórz panel
ponownie. Na zdalnym komputerze niczego nie trzeba instalować.

W Herdr naciśnij ⌘⇧O na Macu lub Ctrl+Shift+O na Windows i Linuksie, jeśli skrót został zainstalowany. Możesz też wybrać Open Local z palety poleceń lub z menu Shift + prawy przycisk, jeśli włączono rozszerzenie menu.

Kliknij **⚙ Ustawienia** u góry i wybierz ulubione kategorie, np. HTML i Obrazy. Tutaj też znajdziesz odświeżanie, import, wklejanie, zmianę języka i czyszczenie listy ostatnich plików. Esc zwija ustawienia. Kolejne Esc zamyka panel. W podglądzie możesz też dodać pojedyncze rozszerzenie, np. .png. **Ulubione filtry** pokazują z bieżącej rozmowy wszystkie pozycje pasujące do co najmniej jednego wyboru. W ustawieniach ponownie kliknij kategorię, aby ją odznaczyć. Rozszerzenie usuniesz przyciskiem ×. Zaznacz **Otwieraj z ulubionymi filtrami**, żeby używać zestawu przy starcie. Bez wybranych filtrów panel otwiera „Wszystko”. Jeśli zestaw nie ma dopasowań, wybierz „Wszystko”, aby zobaczyć pozostałe pliki.

**Zapisz w panelu** dodaje konkretny plik lub link do **Zapisanych plików**. Ta lista obejmuje wszystkie komputery i jest niezależna od filtrów.

**Pobierz wszystko** zapisuje pliki z bieżącej listy po uwzględnieniu filtrów i wyszukiwania. Poczekaj na podsumowanie i wybierz **Pokaż folder**. Każda seria trafia do osobnego folderu w Pobranych. Pliki o identycznych nazwach dostają numery. Panel pomija adresy WWW, katalogi i dowiązania symboliczne. HTML zapisuje bez dodatkowych zasobów. Limit dla pliku zdalnego wynosi 25 MB.

Nagłówek pokazuje komputer bieżącej rozmowy i rozpoznany format rozmowy. „Terminal” oznacza, że mod widzi tylko tekst z ekranu. „Copy only” pozwala wyszukiwać i kopiować rozpoznane ścieżki bez działającego pomocnika Python.

- Najedź na wiersz lub wybierz go strzałkami. Enter otwiera plik. Spacja uruchamia podgląd lub pokazuje plik w menedżerze plików.
- Użyj przycisku „Wklej” do przeszukiwania listy. „Kopiuj” pobiera oryginalną ścieżkę. „Kopia + ścieżka” pobiera plik z drugiego komputera i kopiuje ścieżkę lokalnej kopii.
- „Import” odczytuje zapis rozmowy. Na komputerze lokalnym wybierz plik JSON lub JSONL. W zdalnej karcie wpisz pełną ścieżkę zdalną w polu wyszukiwania i kliknij „Import”. Odświeżenie przywraca automatyczne wykrywanie.
- W OpenCode użyj eksportu sesji JSON. W Claude Code, Codex i Antigravity użyj zapisu JSONL. Gemini CLI może zapisywać JSON lub JSONL. Ukryte odnośniki wymagają odczytu rozmowy.
- Podgląd nie uruchamia skryptów strony. Kliknięcie „Otwórz” uruchamia normalną przeglądarkę. Pobranie HTML może objąć inne zasoby statyczne w podkatalogach. Pliki w pamięci podręcznej nie są trwałym archiwum.

Na nowym komputerze najpierw uruchom Herdr i utwórz własną kopię układu. Z katalogu paczki uruchom poniższe polecenia. Na Windows użyj py -3 zamiast python3. Pierwsze polecenie sprawdza plan zmian. Drugie je stosuje.

    python3 install.py --menu --shortcut
    python3 install.py --menu --shortcut --apply

W razie zajętego skrótu lub własnego menu pomiń odpowiednią opcję. [Tabela zgodności](COMPATIBILITY.md) rozróżnia testy na urządzeniach od sprawdzenia samych formatów. [README](README.md) opisuje zależności, dane i przywracanie poprzedniej wersji.

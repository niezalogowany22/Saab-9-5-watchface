# SAAB 9-5 Watchface for Wear OS

[Polski](#polski) | [English](#english) | [Changelog](CHANGELOG.md)

## Polski

Tarcza na Wear OS wzorowana na zegarach w Saabie 9-5. Obrotomierz liczy kroki, turbo pokazuje tętno, a wskaźnik paliwa to bateria.

<img src="docs/img/1-tarcza.png" width="49%"> <img src="docs/img/2-opis.png" width="49%">

Tarcza jest darmowa. Jeśli Ci się podoba, możesz postawić mi kawę.

<a href="https://buycoffee.to/niezalogowany22"><img src="docs/img/kawa.png" height="48" alt="Postaw mi kawę na buycoffee.to"></a>

### Co jest na tarczy

- godzina, data, najbliższy wschód albo zachód słońca
- kroki na obrotomierzu ze skalą do 7 tysięcy (powyżej wskazówka stoi, liczba rośnie dalej)
- tętno na wskaźniku turbo (kolory są dla wyglądu, to nie strefy medyczne)
- temperatura od -20 do 40 °C i ikona pogody
- bateria od R do F
- najbliższe wydarzenie z kalendarza

W trybie Always on Display zostaje godzina i podziałka do 140, jak w Night Panelu.

INFO DISPL świeci, gdy są nieprzeczytane powiadomienia. Check engine zapala się poniżej 10% baterii, także w trybie Always on Display.

<img src="docs/img/3-staly-ekran.png" width="32%"> <img src="docs/img/4-kontrolki.png" width="32%"> <img src="docs/img/5-pola.png" width="32%">

### Zmiana pól

Przytrzymaj tarczę, wejdź w Dostosuj i dotknij pola. Zmienić można liczbę przy wskaźniku temperatury, wschód i zachód słońca oraz wydarzenie. Lista dostępnych wskazań zależy od aplikacji na zegarku.

Tam też wybierzesz logo na środku: 95, 95 Sedan, 95 SportCombi, 93, Saab albo gryf. Możesz je też wyłączyć.

<img src="docs/img/6-logo.png" width="49%"> <img src="docs/img/7-dotyk.png" width="49%">

Dotknij obrotomierza, a otworzą się kroki. Tak samo działa godzina (alarm), data (kalendarz), turbo (tętno), paliwo (bateria) i temperatura (pogoda). Skrót do pogody działa na zegarkach Samsunga.

Napisy są po polsku, gdy zegarek jest po polsku. W każdym innym języku są po angielsku. Format godziny i jednostki temperatury tarcza bierze z ustawień zegarka.

### Instalacja

Potrzebny jest zegarek z Wear OS 5 lub nowszym. Tarcza była sprawdzana tylko na Galaxy Watch 4 Classic. Plik `.apk` pobierz z zakładki Releases.

#### Z telefonu, Tellyscope

1. Na zegarku wejdź w Ustawienia, Informacje o zegarku, Oprogramowanie i 7 razy dotknij wersji oprogramowania.
2. W Opcjach programisty włącz debugowanie ADB i debugowanie bezprzewodowe. Zegarek i telefon muszą być w tej samej sieci Wi-Fi.
3. Wybierz „Sparuj nowe urządzenie”. Zobaczysz adres IP, port i 6-cyfrowy kod. Nie zamykaj tego ekranu.
4. Zainstaluj na telefonie [Tellyscope](https://github.com/man15h/tellyscope). To aplikacja do telewizorów, ale z zegarkiem też działa.
5. Dodaj w niej nowe urządzenie i wpisz dane z zegarka: IP, port i kod.
6. Po połączeniu wejdź w Apps, Install app i wybierz pobrany plik `.apk`.
7. Przytrzymaj obecną tarczę na zegarku i wybierz nową. Potem wyłącz debugowanie.

Jeśli nie łączy, wygeneruj nowy kod i sprawdź port, bo za każdym razem jest inny.

#### Z telefonu, AnExplorer

1. Zainstaluj [AnExplorer](https://anexplorer.io/features/apk-installer/watch-wear) na telefonie i na zegarku. Oba muszą być w tej samej sieci Wi-Fi.
2. Na zegarku otwórz AnExplorer, wejdź w Transfer i wybierz Receive.
3. Na telefonie otwórz AnExplorer, wejdź w Transfer i wskaż pobrany plik `.apk`. Przyjmij go na zegarku.
4. Znajdź plik na zegarku i dotknij go. Za pierwszym razem zezwól aplikacji na instalowanie z nieznanych źródeł, potem wybierz Install.
5. Przytrzymaj obecną tarczę i wybierz nową.

#### Z telefonu przez przeglądarkę, Wear APK Install

1. Zainstaluj na zegarku [Wear APK Install](https://play.google.com/store/apps/details?id=com.wearos.fileexplorer) (płatna) i uruchom w niej serwer Wi-Fi.
2. Na telefonie w tej samej sieci wpisz w przeglądarce adres z ekranu zegarka i wyślij plik `.apk`.
3. Zatrzymaj serwer, dotknij pliku na zegarku i potwierdź instalację.
4. Przytrzymaj obecną tarczę i wybierz nową.

Jeśli telefon nie łączy się z zegarkiem, sprawdź, czy zegarek jest w Wi-Fi, a nie tylko na Bluetooth. Wyłącz VPN na telefonie i oszczędzanie baterii na zegarku.

#### Z komputera, ADB

Potrzebne są [narzędzia ADB](https://developer.android.com/tools/releases/platform-tools).

1. Na zegarku: Ustawienia, Informacje o zegarku, Oprogramowanie. Dotknij 7 razy wersji oprogramowania.
2. W Opcjach programisty włącz debugowanie ADB i debugowanie bezprzewodowe. Zegarek i komputer muszą być w tej samej sieci Wi-Fi.
3. Wybierz „Sparuj nowe urządzenie” i wpisz na komputerze:

```
adb pair IP:PORT KOD
adb connect IP:PORT
adb install -r Saab-9-5-watchface.apk
```

Port do `connect` jest inny niż do `pair`. Widać go na głównym ekranie debugowania bezprzewodowego.

4. Przytrzymaj tarczę na zegarku i wybierz nową. Potem wyłącz debugowanie.

Jeśli w miejscu pogody są kreski, sprawdź, czy zegarek ma włączoną lokalizację.

## English

A watch face for Wear OS , modelled on the gauges of a Saab 9-5. The rev counter counts steps, the turbo gauge shows your pulse and the fuel gauge is the battery.

<img src="docs/img/1-tarcza-en.png" width="49%"> <img src="docs/img/2-opis-en.png" width="49%">

The watch face is free. If you like it, you can buy me a coffee.

<a href="https://buycoffee.to/niezalogowany22"><img src="docs/img/kawa-en.png" height="48" alt="Buy me a coffee on buycoffee.to"></a>

### What it shows

- time, date, next sunrise or sunset
- steps on the rev counter, up to 7,000 (past that the needle stays put and the number keeps counting)
- pulse on the turbo gauge (the colours are there for looks and are not medical zones)
- temperature from -20 to 40 °C and a weather icon
- battery from R to F
- next calendar event

The always-on display keeps the time and the scale up to 140, like Night Panel.

INFO DISPL lights up when you have unread notifications. Check engine comes on below 10% battery, on the always-on display too.

<img src="docs/img/3-staly-ekran-en.png" width="32%"> <img src="docs/img/4-kontrolki-en.png" width="32%"> <img src="docs/img/5-pola-en.png" width="32%">

### Changing the fields

Hold the watch face, tap Customize, then tap a field. You can change the number next to the temperature gauge, the sunrise/sunset field and the event. What you can pick depends on the apps on your watch.

That's also where you pick the logo in the middle: 95, 95 Sedan, 95 SportCombi, 93, Saab or the griffin. You can turn it off too.

<img src="docs/img/6-logo-en.png" width="49%"> <img src="docs/img/7-dotyk-en.png" width="49%">

Tap the rev counter and your steps open. The time (alarms), date (calendar), turbo (pulse), fuel (battery) and temperature (weather) work the same way. The weather shortcut works on Samsung watches.

Labels are in Polish on a watch set to Polish and in English everywhere else. Time format and temperature units follow the watch settings.

### Installing

You need a watch with Wear OS 5 or newer. It has only been tested on a Galaxy Watch 4 Classic. Download the `.apk` from Releases.

#### From your phone, Tellyscope

1. On the watch, open Settings, About watch, Software information and tap the software version 7 times.
2. In Developer options, turn on ADB debugging and wireless debugging. The watch and the phone have to be on the same Wi-Fi.
3. Tap "Pair new device". You'll see an IP address, a port and a 6-digit code. Keep that screen open.
4. Install [Tellyscope](https://github.com/man15h/tellyscope) on the phone. It's made for TVs, but it works with the watch too.
5. Add a new device in the app and enter the IP, port and code from the watch.
6. Once it's connected, go to Apps, Install app and pick the `.apk` you downloaded.
7. Hold the current watch face and pick the new one. Turn debugging off afterwards.

If it won't connect, generate a new code and check the port, because it's different every time.

#### From your phone, AnExplorer

1. Install [AnExplorer](https://anexplorer.io/features/apk-installer/watch-wear) on both the phone and the watch. They have to be on the same Wi-Fi.
2. On the watch, open AnExplorer, go to Transfer and tap Receive.
3. On the phone, open AnExplorer, go to Transfer and pick the `.apk` you downloaded. Accept it on the watch.
4. Find the file on the watch and tap it. The first time, allow the app to install from unknown sources, then tap Install.
5. Hold the current watch face and pick the new one.

#### From your phone's browser, Wear APK Install

1. Install [Wear APK Install](https://play.google.com/store/apps/details?id=com.wearos.fileexplorer) (paid) on the watch and start its Wi-Fi server.
2. On a phone in the same network, open the address shown on the watch in a browser and upload the `.apk`.
3. Stop the server, tap the file on the watch and confirm.
4. Hold the current watch face and pick the new one.

If the phone can't reach the watch, check that the watch is on Wi-Fi and not just Bluetooth. Turn off any VPN on the phone and battery saver on the watch.

#### From a computer, ADB

You need the [ADB tools](https://developer.android.com/tools/releases/platform-tools).

1. On the watch, open Settings, About watch, Software information. Tap the software version 7 times.
2. In Developer options, turn on ADB debugging and wireless debugging. The watch and the computer have to be on the same Wi-Fi.
3. Choose "Pair new device" and run:

```
adb pair IP:PORT CODE
adb connect IP:PORT
adb install -r Saab-9-5-watchface.apk
```

The port for `connect` is different from the one for `pair`. You'll find it on the main wireless debugging screen.

4. Hold the current watch face and pick the new one. Turn debugging off afterwards.

If you see dashes instead of the temperature, check that location is on.

---

Projekt hobbystyczny, niezwiązany z marką Saab. Nazwy i znaki należą do ich właścicieli.

Hobby project, not affiliated with Saab. Names and trademarks belong to their owners.

<details>
<summary>Dla grzebiących w kodzie / For tinkerers</summary>

- Tarcza jest w Watch Face Format 2, bez własnego kodu. / Built with Watch Face Format 2, no code of its own.
- Każda zmiana na `main` buduje APK i wrzuca go do Releases. Numer wersji to `versionName` w `watchface/build.gradle.kts`; `versionCode` musi rosnąć przy każdej nowej wersji. / Every push to `main` builds an APK and adds it to Releases. The version is `versionName` in `watchface/build.gradle.kts`; `versionCode` has to go up with each new version.
- `tools/build.py` tworzy grafiki, czcionki i `watchface.xml`, więc nadpisuje ręczne zmiany w tym pliku. / `tools/build.py` generates the images, fonts and `watchface.xml`, so it overwrites manual edits to that file.
- Podpis APK bierze się z sekretów repozytorium. Własna kopia potrzebuje własnego klucza. / The APK is signed with a key kept in the repository secrets. A fork needs its own key.
- Licencja / Licence: MIT. Osobne licencje w / Separate licences in `licenses/`: czcionki / fonts DSEG (OFL, zmieniona jako Zegary7 / modified as Zegary7) i / and Cabin (OFL), ikony / icons Tabler (MIT), pliki z przykładów Google / files from Google samples (Apache 2.0).

</details>

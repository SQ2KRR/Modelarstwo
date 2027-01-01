<!-- Ten plik tworzy SQ2KRR/standard/zbuduj.py. Zmieniaj dane w SQ2KRR/standard/projekty/Modelarstwo.json. -->
<p align="center"><img src="grafiki/naglowek.webp" width="100%" alt="Modelarstwo"></p>

# Modelarstwo (Scale Models) 6.0

**Polski** · [English](README.en.md) · [Русский](README.ru.md)

**Modele pojazdów i samolotów do druku 3D, z częściami i instrukcją montażu.**

Wybierasz model, wielkość i drukarkę, a dostajesz części do wydrukowania, listę zakupów i instrukcję z rysunkami. Działa bez internetu.

| Wersja | Stan | Wymagania | Licencja |
|:---:|:---:|:---:|:---:|
| 6.0 | do prób | FreeCAD 1.1+ | [MIT](LICENSE) |

### [⬇ Pobierz wersję 6.0](https://github.com/SQ2KRR/Modelarstwo/raw/main/wydania/Modelarstwo-6.0.zip)

<table>
<tr>
<td width="33%" align="center"><img src="modelarstwo/zasoby/podglad/parowoz_ol49.png" alt="Parowóz Ol49"><br><sub>Parowóz Ol49</sub></td>
<td width="33%" align="center"><img src="modelarstwo/zasoby/podglad/motocykl_sokol_600.png" alt="Sokół 600"><br><sub>Sokół 600</sub></td>
<td width="33%" align="center"><img src="modelarstwo/zasoby/podglad/samolot_gornoplat_lot.png" alt="Górnopłat RC, prototyp"><br><sub>Górnopłat RC, prototyp</sub></td>
</tr>
</table>

## Możliwości

- Siedem zestawów do sklejania według wymiarów oryginału: SM42, EU07, Ol49, Syrena 105, Polski Fiat 126p, Sokół 600 i WFM M06
- Modele ogólne: siedem samolotów i cztery samochody, a do tego szkice w trybie zaawansowanym
- Prototypy latające RC z doborem napędu, wyważeniem i oceną trudności lotu
- Podział na części dopasowany do stołu drukarki oraz próbnik luzu
- Zmiana wymiarów bez utraty własnych przeróbek
- Tryb prosty i zaawansowany, opis każdego ustawienia oraz dokumentacja modelu: rysunek złożeniowy z numerami części, widok rozstrzelony i przekrój, do PDF albo HTML

## Instalacja

**Z menedżera dodatków FreeCAD.** Usuń z katalogu `Mod` kopię zainstalowaną ręcznie. W ustawieniach menedżera, w tabeli **Custom repositories**, dodaj adres `https://github.com/SQ2KRR/Modelarstwo` i gałąź `main`. Potem znajdź dodatek na liście i zainstaluj go.

**Ręcznie z paczki:**

1. Pobierz i rozpakuj paczkę.
2. W FreeCAD otwórz plik `Instaluj.FCMacro` i uruchom go (Makro → Wykonaj makro). Poprzednia wersja trafi do kopii.
3. Uruchom FreeCAD ponownie i wybierz środowisko **Modelarstwo**.

## Pierwsze kroki

1. Wydrukuj **Próbnik luzu** z menu Modelarstwo. Znajdź pierwszy otwór, w który pręt wchodzi ręką, i wpisz jego luz w trybie zaawansowanym.
2. Wybierz model, wielkość i drukarkę, a potem naciśnij **Zbuduj model**.
3. **Rozłóż na części** pokaże, jak model się składa.
4. **Zapisz pliki do druku…** utworzy folder z częściami ułożonymi na stole. Zacznij od pliku `instrukcja`.

## Zanim użyjesz

- **Żadnego modelu jeszcze nie wydrukowano, nie oblatano ani nie postawiono na torach.**
- Modele latające policzono metodami wstępnego projektu. Nie zbadano drgań skrzydeł ani wytrzymałości skorupy.
- Lokomotywy nie mają napędu, a Ol49 jest tylko modelem wystawowym.
- Kształty zestawów zdjęto ze zdjęć i rysunków. Część szerokości i niewidocznych stron jest przyjęta; mówi o tym opis każdego modelu.

## Dokumentacja

- [Paczki, pliki do druku i sumy kontrolne](wydania/README.md)
- [Wymiary oryginałów i ich źródła](dokumentacja/dokumentacja_wymiary_modeli_wiernych-5.2.md)
- [Co sprawdzono](STAN_PROJEKTU.md)
- [Architektura kodu](ARCHITEKTURA.md)
- [Historia zmian](CHANGELOG.md)
- [Szczegółowy opis](dokumentacja/OPIS_SZCZEGOLOWY.md)
- [Zgłoś błąd](https://github.com/SQ2KRR/Modelarstwo/issues)

## Licencja

Kod i dokumentacja projektu: [MIT](LICENSE). Biblioteki i materiały innych autorów zachowują własne licencje.

---

<p align="center"><a href="https://github.com/SQ2KRR">Wszystkie projekty</a> · <a href="https://github.com/SQ2KRR/SQ2KRR/blob/main/KONSTYTUCJA.md">Zasady projektów</a></p>

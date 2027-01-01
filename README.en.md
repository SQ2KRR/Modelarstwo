<!-- Ten plik tworzy SQ2KRR/standard/zbuduj.py. Zmieniaj dane w SQ2KRR/standard/projekty/Modelarstwo.json. -->
<p align="center"><img src="grafiki/naglowek.webp" width="100%" alt="Modelarstwo"></p>

# Modelarstwo (Scale Models) 6.0

[Polski](README.md) · **English** · [Русский](README.ru.md)

**3D-printable vehicle and aircraft models, with parts and assembly instructions.**

Choose a model, size and printer to get printable parts, a shopping list and illustrated instructions. It works offline.

| Version | Status | Requires | Licence |
|:---:|:---:|:---:|:---:|
| 6.0 | for testing | FreeCAD 1.1+ | [MIT](LICENSE) |

### [⬇ Download version 6.0](https://github.com/SQ2KRR/Modelarstwo/raw/main/wydania/Modelarstwo-6.0.zip)

<table>
<tr>
<td width="33%" align="center"><img src="modelarstwo/zasoby/podglad/parowoz_ol49.png" alt="Ol49 steam locomotive"><br><sub>Ol49 steam locomotive</sub></td>
<td width="33%" align="center"><img src="modelarstwo/zasoby/podglad/motocykl_sokol_600.png" alt="Sokół 600"><br><sub>Sokół 600</sub></td>
<td width="33%" align="center"><img src="modelarstwo/zasoby/podglad/samolot_gornoplat_lot.png" alt="High-wing RC aircraft, prototype"><br><sub>High-wing RC aircraft, prototype</sub></td>
</tr>
</table>

## Features

- Seven glue-together kits based on original dimensions: SM42, EU07 and Ol49 locomotives, Syrena 105, Polski Fiat 126p, Sokół 600 and WFM M06
- Generic models: seven aircraft and four road vehicles, plus sketches in advanced mode
- Flying RC prototypes with motor selection, balancing and a flight difficulty rating
- Parts split to fit your print bed, and a clearance test piece
- Dimensions can change without losing your own modifications
- Simple and advanced mode, a description of every setting, and model documentation: an assembly drawing with numbered parts, an exploded view and a section, saved as PDF or HTML

## Installation

**From the FreeCAD Addon Manager.** Remove any copy you installed by hand from the `Mod` folder. In the manager settings, under **Custom repositories**, add `https://github.com/SQ2KRR/Modelarstwo` with the branch `main`. Then find the add-on in the list and install it.

**By hand from the package:**

1. Download and extract the package.
2. Open `Instaluj.FCMacro` in FreeCAD and run it (Macro → Execute macro). The previous version is backed up.
3. Restart FreeCAD and select the **Modelarstwo (Scale Models)** workbench.

## First steps

1. Print the **Clearance gauge** from the Modelarstwo menu. Find the first hole that takes the rod by hand and enter its clearance in advanced mode.
2. Choose a model, size and printer, then press **Build model**.
3. **Spread into parts** shows how the model goes together.
4. **Save files for printing…** creates a folder with parts laid out on the bed. Start with the `instrukcja` file.

## Before you use it

- **No model has been printed, flown or run on track yet.**
- The flying models use preliminary design calculations. Wing flutter and shell strength have not been analysed.
- The locomotives are unpowered, and the Ol49 is for display only.
- The kits were measured from photos and drawings. Some widths and hidden sides are assumed, as each model’s description says.

## Documentation

- [Packages, print files and checksums (Polish)](wydania/README.md)
- [Original dimensions and their sources (Polish)](dokumentacja/dokumentacja_wymiary_modeli_wiernych-5.2.md)
- [Test status (Polish)](STAN_PROJEKTU.md)
- [Code architecture (Polish)](ARCHITEKTURA.md)
- [Changelog (Polish)](CHANGELOG.md)
- [Detailed description (Polish)](dokumentacja/OPIS_SZCZEGOLOWY.md)
- [Report a problem](https://github.com/SQ2KRR/Modelarstwo/issues)

## Licence

Project code and documentation: [MIT](LICENSE). Third-party libraries and materials keep their own licences.

---

<p align="center"><a href="https://github.com/SQ2KRR">All projects</a> · <a href="https://github.com/SQ2KRR/SQ2KRR/blob/main/KONSTYTUCJA.md">Project standard (Polish)</a></p>

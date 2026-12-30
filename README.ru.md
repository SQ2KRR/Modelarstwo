<!-- Ten plik tworzy SQ2KRR/standard/zbuduj.py. Zmieniaj dane w SQ2KRR/standard/projekty/Modelarstwo.json. -->
<p align="center"><img src="grafiki/naglowek.webp" width="100%" alt="Modelarstwo"></p>

# Modelarstwo 3.1

[Polski](README.md) · [English](README.en.md) · **Русский**

**Модели транспорта и самолётов для 3D-печати, с деталями и инструкцией по сборке.**

Выберите модель, размер и принтер и получите детали для печати, список покупок и инструкцию с рисунками. Работает без интернета.

| Версия | Состояние | Требования | Лицензия |
|:---:|:---:|:---:|:---:|
| 3.1 | для испытаний | FreeCAD 1.1+ | [MIT](LICENSE) |

### [⬇ Скачать версию 3.1](https://github.com/SQ2KRR/Modelarstwo/raw/main/wydania/3.1/Modelarstwo-3.1.zip)

<table>
<tr>
<td width="33%" align="center"><img src="modelarstwo/zasoby/podglad/parowoz_ol49.png" alt="Паровоз Ol49"><br><sub>Паровоз Ol49</sub></td>
<td width="33%" align="center"><img src="modelarstwo/zasoby/podglad/syrena_105.png" alt="Syrena 105"><br><sub>Syrena 105</sub></td>
<td width="33%" align="center"><img src="modelarstwo/zasoby/podglad/samolot_gornoplat_lot.png" alt="RC-высокоплан, прототип"><br><sub>RC-высокоплан, прототип</sub></td>
</tr>
</table>

## Возможности

- Семь моделей конкретных машин: локомотивы SM42, EU07 и Ol49, Syrena 105, Polski Fiat 126p, Sokół 600 и WFM M06
- Обобщённые модели: семь самолётов и четыре автомобиля, а также эскизы в расширенном режиме
- Летающие RC-прототипы с подбором мотора, балансировкой и оценкой сложности полёта
- Разделение на детали под размер стола принтера и образец для проверки зазора
- Изменение размеров без потери собственных доработок

## Установка

1. Скачайте и распакуйте архив.
2. Откройте `Instaluj.FCMacro` в FreeCAD и запустите его (Макрос → Выполнить). Прежняя версия сохранится в копии.
3. Перезапустите FreeCAD и выберите верстак **Modelarstwo**.

## Первые шаги

1. Напечатайте **Próbnik luzu** (образец зазора) из меню Modelarstwo. Найдите первое отверстие, в которое стержень входит рукой, и введите его зазор в расширенном режиме.
2. Выберите модель, размер и принтер, затем нажмите **Zbuduj model** (построить модель).
3. **Rozłóż na części** (разобрать) покажет, как собирается модель.
4. **Zapisz pliki do druku…** (сохранить файлы) создаст папку с деталями, разложенными на столе. Начните с файла `instrukcja`.

## Перед использованием

- **Ни одна модель ещё не напечатана, не облётана и не поставлена на рельсы.**
- Летающие модели рассчитаны методами эскизного проектирования. Флаттер крыла и прочность оболочки не исследованы.
- Локомотивы без привода, а Ol49 — только стендовая модель.

## Документация

- [Архивы и контрольные суммы (на польском)](wydania/3.1/README.md)
- [Что проверено (на польском)](STAN_PROJEKTU.md)
- [Архитектура кода (на польском)](ARCHITEKTURA.md)
- [История изменений (на польском)](CHANGELOG.md)
- [Подробное описание (на польском)](dokumentacja/OPIS_SZCZEGOLOWY.md)
- [Сообщить об ошибке](https://github.com/SQ2KRR/Modelarstwo/issues)

## Лицензия

Код и документация проекта: [MIT](LICENSE). Библиотеки и материалы других авторов сохраняют свои лицензии.

---

<p align="center"><a href="https://github.com/SQ2KRR">Все проекты</a> · <a href="https://github.com/SQ2KRR/SQ2KRR/blob/main/KONSTYTUCJA.md">Правила проектов (на польском)</a></p>

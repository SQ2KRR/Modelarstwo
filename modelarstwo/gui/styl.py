"""Wygląd panelu: wzornictwo STUDIO Kaliber z akcentem tego dodatku.

Kolory wspólne z pozostałymi dodatkami rodziny; zmieniaj je tam i tutaj razem.
"""
from pathlib import Path

from PySide import QtGui, QtWidgets

__all__ = ['arkusz', 'kolory']

ZASOBY = (Path(__file__).resolve().parent.parent / 'zasoby').as_posix()

JASNY = dict(tlo='#EEF0F3', powierzchnia='#FFFFFF', zaglebienie='#E4E7EB', linia='#D3D8DE', linia_pola='#77808C',
             tekst='#16191E', drugi='#4B535E', na_akcencie='#FFFFFF', ok='#1B7A33', uwaga='#8F5B00', blad='#BE1E2D',
             akcent='#5A6612', ptaszek='ptaszek_jasny')
CIEMNY = dict(tlo='#1B1E23', powierzchnia='#121418', zaglebienie='#0D0F12', linia='#30353D', linia_pola='#69727E',
              tekst='#E9ECF0', drugi='#B3BAC4', na_akcencie='#0D0F12', ok='#52C46E', uwaga='#F2B53C', blad='#FF6B6B',
              akcent='#B9C95C', ptaszek='ptaszek_ciemny')


def kolory():
    """Wariant jasny lub ciemny, zgodnie z motywem FreeCAD."""
    tlo = QtWidgets.QApplication.palette().color(QtGui.QPalette.Window)
    return CIEMNY if tlo.lightness() < 128 else JASNY


def arkusz(k):
    return f'''
#ModelarstwoPanel, #zawartosc {{ background: {k['tlo']}; color: {k['tekst']}; }}
#ModelarstwoPanel QLabel, #ModelarstwoPanel QCheckBox {{ color: {k['tekst']}; background: transparent; }}
#ModelarstwoPanel QLabel#tytul {{ font-size: 15px; font-weight: 600; }}
#ModelarstwoPanel QLabel#wersja, #ModelarstwoPanel QLabel[rola="podpis"] {{ color: {k['drugi']}; }}
#ModelarstwoPanel QLabel[rola="sekcja"] {{ font-weight: 600; color: {k['drugi']}; padding-top: 10px;
    border-bottom: 1px solid {k['linia']}; padding-bottom: 3px; }}
#ModelarstwoPanel QLabel#podglad {{ background: #FFFFFF; border: 1px solid {k['linia']}; border-radius: 4px; }}
#ModelarstwoPanel QComboBox, #ModelarstwoPanel QAbstractSpinBox, #ModelarstwoPanel QLineEdit {{
    background: {k['powierzchnia']}; color: {k['tekst']}; border: 1px solid {k['linia_pola']}; border-radius: 4px;
    min-height: 26px; padding: 0 6px; }}
#ModelarstwoPanel QComboBox:focus, #ModelarstwoPanel QAbstractSpinBox:focus {{ border: 2px solid {k['akcent']}; }}
#ModelarstwoPanel QCheckBox {{ spacing: 8px; }}
#ModelarstwoPanel QCheckBox::indicator {{ width: 16px; height: 16px; border: 1px solid {k['linia_pola']}; border-radius: 3px;
    background: {k['powierzchnia']}; }}
#ModelarstwoPanel QCheckBox::indicator:checked {{ background: {k['akcent']}; border-color: {k['akcent']};
    image: url({ZASOBY}/{k['ptaszek']}.svg); }}
#ModelarstwoPanel QAbstractSpinBox::up-button, #ModelarstwoPanel QAbstractSpinBox::down-button {{ width: 18px; border: none; background: transparent; }}
#ModelarstwoPanel QAbstractSpinBox::up-arrow {{ image: url({ZASOBY}/gora.svg); width: 10px; height: 10px; }}
#ModelarstwoPanel QAbstractSpinBox::down-arrow {{ image: url({ZASOBY}/dol.svg); width: 10px; height: 10px; }}
#ModelarstwoPanel QComboBox::drop-down {{ width: 20px; border: none; }}
#ModelarstwoPanel QComboBox::down-arrow {{ image: url({ZASOBY}/dol.svg); width: 12px; height: 12px; }}
#ModelarstwoPanel QSlider::groove:horizontal {{ height: 4px; border-radius: 2px; background: {k['linia']}; }}
#ModelarstwoPanel QSlider::sub-page:horizontal {{ height: 4px; border-radius: 2px; background: {k['akcent']}; }}
#ModelarstwoPanel QSlider::handle:horizontal {{ width: 14px; margin: -6px 0; border-radius: 7px; background: {k['akcent']}; }}
#ModelarstwoPanel QComboBox QAbstractItemView {{ background: {k['powierzchnia']}; color: {k['tekst']}; }}
#ModelarstwoPanel QPushButton {{ background: {k['powierzchnia']}; color: {k['tekst']}; border: 1px solid {k['linia_pola']};
    border-radius: 4px; min-height: 28px; min-width: 0; padding: 0 10px; }}
#ModelarstwoPanel QPushButton#dymki {{ min-width: 26px; max-width: 26px; padding: 0; }}
#ModelarstwoPanel QPushButton:hover {{ border-color: {k['akcent']}; }}
#ModelarstwoPanel QPushButton:checked, #ModelarstwoPanel QPushButton#zbuduj {{
    background: {k['akcent']}; color: {k['na_akcencie']}; border-color: {k['akcent']}; }}
#ModelarstwoPanel QPushButton#zbuduj {{ font-weight: 600; }}
#ModelarstwoPanel QPushButton:disabled {{ color: {k['linia_pola']}; border-color: {k['linia']}; background: {k['zaglebienie']}; }}
#ModelarstwoPanel QLabel#stan {{ background: {k['zaglebienie']}; border-radius: 4px; padding: 8px; }}
#ModelarstwoPanel QLabel#stan[rodzaj="ok"] {{ border-left: 4px solid {k['ok']}; }}
#ModelarstwoPanel QLabel#stan[rodzaj="uwaga"] {{ border-left: 4px solid {k['uwaga']}; }}
#ModelarstwoPanel QLabel#stan[rodzaj="blad"] {{ border-left: 4px solid {k['blad']}; }}
#ModelarstwoPanel QScrollArea {{ border: none; background: {k['tlo']}; }}
'''

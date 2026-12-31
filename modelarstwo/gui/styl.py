"""Elementy panelu, których nie opisuje wspólny wygląd dodatków (modelarstwo/wyglad.py)."""
from ..wyglad import arkusz as wspolny
from ..wyglad import barwy as kolory

__all__ = ['arkusz', 'kolory', 'role']


def arkusz(k):
    """Pełny arkusz dla osobnych okien. Panel nakłada wspólną część przez wyglad.ubierz()."""
    return wspolny(k) + role(k)


def role(k):
    return f'''
QLabel[rola="podpis"] {{ color: {k['tekst_drugi']}; }}
QLabel[rola="sekcja"] {{ font-weight: 600; color: {k['tekst_drugi']}; padding-top: 10px;
    border-bottom: 1px solid {k['linia']}; padding-bottom: 3px; }}
QLabel#podglad {{ background: #FFFFFF; border: 1px solid {k['linia']}; border-radius: 4px; }}
QPushButton#zbuduj {{ background: {k['akcent']}; color: {k['na_akcencie']}; border-color: {k['akcent']}; font-weight: 600; }}
QPushButton#zbuduj:disabled {{ color: {k['tekst_trzeci']}; background: {k['zaglebienie']}; border-color: {k['linia']}; }}
QLabel#stan {{ background: {k['zaglebienie']}; border-radius: 4px; padding: 8px; }}
QLabel#stan[rodzaj="ok"] {{ border-left: 4px solid {k['ok']}; }}
QLabel#stan[rodzaj="uwaga"] {{ border-left: 4px solid {k['uwaga']}; }}
QLabel#stan[rodzaj="blad"] {{ border-left: 4px solid {k['blad']}; }}
'''

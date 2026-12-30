import FreeCADGui as Gui


class ModelarstwoWorkbench(Gui.Workbench):
    MenuText = 'Modelarstwo'

    def __init__(self):
        # FreeCAD wykonuje ten plik bez zmiennych globalnych, więc moduły
        # trzeba wczytać dopiero wewnątrz metody.
        from pathlib import Path
        import modelarstwo
        from modelarstwo.jezyk import T
        self.__class__.ToolTip = T('Modele samolotów i samochodów do wydrukowania i złożenia')
        self.__class__.Icon = str(Path(modelarstwo.__file__).parent / 'zasoby' / 'modelarstwo.svg')

    def Initialize(self):
        from modelarstwo.gui import polecenia
        from modelarstwo.jezyk import dodaj_menu_jezyka
        polecenia.rejestruj()
        self.appendMenu('Modelarstwo', list(polecenia.POLECENIA))
        dodaj_menu_jezyka(self, 'Modelarstwo')

    def Activated(self):
        from modelarstwo.gui import panel
        panel.pokaz()

    def Deactivated(self):
        from modelarstwo.gui import panel
        panel.ukryj()

    def GetClassName(self):
        return 'Gui::PythonWorkbench'


Gui.addWorkbench(ModelarstwoWorkbench())

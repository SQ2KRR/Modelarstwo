import FreeCADGui as Gui


class ModelarstwoWorkbench(Gui.Workbench):
    MenuText = 'Modelarstwo'
    ToolTip = 'Modele samolotów i samochodów do wydrukowania i złożenia'

    def __init__(self):
        # FreeCAD wykonuje ten plik bez zmiennych globalnych, więc moduły
        # trzeba wczytać dopiero wewnątrz metody.
        from pathlib import Path
        import modelarstwo
        self.__class__.Icon = str(Path(modelarstwo.__file__).parent / 'zasoby' / 'modelarstwo.svg')

    def Initialize(self):
        from modelarstwo.gui import polecenia
        polecenia.rejestruj()
        self.appendMenu('Modelarstwo', list(polecenia.POLECENIA))

    def Activated(self):
        from modelarstwo.gui import panel
        panel.pokaz()

    def Deactivated(self):
        from modelarstwo.gui import panel
        panel.ukryj()

    def GetClassName(self):
        return 'Gui::PythonWorkbench'


Gui.addWorkbench(ModelarstwoWorkbench())

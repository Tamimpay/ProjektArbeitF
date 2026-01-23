from PyQt5.QtWidgets import QWidget, QGridLayout, QLabel, QLineEdit, QComboBox
from PyQt5.QtCore import Qt

class VerspannungsschaubildWidget(QWidget):
    """
    Widget zur Anzeige und Bearbeitung der Werte für das Verspannungsschaubild.
    Synchronisiert Daten in beide Richtungen mit KraefteWidget und NachgiebigkeitWidget.
    """
    def __init__(self, validator, parent=None):
        super().__init__(parent)
        self.mainwindow = parent
        self.validator = validator
        self.line_edits = {}
        
        # Definieren, welche Variable zu welchem Widget gehört
        self.kraefte_params = [
            "F_A", "F_PA", "F_SA", "F_Z", "F_V", "F_Kerf", 
            "F_Mmin", "F_Mmax", "F_Smax"
        ]
        self.nachgiebigkeit_params = [
            "f_SMmax", "f_PMmax", "f_SnMmax", "f_PnMmax"
        ]
        
        self.setup_ui()

    def setup_ui(self):
        layout = QGridLayout(self)

        # Titel
        title = QLabel("""<p style="font-size:12pt;">Verspannungsschaubild</p>""")
        layout.addWidget(title, 0, 0, 1, 3)
        
        # --- NEU: Fallunterscheidung ComboBox ---
        fall_label = QLabel("Fall (Krafteinleitung):")
        self.fall_combo = QComboBox()
        # Items müssen exakt mit denen in NachgiebigkeitWidget übereinstimmen
        self.fall_combo.addItems([
            "1 - Krafteinleitung an Auflagefläche", 
            "2 - Krafteinleitung innerhalb der verspannten Teile", 
            "3 - Krafteinleitung in der Trennfuge"
        ])
        # Signal verbinden
        self.fall_combo.currentIndexChanged.connect(self.update_fall_source)
        
        layout.addWidget(fall_label, 1, 0)
        layout.addWidget(self.fall_combo, 1, 1, 1, 2) # Spannt über 2 Spalten
        # ----------------------------------------

        # Liste der Variablen für das UI (Pflicht, Name, Einheit, Parameter-Key)
        variables = [
            [0, "Betriebskraft F<sub>A</sub>", "N", "F_A"],
            [0, "Hilfswert F<sub>PA</sub>", "N", "F_PA"],
            [0, "Schraubenzusatzkraft F<sub>SA</sub>", "N", "F_SA"],
            [0, "Setzkraft F<sub>Z</sub>", "N", "F_Z"],
            [0, "Vorspannkraft F<sub>V</sub>", "N", "F_V"],
            [0, "Erforderliche Restklemmkraft F<sub>Kerf</sub>", "N", "F_Kerf"],
            [0, "Minimale Montagekraft F<sub>Mmin</sub>", "N", "F_Mmin"],
            [0, "Maximale Montagekraft F<sub>Mmax</sub>", "N", "F_Mmax"],
            [0, "Maximale Schraubenkraft F<sub>Smax</sub>", "N", "F_Smax"],
            [0, "Länge Schraubennachgiebigkeit f<sub>SMmax</sub>", "mm", "f_SMmax"],
            [0, "Länge Zwischenlagennachgiebigkeit f<sub>PMmax</sub>", "mm", "f_PMmax"],
            [0, "Länge zuger. Schraubennachgiebigkeit f<sub>SnMmax</sub>", "mm", "f_SnMmax"],
            [0, "Länge zuger. Zwischenlagennachgiebigkeit f<sub>PnMmax</sub>", "mm", "f_PnMmax"],
        ]

        # Erstellen der UI-Elemente (Startindex angepasst auf 2 wegen neuer ComboBox)
        for i, (pflicht, name, unit, param) in enumerate(variables, start=2):
            # Label
            label = QLabel(name)
            layout.addWidget(label, i, 0)

            # LineEdit (Jetzt editierbar)
            line_edit = QLineEdit()
            line_edit.setObjectName(param)
            line_edit.setValidator(self.validator)
            # Wenn hier editiert wird, schreibe den Wert zurück in das Quell-Widget
            line_edit.editingFinished.connect(self.update_source_widgets)
            
            layout.addWidget(line_edit, i, 1)
            self.line_edits[param] = line_edit

            # Einheit
            unit_label = QLabel(unit)
            layout.addWidget(unit_label, i, 2)

    def update_fall_source(self):
        """
        Wird aufgerufen, wenn die ComboBox in diesem Widget geändert wird.
        Das eigentliche Syncing passiert im MainWindow, aber wir triggern hier die Berechnung.
        """
        # Die Synchronisation wird im MainWindow über Signale gehandhabt.
        # Aber wir können hier sicherstellen, dass Berechnungen angestoßen werden.
        if self.mainwindow:
            # Wir rufen Calculate auf, welches durch die MainWindow-Verknüpfung 
            # dann auch die Nachgiebigkeit aktualisiert.
            pass 

    def update_source_widgets(self):
        """
        Wird aufgerufen, wenn der Benutzer einen Wert in diesem Widget ändert.
        Schreibt den Wert zurück in das ursprüngliche Widget und startet die Neuberechnung.
        """
        sender = self.sender()
        if not sender:
            return
            
        param = sender.objectName()
        val = self.get_value(param)

        # Wert an das richtige Widget zurückgeben
        if hasattr(self.mainwindow, 'kraefte_widget') and param in self.kraefte_params:
            self.mainwindow.kraefte_widget.set_value(param, val)
            
        elif hasattr(self.mainwindow, 'nachgiebigkeit_widget') and param in self.nachgiebigkeit_params:
            self.mainwindow.nachgiebigkeit_widget.set_value(param, val)

        # Die gesamte Berechnung neu starten, um alle Abhängigkeiten zu aktualisieren
        if self.mainwindow:
            self.mainwindow.calculate()

    def calculate(self):
        """
        Wird vom Mainwindow aufgerufen (Read-Direction).
        Holt die aktuellen berechneten Werte aus den anderen Widgets und zeigt sie an.
        """
        if not self.mainwindow:
            return

        # --- Sync Fall ComboBox ---
        if hasattr(self.mainwindow, 'nachgiebigkeit_widget'):
            source_combo = self.mainwindow.nachgiebigkeit_widget.fall
            current_index = source_combo.currentIndex()
            
            # Verhindere Loop, setze nur wenn unterschiedlich
            if self.fall_combo.currentIndex() != current_index:
                self.fall_combo.blockSignals(True)
                self.fall_combo.setCurrentIndex(current_index)
                self.fall_combo.blockSignals(False)
        # --------------------------

        # Werte aus KraefteWidget holen (Blockieren der Signale verhindert Endlosschleifen)
        if hasattr(self.mainwindow, 'kraefte_widget'):
            for param in self.kraefte_params:
                val = self.mainwindow.kraefte_widget.get_value(param)
                self.set_value(param, val)

        # Werte aus NachgiebigkeitWidget holen
        if hasattr(self.mainwindow, 'nachgiebigkeit_widget'):
            for param in self.nachgiebigkeit_params:
                val = self.mainwindow.nachgiebigkeit_widget.get_value(param)
                self.set_value(param, val)

    def get_value(self, param):
        """
        Liest den Wert sicher aus dem LineEdit.
        """
        line_edit = self.line_edits.get(param)
        if not line_edit:
            return None
        text = line_edit.text()
        if text and text != "None":
            try:
                return float(text.replace(',', '.'))
            except ValueError:
                return None
        return None

    def set_value(self, param, value):
        """
        Setzt den Wert in das LineEdit, ohne das 'editingFinished' Signal auszulösen 
        (um Zyklen zu vermeiden).
        """
        if param not in self.line_edits:
            return

        line_edit = self.line_edits[param]
        
        # Signale blockieren, damit update_source_widgets nicht feuert
        line_edit.blockSignals(True)
        
        if value is None:
            line_edit.setText("")
        else:
            if isinstance(value, (float, int)):
                if abs(value) < 1e-3 or abs(value) > 1e4:
                    text = f"{value:.4e}".replace('e', 'E')
                else:
                    text = f"{value:.4f}".rstrip('0').rstrip('.')
                text = text.replace('.', ',')
                line_edit.setText(text)
            else:
                line_edit.setText(str(value))
        
        line_edit.blockSignals(False)
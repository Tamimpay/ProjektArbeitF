from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QLineEdit, QHBoxLayout,
    QPushButton, QDialog, QTableWidget, QTableWidgetItem, QVBoxLayout,QGridLayout,QScrollArea
)
from PyQt5.QtGui import QPixmap
from PyQt5.QtCore import Qt


class WerkstoffWidget(QWidget):
    """
    Widget zur Eingabe und Berechnung der Werkstoffdaten.

    Attributes:
        mainwindow (Parent): Das Elternobjekt, das als Hauptfenster fungiert.
        festigkeitsklasse (str): Die Festigkeitsklasse des Werkstoffs.
        R_p02 (float): Nennstreckgrenze des Werkstoffs.
        R_m (float): Nennzugfestigkeit des Werkstoffs.
        festigkeitsklasse_lineedit (QLineEdit): Eingabefeld für die Festigkeitsklasse.
        festigkeitsklasse_result_label (QLabel): Label zur Anzeige der Berechnungsergebnisse.
        show_table_button (QPushButton): Button zum Anzeigen der Werkstoffdatentabelle.
    """
    def __init__(self, parent=None):
        """
        Initialisiert das Widget mit einem optionalen Elternobjekt.

        Args:
            parent (QWidget, optional): Das Elternobjekt des Widgets.
        """
        super().__init__(parent)
        self.mainwindow = parent

        self.festigkeitsklasse = None
        self.R_p02 = None
        self.R_m = None

        # Layout einrichten
        layout = QVBoxLayout()
        
        # füge Festigkeitsklasse zeile hinzu
        festigkeitsklasse_label = QLabel('<span style="color: red;">*</span> ' + "Festigkeitsklasse")
         
        self.festigkeitsklasse_lineedit = QLineEdit()
        self.festigkeitsklasse_lineedit.setObjectName("festigkeitsklasse_lineedit")
        self.festigkeitsklasse_lineedit.setToolTip("a.b (Bsp.: 12.9) <br>R<sub>m</sub>=a*100 <br>R<sub>e</sub>=b*R<sub>m</sub>/10")
        self.festigkeitsklasse_lineedit.editingFinished.connect(self.calculate)
        self.festigkeitsklasse_result_label = QLabel("")

        festigkeitsklasse_layout = QHBoxLayout()
        festigkeitsklasse_layout.addWidget(festigkeitsklasse_label)
        festigkeitsklasse_layout.addWidget(self.festigkeitsklasse_lineedit)
        festigkeitsklasse_layout.addWidget(self.festigkeitsklasse_result_label)
        layout.addLayout(festigkeitsklasse_layout)

        # Button hinzufügen, um Tabelle anzuzeigen
        self.show_table_button = QPushButton("Anhang A.1 Werkstoffdaten anzeigen")
        self.show_table_button.clicked.connect(self.show_table_popup)
        layout.addWidget(self.show_table_button)

        self.setLayout(layout)

    def calculate(self):
        """
        Berechnet die Nennzugfestigkeit und Nennstreckgrenze.
        FIX: Behandelt leere Eingaben und verhindert Absturz bei Berechnungsfehlern.
        """
        self.festigkeitsklasse = self.festigkeitsklasse_lineedit.text().replace(',', '.')
        
        # 1. Sofort beenden, wenn das Feld leer ist (Verhindert den Fehler bei Ü 3.5)
        if not self.festigkeitsklasse:
            self.R_m = None
            self.R_p02 = None
            self.festigkeitsklasse_result_label.setText("")
            return

        parts = self.festigkeitsklasse.split('.')
        try:
            if len(parts) == 2:
                first_part = parts[0]
                second_part = parts[1]
            else:
                first_part = parts[0]
                second_part = ''
            
            # Konvertierung zu Integer
            val_1 = int(first_part)
            val_2 = int(second_part) if second_part else 0
            
            # Berechnung mit den Zahlen (lokale Variablen val_1, val_2 nutzen)
            self.R_m = val_1 * 100
            self.R_p02 = val_2 * 10 * val_1
            
            self.festigkeitsklasse_result_label.setText(
                f"Nennzugfestigkeit R<sub>m</sub>: {self.R_m}\n"
                f"Nennstreckgrenze R<sub>eL/p0,2</sub>: {self.R_p02}"
            )
            
        except ValueError:
            # 2. WICHTIG: Bei Fehler sofort aufhören (return)!
            self.festigkeitsklasse_result_label.setText("ungültige Eingabe")
            self.R_m = None
            self.R_p02 = None
            return

        # Trigger update in Dauerfestigkeit (falls vorhanden)
        if self.mainwindow and hasattr(self.mainwindow, 'dauerfestigkeit_widget'):
            self.mainwindow.dauerfestigkeit_widget.calculate()

    def show_table_popup(self):
        """
        Zeigt ein Pop-up-Fenster mit einer Tabelle der Werkstoffdaten an.
        """
        # Erstellt ein pop-up Fenster
        dialog = QDialog(self)
        dialog.setWindowTitle("A.1 Werkstoffdaten")
        dialog.resize(1000, 500)  # Dialoggröße anpassen

        # Erstellen des Layouts für das Dialog-Fenster
        layout = QGridLayout(dialog)

        # Erstellen des Scrollbereichs
        scroll_content = QWidget()
        scroll_layout = QGridLayout(scroll_content)
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setWidget(scroll_content)

        # Maximale Breite und Höhe der Bilder
        max_width = 2500
        max_height = 1500

        # Liste der Bildpfade
        image_paths = ['stor/0365.jpg', 'stor/0366.jpg', 'stor/0367.jpg', 'stor/0368.jpg']

        for i, image_path in enumerate(image_paths):
            pixmap = QPixmap(image_path)
            # Bild skalieren, wobei das Seitenverhältnis beibehalten wird
            scaled_pixmap = pixmap.scaled(max_width, max_height, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            label = QLabel()
            label.setPixmap(scaled_pixmap)
            label.setAlignment(Qt.AlignCenter)
            scroll_layout.addWidget(label, i, 0, Qt.AlignCenter)

        # Scrollbereich zum Layout hinzufügen
        layout.addWidget(scroll_area)

        # Setzt das Layout für den Dialog
        dialog.setLayout(layout)

        # Zeigt den Dialog an
        dialog.exec_()
            

                
            

        """
            # Erstellt eine Tabelle
            table = QTableWidget(4, 3)  # 4 rows, 3 columns for this example
            table.setHorizontalHeaderLabels(["Werkstoff Kurzzeichen", "Mittlere Festigkeitswerte / N/mm^2", "Eigs. und Verwendungsbeispiele"])
            
            # Füllt die Tabelle mit zufälligen Werten
            for i in range(4):
                for j in range(3):
                    table.setItem(i, j, QTableWidgetItem(f"Item {i+1},{j+1}"))

            
            """
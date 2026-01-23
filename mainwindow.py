import sys, re
from PyQt5.QtWidgets import (QApplication, QMainWindow, QMessageBox, QGridLayout, 
                             QTabWidget, QWidget, QComboBox, QVBoxLayout, QPushButton, 
                             QHBoxLayout, QLabel, QLineEdit, QScrollArea, QSpacerItem, 
                             QSizePolicy, QDialog)
from PyQt5.QtGui import QDoubleValidator, QValidator
from PyQt5.QtCore import Qt, QLocale
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qt5agg import NavigationToolbar2QT as NavigationToolbar

from matplotlib.figure import Figure
import matplotlib.pyplot as plt

from nachgiebigkeit import NachgiebigkeitWidget
from gewinde import GewindeWidget
from kraefte import KraefteWidget
from werkstoff import WerkstoffWidget
from dauerfestigkeit import DauerfestigkeitWidget
from wirkungsgrad import WirkungsgradWidget
from nachgiebigkeit import SvgWidget
from verspannungsschaubild import VerspannungsschaubildWidget

# Zur Erstellung der Exe
# pyinstaller --onefile --windowed --exclude-module PySide6 --exclude-module pythoncom --add-data "stor;stor" mainwindow.py
# Dokumentation im Ordner "Projektarbeit/docs/_build/html/index.html"


class MainWindow(QMainWindow):
    """
    Hauptfenster für das Schraubenberechnungsprogramm.
    """

    def __init__(self):
        """
        Initialisiert das Hauptfenster und richtet die Benutzeroberfläche ein.
        """
        super().__init__()

        self.setWindowTitle("Schraubenberechnung")
        self.resize(800, 600)

        #Setze das Gebietsschema auf Deutsch
        german_locale = QLocale(QLocale.German)
        QLocale.setDefault(german_locale)
        self.validator = CustomDoubleValidator(-9999999.0, 9999999.0, 4)

        # Zentrales Layout
        self.central_layout = QVBoxLayout()

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)

        home_tab = QWidget()
        home_layout = QGridLayout(home_tab)
        scroll_area.setWidget(home_tab)

        # Label über den Widgets
        label_text = """
                    <p style="font-size:20pt;">Schrauben & Schraubverbindungen</p>
                    <p style="font-size:12pt;">IGMR RWTH Aachen</p>
                    <p style="font-size: 10pt;">Aufbauend auf dem Vorlesungsumdruck</p>
                    <p style="font-size: 8pt;">Es sind sowohl '.' als auch ',' als Dezimalzeichen zulässig</p>
                    <p style="font-size: 8pt;">Formeln und Hinweise aus und zum Skript sind als Hover hinterlegt</p>
                    <p style="font-size: 8pt;"><span style="color: red;">*</span> kennzeichnen Empfolene Pflichtfelder, diese sind nur für das vollständige Ausrechen wichtig. </p>
                    """
        self.svg_widget = SvgWidget("stor/rwth_igmr_de_cmyk.svg")
        self.svg_widget.setFixedSize(700, 230)
        home_layout.addWidget(self.svg_widget,0,0,Qt.AlignCenter)
        label = QLabel(label_text)
        label.setAlignment(Qt.AlignCenter)  # Zentrieren des Textes
        home_layout.addWidget(label)

        # GewindeWidget
        self.gewinde_widget = GewindeWidget(self.validator, self)
        home_layout.addWidget(self.gewinde_widget)

        #WirkungsgradWidget
        self.wirkungsgrad_widget = WirkungsgradWidget(self.validator, self)
        home_layout.addWidget(self.wirkungsgrad_widget)

        # WerkstoffWidget
        self.werkstoff_widget = WerkstoffWidget(self)
        home_layout.addWidget(self.werkstoff_widget)

        # NachgiebigkeitWidget
        self.nachgiebigkeit_widget = NachgiebigkeitWidget(self.validator, self)
        home_layout.addWidget(self.nachgiebigkeit_widget)

        # KraefteWidget
        self.kraefte_widget = KraefteWidget(self.validator, self)
        home_layout.addWidget(self.kraefte_widget)

        #DauerfestigkeitWidget
        self.dauerfestigkeit_widget = DauerfestigkeitWidget(self.validator, self)
        home_layout.addWidget(self.dauerfestigkeit_widget)

        # VerspannungsschaubildWidget
        self.verspannungsschaubild_widget = VerspannungsschaubildWidget(self.validator, self)
        home_layout.addWidget(self.verspannungsschaubild_widget)

        # Signalverbindungen zwischen Widgets
        self.gewinde_widget.changed_d.connect(lambda value:  self.nachgiebigkeit_widget.update(value, "d"))
        self.gewinde_widget.changed_a_s.connect(lambda value: self.nachgiebigkeit_widget.update(value, "a_s"))
        self.nachgiebigkeit_widget.deltaValuesChanged.connect(self.kraefte_widget.update_delta_values)
        self.wirkungsgrad_widget.changed_my.connect(lambda value:  self.kraefte_widget.set_value("my", value))

        # --- NEU: Synchronisation der Fall-Comboboxen ---
        # Wenn sich Nachgiebigkeit ändert -> Verspannungsschaubild updaten
        self.nachgiebigkeit_widget.fall.currentIndexChanged.connect(self.sync_fall_to_verspannung)
        # Wenn sich Verspannungsschaubild ändert -> Nachgiebigkeit updaten
        self.verspannungsschaubild_widget.fall_combo.currentIndexChanged.connect(self.sync_fall_to_nachgiebigkeit)
        # -----------------------------------------------

        # Hinzufügen der scroll area zum Zentralen Layout 
        self.central_layout.addWidget(scroll_area)

        # Knöpfe initialisieren
        about_button = QPushButton("Über")
        clear_button = QPushButton("Leeren")
        example_button = QPushButton("Beispiel")
        draw_button = QPushButton("Zeichnen")

        # Platzhalter
        spacer = QSpacerItem(40, 20, QSizePolicy.Expanding, QSizePolicy.Minimum)

        # werden verbunden wenn man sie anklickt zu den Funktionen clear_tab oder load_example
        about_button.clicked.connect(self.about)
        clear_button.clicked.connect(self.clear_tab)
        example_button.clicked.connect(self.load_example)
        draw_button.clicked.connect(self.draw)

        # Füge Schaltflächen und Abstandshalter zu einem Container-Widget hinzu
        button_container = QWidget()
        button_layout = QHBoxLayout(button_container)   # Horizontales Layout  Platzhalter --> Buttons

        # QComboBox zur Auswahl der Beispiele
        self.example_selector = QComboBox()
        self.example_selector.addItems(["F20", "H19", "F19", "H22", "Ü 3.1", "Ü 3.5",  "Ü 3.7"])

        button_layout.addWidget(about_button)
        button_layout.addItem(spacer)                   # Spacers sind Items keine Widgets, deswegen addItem
        button_layout.addWidget(clear_button)
        button_layout.addWidget(self.example_selector)
        button_layout.addWidget(example_button)
        button_layout.addWidget(draw_button)

        # den Button Container hinzufügen
        self.central_layout.addWidget(button_container) 

        central_widget = QWidget()
        central_widget.setLayout(self.central_layout)
        self.setCentralWidget(central_widget)

    # --- NEU: Helper Funktionen für Sync ---
    def sync_fall_to_verspannung(self, index):
        """
        Synchronisiert die Auswahl von Nachgiebigkeit -> Verspannungsschaubild.
        """
        target_combo = self.verspannungsschaubild_widget.fall_combo
        if target_combo.currentIndex() != index:
            target_combo.blockSignals(True)
            target_combo.setCurrentIndex(index)
            target_combo.blockSignals(False)

    def sync_fall_to_nachgiebigkeit(self, index):
        """
        Synchronisiert die Auswahl von Verspannungsschaubild -> Nachgiebigkeit
        und triggert die Logik in Nachgiebigkeit.
        """
        target_combo = self.nachgiebigkeit_widget.fall
        if target_combo.currentIndex() != index:
            target_combo.blockSignals(True)
            target_combo.setCurrentIndex(index)
            target_combo.blockSignals(False)
            
            # WICHTIG: Die Logik in Nachgiebigkeit muss ausgeführt werden
            # Da wir Signale blockiert haben, feuert 'currentIndexChanged' in Nachgiebigkeit nicht.
            # Wir rufen die Slots manuell auf.
            self.nachgiebigkeit_widget.krafteinleitung()
            self.nachgiebigkeit_widget.calculate()
            
            # Global calculate, um alles zu aktualisieren
            self.calculate()
    # ---------------------------------------

    def about(self):
        QMessageBox.about(self, "Über Uns", "Dieses Tool wurde innerhalb einer Projektarbeit von<br>Tamim Said, Zaineb, Azza entwickelt<br><br>Version 1.0<br>01.01.2025<br><br><br> P.S.: Wenn du das hier ließt, weil du eine Übung prokrastinierst: Nicht verzweifeln du schaffst das!!!")
    
    
    def draw(self):
        """
        Opens a new window with the Verspannungsschaubild.
        Drawing logic depends on the selected Fall (krafteileitung) and specific variable availability.
        """
        try:
            # 1. Ensure latest values are calculated
            self.calculate()
            
            # Helper to fetch values safely from either Kraefte or Nachgiebigkeit widgets
            def get_val(param_name):
                # Try KraefteWidget
                if param_name in self.kraefte_widget.line_edits:
                    val = self.kraefte_widget.get_value(param_name)
                    if val is not None:
                        return val
                
                # Try NachgiebigkeitWidget
                if param_name in self.nachgiebigkeit_widget.line_edits:
                    val = self.nachgiebigkeit_widget.get_value(param_name)
                    return val
                
                return None

            # 2. Get the current Fall selection
            fall_index = self.verspannungsschaubild_widget.fall_combo.currentIndex()

            # 3. Determine mode and variables
            mode = 0 # 1 = Fall 1 logic, 2 = Fall 2 logic

            if fall_index == 0:
                mode = 1
            elif fall_index == 1:
                mode = 2
            elif fall_index == 2:
                # Conditional Logic for Fall 3
                f_SMmax = get_val("f_SMmax")
                f_PMmax = get_val("f_PMmax")
                if f_SMmax is not None and f_PMmax is not None and f_SMmax != 0 and f_PMmax != 0:
                    mode = 1
                else:
                    mode = 2

            # Data containers
            blue_x, blue_y = [], []
            red_x, red_y = [], []
            blue_label = ""
            red_label = ""
            slope_blue = 0 
            
            # Variables for Red Line geometry (needed for F_A calculation)
            interP_x = 0
            interP_y = 0
            end_x_red = 0

            # Retrieve Common Variables
            F_Mmax = get_val("F_Mmax")
            F_Smax = get_val("F_Smax")

            if F_Mmax is None:
                QMessageBox.warning(self, "Daten fehlen", "F_Mmax konnte nicht geladen werden.")
                return

            # --- SETUP LINES (Blue & Red) ---
            if mode == 1:
                f_SMmax = get_val("f_SMmax")
                f_PMmax = get_val("f_PMmax")
                C_s = get_val("C_s")
                C_p = get_val("C_p")

                if f_SMmax is None or f_PMmax is None:
                    QMessageBox.warning(self, "Daten fehlen", "Für Fall 1 fehlen f_SMmax oder f_PMmax.")
                    return

                interP_x = f_SMmax
                interP_y = F_Mmax
                
                # Calculate Slope of Blue Line
                if interP_x != 0:
                    slope_blue = interP_y / interP_x

                # 1. Extend the existing blue line
                if F_Smax is not None and slope_blue != 0:
                    max_y_blue = max(interP_y, F_Smax)
                    max_x_blue = max_y_blue / slope_blue
                    blue_x = [0, max_x_blue]
                    blue_y = [0, max_y_blue]
                else:
                    blue_x = [0, interP_x]
                    blue_y = [0, interP_y]

                blue_label = f"Schraube c_s ({C_s:.2f} N/mm)" if C_s else "Schraube c_s"

                # Red Line (Starts at InterP, goes down)
                end_x_red = f_SMmax + f_PMmax
                red_x = [interP_x, end_x_red]
                red_y = [interP_y, 0]
                red_label = f"Zwischenlage c_p ({C_p:.2f} N/mm)" if C_p else "Zwischenlage c_p"

            elif mode == 2:
                f_SnMmax = get_val("f_SnMmax")
                f_PnMmax = get_val("f_PnMmax")
                C_sn = get_val("C_sn")
                C_pn = get_val("C_pn")

                if f_SnMmax is None or f_PnMmax is None:
                    QMessageBox.warning(self, "Daten fehlen", "Für Fall 2 fehlen f_SnMmax oder f_PnMmax.")
                    return

                interP_x = f_SnMmax
                interP_y = F_Mmax
                
                if interP_x != 0:
                    slope_blue = interP_y / interP_x

                # 1. Extend the existing blue line
                if F_Smax is not None and slope_blue != 0:
                    max_y_blue = max(interP_y, F_Smax)
                    max_x_blue = max_y_blue / slope_blue
                    blue_x = [0, max_x_blue]
                    blue_y = [0, max_y_blue]
                else:
                    blue_x = [0, interP_x]
                    blue_y = [0, interP_y]

                blue_label = f"Schraube c_sn ({C_sn:.2f} N/mm)" if C_sn else "Schraube c_sn"

                # Red Line
                end_x_red = f_SnMmax + f_PnMmax
                red_x = [interP_x, end_x_red]
                red_y = [interP_y, 0]
                red_label = f"Zwischenlage c_pn ({C_pn:.2f} N/mm)" if C_pn else "Zwischenlage c_pn"

            # 5. Create Plot Window
            self.plot_window = QDialog(self)
            self.plot_window.setWindowTitle("Verspannungsschaubild")
            self.plot_window.resize(900, 700)
            self.plot_window.setWindowFlags(Qt.Window | Qt.WindowMinimizeButtonHint | Qt.WindowMaximizeButtonHint | Qt.WindowCloseButtonHint)

            layout = QVBoxLayout(self.plot_window)
            fig = Figure(figsize=(8, 6), dpi=100, facecolor='white')
            canvas = FigureCanvas(fig)
            toolbar = NavigationToolbar(canvas, self.plot_window)
            layout.addWidget(toolbar)
            layout.addWidget(canvas)

            ax = fig.add_subplot(111)
            
            # Plot Blue and Red Lines
            ax.plot(blue_x, blue_y, 'b-', linewidth=2, label=blue_label)
            ax.plot(red_x, red_y, 'r-', linewidth=2, label=red_label)
            
            # Marker at F_Mmax (interP)
            interP_x_val = blue_x[1] if (F_Smax is None or F_Smax <= F_Mmax) else (F_Mmax/slope_blue if slope_blue!=0 else 0)
            interP_y_val = F_Mmax
            ax.plot(interP_x_val, interP_y_val, 'ko') 

            # --- FORCE DRAWING LOGIC ---
            
            # Geometry limits
            graph_max_x = max(red_x[1], blue_x[1])
            drawing_end_x = graph_max_x * 1.5
            
            # Horizontal Dashed Line (horL1)
            ax.hlines(y=interP_y_val, xmin=interP_x_val, xmax=drawing_end_x, 
                      colors='k', linestyles='--', linewidth=1, label="horL1")

            # X-Axis Management for Right-to-Left forces
            start_x_pos = drawing_end_x * 0.95
            spacing = (drawing_end_x - graph_max_x) * 0.15
            if spacing <= 0: spacing = graph_max_x * 0.1
            
            current_x = start_x_pos
            y_horL1 = interP_y_val
            
            # Dictionary to store coordinate anchors for dependencies (e.g. F_SA above F_PA)
            positions = {}

            # Helper for Arrows
            # Req: All arrows point upward.
            # xy = arrow tip (should be Top Y)
            # xytext = arrow tail (should be Bottom Y)
            def draw_force_arrow(name, val, y_top, y_bot, x_pos, color='black'):
                ax.annotate('', xy=(x_pos, y_top), xytext=(x_pos, y_bot),
                            arrowprops=dict(arrowstyle='->', facecolor=color, linewidth=1.5))
                ax.text(x_pos, (y_top + y_bot)/2, f" {name}", rotation=90, verticalalignment='center', fontsize=9)
                return x_pos

            # --- STANDARD FORCES (Right to Left) ---
            
            # 2. F_Smax (Far Right)
            if F_Smax is not None:
                x_smax = start_x_pos + spacing 
                # Tip at Top (F_Smax), Tail at Bottom (0)
                draw_force_arrow("F_Smax", F_Smax, F_Smax, 0, x_smax)
            
            # Forces hanging from horL1
            # Standard: Tip at y_horL1 (Top), Tail at y_bot (Bottom)
            standard_forces = ["F_Mmax", "F_Mmin", "F_V", "F_PA"]
            
            for force_name in standard_forces:
                val = get_val(force_name)
                if val is not None:
                    y_bot = y_horL1 - val
                    # Store x position and y_bot for dependencies
                    positions[force_name] = {'x': current_x, 'y_bot': y_bot}
                    
                    # Arrow pointing Upward: Tip at y_horL1, Tail at y_bot
                    draw_force_arrow(force_name, val, y_horL1, y_bot, current_x)
                    current_x -= spacing

            # --- STACKED FORCES (F_Kerf, F_Z) ---
            
            # F_Kerf (Hanging from F_PA)
            # Arrow pointing Upward: Tip at Top (y_bot of F_PA), Tail at Bottom
            val = get_val("F_Kerf")
            if val is not None and "F_PA" in positions:
                y_top = positions["F_PA"]['y_bot']
                y_bot = y_top - val
                # Store position including x for line drawing
                positions["F_Kerf"] = {'y_bot': y_bot, 'x': current_x}
                
                draw_force_arrow("F_Kerf", val, y_top, y_bot, current_x)
                current_x -= spacing

            # F_Z (Hanging from F_Kerf)
            # Arrow pointing Upward: Tip at Top (y_bot of F_Kerf), Tail at Bottom
            val = get_val("F_Z")
            if val is not None and "F_Kerf" in positions:
                y_top = positions["F_Kerf"]['y_bot']
                y_bot = y_top - val
                
                draw_force_arrow("F_Z", val, y_top, y_bot, current_x)
                current_x -= spacing

            # --- NEW FORCES (F_SA, F_A) ---

            # 3. F_SA
            # "Position it directly above the force F_PA"
            # y-end = F_Smax, y-start = F_Smax - F_SA
            # Arrow Pointing Upward: Tip at F_Smax
            val_FSA = get_val("F_SA")
            if val_FSA is not None and F_Smax is not None and "F_PA" in positions:
                x_pos_FPA = positions["F_PA"]['x']
                y_start = F_Smax - val_FSA
                y_end = F_Smax
                
                draw_force_arrow("F_SA", val_FSA, y_end, y_start, x_pos_FPA)

            # 4. F_A
            # "Position it so that its y-start intersects the RED line"
            # y-end = F_Smax, y-start = F_Smax - F_A
            val_FA = get_val("F_A")
            
            # We need the red line parameters calculated earlier: (interP_x, interP_y) -> (end_x_red, 0)
            slope_red = 0
            denom = end_x_red - interP_x
            if denom != 0:
                slope_red = -interP_y / denom # (0 - interP_y) / (end_x_red - interP_x)

            if val_FA is not None and F_Smax is not None and slope_red != 0:
                y_start = F_Smax - val_FA
                y_end = F_Smax
                
                # Calculate X intersection with Red Line
                # Equation: y - interP_y = m * (x - interP_x)
                # x = (y - interP_y) / m + interP_x
                # We want x where y = y_start
                
                x_pos_FA = (y_start - interP_y) / slope_red + interP_x
                
                # Draw Arrow Upward: Tip at F_Smax, Tail at y_start
                draw_force_arrow("F_A", val_FA, y_end, y_start, x_pos_FA)

            # --- HORIZONTAL DASHED LINES ---
            
            # 1. From y-start of F_Mmin to BLUE curve
            # F_Mmin arrow hangs from F_Mmax (y_horL1). Its y-start is y_horL1 - F_Mmin.
            # positions["F_Mmin"]['y_bot'] holds exactly this value.
            if "F_Mmin" in positions and slope_blue != 0:
                y_level = positions["F_Mmin"]['y_bot']
                x_start = positions["F_Mmin"]['x']
                
                # Calculate intersection with Blue Curve: x = y / slope
                x_target = y_level / slope_blue
                
                ax.hlines(y=y_level, xmin=x_target, xmax=x_start, 
                          colors='k', linestyles='--', linewidth=0.8)

            # 2. From y-start of F_V to BLUE curve
            # F_V arrow hangs from F_Mmax (y_horL1). Its y-start is y_horL1 - F_V.
            if "F_V" in positions and slope_blue != 0:
                y_level = positions["F_V"]['y_bot']
                x_start = positions["F_V"]['x']
                
                # Calculate intersection with Blue Curve
                x_target = y_level / slope_blue
                
                ax.hlines(y=y_level, xmin=x_target, xmax=x_start, 
                          colors='k', linestyles='--', linewidth=0.8)

            # 3. From y-start of F_PA to RED curve
            # F_PA arrow hangs from F_Mmax (y_horL1). Its y-start is y_horL1 - F_PA.
            if "F_PA" in positions and slope_red != 0:
                y_level = positions["F_PA"]['y_bot']
                x_start = positions["F_PA"]['x']
                
                # Calculate intersection with Red Curve
                # x = (y - interP_y) / m + interP_x
                x_target = (y_level - interP_y) / slope_red + interP_x
                
                ax.hlines(y=y_level, xmin=x_target, xmax=x_start, 
                          colors='k', linestyles='--', linewidth=0.8)

            # 4. From y-end of F_Smax to BLUE curve
            # F_Smax arrow goes from 0 to F_Smax. y-end (tip) is F_Smax.
            if F_Smax is not None and slope_blue != 0:
                y_level = F_Smax
                x_start = start_x_pos + spacing
                
                # Calculate intersection with Blue Curve
                x_target = y_level / slope_blue
                
                ax.hlines(y=y_level, xmin=x_target, xmax=x_start, 
                          colors='k', linestyles='--', linewidth=0.8)

            # 5. From y-start of F_Kerf to BLUE curve
            # F_Kerf arrow hangs from F_PA. Its y-start is the bottom of the arrow.
            if "F_Kerf" in positions and slope_blue != 0:
                y_level = positions["F_Kerf"]['y_bot']
                x_start = positions["F_Kerf"]['x']
                
                # Calculate intersection with Blue Curve
                x_target = y_level / slope_blue
                
                ax.hlines(y=y_level, xmin=x_target, xmax=x_start, 
                          colors='k', linestyles='--', linewidth=0.8)

            # ----------------------------------------------------

            ax.set_title("Verspannungsschaubild")
            ax.set_xlabel("Länge f [mm]")
            ax.set_ylabel("Kraft F [N]")
            ax.grid(True, linestyle='--', alpha=0.6)
            ax.legend(loc='upper left')
            
            ax.set_xlim(left=0, right=drawing_end_x * 1.1)
            ax.set_ylim(bottom=0)

            canvas.draw()
            self.plot_window.show()

        except Exception as e:
            print(f"Error in draw: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(self, "Fehler", f"Fehler beim Zeichnen:\n{str(e)}")

    def calculate(self):
        """
        Berechnet die Werte für alle Widgets. Zu Testzwecken.
        """
        self.gewinde_widget.calculate()
        self.werkstoff_widget.calculate()
        self.wirkungsgrad_widget.calculate()
        self.nachgiebigkeit_widget.delta_calc()
        self.nachgiebigkeit_widget.calculate()
        self.kraefte_widget.calculate()
        self.dauerfestigkeit_widget.calculate()

        # Update das Verspannungsschaubild am Ende der Kette
        self.verspannungsschaubild_widget.calculate()

    def clear_tab(self):
        """
        Leert alle Eingabefelder im ganzen Fenster.
        """
        # Findet alle QLineEdit-Widgets und lösche ihren Text
        for line_edit in self.findChildren(QLineEdit):
            line_edit.clear()

    def closeEvent(self, event):
        """
        Zum ordnungsgemäßen schließen des Fensters.
        """
        print("Programm wird geschlossen")
        event.accept()

    def load_example(self):
        """
        Lädt ein ausgewähltes Beispiel.
        """
        selected_example = self.example_selector.currentText()

        if selected_example == "F20":
            self.load_example_1()
        elif selected_example == "H19":
            self.load_example_2()
        elif selected_example == "F19":
            self.load_example_3()
        elif selected_example == "F22":
           self.load_example_4()
        elif selected_example == "H22":
            self.load_example_5()
        elif selected_example == "Ü 3.1":
            self.load_example_6()
        elif selected_example == "Ü 3.2":
           self.load_example_7()
        elif selected_example == "Ü 3.3":
            self.load_example_8()
        elif selected_example == "Ü 3.4":
           self.load_example_9()
        elif selected_example == "Ü 3.5":
           self.load_example_10()
        elif selected_example == "Ü 3.6":
           self.load_example_11()
        elif selected_example == "Ü 3.7":
            self.load_example_12()
        self.calculate()

    # (Example Loader Methods omitted for brevity, they remain unchanged)
    def load_example_1(self):
        self.gewinde_widget.set_value("d", 12)
        self.gewinde_widget.set_value("P", 1.75)
        self.gewinde_widget.calculate()
        self.werkstoff_widget.festigkeitsklasse_lineedit.setText("12.9")
        self.werkstoff_widget.calculate()
        self.nachgiebigkeit_widget.set_value("d_k", 18)
        self.nachgiebigkeit_widget.set_value("D_B", 13.5)
        self.nachgiebigkeit_widget.calculate()
        self.kraefte_widget.set_value("F_A", 24946)
        self.kraefte_widget.set_value("F_Ao", 24946)
        self.kraefte_widget.set_value("F_Au", 0)
        self.kraefte_widget.set_value("F_Kerf", 3477)
        self.kraefte_widget.set_value("F_Z", 0)
        self.kraefte_widget.set_value("Phi", 0)
        self.kraefte_widget.set_value("alpha_A", 1.6)  
        self.kraefte_widget.calculate()
        self.dauerfestigkeit_widget.set_werkstoff("Cq 45")
        self.dauerfestigkeit_widget.set_value("T_Mmax", 64500)
        self.dauerfestigkeit_widget.calculate()

    def load_example_2(self):
        self.gewinde_widget.set_value("d", 6)
        self.gewinde_widget.calculate()
        self.werkstoff_widget.festigkeitsklasse_lineedit.setText("10.9")
        self.werkstoff_widget.calculate()
        self.nachgiebigkeit_widget.set_value("d_k", 10)
        self.nachgiebigkeit_widget.set_value("D_B", 8)
        self.nachgiebigkeit_widget.calculate()
        self.nachgiebigkeit_widget.delta_calc()
        self.kraefte_widget.set_value("kopf_mutterauflagen", 2)
        self.kraefte_widget.set_value("trennfugen", 1)
        self.kraefte_widget.set_value("R_z", 30)
        self.kraefte_widget.set_value("F_A", 6000)
        self.kraefte_widget.set_value("F_KR", 4000)
        self.kraefte_widget.calculate()
        self.dauerfestigkeit_widget.calculate()

    def load_example_3(self):
        self.gewinde_widget.set_value("d", 6)
        self.gewinde_widget.calculate()
        self.werkstoff_widget.festigkeitsklasse_lineedit.setText("8.8")
        self.werkstoff_widget.calculate()
        self.nachgiebigkeit_widget.set_value("d_k", 10)
        self.nachgiebigkeit_widget.set_value("D_A", 20)
        self.nachgiebigkeit_widget.set_value("D_B", 7)
        self.nachgiebigkeit_widget.set_value("l", 24.2)
        self.nachgiebigkeit_widget.set_value("delta_s", 5.72e-6)
        self.nachgiebigkeit_widget.fall.setCurrentIndex(1)
        self.nachgiebigkeit_widget.set_checkbox_states([True, True, True, True, True, False, True])
        self.nachgiebigkeit_widget.calculate()
        self.nachgiebigkeit_widget.delta_calc()
        self.kraefte_widget.set_value("F_Ao", 1500)
        self.kraefte_widget.set_value("F_Ao", 0)
        self.kraefte_widget.calculate()

    def load_example_4(self): 
        self.gewinde_widget.set_value("d", 14)
        self.gewinde_widget.set_value("P", 2)

    def load_example_5(self):
        self.gewinde_widget.set_value("d", 14)
        self.gewinde_widget.set_value("P", 2)
        self.gewinde_widget.calculate()
        self.werkstoff_widget.festigkeitsklasse_lineedit.setText("12.9")
        self.werkstoff_widget.calculate()
        self.nachgiebigkeit_widget.set_bauteil_param("E", "freies Gewinde", 210000)
        self.nachgiebigkeit_widget.set_bauteil_param("l", "freies Gewinde", 6)
        self.nachgiebigkeit_widget.set_value("d_k", 22)
        self.nachgiebigkeit_widget.set_value("D_B", 15.5)
        self.nachgiebigkeit_widget.calculate()
        self.nachgiebigkeit_widget.delta_calc()
        self.kraefte_widget.set_value("alpha_A", 1.5)
        self.kraefte_widget.set_value("my", 0.2)
        self.kraefte_widget.set_value("F_Mmin", 2500)
        self.kraefte_widget.set_value("F_A", 5000)
        self.kraefte_widget.set_value("F_Ao", 5000)
        self.kraefte_widget.set_value("F_Au", 5000)
        self.kraefte_widget.set_value("F_Z", 0)
        self.kraefte_widget.set_value("F_Kerf", 2000)
        self.kraefte_widget.set_value("Phi", 1.2)
        self.kraefte_widget.calculate()
        self.dauerfestigkeit_widget.set_werkstoff("GJL-250")
        self.dauerfestigkeit_widget.set_value("tau_t", 439.2)
        self.dauerfestigkeit_widget.calculate()

    def load_example_6(self):
        self.gewinde_widget.set_value("d", 8)
        self.gewinde_widget.set_value("P", 1.25)
        self.werkstoff_widget.festigkeitsklasse_lineedit.setText("8.8")
        self.wirkungsgrad_widget.set_value("my", 0.125)
        self.nachgiebigkeit_widget.set_value("m", 10)
        self.nachgiebigkeit_widget.set_value("D_B", 9)
        self.nachgiebigkeit_widget.set_value("D_A", 25)
        self.nachgiebigkeit_widget.set_value("d_k", 13)
        self.nachgiebigkeit_widget.set_value("l", 30)
        self.nachgiebigkeit_widget.fall.setCurrentIndex(2)
        self.nachgiebigkeit_widget.set_checkbox_states([True, True, True, True, False, False, False])
        self.nachgiebigkeit_widget.schraubenart.setCurrentIndex(1)
        self.nachgiebigkeit_widget.set_bauteil_param("l", "freies Gewinde", 18)
        self.nachgiebigkeit_widget.set_bauteil_param("l", "Schaft", 12)
        self.nachgiebigkeit_widget.set_bauteil_param("E", "Kopf", 210000)
        self.nachgiebigkeit_widget.set_bauteil_param("E", "Schaft", 210000)
        self.nachgiebigkeit_widget.set_bauteil_param("E", "freies Gewinde", 210000)
        self.nachgiebigkeit_widget.set_bauteil_param("E", "Mutter/Verschraubung", 210000)
        self.nachgiebigkeit_widget.set_bauteil_param("E", "1 (z.B. Deckel)", 210000)
        self.nachgiebigkeit_widget.set_bauteil_param("E", "2 (z.B. Gehäuse)", 210000)
        self.nachgiebigkeit_widget.set_bauteil_param("l", "1 (z.B. Deckel)", 10)
        self.nachgiebigkeit_widget.set_bauteil_param("l", "2 (z.B. Gehäuse)", 20)
        self.nachgiebigkeit_widget.set_value("n", 0.666)
        self.kraefte_widget.set_value("R_z", 16)
        self.kraefte_widget.set_value("F_A", 16300)
        self.kraefte_widget.set_value("F_Kerf", 6000)
        self.kraefte_widget.set_value("alpha_A", 1.6)
        self.gewinde_widget.calculate()
        self.wirkungsgrad_widget.calculate()
        self.werkstoff_widget.calculate()
        self.werkstoff_widget.calculate()
        self.nachgiebigkeit_widget.calculate()
        self.nachgiebigkeit_widget.delta_calc()
        self.kraefte_widget.calculate()
        self.dauerfestigkeit_widget.calculate()

    def load_example_7(self):
        pass
    def load_example_8(self):
        pass
    def load_example_9(self):
        pass
    def load_example_10(self):
        self.gewinde_widget.set_value("d", 8)
        self.gewinde_widget.set_value("n", 2)
        self.gewinde_widget.set_value("P", 1.25)
        self.gewinde_widget.calculate()
        self.wirkungsgrad_widget.set_value("my", 0.135)
        self.wirkungsgrad_widget.calculate()
        self.kraefte_widget.set_value("alpha_A", 1.4)
        self.kraefte_widget.set_value("R_z", 20)
        self.kraefte_widget.set_value("F_KR", 4500)
        self.kraefte_widget.calculate()

    def load_example_11(self):
        pass
    def load_example_12(self):
        self.gewinde_widget.set_value("d", 10)
        self.gewinde_widget.set_value("P", 1.5)
        self.gewinde_widget.calculate()
        self.werkstoff_widget.festigkeitsklasse_lineedit.setText("10.9")
        self.werkstoff_widget.calculate()
        self.nachgiebigkeit_widget.set_value("m", 8)
        self.nachgiebigkeit_widget.set_value("D_B", 10.5)
        self.nachgiebigkeit_widget.set_value("D_A", 40)
        self.nachgiebigkeit_widget.set_value("d_k", 15)
        self.nachgiebigkeit_widget.set_value("l", 18)
        self.nachgiebigkeit_widget.set_bauteil_param("l", "freies Gewinde", 5)
        self.nachgiebigkeit_widget.set_bauteil_param("l", "Schaft", 38)
        self.nachgiebigkeit_widget.set_bauteil_param("E", "Kopf", 210000)
        self.nachgiebigkeit_widget.set_bauteil_param("E", "Schaft", 210000)
        self.nachgiebigkeit_widget.set_bauteil_param("E", "freies Gewinde", 210000)
        self.nachgiebigkeit_widget.set_bauteil_param("E", "Mutter/Verschraubung", 210000)
        self.nachgiebigkeit_widget.fall.setCurrentIndex(1)
        self.nachgiebigkeit_widget.set_checkbox_states([True, True, True, True, True, False, True])
        self.nachgiebigkeit_widget.set_bauteil_param("E", "3 (z.B. Boden)", 210000)
        self.nachgiebigkeit_widget.set_bauteil_param("l", "3 (z.B. Boden)", 25)
        self.nachgiebigkeit_widget.set_bauteil_param("E", "1 (z.B. Deckel)", 100000)
        self.nachgiebigkeit_widget.set_bauteil_param("l", "1 (z.B. Deckel)", 10)
        self.nachgiebigkeit_widget.set_bauteil_param("E", "2 (z.B. Gehäuse)", 100000)
        self.nachgiebigkeit_widget.set_bauteil_param("l", "2 (z.B. Gehäuse)", 8)
        self.nachgiebigkeit_widget.set_bauteil_param("A", "3 (z.B. Boden)", 90.124)
        self.nachgiebigkeit_widget.calculate()
        self.nachgiebigkeit_widget.delta_calc()
        self.kraefte_widget.set_value("alpha_A", 1)
        self.kraefte_widget.set_value("R_z", 24)
        self.kraefte_widget.set_value("kopf_mutterauflagen", 1)
        self.kraefte_widget.set_value("trennfugen", 2)
        self.kraefte_widget.set_value("gewinde", 2)
        self.kraefte_widget.set_value("F_Kerf", 8000)
        self.kraefte_widget.set_value("F_KR", 8000)
        self.kraefte_widget.set_value("F_A", 30918)
        self.kraefte_widget.calculate()

class CustomDoubleValidator(QDoubleValidator):
    def __init__(self, bottom, top, decimals, parent=None):
        super().__init__(bottom, top, decimals, parent)
        self.setNotation(QDoubleValidator.StandardNotation)
        self.setLocale(QLocale(QLocale.German))

    def validate(self, input, pos):
        if input in ["", "-", ",", ".", "-.", "-,", "e", "E", "e-", "E-", "-e", "-E", "-e-", "-E-"]:
            return (QValidator.Intermediate, input, pos)
        modified_input = input.replace(',', '.')
        if any(modified_input.endswith(suffix) for suffix in ["e", "E", "e-", "E-", "e+", "E+"]):
            return (QValidator.Intermediate, input, pos)
        try:
            value = float(modified_input)
        except ValueError:
            return (QValidator.Invalid, input, pos)
        if self.bottom() <= value <= self.top():
            return (QValidator.Acceptable, input, pos)
        return (QValidator.Invalid, input, pos)
    
def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
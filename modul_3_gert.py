import os
from moss.ems import emsservice
import datetime as dt
import sys
import csv
import ast
import tkinter as tk
from tkinter import ttk, filedialog, scrolledtext, messagebox
import threading
from modul_einstellungen import Settings

class Modul3Gert(ttk.Frame):
    def __init__(self, parent):
        """
        Initialisiert das Modul als Frame innerhalb eines Tabs
        """
        super().__init__(parent)
        # Lade Log-Pfad aus Einstellungen
        default_log_path = Settings.get("log_dateien_path", "D:/Gert/log")
        self.Pfad_log = default_log_path
        self.running = False
        self.setup_gui()
        
    def setup_gui(self):
        """Erstellt die GUI-Komponenten"""
        # Hauptframe
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill='both', expand=True)
        
        # Konfiguriere Grid-Gewichtung
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(7, weight=1)
        
        # Benutzername
        ttk.Label(main_frame, text="Benutzername:", font=("Arial", 10)).grid(row=0, column=0, sticky=tk.W, pady=5)
        # Lade Standard-Benutzername aus Einstellungen
        default_username = Settings.get("gedis_username", "")
        self.username_var = tk.StringVar(value=default_username)
        self.username_entry = ttk.Entry(main_frame, textvariable=self.username_var, width=40)
        self.username_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=10, pady=5)
        
        # Passwort
        ttk.Label(main_frame, text="Passwort:", font=("Arial", 10)).grid(row=1, column=0, sticky=tk.W, pady=5)
        self.password_var = tk.StringVar()
        self.password_entry = ttk.Entry(main_frame, textvariable=self.password_var, show="*", width=40)
        self.password_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=10, pady=5)
        
        # Dokumente Pfad
        ttk.Label(main_frame, text="Dokumente:", font=("Arial", 10)).grid(row=2, column=0, sticky=tk.W, pady=5)
        self.path_var = tk.StringVar()
        path_frame = ttk.Frame(main_frame)
        path_frame.grid(row=2, column=1, sticky=(tk.W, tk.E), padx=10, pady=5)
        path_frame.columnconfigure(0, weight=1)
        
        self.path_entry = ttk.Entry(path_frame, textvariable=self.path_var, width=30)
        self.path_entry.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        self.browse_button = ttk.Button(path_frame, text="auswählen", command=self.browse_folder)
        self.browse_button.grid(row=0, column=1, padx=(5, 0))
        
        # Dokumenttyp Dropdown
        ttk.Label(main_frame, text="Dokumenttyp:", font=("Arial", 10)).grid(row=3, column=0, sticky=tk.W, pady=5)
        self.doctype_var = tk.StringVar(value="1. Urkataster Karten - Flurumring")
        self.doctype_combo = ttk.Combobox(main_frame, textvariable=self.doctype_var, 
                                         values=["1. Urkataster Karten - Flurumring", 
                                                "2. Urkataster Karten - Gemarkungsumring",
                                                "3. Urkataster Karten - Soldnerblattschnitt",
                                                "4. Bodenrichtwertkarten",
                                                "5. Kaufpreiskarten",
                                                "6. Kaufpreiskarteikarten"], 
                                         state="readonly", width=38)
        self.doctype_combo.grid(row=3, column=1, sticky=(tk.W, tk.E), padx=10, pady=5)
        
        # Separator
        separator = ttk.Separator(main_frame, orient='horizontal')
        separator.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=15)
        
        # Start Button (mittig)
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=5, column=0, columnspan=2, pady=5)
        
        self.start_button = ttk.Button(button_frame, text="Einrichtevorgang starten", 
                                      command=self.start_process, 
                                      style="Accent.TButton")
        self.start_button.pack()
        
        # Log Bereich
        log_label = ttk.Label(main_frame, text="Log:", font=("Arial", 10, "bold"))
        log_label.grid(row=6, column=0, columnspan=2, sticky=tk.W, pady=(10, 5))
        
        # ScrolledText für Log-Ausgabe
        self.log_text = scrolledtext.ScrolledText(main_frame, height=20, width=70, 
                                                 wrap=tk.WORD, font=("Consolas", 9))
        self.log_text.grid(row=7, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(5, 0))
        
    def browse_folder(self):
        """Öffnet einen Dialog zur Dateiauswahl"""
        file_paths = filedialog.askopenfilenames(
            title="Dokumente auswählen",
            filetypes=[("PDFA/2b-Dokumente", "*.pdf"), ("PDF Dateien", "*.pdf")]
        )
        if file_paths:
            # Setze den Ordner der ersten ausgewählten Datei als Pfad
            folder_path = os.path.dirname(file_paths[0])
            self.path_var.set(folder_path)
            
    def log_message(self, message):
        """Fügt eine Nachricht zum Log-Widget hinzu"""
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.update_idletasks()
        
    def validate_inputs(self):
        """Validiert die Benutzereingaben"""
        if not self.username_var.get():
            messagebox.showerror("Fehler", "Bitte geben Sie einen Benutzernamen ein.")
            return False
            
        if not self.password_var.get():
            messagebox.showerror("Fehler", "Bitte geben Sie ein Passwort ein.")
            return False
            
        if not self.path_var.get():
            messagebox.showerror("Fehler", "Bitte wählen Sie einen Dokumentenpfad aus.")
            return False
            
        if not os.path.isdir(self.path_var.get()):
            messagebox.showerror("Fehler", "Der angegebene Pfad existiert nicht.")
            return False
            
        return True
        
    def start_process(self):
        """Startet den Einrichteprozess in einem separaten Thread"""
        if not self.validate_inputs():
            return
            
        if self.running:
            messagebox.showwarning("Warnung", "Der Prozess läuft bereits.")
            return
            
        # Deaktiviere UI-Elemente während der Verarbeitung
        self.start_button.config(state="disabled")
        self.browse_button.config(state="disabled")
        self.username_entry.config(state="disabled")
        self.password_entry.config(state="disabled")
        self.path_entry.config(state="disabled")
        self.doctype_combo.config(state="disabled")
        
        # Starte Prozess in separatem Thread
        self.running = True
        thread = threading.Thread(target=self.run_ems_process)
        thread.daemon = True
        thread.start()
        
    def run_ems_process(self):
        """Führt den eigentlichen EMS-Prozess aus"""
        try:
            # datetime
            aktuellesDatum = dt.date.today().strftime("%d.%m.%Y")
            current_date_and_time = dt.datetime.now().strftime('%m_%d_%Y_%H_%M_%S')
            
            # ems connection
            user = self.username_var.get()
            pswd = self.password_var.get()
            system = "http://geodatenlb2.rlp/wega-ems/"
            Pfad_data = self.path_var.get()
            
            # Bestimme DOKTYP basierend auf Dropdown-Auswahl
            if self.doctype_var.get().startswith("1."):
                DOKTYP = "1"
            elif self.doctype_var.get().startswith("2."):
                DOKTYP = "2"
            elif self.doctype_var.get().startswith("3."):
                DOKTYP = "3"
            elif self.doctype_var.get().startswith("4."):
                DOKTYP = "4"
            elif self.doctype_var.get().startswith("5."):
                DOKTYP = "5"
            elif self.doctype_var.get().startswith("6."):
                DOKTYP = "6"
            else:
                DOKTYP = "1"

            self.log_message(f"Verbinde mit EMS-System als Benutzer: {user}")
            
            try:
                my_service = emsservice.Service(system, f"{user}", f"{pswd}")
                my_project = my_service.project("gdm6")
                
                # Objektklasse und Layer basierend auf DOKTYP
                if DOKTYP == "4":
                    my_objectclass = my_project.objectclass("rpborichtwt")
                    my_layer = my_objectclass.layer("rpborichtwt_lyafs")
                elif DOKTYP == "5":
                    my_objectclass = my_project.objectclass("rpkaufkartet")
                    my_layer = my_objectclass.layer("rpkaufkartet_lyafs")
                elif DOKTYP == "6":
                    my_objectclass = my_project.objectclass("rpkaufkarteikartet")
                    my_layer = my_objectclass.layer("rpkaufkarteikartet_lyafs")
                else:
                    my_objectclass = my_project.objectclass("rpurkatasterkarte")
                    my_layer = my_objectclass.layer("rpurkatasterkarte_lyafs")
                    
                self.log_message("Ems-connection ok. Starte Einrichtevorgang ...")
            except Exception as e:
                self.log_message(f"Fehler bei EMS-Verbindung: {str(e)}")
                return

            # --- Umleitung stdout für logfile
            logfile = self.Pfad_log + str(my_objectclass) + "_" + user + "_" + current_date_and_time + ".txt"
            self.log_message(f"Logfile: {logfile}")
            log = open(logfile, 'a')
            
            # Redirect stdout für Logdatei und GUI
            class LogRedirect:
                def __init__(self, widget, file):
                    self.widget = widget
                    self.file = file
                    
                def write(self, text):
                    if text.strip():  # Nur nicht-leere Zeilen
                        self.widget.insert(tk.END, text)
                        self.widget.see(tk.END)
                        self.widget.update_idletasks()
                    self.file.write(text)
                    
                def flush(self):
                    self.file.flush()
            
            old_stdout = sys.stdout
            sys.stdout = LogRedirect(self.log_text, log)
            
            # log-Header
            print(f"System: {system} - User: {user} - Datum: {current_date_and_time}\nEinrichtung gescannter {my_objectclass}")
            print(f"Pfad: {Pfad_data}")
            print(f"Log: {self.Pfad_log}\n")
            
            # lade csv-Tabelle mit den Geometrien der Gemarkungen
            dict_from_csv = {}
            if DOKTYP == "2" or DOKTYP == "4" or DOKTYP == "5" or DOKTYP == "6":
                # Gemarkungsumringe ohne Fluren
                with open('D:/Gert/gem_generalize.csv', mode='r') as inp:
                    reader = csv.reader(inp, delimiter=';')
                    dict_from_csv = {rows[0]:rows[1] for rows in reader}
            elif DOKTYP == "3":
                # Soldnerblattschnitte
                with open('D:/Gert/Soldner_gesamt.csv', mode='r') as inp:
                    reader = csv.reader(inp, delimiter=';')
                    dict_from_csv = {rows[0]:rows[1] for rows in reader}
            else:
                # Fluren + Gemarkungsgeometrien
                with open('D:/Gert/RLP_Fluren_generalize_20240628.csv', mode='r') as inp:
                    reader = csv.reader(inp, delimiter=';')
                    dict_from_csv = {rows[0]:rows[1] for rows in reader}
            # print(dict_from_csv)
            
            # Iteration durch die einzelnen Dateien; Bsp.: GNR-071007_FL-13_KURZ-EK_JAHR-1912_BLA-1_UNR-2_GNR2-1018_BC-5750-00286.pdf
            i = 0
            count = 0
            with os.scandir(Pfad_data) as root_dir:
                for path in root_dir:
                    if path.is_file():
                        i += 1
                        print(f"\n---\nDokument-Nr.: {i}")
                        print(f"Dateiname: {path.name}")
                        
                        # Entferne Dateierweiterung vor dem Parsen
                        filename_without_ext = os.path.splitext(path.name)[0]
                        d = dict(x.split("-", maxsplit=1) for x in filename_without_ext.split("_"))
                        # print(d)
                        
                        if DOKTYP == "1":
                            # Urkatasterkarte
                            GEMNR = d["GNR"] if "GNR" in d else None
                            # Stelle sicher, dass GEMNR 4-stellig ist
                            if GEMNR:
                                GEMNR = GEMNR.zfill(4)
                            
                            FLURNR = d["FL"] if "FL" in d else None
                            WEIT_FLURNR = d["weitFL"] if "weitFL" in d else None         
                            KURZFORM = d["KURZ"] if "KURZ" in d else None
                            GSB = 56
                            JAHRGANG = d["JAHR"] if "JAHR" in d else "0000"
                            BLATTNUMMER = d["BLA"] if "BLA" in d else None
                            UNTERNUMMER = d["UNR"] if "UNR" in d else None
                            ERWEITERUNG = d["ERW"] if "ERW" in d else None
                            BARCODENUMMER = d["BC"] if "BC" in d else None
                            RECHTLSTATUS = 2
                            QUALINFO = 2
                            ARCHIVIERUNG = 1
                            DOKID = GEMNR + "_" + str(FLURNR) + "_" + KURZFORM + "_" + BARCODENUMMER
                            print(f"Dokumentenname (DOKID): {DOKID}\nBarcode: {BARCODENUMMER}\nGemarkungsnummer: {GEMNR}\nFlur: {FLURNR}\nWeitere Flur: {WEIT_FLURNR}\nKurzform: {KURZFORM}\nGSB: {GSB}\nJahrgang: {JAHRGANG}\nBlattnummer: {BLATTNUMMER}\nUnternummer: {UNTERNUMMER}\nErweiterung: {ERWEITERUNG}\nRechtlicher Status: {RECHTLSTATUS}\nQualitätsinformation: {QUALINFO}\n")
                        elif DOKTYP == "2":
                            # Urkataster Karten - Gemarkungsumring
                            GEMNR = d["GNR"] if "GNR" in d else None
                            # Stelle sicher, dass GEMNR 4-stellig ist
                            if GEMNR:
                                GEMNR = GEMNR.zfill(4)
                                
                            KURZFORM = d["KURZ"] if "KURZ" in d else None
                            GSB = 56
                            JAHRGANG = d["JAHR"] if "JAHR" in d else "0000"
                            BLATTNUMMER = d["BLA"] if "BLA" in d else None
                            UNTERNUMMER = d["UNR"] if "UNR" in d else None
                            ERWEITERUNG = d["ERW"] if "ERW" in d else None
                            BARCODENUMMER = d["BC"] if "BC" in d else None
                            RECHTLSTATUS = 2
                            QUALINFO = 2
                            ARCHIVIERUNG = 1
                            DOKID = GEMNR + "_" + KURZFORM + "_" + BARCODENUMMER
                            print(f"Dokumentenname (DOKID): {DOKID}\nBarcode: {BARCODENUMMER}\nGemarkungsnummer: {GEMNR}\nKurzform: {KURZFORM}\nGSB: {GSB}\nJahrgang: {JAHRGANG}\nBlattnummer: {BLATTNUMMER}\nUnternummer: {UNTERNUMMER}\nErweiterung: {ERWEITERUNG}\nRechtlicher Status: {RECHTLSTATUS}\nQualitätsinformation: {QUALINFO}\n")
                        elif DOKTYP == "3":
                            # Urkataster Karten - Soldnerblattschnitt
                            filename_parts = filename_without_ext.split("_")
                            BLATTNUMMER = filename_parts[0] if len(filename_parts) > 0 else None
                            GEMNR = filename_parts[1] if len(filename_parts) > 1 else "0000"
                            KURZFORM = filename_parts[2] if len(filename_parts) > 2 else None
                            JAHRGANG = filename_parts[3] if len(filename_parts) > 3 else "0000"
                            
                            # Stelle sicher, dass GEMNR 4-stellig ist
                            if GEMNR != "0000":
                                GEMNR = GEMNR.zfill(4)
                            
                            # Pauschaleintragungen für Soldnerblattschnitt
                            GSB = 56
                            ERWEITERUNG = None
                            FLURNR = "0"
                            UNTERNUMMER = None
                            RECHTLSTATUS = 2
                            QUALINFO = 2
                            ARCHIVIERUNG = 1
                            DOKID = BLATTNUMMER + "_" + KURZFORM if KURZFORM else BLATTNUMMER
                            print(f"Dokumentenname (DOKID): {DOKID}\nBlattnummer: {BLATTNUMMER}\nGemarkungsnummer: {GEMNR}\nKurzform: {KURZFORM}\nGSB: {GSB}\nJahrgang: {JAHRGANG}\nFlur: {FLURNR}\nUnternummer: {UNTERNUMMER}\nErweiterung: {ERWEITERUNG}\nRechtlicher Status: {RECHTLSTATUS}\nQualitätsinformation: {QUALINFO}\nArchivierung: {ARCHIVIERUNG}\n")
                        elif DOKTYP == "4":
                            # Bodenrichtwertkarten
                            GEMNR = d["GNR"] if "GNR" in d else None
                            # Stelle sicher, dass GEMNR 4-stellig ist
                            if GEMNR:
                                GEMNR = GEMNR.zfill(4)
                                
                            KURZFORM = d["KURZ"] if "KURZ" in d else "BRW"
                            JAHRGANG = d["JAHR"] if "JAHR" in d else "0000"
                            ARCHIVIERUNG = 1
                            DOKID = GEMNR + "_" + JAHRGANG + "_" + KURZFORM
                            print(f"Dokumentenname (DOKID): {DOKID}\nGemarkungsnummer: {GEMNR}\nKurzform: {KURZFORM}\nJahrgang: {JAHRGANG}\nArchivierung: {ARCHIVIERUNG}\n")
                        elif DOKTYP == "5":
                            # Kaufpreiskarten
                            GEMNR = d["GNR"] if "GNR" in d else None
                            # Stelle sicher, dass GEMNR 4-stellig ist
                            if GEMNR:
                                GEMNR = GEMNR.zfill(4)
                                
                            KURZFORM = d["KURZ"] if "KURZ" in d else "KPK"
                            JAHRGANG = d["JAHR"] if "JAHR" in d else "0000"
                            ARCHIVIERUNG = 1
                            DOKID = GEMNR + "_" + JAHRGANG + "_" + KURZFORM
                            print(f"Dokumentenname (DOKID): {DOKID}\nGemarkungsnummer: {GEMNR}\nKurzform: {KURZFORM}\nJahrgang: {JAHRGANG}\nArchivierung: {ARCHIVIERUNG}\n")
                        elif DOKTYP == "6":
                            # Kaufpreiskarteikarten
                            GEMNR = d["GNR"] if "GNR" in d else None
                            # Stelle sicher, dass GEMNR 4-stellig ist
                            if GEMNR:
                                GEMNR = GEMNR.zfill(4)
                                
                            KURZFORM = d["KURZ"] if "KURZ" in d else "KKK"
                            JAHRGANG = d["JAHR"] if "JAHR" in d else "0000"
                            ARCHIVIERUNG = 1
                            DOKID = GEMNR + "_" + JAHRGANG + "_" + KURZFORM
                            print(f"Dokumentenname (DOKID): {DOKID}\nGemarkungsnummer: {GEMNR}\nKurzform: {KURZFORM}\nJahrgang: {JAHRGANG}\nArchivierung: {ARCHIVIERUNG}\n")

# ...existing code bis zur Dateiverarbeitung...

                        if DOKTYP == "2" or DOKTYP == "4" or DOKTYP == "5" or DOKTYP == "6":
                            # Gemarkungsumring-Verarbeitung (für alle vier Dokumenttypen gleich)
                            print(f"Gemarkungsnummer: {GEMNR}")
                            geometry = {}
                            
                            # Normalisiere GEMNR für CSV-Lookup (entferne führende Nullen)
                            gemnr_normalized = GEMNR.lstrip('0') if GEMNR else None
                            print(f"Normalisierte Gemarkungsnummer für CSV-Lookup: {gemnr_normalized}")
                            
                            if gemnr_normalized and gemnr_normalized in dict_from_csv:
                                geom_exist = "ja"
                                print(f"GEMNR vorhanden? {geom_exist}")
                                geometry = {"rings":ast.literal_eval(dict_from_csv[gemnr_normalized]),"spatialReference":{"wkid":25832}}
                            else:
                                geom_exist = "nein"
                                print(f"GEMNR vorhanden? {geom_exist} -> überspringe Dokument")
                                continue
                        elif DOKTYP == "3":
                            # Soldnerblattschnitt-Verarbeitung
                            print(f"Blattnummer: {BLATTNUMMER}")
                            geometry = {}
                            
                            if BLATTNUMMER and BLATTNUMMER in dict_from_csv:
                                geom_exist = "ja"
                                print(f"Blattnummer vorhanden? {geom_exist}")
                                # Soldner-Koordinatensystem (keine WKID bekannt, verwende Standard)
                                geometry = {"rings":[ast.literal_eval(dict_from_csv[BLATTNUMMER])],"spatialReference":{"wkid":25832}}
                            else:
                                geom_exist = "nein"
                                print(f"Blattnummer vorhanden? {geom_exist} -> überspringe Dokument")
                                continue
                        else:
                            # Flur-Verarbeitung (DOKTYP == "1")
                            GEMNR_FLURNR = GEMNR + "_" + FLURNR
                            print(f"Gemarkungsnummer_Flur: {GEMNR_FLURNR}")
                            
                            geom_raw = []
                            
                            if GEMNR_FLURNR in dict_from_csv:
                                geom_exist = "ja"
                                print(f"GEMNR_FLURNR vorhanden? {geom_exist}")
                                print(dict_from_csv[GEMNR_FLURNR])
                                entry = dict_from_csv[GEMNR_FLURNR]
                                geom_raw.append(ast.literal_eval(dict_from_csv[GEMNR_FLURNR]))
                                if WEIT_FLURNR is None:
                                    print("keine weiteren Fluren")
                                else:
                                    # Weitere Fluren (ABER gleiche Gemarkung)
                                    print("weitere Fluren vorhanden") 
                                    print(f"weitFL = {WEIT_FLURNR}")
                                    ANZ_WEIT_FLURNR = WEIT_FLURNR.count("-") + 1
                                    print(f"Anzahl weitere Fluren: {ANZ_WEIT_FLURNR}")      
                                    # Analyse
                                    fl_split = WEIT_FLURNR.split("-")
                                    for j in range(ANZ_WEIT_FLURNR):
                                        print(f"{j+1}. weitere Flur: {fl_split[j]}")
                                        GEMNR_WEIT_FLURNR = GEMNR + "_" + fl_split[j]
                                        if GEMNR_WEIT_FLURNR in dict_from_csv:
                                            print(f"{GEMNR_WEIT_FLURNR} in csv vorhanden!")
                                            geom_raw.append(ast.literal_eval(dict_from_csv[GEMNR_WEIT_FLURNR]))
                                        else:
                                            print(f"{GEMNR_WEIT_FLURNR} in csv nicht vorhanden!")
                                geom_raw_str = str(geom_raw)
                                # Flure, die Multipolygone sind, werden als List in List appendet, d. h. mit runden Klammern, diese müssen entfernt werden
                                geom_raw_str = geom_raw_str.replace("(", "")
                                geom_raw_str = geom_raw_str.replace(")", "")
                                print(f"RAW: {geom_raw_str}")
                                geometry = {"rings":ast.literal_eval(geom_raw_str),"spatialReference":{"wkid":25832}}
                            else:
                                geom_exist = "nein"
                                print(f"GEMNR_FLURNR vorhanden? {geom_exist} -> überspringe Dokument")
                                continue
                        
                        if DOKTYP == "2":
                            feature = [{"geometry":geometry,"attributes":{"DOKID":DOKID,"EINRICHTDATUM":aktuellesDatum,"GEMNR":GEMNR,"KURZFORM":KURZFORM,"GSB":GSB,"JAHRGANG":JAHRGANG,"BLATTNUMMER":BLATTNUMMER,"UNTERNUMMER":UNTERNUMMER,"ERWEITERUNG":ERWEITERUNG,"RECHTLSTATUS":RECHTLSTATUS,"QUALINFO":QUALINFO,"ARCHIVIERUNG":ARCHIVIERUNG},"spatialReference":{"wkid":25832}}]
                        elif DOKTYP == "3":
                            feature = [{"geometry":geometry,"attributes":{"DOKID":DOKID,"EINRICHTDATUM":aktuellesDatum,"GEMNR":GEMNR,"FLURNR":FLURNR,"KURZFORM":KURZFORM,"GSB":GSB,"JAHRGANG":JAHRGANG,"BLATTNUMMER":BLATTNUMMER,"UNTERNUMMER":UNTERNUMMER,"ERWEITERUNG":ERWEITERUNG,"RECHTLSTATUS":RECHTLSTATUS,"QUALINFO":QUALINFO,"ARCHIVIERUNG":ARCHIVIERUNG},"spatialReference":{"wkid":25832}}]
                        elif DOKTYP == "4":
                            feature = [{"geometry":geometry,"attributes":{"ARCHIVIERUNG":ARCHIVIERUNG,"EINRICHTDATUM":aktuellesDatum,"GEMNR":GEMNR,"JAHRGANG":JAHRGANG},"spatialReference":{"wkid":25832}}]
                        elif DOKTYP == "5":
                            feature = [{"geometry":geometry,"attributes":{"ARCHIVIERUNG":ARCHIVIERUNG,"EINRICHTDATUM":aktuellesDatum,"GEMNR":GEMNR,"JAHRGANG":JAHRGANG},"spatialReference":{"wkid":25832}}]
                        elif DOKTYP == "6":
                            feature = [{"geometry":geometry,"attributes":{"ARCHIVIERUNG":ARCHIVIERUNG,"EINRICHTDATUM":aktuellesDatum,"GEMNR":GEMNR,"JAHRGANG":JAHRGANG},"spatialReference":{"wkid":25832}}]
                        else:
                            feature = [{"geometry":geometry,"attributes":{"DOKID":DOKID,"EINRICHTDATUM":aktuellesDatum,"GEMNR":GEMNR,"FLURNR":FLURNR,"KURZFORM":KURZFORM,"GSB":GSB,"JAHRGANG":JAHRGANG,"BLATTNUMMER":BLATTNUMMER,"UNTERNUMMER":UNTERNUMMER,"ERWEITERUNG":ERWEITERUNG,"RECHTLSTATUS":RECHTLSTATUS,"QUALINFO":QUALINFO,"ARCHIVIERUNG":ARCHIVIERUNG},"spatialReference":{"wkid":25832}}]
                        print(f"Das ist der neue Riss mit geometry und attributes:\n{feature}\n")
                        
                        # add_feature Prüfung erfolgreich ja/nein?
                        is_add_feat = False
                        result_add_feat = my_layer.add_features(feature)
                        print(result_add_feat)
                        ihn_result_add_feat = result_add_feat["addResults"]
                        if ihn_result_add_feat[0]["success"] == True:
                            is_add_feat = True
                        print(f"Add Feature: {is_add_feat}")
                        
                        # add attachment - 1) Abfrage, um an die feature_id zu gelangen
                        if DOKTYP == "2":
                            query_sachdaten = f"EINRICHTDATUM='{aktuellesDatum}' AND GEMNR='{GEMNR}' AND DOKID='{DOKID}' AND JAHRGANG='{JAHRGANG}'"
                        elif DOKTYP == "3":
                            query_sachdaten = f"EINRICHTDATUM='{aktuellesDatum}' AND GEMNR='{GEMNR}' AND FLURNR='{FLURNR}' AND DOKID='{DOKID}' AND JAHRGANG='{JAHRGANG}'"
                        elif DOKTYP == "4":
                            query_sachdaten = f"EINRICHTDATUM='{aktuellesDatum}' AND GEMNR='{GEMNR}' AND JAHRGANG='{JAHRGANG}'"
                        elif DOKTYP == "5":
                            query_sachdaten = f"EINRICHTDATUM='{aktuellesDatum}' AND GEMNR='{GEMNR}' AND JAHRGANG='{JAHRGANG}'"
                        elif DOKTYP == "6":
                            query_sachdaten = f"EINRICHTDATUM='{aktuellesDatum}' AND GEMNR='{GEMNR}' AND JAHRGANG='{JAHRGANG}'"
                        else:
                            query_sachdaten = f"EINRICHTDATUM='{aktuellesDatum}' AND GEMNR='{GEMNR}' AND FLURNR='{FLURNR}' AND DOKID='{DOKID}' AND JAHRGANG='{JAHRGANG}'"

                        feature_query = my_layer.query(where=query_sachdaten)
                        anzahl_treffer = len(feature_query)
                        print(f"Die Abfrage ergibt {anzahl_treffer} Treffer")
                        
                        # 2) Check ob query eindeutig, d. h. anzahl_treffer = 1
                        if anzahl_treffer == 1:
                            print(f"Anzahl Treffer nach Query = {anzahl_treffer} -> Zuordnung Feature eindeutig.")
                            query_output = list(feature_query.resolve(with_catalog=True))
                            ID = query_output[0]['features'][0]['attributes']['ID']
                            file_path = Pfad_data + '\\' + path.name
                            print(f"Füge folgende Datei dem Feature mit der ID {ID} hinzu:\n{file_path}")
                            
                            # Prüfung erfolgreich ja/nein?
                            is_add_att = False
                            result_add_att = my_layer.add_attachment(feature_id=ID,app_type='master',file_path=file_path)
                            print(result_add_att)
                            ihn_result_add_att = result_add_att["addAttachmentResult"]
                            if ihn_result_add_att["success"] == True:
                                is_add_att = True
                                os.rename(Pfad_data + '\\' + path.name, Pfad_data + '\\' + 'ok__' + path.name)
                            print(f"Add Attachment: {is_add_att}")
                            
                            count += 1
                            
                        else:
                            print(f"Anzahl Treffer nach Query = {anzahl_treffer} -> Zuordnung Feature nicht eindeutig. Bitte überprüfen!")
                        print("\n########")
                        
            print(f"\n###############\nZusammenfassung:\n{count} / {i} {my_objectclass} im Pfad {Pfad_data} auf {system} {my_project} eingerichtet.")
            
            # --- Umleitung stdout für logfile zurückstellen
            sys.stdout = old_stdout
            log.close()
            
            my_service.close()
            
            #input(f"Process complete. Please check log-File {logfile}. Press RETURN to exit")
            
            self.log_message(f"\nProzess abgeschlossen. Log-Datei: {logfile}")
            
        except Exception as e:
            self.log_message(f"\nFehler beim Ausführen: {str(e)}")
            if 'old_stdout' in locals():
                sys.stdout = old_stdout
            
        finally:
            # UI-Elemente wieder aktivieren
            self.after(0, self.enable_ui_elements)
            self.running = False
            
    def enable_ui_elements(self):
        """Aktiviert die UI-Elemente nach Prozessende"""
        self.start_button.config(state="normal")
        self.browse_button.config(state="normal")
        self.username_entry.config(state="normal")
        self.password_entry.config(state="normal")
        self.path_entry.config(state="normal")
        self.doctype_combo.config(state="normal")

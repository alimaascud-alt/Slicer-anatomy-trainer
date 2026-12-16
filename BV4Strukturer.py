# -*- coding: utf-8 -*-
"""
BV4 Strukturer - 3D Slicer-modul för att öva på neuroanatomiska strukturer.

- Logga in på ett konto. Allt du gör sparas automatiskt i sessioner.
- Välj bild (dataset) överst och bläddra mellan dem. Varje markering hör till
  det dataset den lades ut i, eftersom dataseten inte ligger i samma koordinater.
- Klicka på ett strukturnamn och sedan i en vy för att lägga ut markeringen.
  Klicka på namnet igen för att flytta den.
"""
import datetime
import json
import os
import re
import sys
import threading
import urllib.error
import urllib.request
import uuid

import ctk
import qt
import slicer
import vtk
from slicer.ScriptedLoadableModule import (
    ScriptedLoadableModule,
    ScriptedLoadableModuleWidget,
)
from slicer.util import VTKObservationMixin

STRUKTURER = json.loads(r'''{
 "Modul 1–2": {
  "Cortex cerebri": [
   "Operculum temporale",
   "Lamina terminalis",
   "sulcus parietooccipitalis",
   "cortex visualis primarius (area 17)",
   "sulcus frontalis superior",
   "sulcus frontalis inferior",
   "sulcus temporalis superior",
   "sulcus temporalis inferior",
   "sulcus corporis callosi",
   "cortex auditorius primarius (areae 41,42)",
   "cortex somatosensorius primarius (areae 3,1,2)",
   "gyri temporales transversi",
   "Gyrus rectus",
   "cortex orbitofrontalis",
   "Cortex piriformis",
   "Fissura longitudinalis cerebri",
   "Gyrus angularis",
   "Gyrus cinguli",
   "Gyrus parahippocampalis",
   "Gyrus postcentralis",
   "gyrus temporalis inferior",
   "gyrus temporalis superior",
   "Lobus frontalis",
   "Lobus insularis",
   "lobus limbicus",
   "Lobus occipitalis",
   "Lobus parietalis",
   "Lobus temporalis",
   "Planum temporale",
   "sulcus calcarinus",
   "Sulcus centralis",
   "sulcus intraparietalis",
   "Sulcus lateralis",
   "gyrus lingualis",
   "Cuneus",
   "Praecuneus",
   "Sulcus cinguli",
   "sulcus collateralis",
   "gyrus fusiformis / occipitotemporalis",
   "Sulcus occipitotemporalis",
   "Sulcus olfactorius",
   "Stria genari",
   "Operculum frontale",
   "Operculum parietale",
   "Sulcus precentralis",
   "sulcus postcentralis"
  ],
  "Cranial Nerves": [
   "Chiasma opticum",
   "Tractus opticus",
   "n. oculomotorius",
   "Bulbus olfactorius",
   "n. abducens",
   "n. accessorius",
   "n. facialis",
   "n. glossopharyngeus",
   "n. hypoglossus",
   "n. olfactorius",
   "n. opticus",
   "n. trigeminus",
   "n. trochlearis",
   "n. vagus",
   "n. vestibulocochlearis",
   "Tractus olfactorius"
  ],
  "Deep nuclei": [
   "Corpus geniculatum laterale",
   "Corpus geniculatum mediale",
   "Hippocampus",
   "Amygdala",
   "Globus pallidus externus",
   "Globus pallidus internus"
  ],
  "Ventricles": [
   "Septum pellucidum",
   "aqueductus cerebri/mesencephali",
   "foramen interventriculare",
   "foramen Monroi",
   "plexus choroideus",
   "ventriculus quartus",
   "ventriculus tertius",
   "Ventriculus lateralis",
   "ventriculus lateralis cornu frontale",
   "ventriculus lateralis cornu occipitale",
   "ventriculus lateralis cornu temporale",
   "apertura lateralis ventriculi quarti",
   "Foramen Luschka",
   "apertura mediana ventriculi quarti",
   "Foramen Magendie"
  ],
  "Diencephalon": [
   "Nucleus reticularis thalami",
   "Corpus mamillare",
   "Hypothalamus",
   "Infundibulum",
   "Thalamus",
   "sulcus hypothalamicus"
  ],
  "Medulla oblongata": [
   "tegmentum medullae oblongatae",
   "decussatio lemnisci medialis",
   "fasciculus cuneatus",
   "fasciculus gracilis",
   "tuberculum cuneatum",
   "tuberculum gracile",
   "Area postrema",
   "Obex"
  ],
  "Mesencephalon": [
   "Corpora quadrigemina",
   "Tectum mesencephali",
   "Tegmentum mesencephali",
   "Substantia grisea centralis (PAG)",
   "Colliculus inferior",
   "Colliculus superior",
   "Fossa interpeduncularis"
  ],
  "White matter": [
   "Radiatio optica",
   "lemniscus medialis",
   "lemniscus lateralis",
   "radiatio acustica",
   "commissura anterior",
   "Corpus callosum",
   "capsula interna"
  ],
  "Cerebellum": [
   "cortex cerebelli",
   "hemispherium cerebelli",
   "fissura prima"
  ],
  "Meninges": [
   "cavum subarachnoideum",
   "spatium epidurale",
   "spatium subdurale",
   "cisterna interpeduncularis",
   "arachnoidea mater",
   "Dura mater",
   "falx cerebri",
   "Granulationes arachnoideae",
   "pia mater",
   "tentorium cerebelli",
   "Cisterna magna"
  ],
  "Pons": [
   "nuclei pontis",
   "colliculus facialis",
   "Fossa rhomboidea"
  ],
  "Region": [
   "telencephalon",
   "prosencephalon / rhombencephalon",
   "metencephalon / myelencephalon",
   "Medulla oblongata",
   "Pons",
   "Mesencephalon",
   "Cerebellum",
   "Cerebrum",
   "Diencephalon",
   "Basal ganglia",
   "truncus encephali"
  ],
  "Spinal cord": [
   "sulcus medianus posterior",
   "Cornu posterius medullae spinalis",
   "Medulla spinalis",
   "ganglion sensorium nervi spinalis",
   "Tractus spinothalamicus anterior",
   "Tractus spinothalamicus lateralis"
  ],
  "Blood vessels": [
   "a. basilaris",
   "a. carotis interna",
   "a. cerebelli inferior anterior",
   "a. cerebelli inferior posterior",
   "a. cerebelli superior",
   "a. communicans anterior",
   "a. communicans posterior",
   "a. vertebralis",
   "a. meningea media",
   "a. cerebri anterior",
   "a. cerebri media",
   "a. cerebri posterior"
  ]
 },
 "Modul 3": {
  "Blood vessels": [
   "a. basilaris",
   "a. lenticulostriatae laterales",
   "a. cerebri anterior (A1)",
   "a. cerebri anterior (A2)",
   "a. cerebri anterior (A3)",
   "a. cerebri anterior (A4)",
   "a. cerebri anterior (A5)",
   "a. cerebri media (M1)",
   "a. cerebri media (M2)",
   "a. cerebri media (M3)",
   "a. cerebri media (M4)",
   "a. cerebri posterior (P1)",
   "a. cerebri posterior (P2)",
   "a. cerebri posterior (P3)",
   "a. cerebri posterior (P4)",
   "circulus arteriosus cerebri",
   "vv. cerebri superiores",
   "v. jugularis interna",
   "a. striata longa",
   "a. carotis interna",
   "a. cerebelli inferior anterior",
   "a. cerebelli inferior posterior",
   "a. cerebelli superior",
   "a. communicans anterior",
   "a. communicans posterior",
   "a. vertebralis",
   "confluens sinuum",
   "Sinus rectus",
   "sinus sagittalis superior",
   "sinus sigmoideus",
   "a. choroidea anterior",
   "a. meningea media",
   "a. pericallosa",
   "a. callosomarginalis",
   "sinus transversus",
   "a. ophthalmica",
   "sinus petrosus superior",
   "sinus petrosus inferior",
   "sinus cavernosus",
   "v. basalis",
   "v. cerebri magna",
   "v. cerebri interna",
   "v. cerebri media superficialis",
   "sinus sagittalis inferior",
   "v. emissaria",
   "v. anastomotica superior",
   "v. Trolard",
   "v. anastomotica inferior",
   "v. Labbé",
   "a. cerebri anterior",
   "a. cerebri media",
   "a. cerebri posterior"
  ],
  "Cerebellum": [
   "Pedunculus cerebellaris superior",
   "lobus flocculonodularis",
   "arbor vitae",
   "Tonsilla",
   "Fissura posterior superior/ postclivalis",
   "Flocculus",
   "hemispherium cerebelli",
   "lobus anterior cerebelli",
   "lobus posterior cerebelli",
   "pedunculus cerebellaris inferior",
   "pedunculus cerebellaris medius",
   "Vermis",
   "Nucleus dentatus",
   "fissura prima",
   "fissura horizontalis",
   "Nodulus"
  ],
  "Cortex cerebri": [
   "Gyrus frontalis medialis",
   "Polus frontalis",
   "Polus occipitalis",
   "Polus temporalis",
   "Lobulus paracentralis",
   "area premotoria / area motoria supplementaria",
   "gyri orbitales",
   "area oculomotoria frontalis (area 8)",
   "cortex motorius primarius (area 4)",
   "gyrus frontalis inferior",
   "gyrus frontalis medius",
   "gyrus frontalis superior",
   "Gyrus precentralis",
   "Gyrus supramarginalis",
   "gyrus temporalis medius",
   "Gyrus subcallosus",
   "Cortex prefrontalis",
   "lobulus parietalis superior",
   "lobulus parietalis inferior",
   "Operculum frontale",
   "Operculum parietale",
   "Sulcus precentralis",
   "sulcus postcentralis",
   "sulcus paracentralis",
   "Substantia perforata anterior",
   "Sulcus marginalis",
   "Incisura preoccipitalis"
  ],
  "Mesencephalon": [
   "crus cerebri",
   "pedunculus cerebri",
   "nucleus ruber",
   "Substantia nigra",
   "Area tegmentalis ventralis (VTA)",
   "Substantia perforata posterior"
  ],
  "Spinal cord": [
   "a. spinalis anterior",
   "a. spinalis posterior",
   "Cornu laterale medullae spinalis",
   "cauda equina",
   "Cornu anterius medullae spinalis",
   "fissura mediana anterior medullae spinalis",
   "conus medullaris",
   "funiculus posterior",
   "funiculus anterior",
   "Intumescentia cervicalis",
   "Intumescentia lumbosacralis",
   "canalis centralis",
   "Ligamentum denticulatum",
   "filum terminale",
   "Tractus corticospinalis lateralis",
   "Tractus corticospinalis anterior",
   "Tractus spinocerebellaris anterior",
   "Tractus spinocerebellaris posterior",
   "Tractus reticulospinalis",
   "Tractus hypothalamospinalis",
   "Tractus vestibulospinalis"
  ],
  "Deep nuclei": [
   "Striatum",
   "Nucleus accumbens",
   "Putamen",
   "Claustrum",
   "nucleus subthalamicus",
   "Nucleus lentiformis",
   "nucleus caudatus",
   "nucleus caudatus caput",
   "nucleus caudatus corpus",
   "nucleus caudatus cauda"
  ],
  "White matter": [
   "fasciculus longitudinalis medialis",
   "Radix anterior",
   "capsula extrema",
   "capsula externa",
   "pyramis medullae oblongatae",
   "ramus communicans albus",
   "ramus communicans griseus",
   "radix posterior",
   "Truncus sympathicus",
   "Centrum semiovale",
   "commissura posterior",
   "corona radiata",
   "Capsula interna, genu",
   "Capsula interna, crus posterius",
   "Capsula interna, crus anterius",
   "Corpus callosum splenium",
   "Corpus callosum genu",
   "Corpus callosum corpus/truncus",
   "Corpus callosum rostrum"
  ],
  "Eye": [
   "m. rectus inferior",
   "m. rectus superior",
   "m. rectus lateralis",
   "m. rectus medialis",
   "m. obliquus inferior",
   "m. obliquus superior"
  ],
  "Pons": [
   "basis pontis",
   "Tegmentum pontis"
  ]
 },
 "Modul 4": {
  "Blood vessels": [
   "a. basilaris"
  ],
  "Deep nuclei": [
   "gyrus dentatus",
   "substantia innominata",
   "Pes hippocampi"
  ],
  "Cortex cerebri": [
   "area Broca",
   "area Wernicke",
   "Uncus"
  ],
  "Diencephalon": [
   "epithalamus",
   "hypophysis",
   "Habenula",
   "Adhesio interthalamica",
   "Pulvinar",
   "stria medullaris thalami",
   "glandula pinealis",
   "Eminentia mediana",
   "Tuber cinereum",
   "Lamina medullaris interna thalami"
  ],
  "Pons": [
   "striae medullares ventriculi quarti",
   "Nucleus caeruleus / Locus coeruleus",
   "Eminentia medialis",
   "Sulcus medianus"
  ],
  "Medulla oblongata": [
   "oliva"
  ],
  "Mesencephalon": [
   "nucleus raphes dorsalis"
  ],
  "Spinal cord": [
   "funiculus lateralis"
  ],
  "White matter": [
   "Fornix",
   "Fimbria",
   "Fasciculus longitudinalis superior",
   "Fasciculus longitudinalis inferior",
   "cingulum",
   "Fasciculus uncinatus",
   "fasciculus arcuatus"
  ]
 }
}''')

NAME_ROLE = qt.Qt.UserRole
CAT_ROLE = qt.Qt.UserRole + 1
ATTR_MODUL = "BV4.modul"
ATTR_BILD = "BV4.bild"
ATTR_SPAR = "BV4.spar"  # extra punkter för en struktur (följ/rita) ligger i en egen lista utan namn
NO_IMAGE = "(ingen bild)"
MAX_TRACE = 200  # max punkter per struktur och bild i följ-läget
DRAW_STEP_MM = 2.0  # avstånd mellan punkter när man ritar
UPDATE_URL = "https://raw.githubusercontent.com/alimaascud-alt/Slicer-anatomy-trainer/main/BV4Strukturer.py"

# Anonym statistik: markeringarna skickas till kursens databas. Nyckeln är publik och får bara
# anropa funktionen spara_val (skriva). Den kan inte läsa något, och facit finns inte där.
STAT_URL = "https://ztbxyhimewywcfohlmtr.supabase.co"
STAT_KEY = "sb_publishable_42xXUwTqMCZHqzLffXXKdw_RvTuOKYH"  # publik nyckel, får bara anropa spara_val
STAT_VERSION = 1


def statistikPa(folder):
    return bool(STAT_URL and STAT_KEY) and not os.path.exists(os.path.join(folder, "ingen_statistik"))


def skickaStatistik(rows):
    """Skickar sessioner anonymt i bakgrunden. Fel ignoreras, nästa sparning försöker igen."""
    def run():
        for row in rows:
            try:
                req = urllib.request.Request(
                    STAT_URL.rstrip("/") + "/rest/v1/rpc/spara_val",
                    data=json.dumps(row).encode("utf-8"),
                    headers={"apikey": STAT_KEY, "Authorization": "Bearer " + STAT_KEY,
                             "Content-Type": "application/json"},
                    method="POST")
                urllib.request.urlopen(req, timeout=15).read()
            except Exception as e:
                print("BV4: kunde inte skicka statistik (%s)" % e)
                if not isinstance(e, urllib.error.HTTPError):
                    return  # nätverksfel: försök igen vid nästa sparning
    threading.Thread(target=run, daemon=True).start()


UPDATE_STATE = {"ny": False, "kontroller": 0}
CHECK_INTERVAL_MS = 30 * 60 * 1000  # leta efter ny version var 30:e minut medan Slicer är öppet


def scheduleUpdateCheck(delay_ms):
    qt.QTimer.singleShot(delay_ms, startUpdateCheck)


def startUpdateCheck():
    UPDATE_STATE["kontroller"] = 0
    threading.Thread(target=autoUpdate, args=(os.path.abspath(__file__),), daemon=True).start()
    qt.QTimer.singleShot(2000, reloadWhenUpdated)


def reloadWhenUpdated():
    """Körs i huvudtråden med timer: laddar om modulen när en ny version har hämtats,
    så att en enda start av Slicer räcker. Väntar om man håller på att placera."""
    UPDATE_STATE["kontroller"] += 1
    if not UPDATE_STATE["ny"]:
        if UPDATE_STATE["kontroller"] < 60:  # nedladdningen tar sekunder; vänta högst 2 minuter
            qt.QTimer.singleShot(2000, reloadWhenUpdated)
        else:
            scheduleUpdateCheck(CHECK_INTERVAL_MS)
        return
    widget = getattr(slicer.modules, "BV4StrukturerWidget", None)
    busy = qt.QApplication.activeModalWidget() is not None  # t.ex. en öppen fildialog
    if busy or (widget is not None and (getattr(widget, "pendingName", None) or getattr(widget, "loadingSession", False))):
        qt.QTimer.singleShot(2000, reloadWhenUpdated)  # vänta tills placeringen är klar
        return
    UPDATE_STATE["ny"] = False
    try:
        if widget is not None:
            widget.flushSave()
            slicer.bv4ReloadState = widget.reloadState()
        slicer.util.reloadScriptedModule("BV4Strukturer")
        print("BV4 Strukturer: uppdaterad till senaste versionen.")
    except Exception as e:
        print("BV4 Strukturer: kunde inte ladda om (%s). Starta om Slicer." % e)
    # fortsätt leta i den nya versionen (eller i den här om omladdningen misslyckades)
    new = sys.modules.get("BV4Strukturer")
    getattr(new, "scheduleUpdateCheck", scheduleUpdateCheck)(CHECK_INTERVAL_MS)


def autoUpdate(path):
    """Hämtar senaste versionen från GitHub i bakgrunden. Gäller från nästa start av Slicer.
    Lägg en fil som heter ingen_autouppdatering i modulmappen för att stänga av."""
    try:
        folder = os.path.dirname(path)
        if any(os.path.exists(os.path.join(folder, n)) for n in ("ingen_autouppdatering", ".git")):
            return  # avstängd, eller klonad med git (då gäller git pull)
        new = urllib.request.urlopen(UPDATE_URL, timeout=20).read()
        with open(path, "rb") as f:
            if f.read() == new:
                return
        compile(new, path, "exec")  # skriv aldrig över med en trasig fil
        if b"class BV4StrukturerWidget" not in new:
            return
        tmp = path + ".ny"
        with open(tmp, "wb") as f:
            f.write(new)
        os.replace(tmp, path)
        UPDATE_STATE["ny"] = True
        print("BV4 Strukturer: ny version hämtad, laddar om modulen.")
    except Exception as e:
        print("BV4 Strukturer: kunde inte söka efter uppdatering (%s)" % e)


class BV4Strukturer(ScriptedLoadableModule):
    def __init__(self, parent):
        ScriptedLoadableModule.__init__(self, parent)
        parent.title = "BV4 Strukturer"
        parent.categories = ["BV4"]
        parent.dependencies = []
        parent.contributors = ["Slicer-anatomy-trainer"]
        parent.helpText = (
            "Logga in, välj bild och klicka på en struktur i listan och sedan i en vy "
            "för att lägga ut en markering. Klicka på namnet igen för att flytta den. "
            "Dubbelklick hoppar till markeringen. Allt sparas automatiskt i sessioner."
        )
        parent.acknowledgementText = "Strukturlistan är inbäddad i modulen."
        startUpdateCheck()


class BV4StrukturerWidget(ScriptedLoadableModuleWidget, VTKObservationMixin):
    def __init__(self, parent=None):
        ScriptedLoadableModuleWidget.__init__(self, parent)
        VTKObservationMixin.__init__(self)
        self.pendingName = None
        self.pendingCategory = None
        self.observedNode = None
        self.user = None
        self.session = None
        self.loadingSession = False
        self.saveTimer = None
        self.shortcuts = []
        self.drawTags = []  # (interactor, tag) för rit-läget
        self.drawing = False
        self.lastDrawRas = None

    # ================================================================== UI
    def setup(self):
        ScriptedLoadableModuleWidget.setup(self)

        self.saveTimer = qt.QTimer()
        self.saveTimer.setSingleShot(True)
        self.saveTimer.setInterval(800)
        self.saveTimer.connect("timeout()", self.saveSession)

        # ---- Konto och sessioner
        accBox = ctk.ctkCollapsibleButton()
        accBox.text = "Konto och sessioner"
        self.layout.addWidget(accBox)
        acc = qt.QVBoxLayout(accBox)

        self.loginRow = qt.QWidget()
        lr = qt.QHBoxLayout(self.loginRow)
        lr.setContentsMargins(0, 0, 0, 0)
        lr.addWidget(qt.QLabel("Konto:"))
        self.userCombo = qt.QComboBox()
        self.userCombo.editable = True
        self.userCombo.toolTip = "Välj ditt konto eller skriv ett nytt namn"
        lr.addWidget(self.userCombo, 1)
        self.loginButton = qt.QPushButton("Logga in")
        lr.addWidget(self.loginButton)
        acc.addWidget(self.loginRow)

        self.userRow = qt.QWidget()
        ur = qt.QHBoxLayout(self.userRow)
        ur.setContentsMargins(0, 0, 0, 0)
        self.userLabel = qt.QLabel("")
        ur.addWidget(self.userLabel, 1)
        self.sceneButton = qt.QPushButton("Datafil ...")
        self.sceneButton.toolTip = "Välj vilken scen (.mrml/.mrb) med dina dataset som laddas när du loggar in"
        ur.addWidget(self.sceneButton)
        self.logoutButton = qt.QPushButton("Logga ut")
        ur.addWidget(self.logoutButton)
        acc.addWidget(self.userRow)

        if statistikPa(os.path.dirname(os.path.abspath(__file__))):
            note = qt.QLabel("<small>Dina markeringar skickas anonymt (utan namn) till kursens databas "
                             "för statistik. Du får inget facit eller rättning tillbaka.</small>")
            note.setWordWrap(True)
            acc.addWidget(note)

        self.sessionTree = qt.QTreeWidget()
        self.sessionTree.setHeaderLabels(["Session", "Bilder"] + [m.replace("Modul ", "M") for m in STRUKTURER])
        self.sessionTree.setRootIsDecorated(False)
        self.sessionTree.setMinimumHeight(70)
        self.sessionTree.setMaximumHeight(110)
        self.sessionTree.header().setSectionResizeMode(0, qt.QHeaderView.ResizeToContents)
        self.sessionTree.header().setSectionResizeMode(1, qt.QHeaderView.Stretch)
        acc.addWidget(self.sessionTree)

        sr = qt.QHBoxLayout()
        self.newSessionButton = qt.QPushButton("Ny session")
        self.openSessionButton = qt.QPushButton("Öppna")
        self.openSessionButton.toolTip = "Öppna vald session (dubbelklick fungerar också)"
        self.deleteSessionButton = qt.QPushButton("Radera")
        sr.addWidget(self.newSessionButton)
        sr.addWidget(self.openSessionButton)
        sr.addWidget(self.deleteSessionButton)
        acc.addLayout(sr)

        self.sessionLabel = qt.QLabel("")
        self.sessionLabel.setWordWrap(True)
        acc.addWidget(self.sessionLabel)

        # ---- Strukturlista
        box = ctk.ctkCollapsibleButton()
        box.text = "Strukturlista"
        self.layout.addWidget(box)
        self.strukturBox = box
        form = qt.QVBoxLayout(box)

        vr = qt.QHBoxLayout()
        vr.addWidget(qt.QLabel("Bild:"))
        self.prevVolumeButton = qt.QToolButton()
        self.prevVolumeButton.setText("◀")
        self.prevVolumeButton.toolTip = "Föregående bild (Ctrl/Cmd + vänsterpil)"
        vr.addWidget(self.prevVolumeButton)
        self.volumeSelector = slicer.qMRMLNodeComboBox()
        self.volumeSelector.nodeTypes = ["vtkMRMLScalarVolumeNode", "vtkMRMLVectorVolumeNode"]
        self.volumeSelector.showChildNodeTypes = False
        self.volumeSelector.addEnabled = False
        self.volumeSelector.removeEnabled = False
        self.volumeSelector.renameEnabled = False
        self.volumeSelector.noneEnabled = False
        self.volumeSelector.showHidden = False
        self.volumeSelector.toolTip = "Bilden som visas i vyerna. Scrolla med musen över listan för att byta."
        self.volumeSelector.setMRMLScene(slicer.mrmlScene)
        vr.addWidget(self.volumeSelector, 1)
        self.nextVolumeButton = qt.QToolButton()
        self.nextVolumeButton.setText("▶")
        self.nextVolumeButton.toolTip = "Nästa bild (Ctrl/Cmd + högerpil)"
        vr.addWidget(self.nextVolumeButton)
        form.addLayout(vr)

        row = qt.QHBoxLayout()
        row.addWidget(qt.QLabel("Modul:"))
        self.moduleCombo = qt.QComboBox()
        for modul in STRUKTURER:
            self.moduleCombo.addItem(modul)
        row.addWidget(self.moduleCombo, 1)
        form.addLayout(row)

        self.searchEdit = qt.QLineEdit()
        self.searchEdit.setPlaceholderText("Sök struktur ...")
        form.addWidget(self.searchEdit)

        self.tree = qt.QTreeWidget()
        self.tree.setColumnCount(2)
        self.tree.setHeaderLabels(["Struktur", ""])
        self.tree.setMinimumHeight(140)  # krymper så att knapparna under listan syns utan att rulla
        self.tree.header().setStretchLastSection(False)
        self.tree.header().setSectionResizeMode(0, qt.QHeaderView.Stretch)
        self.tree.header().setSectionResizeMode(1, qt.QHeaderView.ResizeToContents)
        form.addWidget(self.tree, 1)  # listan tar ledigt utrymme, kontrollerna under syns alltid

        legend = qt.QLabel("✓ = utlagd i den här bilden,  ○ = utlagd i en annan bild")
        legend.setStyleSheet("color: gray")
        form.addWidget(legend)

        self.statusLabel = qt.QLabel("")
        self.statusLabel.setWordWrap(True)
        form.addWidget(self.statusLabel)

        btnRow = qt.QHBoxLayout()
        self.jumpButton = qt.QPushButton("Hoppa till")
        self.jumpButton.toolTip = "Centrera vyerna på vald strukturs markering"
        self.deleteButton = qt.QPushButton("Ta bort")
        self.deleteButton.toolTip = "Ta bort vald strukturs markering(ar) i den här bilden"
        self.cancelButton = qt.QPushButton("Avbryt placering")
        btnRow.addWidget(self.jumpButton)
        btnRow.addWidget(self.deleteButton)
        btnRow.addWidget(self.cancelButton)
        form.addLayout(btnRow)

        traceRow = qt.QHBoxLayout()
        self.traceCheck = qt.QCheckBox("Följ strukturen (flera punkter)")
        self.traceCheck.toolTip = ("För banor, sulci, kärl m.m.: varje klick lägger till en punkt längs strukturen "
                                   "i stället för att flytta den. Esc eller högerklick avslutar.")
        self.undoPointButton = qt.QPushButton("Ta bort senaste punkt")
        self.undoPointButton.toolTip = "Tar bort den senast lagda punkten för vald struktur i den här bilden"
        self.drawCheck = qt.QCheckBox("Rita")
        self.drawCheck.toolTip = ("Med Följ strukturen: håll ned vänster musknapp och dra längs strukturen, "
                                  "så läggs en punkt var %g:e mm. Avbryt placering avslutar." % DRAW_STEP_MM)
        traceRow.addWidget(self.traceCheck)
        traceRow.addWidget(self.drawCheck)
        traceRow.addWidget(self.undoPointButton)
        form.addLayout(traceRow)

        self.hideLabelsCheck = qt.QCheckBox("Dölj namnen i vyerna (för att öva)")
        form.addWidget(self.hideLabelsCheck)

        sizeRow = qt.QHBoxLayout()
        sizeRow.addWidget(qt.QLabel("Punktstorlek:"))
        self.sizeSlider = ctk.ctkSliderWidget()
        self.sizeSlider.minimum = 0.3
        self.sizeSlider.maximum = 5.0
        self.sizeSlider.singleStep = 0.1
        self.sizeSlider.decimals = 1
        try:
            self.sizeSlider.value = float(qt.QSettings().value("BV4Strukturer/punktstorlek") or 3.0)
        except (TypeError, ValueError):
            self.sizeSlider.value = 3.0
        self.sizeSlider.toolTip = "Storlek på punkterna i snittvyerna (Slicers standard är 3)"
        sizeRow.addWidget(self.sizeSlider)
        form.addLayout(sizeRow)

        fileRow = qt.QHBoxLayout()
        self.saveButton = qt.QPushButton("Exportera fil ...")
        self.loadButton = qt.QPushButton("Importera fil ...")
        fileRow.addWidget(self.saveButton)
        fileRow.addWidget(self.loadButton)
        form.addLayout(fileRow)

        self.layout.setStretchFactor(self.strukturBox, 1)

        # ---- signaler
        self.loginButton.connect("clicked()", self.onLogin)
        self.userCombo.lineEdit().connect("returnPressed()", self.onLogin)
        self.logoutButton.connect("clicked()", self.onLogout)
        self.sceneButton.connect("clicked()", self.onChooseScene)
        self.newSessionButton.connect("clicked()", self.onNewSession)
        self.openSessionButton.connect("clicked()", self.onOpenSession)
        self.sessionTree.connect("itemDoubleClicked(QTreeWidgetItem*,int)", lambda item, col: self.onOpenSession())
        self.deleteSessionButton.connect("clicked()", self.onDeleteSession)

        self.volumeSelector.connect("currentNodeChanged(vtkMRMLNode*)", self.onVolumeChanged)
        self.prevVolumeButton.connect("clicked()", lambda: self.stepVolume(-1))
        self.nextVolumeButton.connect("clicked()", lambda: self.stepVolume(1))
        self.moduleCombo.connect("currentIndexChanged(int)", self.onModuleChanged)
        self.searchEdit.connect("textChanged(QString)", self.applyFilter)
        self.tree.connect("itemClicked(QTreeWidgetItem*,int)", self.onItemClicked)
        self.tree.connect("itemDoubleClicked(QTreeWidgetItem*,int)", self.onItemDoubleClicked)
        self.jumpButton.connect("clicked()", self.onJump)
        self.deleteButton.connect("clicked()", self.onDelete)
        self.cancelButton.connect("clicked()", self.cancelPlacing)
        self.hideLabelsCheck.connect("toggled(bool)", self.onHideLabels)
        self.sizeSlider.connect("valueChanged(double)", self.onPointSize)
        self.traceCheck.connect("toggled(bool)", self.onTraceToggled)
        self.drawCheck.connect("toggled(bool)", self.onDrawToggled)
        self.undoPointButton.connect("clicked()", self.onUndoPoint)
        interactionNode = slicer.app.applicationLogic().GetInteractionNode()
        if interactionNode:
            self.addObserver(interactionNode, interactionNode.InteractionModeChangedEvent, self.onInteractionModeChanged)
        self.saveButton.connect("clicked()", self.onExport)
        self.loadButton.connect("clicked()", self.onImport)

        mw = slicer.util.mainWindow()
        for keys, step in (("Ctrl+Left", -1), ("Ctrl+Right", 1)):
            sc = qt.QShortcut(qt.QKeySequence(keys), mw)
            sc.connect("activated()", lambda s=step: self.stepVolume(s))
            self.shortcuts.append(sc)

        self.addObserver(slicer.mrmlScene, slicer.mrmlScene.EndCloseEvent, self.onSceneClosed)
        self.addObserver(slicer.mrmlScene, slicer.mrmlScene.EndImportEvent, self.onSceneImported)
        self.addObserver(slicer.mrmlScene, slicer.mrmlScene.StartCloseEvent, lambda caller, event: self.flushSave())
        slicer.app.connect("aboutToQuit()", self.flushSave)
        try:
            slicer.app.ioManager().connect("newFileLoaded(qSlicerIO::IOProperties)", self.onFileLoaded)
        except Exception:
            pass

        self.syncVolumeSelectorToViews()
        self.observeViews()
        self.migrateOldNodes()
        self.onModuleChanged()
        self.fillUsers()
        self.updateAccountUi()
        st = getattr(slicer, "bv4ReloadState", None)
        if st:
            slicer.bv4ReloadState = None
            try:
                self.restoreAfterReload(st)
            except Exception as e:
                print("BV4 Strukturer: kunde inte återställa efter uppdatering (%s)" % e)

    def cleanup(self):
        self.stopDrawObservers()
        self.flushSave()
        self.user = None  # en gammal widget efter omladdning ska aldrig spara igen
        for sc in self.shortcuts:
            sc.setParent(None)
        self.shortcuts = []
        self.removeObservers()

    def exit(self):
        self.flushSave()

    def reloadState(self):
        if not self.user:
            return None
        return {"user": self.user, "session": (self.session or {}).get("id"),
                "bild": self.currentImageName(), "modul": self.moduleCombo.currentIndex}

    def restoreAfterReload(self, st):
        """Fortsätt där man var efter en automatisk uppdatering. Markeringarna finns kvar i scenen."""
        self.user = st["user"]
        self.updateAccountUi()
        try:
            with open(self.sessionPath(st["session"]), encoding="utf-8") as f:
                self.session = json.load(f)
        except Exception:
            self.startNewSession(clear=False)
        self.selectImageByName(st.get("bild"))
        if st.get("modul") is not None:
            self.moduleCombo.setCurrentIndex(st["modul"])
        self.observeNode(self.markupsNode())
        self.updateVisibility()
        self.refreshMarks()
        self.refreshSessions()
        self.updateSessionLabel()
        self.statusLabel.setText("Modulen uppdaterades till senaste versionen. Du kan fortsätta där du var.")

    def enter(self):
        self.migrateOldNodes()
        self.observeNode(self.markupsNode())
        self.updateVisibility()
        self.refreshMarks()

    # ================================================================ bilder
    def currentVolume(self):
        return self.volumeSelector.currentNode()

    def currentImageName(self):
        vol = self.currentVolume()
        return vol.GetName() if vol else NO_IMAGE

    @staticmethod
    def backgroundVolume():
        try:
            lm = slicer.app.layoutManager()
            vid = lm.sliceWidget("Red").sliceLogic().GetSliceCompositeNode().GetBackgroundVolumeID()
            return slicer.mrmlScene.GetNodeByID(vid) if vid else None
        except Exception:
            return None

    def observeViews(self):
        """Byts bilden i snittvyerna (lagerväljaren i vyn) följer modulens Bild med,
        så att nya markeringar aldrig sparas på fel bild."""
        try:
            cn = slicer.app.layoutManager().sliceWidget("Red").sliceLogic().GetSliceCompositeNode()
        except Exception:
            return
        if cn is not None and not self.hasObserver(cn, vtk.vtkCommand.ModifiedEvent, self.onViewsChanged):
            self.addObserver(cn, vtk.vtkCommand.ModifiedEvent, self.onViewsChanged)

    def onViewsChanged(self, caller, event):
        bg = self.backgroundVolume()
        if bg is not None and bg is not self.volumeSelector.currentNode():
            self.volumeSelector.setCurrentNode(bg)  # kör onVolumeChanged: rätt lista visas och blir aktiv

    def syncVolumeSelectorToViews(self):
        bg = self.backgroundVolume()
        if bg is not None and bg is not self.volumeSelector.currentNode():
            self.volumeSelector.blockSignals(True)
            self.volumeSelector.setCurrentNode(bg)
            self.volumeSelector.blockSignals(False)

    def stepVolume(self, step):
        n = self.volumeSelector.nodeCount()
        if n < 2:
            return
        cur = self.volumeSelector.currentNode()
        idx = 0
        for i in range(n):
            if self.volumeSelector.nodeFromIndex(i) is cur:
                idx = i
                break
        self.volumeSelector.setCurrentNode(self.volumeSelector.nodeFromIndex((idx + step) % n))

    def onVolumeChanged(self, vol):
        if vol is not None:
            slicer.util.setSliceViewerLayers(background=vol, fit=False)
        pending, cat = self.pendingName, self.pendingCategory
        node = self.markupsNode()
        self.observeNode(node)
        selectionNode = slicer.app.applicationLogic().GetSelectionNode()
        if selectionNode and node is not None:
            selectionNode.SetActivePlaceNodeID(node.GetID())
        self.updateVisibility()
        self.refreshMarks()
        if pending:
            self.startPlacing(pending, cat)
        else:
            self.statusLabel.setText("Bild: <b>%s</b>" % self.currentImageName())

    def selectImageByName(self, name):
        if not name or name == self.currentImageName():
            return True
        for i in range(self.volumeSelector.nodeCount()):
            n = self.volumeSelector.nodeFromIndex(i)
            if n is not None and n.GetName() == name:
                self.volumeSelector.setCurrentNode(n)
                return True
        return False

    # ============================================================== markups
    def currentModule(self):
        return self.moduleCombo.currentText

    @staticmethod
    def bv4Nodes():
        nodes = []
        for n in slicer.util.getNodesByClass("vtkMRMLMarkupsFiducialNode"):
            if n.GetAttribute(ATTR_MODUL):
                nodes.append(n)
        return nodes

    def markupsNode(self, create=True, modul=None, bild=None):
        modul = modul or self.currentModule()
        bild = bild or self.currentImageName()
        for n in self.bv4Nodes():
            if (n.GetAttribute(ATTR_MODUL) == modul and n.GetAttribute(ATTR_BILD) == bild
                    and not n.GetAttribute(ATTR_SPAR)):
                return n
        if not create:
            return None
        node = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLMarkupsFiducialNode", "BV4 %s – %s" % (modul, bild))
        node.SetAttribute(ATTR_MODUL, modul)
        node.SetAttribute(ATTR_BILD, bild)
        node.CreateDefaultDisplayNodes()
        dn = node.GetDisplayNode()
        if dn:
            dn.SetSelectedColor(1.0, 0.85, 0.0)
            dn.SetTextScale(3.0)
            dn.SetGlyphScale(2.5)
            dn.SetPointLabelsVisibility(not self.hideLabelsCheck.checked)
            dn.SetVisibility(bild == self.currentImageName() and modul == self.currentModule())
        return node

    def traceNode(self, name, create=True, modul=None, bild=None):
        """Lista för en strukturs extra punkter: halvgenomskinliga, utan namn, så att det ritade
        syns som ett färgat spår över strukturen och namnet bara står vid första punkten."""
        modul = modul or self.currentModule()
        bild = bild or self.currentImageName()
        for n in self.bv4Nodes():
            if (n.GetAttribute(ATTR_SPAR) == name and n.GetAttribute(ATTR_MODUL) == modul
                    and n.GetAttribute(ATTR_BILD) == bild):
                return n
        if not create:
            return None
        node = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLMarkupsFiducialNode", "BV4 spår %s – %s" % (name, bild))
        node.SetAttribute(ATTR_MODUL, modul)
        node.SetAttribute(ATTR_BILD, bild)
        node.SetAttribute(ATTR_SPAR, name)
        node.SetLocked(True)
        node.CreateDefaultDisplayNodes()
        dn = node.GetDisplayNode()
        if dn:
            dn.SetSelectedColor(1.0, 0.85, 0.0)
            dn.SetColor(1.0, 0.85, 0.0)
            self.applyTraceLook(dn)
            dn.SetVisibility(bild == self.currentImageName() and modul == self.currentModule())
        return node

    def applyTraceLook(self, dn):
        dn.SetPointLabelsVisibility(False)
        dn.SetOpacity(0.45)
        try:
            dn.SetGlyphTypeFromString("Sphere3D")
        except Exception:
            pass
        dn.SetUseGlyphScale(False)
        dn.SetGlyphSize(max(1.0, self.sizeSlider.value))  # mm; punkterna ligger var 2:a mm och flyter ihop

    def allIndices(self, name):
        """[(lista, index)] för strukturens punkter i aktuell bild och modul, första punkten först."""
        out = []
        main = self.markupsNode(create=False)
        if main is not None:
            out += [(main, i) for i in self.pointIndices(main, name)]
        tr = self.traceNode(name, create=False)
        if tr is not None:
            out += [(tr, i) for i in self.definedIndices(tr)]
        return out

    def addPointFor(self, name, category, ras):
        """Första punkten i huvudlistan (med namn), resten i strukturens spår."""
        main = self.markupsNode()
        if self.pointIndices(main, name):
            node = self.traceNode(name)
        else:
            node = main
        self.loadingSession, was = True, self.loadingSession
        try:
            k = node.AddControlPoint(vtk.vtkVector3d(*ras), name)
            node.SetNthControlPointDescription(k, category or "")
        finally:
            self.loadingSession = was

    def migrateOldNodes(self):
        """Markeringar från första versionen (utan bild) knyts till aktuell bild."""
        for modul in STRUKTURER:
            old = slicer.mrmlScene.GetFirstNodeByName("BV4 " + modul)
            if old is not None and not old.GetAttribute(ATTR_MODUL):
                old.SetAttribute(ATTR_MODUL, modul)
                old.SetAttribute(ATTR_BILD, self.currentImageName())
                old.SetName("BV4 %s – %s" % (modul, self.currentImageName()))

    def updateVisibility(self):
        img, mod = self.currentImageName(), self.currentModule()
        for n in self.bv4Nodes():
            dn = n.GetDisplayNode()
            if dn:
                dn.SetVisibility(n.GetAttribute(ATTR_BILD) == img and n.GetAttribute(ATTR_MODUL) == mod)
                if n.GetAttribute(ATTR_SPAR):
                    self.applyTraceLook(dn)
                else:
                    dn.SetPointLabelsVisibility(not self.hideLabelsCheck.checked)
                    self.applyPointSize(dn)

    def applyPointSize(self, dn):
        size = self.sizeSlider.value
        dn.SetUseGlyphScale(True)
        dn.SetGlyphScale(size)
        dn.SetGlyphSize(size * 5.0 / 3.0)  # 3D-vyn, mm (standard 5)
        dn.SetTextScale(min(3.0, max(1.5, size)))

    def onPointSize(self, value):
        qt.QSettings().setValue("BV4Strukturer/punktstorlek", value)
        for n in self.bv4Nodes():
            dn = n.GetDisplayNode()
            if dn:
                if n.GetAttribute(ATTR_SPAR):
                    self.applyTraceLook(dn)
                else:
                    self.applyPointSize(dn)

    def observeNode(self, node):
        if node is self.observedNode:
            return
        if self.observedNode is not None:
            self.removeObserver(self.observedNode, slicer.vtkMRMLMarkupsNode.PointPositionDefinedEvent, self.onPointDefined)
            self.removeObserver(self.observedNode, slicer.vtkMRMLMarkupsNode.PointRemovedEvent, self.onPointsChanged)
            self.removeObserver(self.observedNode, slicer.vtkMRMLMarkupsNode.PointModifiedEvent, self.onPointsChanged)
        self.observedNode = node
        if node is not None:
            self.addObserver(node, slicer.vtkMRMLMarkupsNode.PointPositionDefinedEvent, self.onPointDefined)
            self.addObserver(node, slicer.vtkMRMLMarkupsNode.PointRemovedEvent, self.onPointsChanged)
            self.addObserver(node, slicer.vtkMRMLMarkupsNode.PointModifiedEvent, self.onPointsChanged)

    @staticmethod
    def definedIndices(node):
        if node is None:
            return []
        return [i for i in range(node.GetNumberOfControlPoints())
                if node.GetNthControlPointPositionStatus(i) == node.PositionDefined]

    def pointIndices(self, node, name):
        return [i for i in self.definedIndices(node) if node.GetNthControlPointLabel(i) == name]

    def placedElsewhere(self, modul):
        """namn -> lista av bilder där strukturen är utlagd (andra än aktuell)."""
        img = self.currentImageName()
        out = {}
        for n in self.bv4Nodes():
            if n.GetAttribute(ATTR_MODUL) != modul or n.GetAttribute(ATTR_BILD) == img:
                continue
            for i in self.definedIndices(n):
                out.setdefault(n.GetNthControlPointLabel(i), []).append(n.GetAttribute(ATTR_BILD))
        return out

    # ================================================================= träd
    def onModuleChanged(self, *args):
        self.cancelPlacing()
        node = self.markupsNode()
        self.observeNode(node)
        self.updateVisibility()
        self.tree.clear()
        for category, names in STRUKTURER[self.currentModule()].items():
            catItem = qt.QTreeWidgetItem(self.tree)
            catItem.setData(0, CAT_ROLE, category)
            font = catItem.font(0)
            font.setBold(True)
            catItem.setFont(0, font)
            for name in names:
                item = qt.QTreeWidgetItem(catItem)
                item.setText(0, name)
                item.setData(0, NAME_ROLE, name)
                item.setData(0, CAT_ROLE, category)
        self.refreshMarks()
        self.applyFilter(self.searchEdit.text)

    def refreshMarks(self):
        node = self.markupsNode(create=False)
        counts = {}
        for i in (self.definedIndices(node) if node else []):
            lbl = node.GetNthControlPointLabel(i)
            counts[lbl] = counts.get(lbl, 0) + 1
        img, mod = self.currentImageName(), self.currentModule()
        for tr in self.bv4Nodes():
            sp = tr.GetAttribute(ATTR_SPAR)
            if sp and sp in counts and tr.GetAttribute(ATTR_BILD) == img and tr.GetAttribute(ATTR_MODUL) == mod:
                counts[sp] += len(self.definedIndices(tr))
        here = set(counts)
        elsewhere = self.placedElsewhere(self.currentModule())
        for c in range(self.tree.topLevelItemCount):
            catItem = self.tree.topLevelItem(c)
            n = catItem.childCount()
            done = 0
            for i in range(n):
                item = catItem.child(i)
                name = item.data(0, NAME_ROLE)
                tip = item.data(0, CAT_ROLE) + ": " + name
                if name in here:
                    item.setText(1, "✓" if counts[name] == 1 else "✓%d" % counts[name])
                    done += 1
                elif name in elsewhere:
                    item.setText(1, "○")
                    tip += "\nUtlagd i: " + ", ".join(sorted(set(elsewhere[name])))
                    done += 1
                else:
                    item.setText(1, "")
                item.setToolTip(0, tip)
                item.setToolTip(1, tip)
            catItem.setText(0, "%s  (%d/%d)" % (catItem.data(0, CAT_ROLE), done, n))

    def applyFilter(self, text):
        text = (text or "").strip().lower()
        for c in range(self.tree.topLevelItemCount):
            catItem = self.tree.topLevelItem(c)
            anyVisible = False
            for i in range(catItem.childCount()):
                item = catItem.child(i)
                visible = (not text) or (text in item.data(0, NAME_ROLE).lower())
                item.setHidden(not visible)
                anyVisible = anyVisible or visible
            catItem.setHidden(not anyVisible)
            catItem.setExpanded(bool(text))

    # ============================================================ placering
    def onItemClicked(self, item, column):
        name = item.data(0, NAME_ROLE)
        if not name:
            item.setExpanded(not item.isExpanded())
            return
        try:
            self.startPlacing(name, item.data(0, CAT_ROLE))
        except Exception:
            import traceback
            err = traceback.format_exc()
            print(err)
            slicer.util.errorDisplay("Kunde inte starta placeringen. Skicka en skärmbild av detta:\n\n"
                                     + "Slicer " + slicer.app.applicationVersion + "\n" + err,
                                     windowTitle="BV4 Strukturer")

    def onItemDoubleClicked(self, item, column):
        name = item.data(0, NAME_ROLE)
        if name:
            self.cancelPlacing()
            self.jumpTo(name)

    def startPlacing(self, name, category):
        self.observeViews()
        bg = self.backgroundVolume()
        if bg is not None and bg is not self.currentVolume():
            self.volumeSelector.setCurrentNode(bg)
        if self.currentVolume() is None:
            self.syncVolumeSelectorToViews()
        if self.currentVolume() is None and self.volumeSelector.nodeCount() > 0:
            self.volumeSelector.setCurrentNode(self.volumeSelector.nodeFromIndex(0))
        if self.currentVolume() is None:
            msg = ("Ingen bild är laddad, så det finns inget att lägga ut markeringen i.\n\n"
                   "Klicka på \"Datafil ...\" uppe i panelen och välj din datasetfil (.mrb), "
                   "eller ladda en bild via File > Add Data.")
            self.statusLabel.setText("<b>Ingen bild laddad.</b> Klicka på <b>Datafil ...</b> och välj din .mrb-fil.")
            slicer.util.warningDisplay(msg, windowTitle="BV4 Strukturer")
            return
        node = self.markupsNode()
        self.observeNode(node)
        self.pendingName = name
        self.pendingCategory = category
        # Slicer 5+: SetControlPointLabelFormat, Slicer 4.11: SetMarkupLabelFormat
        setFormat = getattr(node, "SetControlPointLabelFormat", None) or getattr(node, "SetMarkupLabelFormat", None)
        if setFormat:
            setFormat(name)
        node.SetLocked(False)
        if node.GetDisplayNode() is None:
            node.CreateDefaultDisplayNodes()
        node.GetDisplayNode().SetVisibility(True)
        self.applyPointSize(node.GetDisplayNode())
        selectionNode = slicer.app.applicationLogic().GetSelectionNode()
        selectionNode.SetReferenceActivePlaceNodeClassName("vtkMRMLMarkupsFiducialNode")
        selectionNode.SetActivePlaceNodeID(node.GetID())
        interactionNode = slicer.app.applicationLogic().GetInteractionNode()
        trace = self.traceCheck.checked
        if trace and self.drawCheck.checked:
            interactionNode.SetPlaceModePersistence(0)
            if interactionNode.GetCurrentInteractionMode() == interactionNode.Place:
                interactionNode.SetCurrentInteractionMode(interactionNode.ViewTransform)
            self.startDrawObservers()
            self.statusLabel.setText(
                "Rita: <b>%s</b> i <i>%s</i> (%d punkter). Håll ned vänster musknapp och dra längs strukturen. "
                "Klicka på Avbryt placering när du är klar."
                % (name, self.currentImageName(), len(self.allIndices(name))))
            return
        interactionNode.SetPlaceModePersistence(1 if trace else 0)
        interactionNode.SetCurrentInteractionMode(interactionNode.Place)
        if trace:
            self.statusLabel.setText(
                "Följ: <b>%s</b> i <i>%s</i> (%d punkter). Klicka längs strukturen, scrolla mellan snitten "
                "och klicka igen. Esc eller högerklick avslutar."
                % (name, self.currentImageName(), len(self.allIndices(name))))
            return
        verb = "Flytta" if self.pointIndices(node, name) else "Placera"
        self.statusLabel.setText(
            "%s: <b>%s</b> i <i>%s</i>. Klicka i en av snittvyerna (röd, gul eller grön). "
            "(Högerklick eller Esc avbryter.)"
            % (verb, name, self.currentImageName()))

    def cancelPlacing(self):
        self.pendingName = None
        self.pendingCategory = None
        self.stopDrawObservers()
        interactionNode = slicer.app.applicationLogic().GetInteractionNode()
        if interactionNode:
            interactionNode.SetPlaceModePersistence(0)
            if interactionNode.GetCurrentInteractionMode() == interactionNode.Place:
                interactionNode.SetCurrentInteractionMode(interactionNode.ViewTransform)
        if hasattr(self, "statusLabel") and self.user:
            self.statusLabel.setText("Klicka på en struktur för att placera den.")

    def onPointDefined(self, caller, event):
        if self.loadingSession:
            return
        node = caller
        if not self.pendingName:
            self.refreshMarks()
            return
        defined = self.definedIndices(node)
        if not defined:
            return
        newIndex = max(defined)  # i följ-läget kan en förhandsvisningspunkt ligga sist
        name = self.pendingName
        node.SetNthControlPointLabel(newIndex, name)
        node.SetNthControlPointDescription(newIndex, self.pendingCategory or "")
        if self.traceCheck.checked:
            n = len(self.allIndices(name))
            if n > MAX_TRACE:
                node.RemoveNthControlPoint(newIndex)
                self.statusLabel.setText("Max %d punkter per struktur och bild." % MAX_TRACE)
                return
            if len(self.pointIndices(node, name)) > 1:  # flytta extrapunkten till strukturens spår
                pos = [0.0, 0.0, 0.0]
                node.GetNthControlPointPosition(newIndex, pos)
                self.loadingSession = True
                try:
                    node.RemoveNthControlPoint(newIndex)
                finally:
                    self.loadingSession = False
                self.addPointFor(name, self.pendingCategory, pos)
            self.statusLabel.setText("Följ: <b>%s</b> i <i>%s</i> (%d punkter). Esc avslutar."
                                     % (name, self.currentImageName(), n))
            self.refreshMarks()
            self.scheduleSave()
            return
        for i in sorted(self.pointIndices(node, name), reverse=True):
            if i != newIndex:
                node.RemoveNthControlPoint(i)
        tr = self.traceNode(name, create=False)
        if tr is not None:  # en enda punkt ersätter ett tidigare spår
            slicer.mrmlScene.RemoveNode(tr)
        self.pendingName = None
        self.pendingCategory = None
        self.statusLabel.setText("Lagt ut: <b>%s</b> i <i>%s</i>" % (name, self.currentImageName()))
        self.refreshMarks()
        self.scheduleSave()

    def onInteractionModeChanged(self, caller, event):
        """I följ-läget avslutar Esc/högerklick placeringen; glöm då vilken struktur som följdes."""
        if self.drawCheck.checked:
            return  # rit-läget använder inte Slicers placeringsläge
        if self.pendingName and self.traceCheck.checked and caller.GetCurrentInteractionMode() != caller.Place:
            name = self.pendingName
            self.cancelPlacing()
            n = len(self.allIndices(name))
            self.statusLabel.setText("Klar: <b>%s</b>, %d punkter i <i>%s</i>." % (name, n, self.currentImageName()))

    # ------------------------------------------------------------ rit-läge
    def onTraceToggled(self, on):
        if not on and self.drawCheck.checked:
            self.drawCheck.checked = False
        self.cancelPlacing()

    def onDrawToggled(self, on):
        if on and not self.traceCheck.checked:
            self.traceCheck.checked = True  # rita är ett sätt att följa en struktur
        self.cancelPlacing()

    def sliceWidgets(self):
        lm = slicer.app.layoutManager()
        out = []
        for name in lm.sliceViewNames():
            w = lm.sliceWidget(name)
            if w is not None:
                out.append(w)
        return out

    def startDrawObservers(self):
        self.stopDrawObservers()
        for sw in self.sliceWidgets():
            inter = sw.sliceView().interactorStyle().GetInteractor()
            for ev in ("LeftButtonPressEvent", "MouseMoveEvent", "LeftButtonReleaseEvent"):
                cb = (lambda w: lambda caller, event: self.onDrawEvent(w, caller, event))(sw)
                tag = inter.AddObserver(ev, cb, 10.0)  # före Slicers egen hantering
                self.drawTags.append((inter, tag))

    def stopDrawObservers(self):
        for inter, tag in getattr(self, "drawTags", []):
            try:
                inter.RemoveObserver(tag)
            except Exception:
                pass
        self.drawTags = []
        self.drawing = False
        self.lastDrawRas = None

    @staticmethod
    def eventRas(sliceWidget, interactor):
        x, y = interactor.GetEventPosition()
        xyToRas = sliceWidget.sliceLogic().GetSliceNode().GetXYToRAS()
        ras = xyToRas.MultiplyPoint((x, y, 0, 1))
        return list(ras[:3])

    def abortEvent(self, interactor):
        for inter, tag in self.drawTags:
            if inter is interactor:
                cmd = inter.GetCommand(tag)
                if cmd is not None:
                    cmd.SetAbortFlag(1)

    def onDrawEvent(self, sliceWidget, interactor, event):
        if not self.pendingName:
            return
        if event == "LeftButtonPressEvent":
            self.drawing = True
            self.lastDrawRas = None
            self.addDrawPoint(self.eventRas(sliceWidget, interactor))
        elif event == "MouseMoveEvent":
            if not self.drawing:
                return
            ras = self.eventRas(sliceWidget, interactor)
            last = self.lastDrawRas
            if last is None or sum((a - b) ** 2 for a, b in zip(ras, last)) >= DRAW_STEP_MM ** 2:
                self.addDrawPoint(ras)
        elif event == "LeftButtonReleaseEvent":
            if not self.drawing:
                return
            self.drawing = False
            self.refreshMarks()
            self.scheduleSave()
        self.abortEvent(interactor)  # ingen fönsternivå eller panorering medan man ritar

    def addDrawPoint(self, ras):
        name = self.pendingName
        n = len(self.allIndices(name))
        if n >= MAX_TRACE:
            self.statusLabel.setText("Max %d punkter per struktur och bild." % MAX_TRACE)
            return
        self.addPointFor(name, self.pendingCategory, ras)
        self.lastDrawRas = ras
        self.statusLabel.setText("Rita: <b>%s</b> i <i>%s</i> (%d punkter)." % (name, self.currentImageName(), n + 1))

    def onUndoPoint(self):
        name = self.pendingName or self.selectedName()
        idx = self.allIndices(name) if name else []
        if not idx:
            return
        node, i = idx[-1]
        node.RemoveNthControlPoint(i)
        self.statusLabel.setText("Tog bort senaste punkten för <b>%s</b> (%d kvar)." % (name, len(idx) - 1))
        self.refreshMarks()
        self.scheduleSave()

    def onPointsChanged(self, caller, event):
        if self.loadingSession:
            return
        self.refreshMarks()
        self.scheduleSave()

    # ============================================================= knappar
    def selectedName(self):
        item = self.tree.currentItem()
        return item.data(0, NAME_ROLE) if item else None

    def jumpTo(self, name):
        node = self.markupsNode(create=False)
        idx = self.pointIndices(node, name)
        if not idx:
            others = self.placedElsewhere(self.currentModule()).get(name)
            if others and self.selectImageByName(sorted(others)[0]):
                node = self.markupsNode(create=False)
                idx = self.pointIndices(node, name)
        if not idx:
            self.statusLabel.setText("<b>%s</b> är inte utlagd än." % name)
            return
        slicer.modules.markups.logic().JumpSlicesToNthPointInMarkup(node.GetID(), idx[0], True)
        self.statusLabel.setText("Visar: <b>%s</b> i <i>%s</i>" % (name, self.currentImageName()))

    def onJump(self):
        name = self.selectedName()
        if name:
            self.cancelPlacing()
            self.jumpTo(name)

    def onDelete(self):
        name = self.selectedName()
        node = self.markupsNode(create=False)
        if not name or node is None:
            return
        self.cancelPlacing()
        for i in sorted(self.pointIndices(node, name), reverse=True):
            node.RemoveNthControlPoint(i)
        tr = self.traceNode(name, create=False)
        if tr is not None:
            slicer.mrmlScene.RemoveNode(tr)
        self.statusLabel.setText("Borttagen: <b>%s</b> i <i>%s</i>" % (name, self.currentImageName()))
        self.refreshMarks()
        self.scheduleSave()

    def onHideLabels(self, hide):
        self.updateVisibility()

    def onExport(self):
        node = self.markupsNode()
        safe = re.sub(r"[^\w\-]+", "_", "%s_%s" % (self.currentModule(), self.currentImageName()))
        default = os.path.join(os.path.expanduser("~"), "Documents", "BV4_%s.mrk.json" % safe)
        path = qt.QFileDialog.getSaveFileName(None, "Exportera markeringar", default, "Markups (*.mrk.json)")
        if path:
            if not path.endswith(".mrk.json"):
                path += ".mrk.json"
            ok = slicer.util.saveNode(node, path)
            self.statusLabel.setText("Exporterat till %s" % path if ok else "Kunde inte spara.")

    def onImport(self):
        path = qt.QFileDialog.getOpenFileName(None, "Importera markeringar",
                                              os.path.join(os.path.expanduser("~"), "Documents"),
                                              "Markups (*.mrk.json *.json *.fcsv)")
        if not path:
            return
        self.cancelPlacing()
        loaded = slicer.util.loadMarkups(path)
        if not loaded:
            self.statusLabel.setText("Kunde inte ladda filen.")
            return
        target = self.markupsNode()
        pos = [0.0, 0.0, 0.0]
        for i in range(loaded.GetNumberOfControlPoints()):
            label = loaded.GetNthControlPointLabel(i)
            loaded.GetNthControlPointPosition(i, pos)
            for j in sorted(self.pointIndices(target, label), reverse=True):
                target.RemoveNthControlPoint(j)
            k = target.AddControlPoint(vtk.vtkVector3d(*pos), label)
            target.SetNthControlPointDescription(k, loaded.GetNthControlPointDescription(i))
        slicer.mrmlScene.RemoveNode(loaded)
        self.statusLabel.setText("Importerat %s till %s" % (os.path.basename(path), self.currentImageName()))
        self.refreshMarks()
        self.scheduleSave()

    def onSceneClosed(self, caller, event):
        self.observedNode = None
        self.pendingName = None
        if self.user:
            self.startNewSession(clear=False)
            self.refreshSessions()
        self.observeNode(self.markupsNode(create=False))
        self.refreshMarks()

    # =============================================================== konton
    @staticmethod
    def accountsDir():
        return os.path.join(os.path.dirname(os.path.abspath(__file__)), "konton")

    def sessionsDir(self):
        return os.path.join(self.accountsDir(), self.user, "sessioner")

    def fillUsers(self):
        d = self.accountsDir()
        users = sorted(n for n in os.listdir(d) if os.path.isdir(os.path.join(d, n))) if os.path.isdir(d) else []
        last = qt.QSettings().value("BV4Strukturer/lastUser") or ""
        self.userCombo.clear()
        for u in users:
            self.userCombo.addItem(u)
        if last in users:
            self.userCombo.setCurrentIndex(users.index(last))
        elif not users:
            self.userCombo.setEditText("")

    def updateAccountUi(self):
        loggedIn = self.user is not None
        self.loginRow.setVisible(not loggedIn)
        self.userRow.setVisible(loggedIn)
        self.sessionTree.setVisible(loggedIn)
        for b in (self.newSessionButton, self.openSessionButton, self.deleteSessionButton):
            b.setVisible(loggedIn)
        self.sessionLabel.setVisible(loggedIn)
        self.strukturBox.enabled = loggedIn
        if loggedIn:
            self.userLabel.setText("Inloggad som <b>%s</b>" % self.user)
        else:
            self.statusLabel.setText("Logga in för att börja. Allt du lägger ut sparas automatiskt i ditt konto.")

    def onLogin(self):
        name = re.sub(r"[^\w\- ]", "", (self.userCombo.currentText or "")).strip()
        if not name:
            slicer.util.warningDisplay("Skriv ett namn för kontot.")
            return
        os.makedirs(os.path.join(self.accountsDir(), name, "sessioner"), exist_ok=True)
        self.user = name
        qt.QSettings().setValue("BV4Strukturer/lastUser", name)
        self.updateAccountUi()
        loaded = self.autoLoadScene()
        sessions = self.readSessions()
        self.skickaSessioner(sessions)
        if sessions:
            self.openSessionById(sessions[0]["id"])
        else:
            self.startNewSession(clear=False)
            self.refreshSessions()
            self.scheduleSave()
        if not loaded and not self.hasVolumes():
            self.statusLabel.setText(
                "Ingen bild laddad. Klicka på <b>Datafil ...</b> och välj din scen (t.ex. open_me.mrml), "
                "så laddas den automatiskt varje gång du loggar in.")

    # ------------------------------------------------------------ datafil
    def accountFile(self):
        return os.path.join(self.accountsDir(), self.user, "konto.json")

    def readAccount(self):
        try:
            with open(self.accountFile(), encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}

    def writeAccount(self, data):
        with open(self.accountFile(), "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)

    @staticmethod
    def isTempPath(path):
        # En .mrb packas upp i en tillfällig mapp som försvinner när Slicer stängs
        p = (path or "").replace("\\", "/")
        return "/SlicerIO/" in p or "/Caches/" in p or "/_tmp" in p

    def rememberScene(self, path):
        if not self.user or not path or self.isTempPath(path):
            return
        acc = self.readAccount()
        if acc.get("scen") != path:
            acc["scen"] = path
            self.writeAccount(acc)

    @staticmethod
    def hasVolumes():
        for cls in ("vtkMRMLScalarVolumeNode", "vtkMRMLVectorVolumeNode"):
            for n in slicer.util.getNodesByClass(cls):
                if not n.IsA("vtkMRMLLabelMapVolumeNode"):
                    return True
        return False

    def loadSceneFile(self, path):
        self.statusLabel.setText("Laddar %s ..." % os.path.basename(path))
        slicer.app.processEvents()
        try:
            slicer.util.loadScene(path)
        except Exception as e:
            slicer.util.errorDisplay("Kunde inte ladda %s: %s" % (path, e))
            return False
        self.afterSceneLoaded()
        return True

    def autoLoadScene(self):
        if self.hasVolumes():
            self.rememberScene(slicer.mrmlScene.GetURL())
            return False
        path = self.readAccount().get("scen")
        if not path or self.isTempPath(path):
            return False
        if not os.path.exists(path):
            self.statusLabel.setText("Hittar inte datafilen %s. Välj den igen med <b>Datafil ...</b>." % path)
            return False
        return self.loadSceneFile(path)

    def afterSceneLoaded(self):
        self.syncVolumeSelectorToViews()
        if self.volumeSelector.currentNode() is None and self.volumeSelector.nodeCount() > 0:
            self.volumeSelector.setCurrentNode(self.volumeSelector.nodeFromIndex(0))
        self.migrateOldNodes()
        self.observeNode(self.markupsNode())
        self.updateVisibility()
        self.refreshMarks()

    def onFileLoaded(self, props):
        try:
            name = props.get("fileName") if hasattr(props, "get") else None
        except Exception:
            name = None
        if isinstance(name, (list, tuple)):
            name = name[0] if name else None
        if name and str(name).lower().endswith((".mrb", ".mrml")):
            self.rememberScene(str(name))

    def onSceneImported(self, caller, event):
        self.rememberScene(slicer.mrmlScene.GetURL())
        self.afterSceneLoaded()

    def onChooseScene(self):
        start = self.readAccount().get("scen") or os.path.join(os.path.expanduser("~"), "Downloads")
        path = qt.QFileDialog.getOpenFileName(None, "Välj scen med dina dataset", start,
                                              "Slicer-scen (*.mrml *.mrb)")
        if not path:
            return
        acc = self.readAccount()
        acc["scen"] = path
        self.writeAccount(acc)
        if self.hasVolumes():
            self.statusLabel.setText("Sparat. <b>%s</b> laddas nästa gång du loggar in." % os.path.basename(path))
            return
        if self.loadSceneFile(path) and self.session:
            sid = self.session.get("id")
            if sid and os.path.exists(self.sessionPath(sid)):
                self.openSessionById(sid)
            else:
                self.statusLabel.setText("Laddat <b>%s</b>. Den laddas automatiskt nästa gång du loggar in."
                                         % os.path.basename(path))

    def onLogout(self):
        self.flushSave()
        self.cancelPlacing()
        self.clearAllNodes()
        self.user = None
        self.session = None
        self.sessionTree.clear()
        self.fillUsers()
        self.updateAccountUi()

    # ============================================================ sessioner
    def clearAllNodes(self):
        self.loadingSession = True
        try:
            self.observeNode(None)
            for n in self.bv4Nodes():
                slicer.mrmlScene.RemoveNode(n)
        finally:
            self.loadingSession = False
        self.observeNode(self.markupsNode())
        self.updateVisibility()
        self.refreshMarks()

    def startNewSession(self, clear=True):
        self.flushSave()
        if clear:
            self.cancelPlacing()
            self.clearAllNodes()
        now = datetime.datetime.now()
        self.session = {
            "id": now.strftime("%Y-%m-%d_%H%M%S"),
            "skapad": now.strftime("%Y-%m-%d %H:%M"),
            "bild": self.currentImageName(),
            "punkter": {},
        }
        self.updateSessionLabel()

    def onNewSession(self):
        self.startNewSession(clear=True)
        self.refreshSessions()

    def sessionPath(self, sid):
        return os.path.join(self.sessionsDir(), sid + ".json")

    def collectPoints(self):
        out = {m: [] for m in STRUKTURER}
        pos = [0.0, 0.0, 0.0]
        for n in self.bv4Nodes():
            modul = n.GetAttribute(ATTR_MODUL)
            if modul not in out:
                continue
            for i in self.definedIndices(n):
                n.GetNthControlPointPosition(i, pos)
                out[modul].append({"namn": n.GetNthControlPointLabel(i),
                                   "omrade": n.GetNthControlPointDescription(i),
                                   "bild": n.GetAttribute(ATTR_BILD),
                                   "ras": [round(pos[0], 2), round(pos[1], 2), round(pos[2], 2)]})
        return out

    def scheduleSave(self):
        if self.user and self.session and not self.loadingSession and self.saveTimer:
            self.saveTimer.start()

    def flushSave(self):
        if self.saveTimer is not None:
            self.saveTimer.stop()
        try:
            self.saveSession()
        except Exception as e:
            print("BV4: kunde inte spara sessionen: %s" % e)

    def saveSession(self):
        if not self.user or not self.session or self.loadingSession:
            return
        pts = self.collectPoints()
        path = self.sessionPath(self.session["id"])
        if not any(pts.values()) and not os.path.exists(path):
            return
        self.session["punkter"] = pts
        if self.currentVolume() is not None:
            self.session["bild"] = self.currentImageName()
        self.session["andrad"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.session, f, ensure_ascii=False, indent=1)
        os.replace(tmp, path)
        self.skickaSessioner([self.session])
        self.updateSessionLabel()
        self.refreshSessions()

    def anonymId(self):
        """Slumpat id per konto, så att sessioner kan räknas utan att namnet skickas."""
        data = self.readAccount()
        if not data.get("anonym_id"):
            data["anonym_id"] = str(uuid.uuid4())
            self.writeAccount(data)
        return data["anonym_id"]

    def skickaSessioner(self, sessions):
        if not self.user or not statistikPa(os.path.dirname(os.path.abspath(__file__))):
            return
        try:
            klient = self.anonymId()
            rows = [{"p_klient": klient, "p_session": s["id"], "p_andrad": s.get("andrad") or s.get("skapad"),
                     "p_punkter": s.get("punkter") or {}, "p_version": STAT_VERSION}
                    for s in sessions if s.get("id") and any((s.get("punkter") or {}).values())]
            if rows:
                skickaStatistik(rows)
        except Exception as e:
            print("BV4: kunde inte förbereda statistik (%s)" % e)

    def updateSessionLabel(self):
        if not self.session:
            self.sessionLabel.setText("")
            return
        self.sessionLabel.setText("Aktiv session: <b>%s</b> (sparas automatiskt)" % self.session["skapad"])

    def readSessions(self):
        d = self.sessionsDir()
        res = []
        if os.path.isdir(d):
            for fn in os.listdir(d):
                if fn.endswith(".json"):
                    try:
                        with open(os.path.join(d, fn), encoding="utf-8") as f:
                            res.append(json.load(f))
                    except Exception:
                        pass
        res.sort(key=lambda s: s.get("id", ""), reverse=True)
        return res

    def refreshSessions(self):
        if not self.user:
            return
        self.sessionTree.clear()
        modules = list(STRUKTURER)
        for s in self.readSessions():
            item = qt.QTreeWidgetItem(self.sessionTree)
            label = s.get("skapad", s.get("id", ""))
            if self.session and s.get("id") == self.session.get("id"):
                label += "  (aktiv)"
            item.setText(0, label)
            pts = s.get("punkter", {})
            bilder = sorted(set(p.get("bild") or s.get("bild", "") for v in pts.values() for p in v))
            item.setText(1, ", ".join(b for b in bilder if b))
            for col, modul in enumerate(modules, start=2):
                total = sum(len(v) for v in STRUKTURER[modul].values())
                uniq = len(set(p["namn"] for p in pts.get(modul, [])))
                item.setText(col, "%d/%d" % (uniq, total))
            item.setData(0, NAME_ROLE, s.get("id"))
            item.setToolTip(0, "Senast ändrad: %s" % s.get("andrad", "-"))
            item.setToolTip(1, item.text(1))

    def selectedSessionId(self):
        item = self.sessionTree.currentItem()
        return item.data(0, NAME_ROLE) if item else None

    def onOpenSession(self):
        sid = self.selectedSessionId()
        if sid:
            self.openSessionById(sid)

    def openSessionById(self, sid):
        try:
            with open(self.sessionPath(sid), encoding="utf-8") as f:
                data = json.load(f)
        except Exception as e:
            slicer.util.errorDisplay("Kunde inte öppna sessionen: %s" % e)
            return
        self.flushSave()
        self.cancelPlacing()
        self.clearAllNodes()
        pts = data.get("punkter", {})
        self.loadingSession = True
        try:
            for modul in STRUKTURER:
                for p in pts.get(modul, []):
                    bild = p.get("bild") or data.get("bild") or self.currentImageName()
                    node = self.markupsNode(create=True, modul=modul, bild=bild)
                    if self.pointIndices(node, p["namn"]):  # fler punkter för samma struktur = spår
                        node = self.traceNode(p["namn"], create=True, modul=modul, bild=bild)
                    k = node.AddControlPoint(vtk.vtkVector3d(*p["ras"]), p["namn"])
                    node.SetNthControlPointDescription(k, p.get("omrade", ""))
        finally:
            self.loadingSession = False
        self.session = data
        self.selectImageByName(data.get("bild"))
        best = max(STRUKTURER, key=lambda m: len(pts.get(m, [])))
        if pts.get(best) and best != self.currentModule():
            self.moduleCombo.setCurrentIndex(list(STRUKTURER).index(best))
        self.observeNode(self.markupsNode())
        self.updateVisibility()
        self.refreshMarks()
        self.refreshSessions()
        self.updateSessionLabel()
        n = sum(len(v) for v in pts.values())
        self.statusLabel.setText(
            "Öppnade sessionen %s med %d markeringar. Dubbelklicka på en struktur med ✓ eller ○ för att hoppa dit."
            % (data.get("skapad", sid), n))

    def onDeleteSession(self):
        sid = self.selectedSessionId()
        if not sid:
            return
        if not slicer.util.confirmYesNoDisplay("Radera sessionen %s? Det går inte att ångra." % sid):
            return
        path = self.sessionPath(sid)
        if os.path.exists(path):
            os.remove(path)
        if self.session and self.session.get("id") == sid:
            self.startNewSession(clear=True)
        self.refreshSessions()

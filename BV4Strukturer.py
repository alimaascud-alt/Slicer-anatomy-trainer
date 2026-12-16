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
import random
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
ATTR_MASK = "BV4.mask"  # segmentering (målade hologram) för en bild
MASK_SAMPLES = 30  # utspridda punkter per målad struktur som skickas till statistiken
# Strukturer som består av andra i listan. Målas delarna räknas helheten ut som summan av dem.
DELAR = {
    "Nucleus lentiformis": ["Putamen", "Globus pallidus externus", "Globus pallidus internus"],
    "nucleus caudatus": ["nucleus caudatus caput", "nucleus caudatus corpus", "nucleus caudatus cauda"],
    "Striatum": ["nucleus caudatus", "Putamen", "Nucleus accumbens"],
    "capsula interna": ["Capsula interna, crus anterius", "Capsula interna, genu", "Capsula interna, crus posterius"],
}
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
VERSION = "prov-3"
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
    widget, busy = moduleBusy()  # placering, målning eller öppen dialog
    if busy:
        qt.QTimer.singleShot(2000, reloadWhenUpdated)  # vänta tills placeringen är klar
        return
    UPDATE_STATE["ny"] = False
    reloadNow(widget)
    # fortsätt leta i den nya versionen (eller i den här om omladdningen misslyckades)
    new = sys.modules.get("BV4Strukturer")
    getattr(new, "scheduleUpdateCheck", scheduleUpdateCheck)(CHECK_INTERVAL_MS)


def moduleBusy():
    widget = getattr(slicer.modules, "BV4StrukturerWidget", None)
    busy = qt.QApplication.activeModalWidget() is not None
    if widget is not None:
        busy = busy or any(getattr(widget, a, None) for a in ("pendingName", "loadingSession", "paintName"))
        prov = getattr(widget, "prov", None)
        busy = busy or (prov is not None and prov.pagar())  # ladda aldrig om mitt i ett övningsprov
    return widget, busy


def reloadNow(widget):
    try:
        if widget is not None:
            widget.flushSave()
            slicer.bv4ReloadState = widget.reloadState()
        slicer.util.reloadScriptedModule("BV4Strukturer")
        print("BV4 Strukturer: uppdaterad till senaste versionen.")
    except Exception as e:
        print("BV4 Strukturer: kunde inte ladda om (%s). Starta om Slicer." % e)


WATCH_GEN = object()


def watchOwnFile(gen=None, mtime=None):
    """Testläge (filen ingen_autouppdatering finns): laddar om modulen direkt när filen byts ut,
    så att en ny version kan provas utan att starta om Slicer."""
    gen = gen or WATCH_GEN
    if getattr(sys.modules.get(__name__), "WATCH_GEN", None) is not gen:
        return  # en nyare inläsning av modulen har tagit över
    path = os.path.abspath(__file__)
    try:
        m = os.path.getmtime(path)
    except OSError:
        m = mtime
    if mtime is not None and m != mtime and os.path.exists(os.path.join(os.path.dirname(path), "ingen_autouppdatering")):
        widget, busy = moduleBusy()
        if busy:
            qt.QTimer.singleShot(2000, lambda: watchOwnFile(gen, mtime))
            return
        try:
            with open(path, encoding="utf-8") as f:
                compile(f.read(), path, "exec")
        except Exception:
            mtime = m  # trasig eller halvskriven fil: vänta på nästa
        else:
            reloadNow(widget)
            return
    qt.QTimer.singleShot(3000, lambda: watchOwnFile(gen, m if mtime is None else mtime))


qt.QTimer.singleShot(3000, watchOwnFile)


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



# ============================================================ Övningsprov
# Övningsprov i Slicer: 7 att markera, 3 utmarkerade att namnge,
# 3 funktionsfrågor som text (strukturen ska också markeras), 12 min. Inget rättas och inget sparas:
# eleverna rättar varandra direkt vid datorn eller med en lärare.
ANTAL_MARKERA = 7
ANTAL_NAMNGE = 3
ANTAL_FUNKTION = 3
PROVTID_S = 12 * 60
ATTR_PROVNOD = "BV4.prov"
# Funktionsfrågor om banor och större delar.
PROV_FRAGOR = json.loads(r'''[{"struktur":"basis pontis","fraga":"Var kommer axon från basis pontis terminera?"},{"struktur":"Tractus olfactorius","fraga":"Var kommer axon från tractus olfactorius att terminera?"},{"struktur":"Tractus opticus","fraga":"Var kommer axon från tractus opticus terminera?"},{"struktur":"Colliculus inferior","fraga":"Var kommer axon från colliculus inferior terminera?"},{"struktur":"Colliculus inferior","fraga":"Varifrån får colliculus inferior sina afferenta signaler?"},{"struktur":"Corpus geniculatum mediale","fraga":"Var kommer axon från corpus geniculatum mediale terminera?"},{"struktur":"Corpus geniculatum mediale","fraga":"Varifrån får corpus geniculatum mediale sina afferenta signaler?"},{"struktur":"commissura posterior","fraga":"Var kommer axon från commissura posterior terminera?"},{"struktur":"Nucleus dentatus","fraga":"Var kommer axon från nucleus dentatus terminera?"},{"struktur":"tuberculum cuneatum","fraga":"Var kommer axon från tuberculum cuneatum terminera?"},{"struktur":"nucleus ruber","fraga":"Varifrån får nucleus ruber sina afferenta signaler?"},{"struktur":"Pedunculus cerebellaris superior","fraga":"Beskriv en bana som går i pedunculus cerebellaris superior."},{"struktur":"pedunculus cerebellaris inferior","fraga":"Beskriv vilka banor som går i pedunculus cerebellaris inferior."},{"struktur":"pedunculus cerebellaris medius","fraga":"Beskriv vilka banor som går i pedunculus cerebellaris medius."},{"struktur":"crus cerebri","fraga":"Beskriv vilka banor som går i crus cerebri."},{"struktur":"commissura anterior","fraga":"Vilka delar av hjärnan sammankopplas av commissura anterior?"},{"struktur":"Fasciculus longitudinalis inferior","fraga":"Vilka delar av hjärnan sammankopplas av fasciculus longitudinalis inferior?"},{"struktur":"Tractus corticospinalis lateralis","fraga":"Var börjar och var slutar tractus corticospinalis lateralis, och var korsar den?"},{"struktur":"Tractus corticospinalis anterior","fraga":"Hur skiljer sig tractus corticospinalis anterior från den laterala?"},{"struktur":"Tractus spinothalamicus lateralis","fraga":"Vilken modalitet förmedlar tractus spinothalamicus lateralis, var korsar den och var slutar den?"},{"struktur":"Tractus spinothalamicus anterior","fraga":"Vilken modalitet förmedlar tractus spinothalamicus anterior och var slutar den?"},{"struktur":"Tractus spinocerebellaris posterior","fraga":"Var slutar tractus spinocerebellaris posterior och via vilken pedunkel?"},{"struktur":"Tractus spinocerebellaris anterior","fraga":"Via vilken pedunkel når tractus spinocerebellaris anterior cerebellum?"},{"struktur":"fasciculus gracilis","fraga":"Vilken information går i fasciculus gracilis och var slutar den?"},{"struktur":"fasciculus cuneatus","fraga":"Vilken information går i fasciculus cuneatus och var slutar den?"},{"struktur":"lemniscus medialis","fraga":"Vilken bana bildar lemniscus medialis och var slutar den?"},{"struktur":"decussatio lemnisci medialis","fraga":"Vilka axon korsar i decussatio lemnisci medialis?"},{"struktur":"lemniscus lateralis","fraga":"Vilken signal går i lemniscus lateralis och var slutar den?"},{"struktur":"Radiatio optica","fraga":"Varifrån kommer och var slutar radiatio optica?"},{"struktur":"radiatio acustica","fraga":"Varifrån kommer och var slutar radiatio acustica?"},{"struktur":"Fornix","fraga":"Var kommer axon i fornix att terminera?"},{"struktur":"fasciculus longitudinalis medialis","fraga":"Vilka strukturer kopplar fasciculus longitudinalis medialis (MLF) ihop?"},{"struktur":"fasciculus arcuatus","fraga":"Vilka områden kopplar fasciculus arcuatus ihop och vad händer vid skada?"},{"struktur":"Fasciculus uncinatus","fraga":"Vilka områden kopplar fasciculus uncinatus ihop?"},{"struktur":"cingulum","fraga":"Vilka strukturer förbinds av cingulum?"},{"struktur":"Corpus callosum","fraga":"Vad förbinder corpus callosum?"},{"struktur":"Capsula interna, crus posterius","fraga":"Vilka banor går i capsula internas crus posterius?"},{"struktur":"Capsula interna, genu","fraga":"Vilken bana går i genu capsulae internae?"},{"struktur":"Capsula interna, crus anterius","fraga":"Vilka fibrer går i capsula internas crus anterius?"},{"struktur":"Tractus vestibulospinalis","fraga":"Varifrån kommer tractus vestibulospinalis och vad gör den?"},{"struktur":"Tractus reticulospinalis","fraga":"Varifrån kommer tractus reticulospinalis och vad styr den?"},{"struktur":"Tractus hypothalamospinalis","fraga":"Vad gör tractus hypothalamospinalis och var slutar den?"},{"struktur":"stria medullaris thalami","fraga":"Vilka strukturer förbinder stria medullaris thalami?"},{"struktur":"Fimbria","fraga":"Vad bildar fimbria och vart går fibrerna?"},{"struktur":"Fasciculus longitudinalis superior","fraga":"Vilka lober förbinds av fasciculus longitudinalis superior?"},{"struktur":"Medulla oblongata","fraga":"Vilken vital funktion har sitt centrum i medulla oblongata och pons?"},{"struktur":"Tegmentum mesencephali","fraga":"För vilken typ av motorik är tegmentum mesencephali viktig?"},{"struktur":"Thalamus","fraga":"Vilken viktig roll har thalamus?"},{"struktur":"Hypothalamus","fraga":"På vilket sätt påverkar hypothalamus ryggmärgen?"},{"struktur":"Pons","fraga":"Pons innehåller många olika kärnor, bland annat till kranialnerver. Ge ett exempel."},{"struktur":"Tegmentum pontis","fraga":"Vilken roll har tegmentum pontis för somatosensorik?"},{"struktur":"Cerebellum","fraga":"Vilken är cerebellums huvudsakliga funktion och åt vilken sida verkar den?"},{"struktur":"lobus flocculonodularis","fraga":"Vilken funktion har lobus flocculonodularis?"},{"struktur":"Vermis","fraga":"Vilken funktion har vermis cerebelli?"},{"struktur":"hemispherium cerebelli","fraga":"Vilken funktion har cerebellums laterala hemisfärer?"},{"struktur":"Basal ganglia","fraga":"För vilken typ av minne är basala ganglierna centrala?"},{"struktur":"Hippocampus","fraga":"För vilken typ av minne är hippocampus central?"},{"struktur":"Mesencephalon","fraga":"Vilka kranialnervskärnor ligger i mesencephalon?"},{"struktur":"Diencephalon","fraga":"Vilka huvuddelar ingår i diencephalon?"},{"struktur":"Lobus frontalis","fraga":"Nämn två viktiga funktioner för frontalloben."},{"struktur":"Lobus parietalis","fraga":"Nämn två viktiga funktioner för parietalloben."},{"struktur":"Lobus temporalis","fraga":"Nämn två viktiga funktioner för temporalloben."},{"struktur":"Lobus occipitalis","fraga":"Vilken är occipitallobens huvudfunktion?"},{"struktur":"Lobus insularis","fraga":"Vilken funktion har insula?"},{"struktur":"lobus limbicus","fraga":"Vilken funktion har lobus limbicus?"},{"struktur":"Striatum","fraga":"Vilken roll har striatum i basala ganglierna?"},{"struktur":"truncus encephali","fraga":"Vilka delar ingår i truncus encephali och nämn en livsviktig funktion?"},{"struktur":"Medulla spinalis","fraga":"Var slutar ryggmärgen hos vuxna och vad fortsätter nedanför?"},{"struktur":"Corpus mamillare","fraga":"Vilken huvudsaklig funktion har corpus mamillare?"},{"struktur":"Eminentia mediana","fraga":"Vilken huvudsaklig funktion har eminentia mediana?"},{"struktur":"Infundibulum","fraga":"Vilken funktion har infundibulum?"},{"struktur":"Area postrema","fraga":"Vilken funktion har area postrema?"},{"struktur":"Substantia grisea centralis (PAG)","fraga":"Vad är en central funktion för PAG?"},{"struktur":"Nucleus caeruleus / Locus coeruleus","fraga":"Vilken signalsubstans är locus coeruleus särskilt viktig för?"},{"struktur":"nucleus raphes dorsalis","fraga":"Vilken signalsubstans är nucleus raphes dorsalis viktig för?"},{"struktur":"Area tegmentalis ventralis (VTA)","fraga":"Vilken signalsubstans skickar VTA ut och vart?"},{"struktur":"Substantia nigra","fraga":"Vilken huvudsaklig funktion har substantia nigra?"},{"struktur":"Nucleus accumbens","fraga":"Vilken funktion har nucleus accumbens?"},{"struktur":"nucleus subthalamicus","fraga":"Vad händer vid skada på nucleus subthalamicus?"},{"struktur":"Putamen","fraga":"Vilken huvudfunktion har putamen?"},{"struktur":"Globus pallidus internus","fraga":"Vilken roll har globus pallidus internus i basala ganglierna?"},{"struktur":"Amygdala","fraga":"Vilken funktion är amygdala huvudsakligen associerad med?"},{"struktur":"Corpus geniculatum laterale","fraga":"För vilket sinne är corpus geniculatum laterale viktigast?"},{"struktur":"Habenula","fraga":"Vilken funktion har habenula?"},{"struktur":"glandula pinealis","fraga":"Vad produceras i glandula pinealis?"},{"struktur":"oliva","fraga":"Vilken funktion har oliva?"},{"struktur":"Flocculus","fraga":"I vilken reflex har flocculus en viktig funktion?"},{"struktur":"Pulvinar","fraga":"Vilken funktion har pulvinar?"},{"struktur":"Lamina medullaris interna thalami","fraga":"Vad delar lamina medullaris interna thalami upp?"},{"struktur":"Nucleus reticularis thalami","fraga":"Vad gör nucleus reticularis thalami?"},{"struktur":"Claustrum","fraga":"Mellan vilka två vita banor ligger claustrum?"},{"struktur":"Tuber cinereum","fraga":"Vad finns i tuber cinereum och vad styr det?"},{"struktur":"Tectum mesencephali","fraga":"Vilka funktioner har colliculi superiores och inferiores i tectum?"},{"struktur":"Colliculus superior","fraga":"Vilken funktion har colliculus superior?"},{"struktur":"Fossa rhomboidea","fraga":"Vad utgör fossa rhomboidea och vad finns under dess golv?"},{"struktur":"colliculus facialis","fraga":"Vad bildar colliculus facialis?"},{"struktur":"Obex","fraga":"Vilken är den kaudala fortsättningen på obex?"},{"struktur":"Substantia perforata posterior","fraga":"Vilken viktig roll har substantia perforata posterior?"},{"struktur":"Substantia perforata anterior","fraga":"Vilka kärl tränger in genom substantia perforata anterior?"},{"struktur":"Fornix","fraga":"Vilken huvudsaklig funktion har fornix?"},{"struktur":"plexus choroideus","fraga":"Vilken huvudsaklig funktion har plexus choroideus?"},{"struktur":"Septum pellucidum","fraga":"Vad skiljer septum pellucidum åt?"},{"struktur":"Gyrus precentralis","fraga":"Vilken huvudsaklig funktion har gyrus precentralis?"},{"struktur":"Gyrus postcentralis","fraga":"Vilken huvudsaklig funktion har gyrus postcentralis?"},{"struktur":"Cuneus","fraga":"För vilken del av synfältet är cuneus viktig?"},{"struktur":"gyrus lingualis","fraga":"För vilken del av synfältet är gyrus lingualis viktig?"},{"struktur":"Gyrus cinguli","fraga":"För vilken kognitiv funktion är gyrus cinguli viktig?"},{"struktur":"cortex orbitofrontalis","fraga":"För vilken kognitiv funktion är cortex orbitofrontalis viktig?"},{"struktur":"Operculum frontale","fraga":"Nämn en viktig funktion som sköts i operculum frontale."},{"struktur":"Gyrus subcallosus","fraga":"Vilken emotion är gyrus subcallosus sammankopplad med?"},{"struktur":"Praecuneus","fraga":"Vilket hjärnnätverk är praecuneus mest sammankopplat med?"},{"struktur":"gyrus fusiformis / occipitotemporalis","fraga":"Vilken huvudsaklig funktion har gyrus fusiformis?"},{"struktur":"area Broca","fraga":"Var ligger Brocas område och vad ger en skada?"},{"struktur":"area Wernicke","fraga":"Var ligger Wernickes område och vad ger en skada?"},{"struktur":"Gyrus angularis","fraga":"Vilken funktion har gyrus angularis (vänster)?"},{"struktur":"area oculomotoria frontalis (area 8)","fraga":"Vilken funktion har frontala ögonfältet (area 8)?"},{"struktur":"Cortex prefrontalis","fraga":"Vilken funktion har prefrontala cortex?"},{"struktur":"Hippocampus","fraga":"Vilken bana är hippocampus huvudsakliga utgång?"},{"struktur":"Cortex piriformis","fraga":"Vilken funktion har cortex piriformis?"},{"struktur":"n. oculomotorius","fraga":"Vilken funktion har n. oculomotorius?"},{"struktur":"n. trochlearis","fraga":"Vilken funktion har n. trochlearis?"},{"struktur":"n. abducens","fraga":"Vilken funktion har n. abducens?"},{"struktur":"n. trigeminus","fraga":"Vilken funktion har n. trigeminus?"},{"struktur":"n. facialis","fraga":"Vilken somatisk funktion har n. facialis?"},{"struktur":"n. vestibulocochlearis","fraga":"Vilken funktion har n. vestibulocochlearis?"},{"struktur":"n. glossopharyngeus","fraga":"Vilken funktion har n. glossopharyngeus?"},{"struktur":"n. vagus","fraga":"Vilken funktion har n. vagus?"},{"struktur":"n. accessorius","fraga":"Vilken funktion har n. accessorius?"},{"struktur":"n. hypoglossus","fraga":"Vilken funktion har n. hypoglossus?"},{"struktur":"n. opticus","fraga":"Vad händer med synfältet vid skada på chiasma opticum (mitten)?"},{"struktur":"Chiasma opticum","fraga":"Vilka fibrer korsar i chiasma opticum?"},{"struktur":"Tractus opticus","fraga":"Vilket synfältsbortfall ger en skada på höger tractus opticus?"},{"struktur":"arachnoidea mater","fraga":"Vilken funktion har arachnoidea mater?"},{"struktur":"Dura mater","fraga":"Vilken funktion har dura mater?"},{"struktur":"pia mater","fraga":"Vilken funktion har pia mater?"},{"struktur":"Granulationes arachnoideae","fraga":"Vilken funktion har granulationes arachnoideae?"},{"struktur":"Ventriculus lateralis","fraga":"Hur tömmer sig de laterala ventriklarna?"},{"struktur":"ventriculus tertius","fraga":"Hur tömmer sig ventriculus tertius till fjärde ventrikeln?"},{"struktur":"aqueductus cerebri/mesencephali","fraga":"Mellan vilka ventriklar går aqueductus cerebri?"},{"struktur":"ventriculus quartus","fraga":"Var tömmer sig ventriculus quartus?"},{"struktur":"Cisterna magna","fraga":"Vilken ventrikel tömmer sig i cisterna magna?"},{"struktur":"cauda equina","fraga":"Vad innehåller cauda equina?"},{"struktur":"sinus sagittalis superior","fraga":"Hur når blodet sinus sagittalis superior?"},{"struktur":"confluens sinuum","fraga":"Vilka sinus går ihop i confluens sinuum?"},{"struktur":"Sinus rectus","fraga":"Till vilket kärl tömmer sig sinus rectus?"},{"struktur":"sinus sigmoideus","fraga":"Var tömmer sig sinus sigmoideus?"},{"struktur":"v. cerebri magna","fraga":"Vilka vener bildar v. cerebri magna (Galeni) och var tömmer den sig?"},{"struktur":"a. basilaris","fraga":"Vilken del av hjärnan försörjs med blod från a. basilaris?"},{"struktur":"a. cerebri posterior","fraga":"Vilken del av hjärnan försörjs med blod från a. cerebri posterior?"},{"struktur":"a. cerebri media","fraga":"Vilken del av hjärnan försörjs med blod från a. cerebri media?"},{"struktur":"a. cerebri anterior","fraga":"Vilken del av hjärnan försörjs med blod från a. cerebri anterior?"},{"struktur":"a. cerebelli inferior anterior","fraga":"Vilken del av hjärnan försörjs med blod från a. cerebelli inferior anterior?"},{"struktur":"a. cerebelli inferior posterior","fraga":"Vilken del av hjärnan försörjs med blod från a. cerebelli inferior posterior?"},{"struktur":"a. vertebralis","fraga":"Vilken del av hjärnan försörjs med blod från a. vertebralis?"},{"struktur":"a. choroidea anterior","fraga":"Vilken del av hjärnan försörjs med blod från a. choroidea anterior?"},{"struktur":"a. lenticulostriatae laterales","fraga":"Vilken del av hjärnan försörjs med blod via a. lenticulostriatae laterales?"}]''')
# Utmarkerade punkter per bild.
PROV_PUNKTER = json.loads(r'''[{"namn":"Substantia nigra","bild":"Big brain 400 ljus","ras":[7.2,-8.3,-13.8]},{"namn":"Crus cerebri","bild":"Big brain 400 ljus","ras":[13.1,-11.2,-13.8]},{"namn":"Nucleus ruber","bild":"Big brain 400 ljus","ras":[8.2,-22.2,-13.8]},{"namn":"Area tegmentalis ventralis (VTA)","bild":"Big brain 400 ljus","ras":[4.0,-13.3,-12.4]},{"namn":"Corpus geniculatum laterale","bild":"Big brain 400 ljus","ras":[23.3,-26.6,-7.0]},{"namn":"Lobus insularis","bild":"Big brain 400 ljus","ras":[26.2,-11.2,14.3]},{"namn":"Operculum temporale","bild":"Big brain 400 ljus","ras":[50.8,-10.3,6.8]},{"namn":"Operculum parietale","bild":"Big brain 400 ljus","ras":[25.0,-31.0,11.1]},{"namn":"Commissura anterior","bild":"Big brain 400 ljus","ras":[12.8,4.7,-9.8]},{"namn":"Sulcus centralis","bild":"Big brain 400 ljus","ras":[4.1,79.0,-32.5]},{"namn":"Sulcus olfactorius","bild":"Ex_vivo 500","ras":[-7.7,33.2,-30.2]},{"namn":"Bulbus olfactorius","bild":"Ex_vivo 500","ras":[5.8,37.6,-31.0]},{"namn":"Pons","bild":"Ex_vivo 500","ras":[-0.2,-48.7,-65.7]},{"namn":"Medulla oblongata","bild":"Ex_vivo 500","ras":[-0.2,-48.7,-65.7]},{"namn":"Colliculus superior","bild":"Ex_vivo 500","ras":[0.8,-39.2,-12.7]},{"namn":"Colliculus inferior","bild":"Ex_vivo 500","ras":[0.8,-39.2,-12.7]},{"namn":"Corpora quadrigemina","bild":"Ex_vivo 500","ras":[0.7,-36.2,-5.8]},{"namn":"Aqueductus cerebri/mesencephali","bild":"Ex_vivo 500","ras":[0.4,-32.8,-9.0]},{"namn":"Nucleus raphes dorsalis","bild":"Ex_vivo 500","ras":[0.3,-33.8,-16.6]},{"namn":"Pedunculus cerebri","bild":"Ex_vivo 500","ras":[2.2,-32.8,-14.0]},{"namn":"Crus cerebri","bild":"Ex_vivo 500","ras":[-16.7,-19.0,-15.8]},{"namn":"Substantia nigra","bild":"Ex_vivo 500","ras":[10.4,-16.6,-10.4]},{"namn":"Fossa interpeduncularis","bild":"Ex_vivo 500","ras":[-3.8,-12.8,-17.0]},{"namn":"Substantia perforata posterior","bild":"Ex_vivo 500","ras":[5.1,-12.8,-17.0]},{"namn":"N. oculomotorius","bild":"Ex_vivo 500","ras":[8.4,-8.4,-27.2]},{"namn":"N. trochlearis","bild":"Ex_vivo 500","ras":[12.6,-29.3,-19.6]},{"namn":"Basis pontis","bild":"Ex_vivo 500","ras":[3.1,-28.2,-48.1]},{"namn":"Pedunculus cerebellaris medius","bild":"Ex_vivo 500","ras":[-5.6,-19.2,-29.0]},{"namn":"Pyramis medullae oblongatae","bild":"Ex_vivo 500","ras":[-0.4,-34.2,-54.2]},{"namn":"Oliva","bild":"Ex_vivo 500","ras":[3.5,-31.7,-53.4]},{"namn":"A. basilaris","bild":"Ex_vivo 500","ras":[-2.6,-11.8,-35.6]},{"namn":"Ventriculus quartus","bild":"Ex_vivo 500","ras":[2.7,-48.5,-29.0]},{"namn":"Fossa rhomboidea","bild":"Ex_vivo 500","ras":[-4.1,-39.9,-29.0]},{"namn":"Sulcus medianus","bild":"Ex_vivo 500","ras":[-0.5,-38.3,-29.0]},{"namn":"Eminentia medialis","bild":"Ex_vivo 500","ras":[1.2,-39.0,-29.0]},{"namn":"Nucleus caeruleus / Locus coeruleus","bild":"Ex_vivo 500","ras":[2.9,-35.5,-20.6]},{"namn":"Canalis centralis","bild":"Ex_vivo 500","ras":[-1.1,-45.7,-46.8]},{"namn":"Obex","bild":"Ex_vivo 500","ras":[-2.2,-46.7,-49.7]},{"namn":"Area postrema","bild":"Ex_vivo 500","ras":[-1.9,-46.3,-53.2]},{"namn":"Tuberculum gracile","bild":"Ex_vivo 500","ras":[-0.7,-46.7,-55.6]},{"namn":"Tuberculum cuneatum","bild":"Ex_vivo 500","ras":[4.1,-47.8,-55.6]},{"namn":"Fasciculus cuneatus","bild":"Ex_vivo 500","ras":[0.1,-51.1,-60.8]},{"namn":"Fasciculus gracilis","bild":"Ex_vivo 500","ras":[0.1,-51.1,-60.8]},{"namn":"N. trigeminus","bild":"Ex_vivo 500","ras":[-6.5,-21.8,-39.9]},{"namn":"Flocculus","bild":"Ex_vivo 500","ras":[23.6,-34.3,-43.6]},{"namn":"N. vestibulocochlearis","bild":"Ex_vivo 500","ras":[16.5,-36.7,-43.8]},{"namn":"Lemniscus lateralis","bild":"Ex_vivo 500","ras":[7.5,-35.7,-21.6]},{"namn":"Corpus geniculatum mediale","bild":"Ex_vivo 500","ras":[18.0,-23.6,-7.6]},{"namn":"Corpus geniculatum laterale","bild":"Ex_vivo 500","ras":[21.1,-26.5,-6.8]},{"namn":"Gyri temporales transversi","bild":"Ex_vivo 500","ras":[48.6,3.6,-6.4]},{"namn":"Planum temporale","bild":"Ex_vivo 500","ras":[42.0,-21.0,11.0]},{"namn":"Sulcus calcarinus","bild":"Ex_vivo 500","ras":[-2.7,-85.9,-1.8]},{"namn":"Gyrus lingualis","bild":"Ex_vivo 500","ras":[-4.5,-81.0,7.0]},{"namn":"Nucleus caudatus","bild":"Ex_vivo 500","ras":[10.6,10.4,15.1]},{"namn":"Foramen interventriculare","bild":"Ex_vivo 500","ras":[3.0,-1.2,12.6]},{"namn":"Nucleus caudatus caput","bild":"Ex_vivo 500","ras":[10.6,16.5,12.8]},{"namn":"Thalamus","bild":"Ex_vivo 500","ras":[16.8,-9.2,26.2]},{"namn":"Nucleus caudatus corpus","bild":"Ex_vivo 500","ras":[16.8,-9.2,26.6]},{"namn":"Nucleus caudatus cauda","bild":"Ex_vivo 500","ras":[24.3,-33.2,16.3]},{"namn":"Ventriculus lateralis cornu temporale","bild":"Ex_vivo 500","ras":[37.4,-23.9,-10.6]},{"namn":"Globus pallidus externus","bild":"Ex_vivo 500","ras":[20.4,-7.7,-0.4]},{"namn":"Capsula externa","bild":"Ex_vivo 500","ras":[33.9,-15.7,-0.4]},{"namn":"Claustrum","bild":"Ex_vivo 500","ras":[28.3,23.1,-0.4]},{"namn":"Nucleus subthalamicus","bild":"Ex_vivo 500","ras":[-10.6,-10.1,-9.0]},{"namn":"Gyrus frontalis superior","bild":"Ex_vivo 500","ras":[14.0,-15.6,55.8]},{"namn":"Nuclei pontis","bild":"Ex_vivo 500","ras":[4.0,-23.2,-31.2]},{"namn":"Nucleus dentatus","bild":"Ex_vivo 500","ras":[-16.7,-60.1,-30.5]},{"namn":"Pedunculus cerebellaris superior","bild":"Ex_vivo 500","ras":[-6.3,-35.0,-22.5]},{"namn":"Nucleus ruber","bild":"Ex_vivo 500","ras":[-6.4,-20.4,-10.4]},{"namn":"Amygdala","bild":"Ex_vivo 500","ras":[21.6,1.6,-35.2]},{"namn":"Gyrus parahippocampalis","bild":"Ex_vivo 500","ras":[11.6,-4.6,-21.4]},{"namn":"Uncus","bild":"Ex_vivo 500","ras":[11.6,-4.6,-22.0]},{"namn":"Sulcus collateralis","bild":"Ex_vivo 500","ras":[25.7,-8.0,-33.3]},{"namn":"Hippocampus","bild":"Ex_vivo 500","ras":[24.4,-8.6,-23.0]},{"namn":"Fimbria","bild":"Ex_vivo 500","ras":[25.8,-20.4,-12.0]},{"namn":"Gyrus dentatus","bild":"Ex_vivo 500","ras":[25.8,-21.4,-13.2]},{"namn":"Fornix","bild":"Ex_vivo 500","ras":[26.6,-22.2,-12.1]},{"namn":"Commissura anterior","bild":"Ex_vivo 500","ras":[-6.8,3.6,-5.0]},{"namn":"Corpus mamillare","bild":"Ex_vivo 500","ras":[-1.6,-7.8,-14.2]},{"namn":"Nucleus accumbens","bild":"Ex_vivo 500","ras":[14.1,8.0,-13.9]},{"namn":"Cortex orbitofrontalis","bild":"Ex_vivo 500","ras":[-0.2,9.3,-20.2]},{"namn":"Gyrus rectus","bild":"Ex_vivo 500","ras":[-1.0,46.0,-27.4]},{"namn":"Cortex prefrontalis","bild":"Ex_vivo 500","ras":[-11.7,-42.4,55.8]},{"namn":"Gyrus precentralis","bild":"Ex_vivo 500","ras":[41.2,-13.7,58.6]},{"namn":"Sulcus centralis","bild":"Ex_vivo 500","ras":[27.4,-27.6,58.0]},{"namn":"Area premotoria / area motoria supplementaria","bild":"Ex_vivo 500","ras":[21.8,-17.0,56.6]},{"namn":"Area tegmentalis ventralis (VTA)","bild":"Ex_vivo 500","ras":[8.3,-15.1,-16.0]},{"namn":"Stria genari","bild":"Ex_vivo 500","ras":[25.1,-77.9,3.9]},{"namn":"Radiatio optica","bild":"Ex_vivo 500","ras":[35.0,-65.4,4.0]},{"namn":"Stria medullaris thalami","bild":"Ex_vivo 500","ras":[-0.8,-16.1,10.3]},{"namn":"Fasciculus longitudinalis medialis","bild":"Ex_vivo 500","ras":[1.6,-33.7,-34.9]},{"namn":"Ventriculus tertius","bild":"Ex_vivo 500","ras":[1.5,-13.6,15.8]},{"namn":"Capsula interna","bild":"Ex_vivo 500","ras":[1.3,4.8,7.3]},{"namn":"Putamen","bild":"Ex_vivo 500","ras":[24.4,14.3,2.4]},{"namn":"Globus pallidus internus","bild":"Ex_vivo 500","ras":[15.2,-3.2,-0.2]},{"namn":"Pes hippocampi","bild":"Ex_vivo 500","ras":[18.4,-10.3,-24.1]},{"namn":"Tractus opticus","bild":"Ex_vivo 500","ras":[8.4,-0.5,-17.9]},{"namn":"Sulcus hypothalamicus","bild":"Ex_vivo 500","ras":[-2.1,-28.2,4.2]},{"namn":"Chiasma opticum","bild":"Ex_vivo 500","ras":[-4.3,6.4,-22.3]},{"namn":"Habenula","bild":"Ex_vivo 500","ras":[-2.6,-24.0,0.4]},{"namn":"N. opticus","bild":"Ex_vivo 500","ras":[6.4,9.1,-24.9]},{"namn":"Adhesio interthalamica","bild":"Ex_vivo 500","ras":[0.2,-15.7,5.4]},{"namn":"Lamina medullaris interna thalami","bild":"Ex_vivo 500","ras":[6.0,-11.9,12.4]},{"namn":"Lamina terminalis","bild":"Ex_vivo 500","ras":[-1.7,5.3,-14.2]},{"namn":"Eminentia mediana","bild":"Ex_vivo 500","ras":[-1.7,2.3,-17.2]},{"namn":"Ventriculus lateralis cornu frontale","bild":"Ex_vivo 500","ras":[8.3,-28.0,13.6]},{"namn":"A. ophthalmica","bild":"In vivo 7T 500M","ras":[20.1,30.1,-21.1]},{"namn":"Tractus opticus","bild":"In vivo 7T 500M","ras":[4.6,-0.2,-10.3]},{"namn":"Corpus geniculatum laterale","bild":"In vivo 7T 500M","ras":[22.8,-27.5,-3.7]},{"namn":"Gyrus parahippocampalis","bild":"In vivo 7T 500M","ras":[27.4,-26.1,-15.8]},{"namn":"Gyrus fusiformis / occipitotemporalis","bild":"In vivo 7T 500M","ras":[39.8,-25.5,-25.2]},{"namn":"Chiasma opticum","bild":"In vivo 7T 500M","ras":[4.4,1.2,-11.6]},{"namn":"Corpus geniculatum mediale","bild":"In vivo 7T 500M","ras":[17.4,-28.0,-2.7]},{"namn":"Ventriculus lateralis cornu temporale","bild":"In vivo 7T 500M","ras":[31.5,-8.0,-12.8]},{"namn":"Hippocampus","bild":"In vivo 7T 500M","ras":[17.5,-8.0,-12.2]},{"namn":"Sulcus collateralis","bild":"In vivo 7T 500M","ras":[32.5,-8.0,-21.9]},{"namn":"Sulcus occipitotemporalis","bild":"In vivo 7T 500M","ras":[42.6,-16.3,-21.7]},{"namn":"Planum temporale","bild":"In vivo 7T 500M","ras":[35.3,-32.0,14.6]},{"namn":"Crus cerebri","bild":"In vivo 7T 500M","ras":[6.8,-16.5,-9.4]},{"namn":"Substantia nigra","bild":"In vivo 7T 500M","ras":[6.9,-16.2,-9.2]},{"namn":"Tegmentum mesencephali","bild":"In vivo 7T 500M","ras":[7.9,-32.1,-9.2]},{"namn":"Aqueductus cerebri/mesencephali","bild":"In vivo 7T 500M","ras":[6.0,-32.3,-9.2]},{"namn":"Ventriculus tertius","bild":"In vivo 7T 500M","ras":[0.4,-1.7,-6.4]},{"namn":"Hypothalamus","bild":"In vivo 7T 500M","ras":[2.9,3.3,-10.7]},{"namn":"Infundibulum","bild":"In vivo 7T 500M","ras":[0.4,-5.2,-10.2]},{"namn":"Tuber cinereum","bild":"In vivo 7T 500M","ras":[0.3,-10.0,-8.7]},{"namn":"Eminentia mediana","bild":"In vivo 7T 500M","ras":[-1.6,-5.7,-8.2]},{"namn":"Tectum mesencephali","bild":"In vivo 7T 500M","ras":[0.3,-30.2,1.4]},{"namn":"Mesencephalon","bild":"In vivo 7T 500M","ras":[-8.2,-26.3,-12.4]},{"namn":"Fossa interpeduncularis","bild":"In vivo 7T 500M","ras":[1.5,-19.5,-12.2]},{"namn":"N. oculomotorius","bild":"In vivo 7T 500M","ras":[2.0,-12.5,-13.9]},{"namn":"Gyrus angularis","bild":"In vivo 7T 500M","ras":[-37.1,-65.2,50.3]},{"namn":"Gyrus temporalis medius","bild":"In vivo 7T 500M","ras":[-41.8,-59.8,51.3]},{"namn":"Sulcus intraparietalis","bild":"In vivo 7T 500M","ras":[-25.2,-67.5,43.3]},{"namn":"N. facialis","bild":"In vivo 7T 500M","ras":[19.0,-31.8,-34.2]},{"namn":"Gyrus frontalis medius","bild":"In vivo 7T 500M","ras":[25.3,9.7,48.3]},{"namn":"Cortex motorius primarius (area 4)","bild":"In vivo 7T 500M","ras":[9.5,16.2,51.8]},{"namn":"Sulcus centralis","bild":"In vivo 7T 500M","ras":[19.5,-36.0,54.3]},{"namn":"Sulcus marginalis","bild":"In vivo 7T 500M","ras":[4.8,-52.0,70.1]},{"namn":"Gyrus postcentralis","bild":"In vivo 7T 500M","ras":[23.4,-38.2,63.3]},{"namn":"Area premotoria / area motoria supplementaria","bild":"In vivo 7T 500M","ras":[2.4,-22.7,50.8]},{"namn":"Area oculomotoria frontalis (area 8)","bild":"In vivo 7T 500M","ras":[20.3,-12.5,52.5]},{"namn":"Centrum semiovale","bild":"In vivo 7T 500M","ras":[28.0,-22.8,39.3]},{"namn":"Corona radiata","bild":"In vivo 7T 500M","ras":[24.3,-14.3,20.7]},{"namn":"Capsula interna","bild":"In vivo 7T 500M","ras":[20.5,-17.5,15.6]},{"namn":"Cerebellum","bild":"In vivo 7T 500M","ras":[0.9,-66.7,-16.2]},{"namn":"Fissura prima","bild":"In vivo 7T 500M","ras":[0.5,-60.5,-18.9]},{"namn":"Fissura posterior superior/ postclivalis","bild":"In vivo 7T 500M","ras":[26.0,-78.5,-30.4]},{"namn":"Gyrus cinguli","bild":"In vivo 7T 500M","ras":[50.6,-52.8,-13.8]},{"namn":"Sulcus precentralis","bild":"In vivo 7T 500M","ras":[29.0,-18.3,54.5]},{"namn":"Cortex prefrontalis","bild":"In vivo 7T 500M","ras":[0.8,19.2,54.5]},{"namn":"Cortex orbitofrontalis","bild":"In vivo 7T 500M","ras":[31.9,47.3,-1.2]},{"namn":"Fimbria","bild":"In vivo 7T 500M","ras":[31.8,-22.3,-4.9]},{"namn":"Gyrus dentatus","bild":"In vivo 7T 500M","ras":[25.8,-22.3,-9.4]},{"namn":"Substantia perforata anterior","bild":"In vivo 7T 500M","ras":[14.1,-1.0,-6.7]},{"namn":"Basal ganglia","bild":"In vivo 7T 500M","ras":[11.0,4.5,-9.0]},{"namn":"Ventriculus lateralis","bild":"In vivo 7T 500M","ras":[-2.6,6.9,12.0]},{"namn":"Basis pontis","bild":"In vivo 7T 500M","ras":[0.2,-21.2,-18.4]},{"namn":"Lobus frontalis","bild":"In vivo 7T 500M","ras":[-24.1,41.0,41.4]},{"namn":"Nucleus caudatus","bild":"In vivo 7T 500M","ras":[13.0,15.3,6.1]},{"namn":"Globus pallidus externus","bild":"In vivo 7T 500M","ras":[15.8,1.0,0.3]},{"namn":"Foramen interventriculare","bild":"In vivo 7T 500M","ras":[3.1,-6.8,14.2]},{"namn":"Thalamus","bild":"In vivo 7T 500M","ras":[3.9,-8.3,9.4]},{"namn":"Amygdala","bild":"In vivo 7T 500M","ras":[21.8,-2.0,-22.6]},{"namn":"A. basilaris","bild":"In vivo 7T 500M","ras":[2.4,-13.6,-17.1]},{"namn":"A. cerebri posterior","bild":"In vivo 7T 500M","ras":[-2.8,-13.4,-15.7]},{"namn":"A. carotis interna","bild":"In vivo 7T 500M","ras":[9.7,-9.3,-32.3]},{"namn":"A. cerebelli inferior posterior","bild":"In vivo 7T 500M","ras":[-10.1,-37.0,-42.8]},{"namn":"A. cerebelli inferior anterior","bild":"In vivo 7T 500M","ras":[-0.1,-15.8,-39.5]}]''')


def arRyggbild(namn):
    """Bilderna i kursens Ryggmärg.mrb heter sub-01_T2TSE, sub-09_CISS, sub-barcelona06_T1w."""
    return bool(re.search(r"(?i)^sub-|rygg|spin", namn or ""))


def provKortBild(namn):
    n = (namn or "").lower().replace("_", " ")
    for nyckel, kort in (("ex vivo", "Ex vivo"), ("in vivo", "In vivo"), ("big brain", "BigBrain")):
        if nyckel in n:
            return kort
    return namn


class Ovningsprov(VTKObservationMixin):
    """Övningsprov i Slicer. Rättar inget."""
    def __init__(self, widget, layout):
        VTKObservationMixin.__init__(self)
        self.w = widget
        self.fragor = []
        self.aktiv = None
        self.svarNode = None
        self.utNode = None
        self.dolda = []
        self.slut = None
        self.last = False  # inlämnat eller öppnat för rättning: inget kan ändras
        self.timer = None
        self.provId = None
        self.bygg(layout)
        self.tabortProvNoder()  # rester från en tidigare inläsning av modulen

    def bygg(self, layout):
        self.STRUKTURER = STRUKTURER
        self.allaNamn = sorted({n for mod in self.STRUKTURER.values() for cat in mod.values() for n in cat},
                               key=str.lower)
        self.bank = PROV_FRAGOR
        self.punkter = PROV_PUNKTER

        box = qt.QGroupBox("Övningsprov")  # alltid synlig, kan inte fällas ihop
        box.setStyleSheet("QGroupBox { font-weight: bold; }")
        layout.insertWidget(1, box)  # direkt under konto och sessioner
        self.box = box
        lay = qt.QVBoxLayout(box)

        info = qt.QLabel("Övningsprov: <b>7</b> att markera, <b>3</b> utmarkerade att namnge, "
                         "<b>3</b> funktionsfrågor (säg svaret högt), <b>12 min</b>. Rätta varandra efteråt.")
        info.setWordWrap(True)
        lay.addWidget(info)

        r = qt.QHBoxLayout()
        r.addWidget(qt.QLabel("Strukturer från:"))
        self.modulCombo = qt.QComboBox()
        self.modulCombo.addItem("Hela listan")
        for m in self.STRUKTURER:
            self.modulCombo.addItem(m)
        r.addWidget(self.modulCombo, 1)
        self.tidCheck = qt.QCheckBox("Tid 12 min")
        self.tidCheck.checked = True
        r.addWidget(self.tidCheck)
        lay.addLayout(r)

        r = qt.QHBoxLayout()
        self.startButton = qt.QPushButton("Starta nytt prov")
        self.lamnaButton = qt.QPushButton("Lämna in")
        self.lamnaButton.enabled = False
        self.avslutaButton = qt.QPushButton("Avsluta")
        self.avslutaButton.toolTip = "Tar bort provets punkter och visar dina vanliga markeringar igen"
        self.avslutaButton.enabled = False
        r.addWidget(self.startButton)
        r.addWidget(self.lamnaButton)
        r.addWidget(self.avslutaButton)
        lay.addLayout(r)

        self.tidLabel = qt.QLabel("")
        self.tidLabel.setStyleSheet("font-size: 16px; font-weight: bold")
        lay.addWidget(self.tidLabel)

        self.svarBox = qt.QWidget()
        sb = qt.QVBoxLayout(self.svarBox)
        sb.setContentsMargins(0, 0, 0, 0)
        self.fragaLabel = qt.QLabel("")
        self.fragaLabel.setWordWrap(True)
        self.fragaLabel.setStyleSheet("font-size: 14px")
        self.fragaLabel.setMinimumHeight(72)  # plats för frågor på tre rader
        sb.addWidget(self.fragaLabel)
        self.namnEdit = qt.QLineEdit()
        self.namnEdit.setPlaceholderText("Skriv strukturens namn ...")
        sb.addWidget(self.namnEdit)
        self.funkEdit = qt.QPlainTextEdit()
        self.funkEdit.setPlaceholderText("Skriv strukturens funktion ...")
        self.funkEdit.setVisible(False)  # funktionen sägs högt, inget skrivs
        self.funkEdit.setMaximumHeight(90)
        sb.addWidget(self.funkEdit)
        lay.addWidget(self.svarBox)
        self.svarBox.setVisible(False)

        self.lista = qt.QTreeWidget()
        self.lista.setHeaderLabels(["#", "Uppgift", "Bild"])
        self.lista.setRootIsDecorated(False)
        self.lista.setMinimumHeight(220)
        self.lista.setVisible(False)  # syns bara under ett prov, så att strukturlistan får plats
        h = self.lista.header()
        h.setSectionResizeMode(0, qt.QHeaderView.ResizeToContents)
        h.setSectionResizeMode(1, qt.QHeaderView.Stretch)
        h.setSectionResizeMode(2, qt.QHeaderView.ResizeToContents)
        lay.addWidget(self.lista, 1)

        self.status = qt.QLabel("")
        self.status.setWordWrap(True)
        self.status.setTextInteractionFlags(qt.Qt.TextSelectableByMouse)
        lay.addWidget(self.status)

        self.startButton.connect("clicked()", self.startaProv)
        self.lamnaButton.connect("clicked()", self.lamnaIn)
        self.avslutaButton.connect("clicked()", self.avsluta)
        self.lista.connect("itemClicked(QTreeWidgetItem*, int)", self.onValj)
        self.namnEdit.connect("textEdited(QString)", self.onNamnText)
        self.funkEdit.connect("textChanged()", self.onFunkText)

        comp = qt.QCompleter(self.allaNamn)
        comp.setCaseSensitivity(qt.Qt.CaseInsensitive)
        try:
            comp.setFilterMode(qt.Qt.MatchContains)
        except Exception:
            pass
        self.namnEdit.setCompleter(comp)

        self.timer = qt.QTimer()
        self.timer.setInterval(1000)
        self.timer.connect("timeout()", self.tick)

    def cleanup(self):
        if self.timer:
            self.timer.stop()
        self.removeObservers()

    # ------------------------------------------------------------ hjälp
    @staticmethod
    def volymer():
        return [n for n in slicer.util.getNodesByClass("vtkMRMLScalarVolumeNode")
                if not n.GetHideFromEditors() and not n.IsA("vtkMRMLLabelMapVolumeNode")]

    @staticmethod
    def volymNamed(name):
        for n in slicer.util.getNodesByClass("vtkMRMLScalarVolumeNode"):
            if n.GetName() == name:
                return n
        return None

    @staticmethod
    def bakgrund():
        try:
            cn = slicer.app.layoutManager().sliceWidget("Red").sliceLogic().GetSliceCompositeNode()
            vid = cn.GetBackgroundVolumeID()
            return slicer.mrmlScene.GetNodeByID(vid) if vid else None
        except Exception:
            return None

    @staticmethod
    def visaVolym(vol):
        if vol is None:
            return
        byte = vol is not Ovningsprov.bakgrund()
        slicer.util.setSliceViewerLayers(background=vol, foreground=None, label=None)
        if byte:
            slicer.util.resetSliceViews()  # ny bild: centrera så att hela bilden syns
        try:
            slicer.modules.BV4StrukturerWidget.volumeSelector.setCurrentNode(vol)  # håll bildvalet i takt
        except Exception:
            pass

    @staticmethod
    def hoppa(ras):
        slicer.modules.markups.logic().JumpSlicesToLocation(ras[0], ras[1], ras[2], True)

    @staticmethod
    def punktPos(node, i):
        p = [0.0, 0.0, 0.0]
        try:
            node.GetNthControlPointPositionWorld(i, p)
        except TypeError:
            v = node.GetNthControlPointPositionWorld(i)
            p = [v[0], v[1], v[2]]
        return p

    @staticmethod
    def laggTill(node, ras, label):
        if hasattr(node, "AddControlPoint"):
            try:
                return node.AddControlPoint(vtk.vtkVector3d(*ras), label)
            except TypeError:
                return node.AddControlPoint(ras, label)
        return node.AddFiducial(ras[0], ras[1], ras[2], label)

    def nyNode(self, namn, farg):
        node = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLMarkupsFiducialNode", namn)
        node.SetAttribute(ATTR_PROVNOD, "1")
        node.CreateDefaultDisplayNodes()
        d = node.GetDisplayNode()
        d.SetSelectedColor(*farg)
        d.SetColor(*farg)
        d.SetTextScale(2.0)
        try:
            d.SetGlyphScale(2.5)
        except Exception:
            pass
        return node

    def tabortProvNoder(self):
        for n in list(slicer.util.getNodesByClass("vtkMRMLMarkupsFiducialNode")):
            if n.GetAttribute(ATTR_PROVNOD):
                self.removeObservers(n)
                slicer.mrmlScene.RemoveNode(n)
        self.svarNode = self.utNode = None

    def doljAndra(self):
        """Dina vanliga markeringar och hologram göms under provet så att de inte avslöjar svaren."""
        self.w.strukturBox.collapsed = True
        self.w.updateVisibility()

    def visaAndra(self):
        self.w.strukturBox.collapsed = False
        self.w.updateVisibility()

    # ---------------------------------------------------------- skapa prov
    def kandidater(self):
        val = self.modulCombo.currentText
        mods = self.STRUKTURER.values() if val == "Hela listan" else [self.STRUKTURER[val]]
        return sorted({n for mod in mods for cat in mod.values() for n in cat})

    def pagar(self):
        return self.svarNode is not None and not self.last

    def visas(self):
        """Provets punkter ligger i scenen (pågående eller inlämnat prov)."""
        return self.svarNode is not None

    def startaProv(self):
        vols = self.volymer()
        if not vols:
            slicer.util.warningDisplay("Ingen bild är laddad. Klicka på Datafil ... uppe i panelen och välj din .mrb-fil.",
                                       windowTitle="BV4 Strukturer")
            return
        if self.pagar() and not slicer.util.confirmYesNoDisplay("Ett prov pågår. Kasta det och starta ett nytt?"):
            return
        if not self.pagar() and self.svarNode is None:
            self.forraBild = self.bakgrund()  # återställs när provet avslutas
        self.tabortProvNoder()
        self.doljAndra()
        rnd = random.Random()
        volNamn = {v.GetName() for v in vols}
        kand = set(self.kandidater())
        punkter = [p for p in self.punkter if p["bild"] in volNamn]

        # 3 funktionsfrågor som text: frågan gäller en struktur som också ska markeras
        bank = [b for b in self.bank if b["struktur"] in kand] or list(self.bank)
        rnd.shuffle(bank)
        funktion, sett = [], set()
        for b in bank:
            if len(funktion) == ANTAL_FUNKTION:
                break
            if b["struktur"] not in sett:
                funktion.append(b)
                sett.add(b["struktur"])

        # 3 utmarkerade att namnge, inte samma som funktionsfrågorna
        pool = [p for p in punkter if p["namn"] in kand and p["namn"] not in sett]
        rnd.shuffle(pool)
        namnge, tagna = [], set(sett)
        for p in pool:
            if len(namnge) == ANTAL_NAMNGE:
                break
            if p["namn"] not in tagna:
                namnge.append(p)
                tagna.add(p["namn"])

        # 7 att markera: funktionsfrågornas strukturer + slumpade, slumpad bild per struktur
        fs = [b["struktur"] for b in funktion]
        rest = sorted(kand - tagna)
        markera = fs + rnd.sample(rest, max(0, min(ANTAL_MARKERA - len(fs), len(rest))))
        rnd.shuffle(markera)

        rygg = {n for mod in self.STRUKTURER.values() for kat, ns in mod.items() if kat == "Spinal cord" for n in ns}
        ryggVols = [v for v in vols if arRyggbild(v.GetName())]
        hjarnVols = [v for v in vols if not arRyggbild(v.GetName())] or vols
        self.fragor = []
        for n in markera:
            val = ryggVols if (n in rygg and ryggVols) else hjarnVols
            self.fragor.append({"typ": "markera", "namn": n, "bild": rnd.choice(val).GetName(), "ras": None})
        nr = 1
        for p in namnge:
            self.fragor.append({"typ": "namnge", "nr": nr, "bild": p["bild"], "ras": p["ras"], "svar": "",
                                "namn": p["namn"]})
            nr += 1
        for b in funktion:
            self.fragor.append({"typ": "funktion", "bild": "", "ras": None, "svar": "",
                                "namn": b["struktur"], "fraga": b["fraga"]})

        self.byggNoder()
        self.doljAndra()  # nu när provets punkter finns: göm de vanliga
        self.last = False
        self.aktiv = None
        self.synka()  # inga numrerade punkter syns innan en fråga är vald
        self.provId = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        self.aktiv = None
        self.lamnaButton.enabled = True
        self.avslutaButton.enabled = True
        self.svarBox.setVisible(False)
        self.lista.setVisible(True)
        self.fyllLista()
        self.status.setText("Klicka på en uppgift i listan. Markera: klicka sedan i en snittvy. "
                            "Namnge: skriv namnet i rutan ovanför listan. Funktion: säg svaret högt.")
        if self.tidCheck.checked:
            self.slut = datetime.datetime.now() + datetime.timedelta(seconds=PROVTID_S)
            self.timer.start()
            self.tick()
        else:
            self.slut = None
            self.tidLabel.setText("Ingen tidsgräns")

    def byggNoder(self):
        self.svarNode = self.nyNode("Prov – dina markeringar", (1.0, 0.85, 0.1))
        self.addObserver(self.svarNode, slicer.vtkMRMLMarkupsNode.PointPositionDefinedEvent, self.onPunkt)
        self.utNode = self.nyNode("Prov – utmarkerade", (0.2, 0.6, 1.0))
        self.utNode.SetLocked(True)
        for q in self.fragor:
            if q["typ"] == "namnge":
                self.laggTill(self.utNode, q["ras"], str(q["nr"]))
            elif q.get("ras"):
                self.laggTill(self.svarNode, q["ras"], q["namn"])

    def radText(self, q):
        if q["typ"] == "markera":
            return "Markera: " + q["namn"], provKortBild(q["bild"]), bool(q["ras"])
        if q["typ"] == "namnge":
            return ("Namnge punkt %d%s" % (q["nr"], (": " + q["svar"]) if q["svar"] else ""),
                    provKortBild(q["bild"]), bool(q["svar"]))
        return "Funktion: " + q["fraga"], "", False

    def fyllLista(self):
        self.lista.clear()
        for i, q in enumerate(self.fragor):
            text, bild, klar = self.radText(q)
            it = qt.QTreeWidgetItem([str(i + 1) + (" ✓" if klar else ""), text, bild])
            it.setToolTip(1, text)
            self.lista.addTopLevelItem(it)

    def uppdateraRad(self, i):
        it = self.lista.topLevelItem(i)
        if it is not None:
            text, bild, klar = self.radText(self.fragor[i])
            it.setText(0, str(i + 1) + (" ✓" if klar else ""))
            it.setText(1, text)
            it.setText(2, bild)

    # ------------------------------------------------------------- under provet
    def onValj(self, item, col):
        i = int(item.text(0).split()[0]) - 1
        q = self.fragor[i]
        self.aktiv = i
        self.svarBox.setVisible(True)
        self.namnEdit.setVisible(q["typ"] == "namnge")
        self.funkEdit.setVisible(False)
        self.namnEdit.setReadOnly(self.last)
        self.funkEdit.setReadOnly(self.last)
        if q["bild"]:
            self.visaVolym(self.volymNamed(q["bild"]))
        self.synka()
        if q["typ"] == "funktion":
            self.fragaLabel.setText("<b>Funktionsfråga</b>, säg svaret högt:<br><b>%s</b>" % q["fraga"])
            return
        if q["typ"] == "markera":
            self.fragaLabel.setText("<b>Markera %s</b> i <i>%s</i>." % (q["namn"], q["bild"]))
            if self.last:
                if q["ras"]:
                    self.hoppa(q["ras"])
                else:
                    self.status.setText("Ingen punkt utlagd för %s." % q["namn"])
            else:
                self.placera(i)
            return
        self.hoppa(q["ras"])
        if q["typ"] == "namnge":
            self.fragaLabel.setText("<b>Vad heter strukturen vid punkt %d</b> (blå) i <i>%s</i>?" % (q["nr"], q["bild"]))
            self.namnEdit.setText(q["svar"])
            if not self.last:
                self.namnEdit.setFocus()

    def synka(self):
        """Visa bara den numrerade punkt som frågan gäller, och egna markeringar i den bild som visas."""
        q = self.fragor[self.aktiv] if self.aktiv is not None else None
        aktivNr = str(q["nr"]) if q and q["typ"] == "namnge" else None
        if self.utNode is not None:
            for j in range(self.utNode.GetNumberOfControlPoints()):
                self.utNode.SetNthControlPointVisibility(j, self.utNode.GetNthControlPointLabel(j) == aktivNr)
        if self.svarNode is not None:
            bg = self.bakgrund()
            bildAv = {f["namn"]: f["bild"] for f in self.fragor if f["typ"] == "markera"}
            for j in range(self.svarNode.GetNumberOfControlPoints()):
                b = bildAv.get(self.svarNode.GetNthControlPointLabel(j))
                self.svarNode.SetNthControlPointVisibility(j, bg is None or b is None or b == bg.GetName())

    def placera(self, i):
        q = self.fragor[i]
        node = self.svarNode
        for j in range(node.GetNumberOfControlPoints() - 1, -1, -1):  # flytta: ta bort tidigare punkt
            if node.GetNthControlPointLabel(j) == q["namn"]:
                node.RemoveNthControlPoint(j)
        q["ras"] = None
        self.uppdateraRad(i)
        setFormat = getattr(node, "SetControlPointLabelFormat", None) or getattr(node, "SetMarkupLabelFormat", None)
        if setFormat:
            setFormat(q["namn"])
        sel = slicer.app.applicationLogic().GetSelectionNode()
        sel.SetReferenceActivePlaceNodeClassName("vtkMRMLMarkupsFiducialNode")
        sel.SetActivePlaceNodeID(node.GetID())
        inter = slicer.app.applicationLogic().GetInteractionNode()
        inter.SetPlaceModePersistence(0)
        inter.SetCurrentInteractionMode(inter.Place)
        self.status.setText("Placera <b>%s</b> i <i>%s</i>: klicka i en snittvy." % (q["namn"], q["bild"]))

    def onPunkt(self, caller, event):
        if self.aktiv is None or self.last:
            return
        q = self.fragor[self.aktiv]
        n = caller.GetNumberOfControlPoints()
        if q["typ"] != "markera" or n == 0:
            return
        caller.SetNthControlPointLabel(n - 1, q["namn"])
        q["ras"] = self.punktPos(caller, n - 1)
        bg = self.bakgrund()
        if bg is not None:
            q["bild"] = bg.GetName()  # svaret gäller bilden punkten sattes i
        self.uppdateraRad(self.aktiv)
        self.status.setText("Utlagd: <b>%s</b>. Klicka på raden igen för att flytta." % q["namn"])

    def onNamnText(self, text):
        if self.aktiv is not None and not self.last and self.fragor[self.aktiv]["typ"] == "namnge":
            self.fragor[self.aktiv]["svar"] = text.strip()
            self.uppdateraRad(self.aktiv)

    def onFunkText(self):
        if self.aktiv is not None and not self.last and self.fragor[self.aktiv]["typ"] == "funktion":
            self.fragor[self.aktiv]["svar"] = self.funkEdit.toPlainText().strip()
            self.uppdateraRad(self.aktiv)

    def tick(self):
        if self.slut is None:
            return
        kvar = int((self.slut - datetime.datetime.now()).total_seconds())
        if kvar <= 0:
            self.timer.stop()
            if not self.last:
                self.lamnaIn(tidSlut=True)
            return
        self.tidLabel.setText("Tid kvar: %d:%02d" % (kvar // 60, kvar % 60))
        self.tidLabel.setStyleSheet("font-size: 16px; font-weight: bold; color: %s" % ("red" if kvar < 60 else "black"))

    # ------------------------------------------------------------ inlämning
    def lamnaIn(self, tidSlut=False):
        if not self.fragor or self.last:
            return
        if not tidSlut and not slicer.util.confirmYesNoDisplay("Lämna in provet?"):
            return
        self.timer.stop()
        inter = slicer.app.applicationLogic().GetInteractionNode()
        inter.SetCurrentInteractionMode(inter.ViewTransform)
        self.last = True
        self.svarNode.SetLocked(True)
        self.lamnaButton.enabled = False
        self.tidLabel.setText("Tiden är slut, provet är inlämnat" if tidSlut else "Inlämnat")
        self.tidLabel.setStyleSheet("font-size: 16px; font-weight: bold")
        self.status.setText("Rätta tillsammans med en kurskamrat eller lärare, eller med kursmaterialet: "
                            "klicka på en rad för att se punkten eller svaret. <b>Avsluta</b> tar bort provet.")

    def avsluta(self):
        if self.pagar() and not slicer.util.confirmYesNoDisplay("Provet är inte inlämnat. Avsluta ändå?"):
            return
        self.timer.stop()
        self.tabortProvNoder()
        forra = getattr(self, "forraBild", None)
        if forra is not None and slicer.mrmlScene.IsNodePresent(forra):
            self.visaVolym(forra)
        self.forraBild = None
        self.visaAndra()
        self.fragor = []
        self.lista.clear()
        self.lista.setVisible(False)
        self.svarBox.setVisible(False)
        self.tidLabel.setText("")
        self.status.setText("")
        self.lamnaButton.enabled = False
        self.avslutaButton.enabled = False
        self.last = False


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
        self.paintName = None  # struktur som målas just nu
        self.segEditor = None
        self.maskDirty = False
        self.painted = {}  # bild -> namn på målade strukturer
        self.prov = None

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
        self.extraButton = qt.QPushButton("+ Dataset ...")
        self.extraButton.toolTip = ("Lägg till ett dataset till (t.ex. ett dataset med ryggmärgen) ovanpå det som är laddat. "
                                    "Det laddas sedan automatiskt när du loggar in.")
        ur.addWidget(self.extraButton)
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
        self.paintCheck = qt.QCheckBox("Måla (hologram)")
        self.paintCheck.toolTip = ("Klicka på en struktur och måla den med penseln. Den syns som ett halvgenomskinligt "
                                   "färgat område. Avbryt placering avslutar.")
        traceRow.addWidget(self.traceCheck)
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

        self.paintBox = qt.QWidget()  # penseln från Slicers segmentering, visas bara när man målar
        self.paintLayout = qt.QVBoxLayout(self.paintBox)
        self.paintLayout.setContentsMargins(0, 0, 0, 0)
        self.paintBox.setVisible(False)
        toolRow = qt.QHBoxLayout()
        self.toolButtons = {}
        for effect, label, tip in (("Paint", "Pensel", "Måla med en rund pensel"),
                                   ("Draw", "Rita kontur", "Dra runt kanten; allt innanför fylls i när du släpper musknappen"),
                                   ("Level tracing", "Följ kant", "Följer kanten där gråskalan skiftar; klicka för att fylla"),
                                   ("Erase", "Sudda", "Suddar allt målat under penseln, oavsett struktur")):
            b = qt.QPushButton(label)
            b.checkable = True
            b.toolTip = tip
            b.connect("clicked()", lambda e=effect: self.setPaintTool(e))
            toolRow.addWidget(b)
            self.toolButtons[effect] = b
        self.paintLayout.addLayout(toolRow)
        brushRow = qt.QHBoxLayout()
        self.brushLabel = qt.QLabel("Penselstorlek (mm):")
        brushRow.addWidget(self.brushLabel)
        self.brushSlider = ctk.ctkSliderWidget()
        self.brushSlider.minimum = 0.1
        self.brushSlider.maximum = 20.0
        self.brushSlider.singleStep = 0.1
        self.brushSlider.decimals = 1
        self.brushSlider.value = self.toolSize("Paint")
        self.brushSlider.toolTip = "Pensel och sudd har var sin storlek. Shift + scrollhjul ändrar också storleken."
        self.brushSlider.connect("valueChanged(double)", self.onBrushSize)
        brushRow.addWidget(self.brushSlider)
        self.sphereCheck = qt.QCheckBox("3D (klot)")
        self.sphereCheck.toolTip = "Penseln och suddet tar flera snitt på en gång, som ett klot"
        self.sphereCheck.checked = qt.QSettings().value("BV4Strukturer/klot") in (True, "true", "1")
        self.sphereCheck.connect("toggled(bool)", self.onSphereToggled)
        brushRow.addWidget(self.sphereCheck)
        self.paintLayout.addLayout(brushRow)
        edgeRow = qt.QHBoxLayout()
        for label, tip, fn in (("Väx 0,5 mm", "Flyttar hela kanten utåt", lambda: self.applyWholeEffect("Margin", {"MarginSizeMm": 0.5})),
                               ("Krymp 0,5 mm", "Flyttar hela kanten inåt", lambda: self.applyWholeEffect("Margin", {"MarginSizeMm": -0.5})),
                               ("Jämna kanter", "Tar bort hack och små utstickare",
                                lambda: self.applyWholeEffect("Smoothing", {"SmoothingMethod": "MEDIAN", "KernelSizeMm": 1.0})),
                               ("Fyll mellan snitt", "Måla t.ex. vart 5:e snitt, klicka här så fylls snitten emellan",
                                self.fillBetweenSlices)):
            b = qt.QPushButton(label)
            b.toolTip = tip + " (bara strukturen du målar, i den här bilden). Ångra med Ctrl+Z."
            b.connect("clicked()", fn)
            edgeRow.addWidget(b)
        self.paintLayout.addLayout(edgeRow)
        spreadRow = qt.QHBoxLayout()
        self.spreadButton = qt.QPushButton("Sprid till närliggande snitt")
        self.spreadButton.toolTip = ("Måla strukturen i ett snitt och klicka. Slicer fyller i snitten ovanför och under "
                                     "utifrån bilden (Grow from seeds). Ett förslag: sudda eller ångra om det blir fel.")
        self.spreadButton.connect("clicked()", self.spreadToNeighbours)
        spreadRow.addWidget(self.spreadButton)
        spreadRow.addWidget(qt.QLabel("±mm:"))
        self.spreadSpin = qt.QDoubleSpinBox()
        self.spreadSpin.minimum = 1.0
        self.spreadSpin.maximum = 30.0
        self.spreadSpin.singleStep = 1.0
        self.spreadSpin.value = 5.0
        spreadRow.addWidget(self.spreadSpin)
        self.undoSpreadButton = qt.QPushButton("Ångra spridning")
        self.undoSpreadButton.enabled = False
        self.undoSpreadButton.connect("clicked()", self.undoSpread)
        spreadRow.addWidget(self.undoSpreadButton)
        self.paintLayout.addLayout(spreadRow)
        self.removeMaskButton = qt.QPushButton("Ta bort hologrammet för strukturen")
        self.removeMaskButton.toolTip = "Tar bort det målade området för strukturen i den här bilden"
        self.removeMaskButton.connect("clicked()", self.onRemoveMask)
        self.paintLayout.addWidget(self.removeMaskButton)
        self.maleBox = ctk.ctkCollapsibleButton()  # färgningen (hologram) fälls ut när man vill måla
        self.maleBox.text = "Måla (hologram)"
        self.maleBox.collapsed = True
        maleLay = qt.QVBoxLayout(self.maleBox)
        maleLay.addWidget(self.paintCheck)
        maleLay.addWidget(self.paintBox)
        form.addWidget(self.maleBox)

        fileRow = qt.QHBoxLayout()
        self.saveButton = qt.QPushButton("Exportera fil ...")
        self.loadButton = qt.QPushButton("Importera fil ...")
        fileRow.addWidget(self.saveButton)
        fileRow.addWidget(self.loadButton)
        form.addLayout(fileRow)

        self.layout.setStretchFactor(self.strukturBox, 1)

        # ---- Övningsprov
        self.prov = Ovningsprov(self, self.layout)

        # ---- signaler
        self.loginButton.connect("clicked()", self.onLogin)
        self.userCombo.lineEdit().connect("returnPressed()", self.onLogin)
        self.logoutButton.connect("clicked()", self.onLogout)
        self.sceneButton.connect("clicked()", self.onChooseScene)
        self.extraButton.connect("clicked()", self.onAddDataset)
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
        self.paintCheck.connect("toggled(bool)", self.onPaintToggled)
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
        folder = os.path.dirname(os.path.abspath(__file__))
        if os.path.exists(os.path.join(folder, "ingen_autouppdatering")):
            try:
                with open(os.path.join(folder, "senast_laddad.txt"), "w", encoding="utf-8") as f:
                    f.write("%s %s\n" % (VERSION, datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
            except OSError:
                pass
        st = getattr(slicer, "bv4ReloadState", None)
        if st:
            slicer.bv4ReloadState = None
            try:
                self.restoreAfterReload(st)
            except Exception as e:
                print("BV4 Strukturer: kunde inte återställa efter uppdatering (%s)" % e)

    def cleanup(self):
        if self.prov is not None:
            self.prov.cleanup()
        self.stopPainting()
        self.unwatchDrawRelease()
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
        for n in self.maskNodes():  # hologrammen ligger kvar i scenen; bevaka dem i den nya versionen
            self.setupMaskNode(n)
        self.updatePainted()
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
        pending, cat, painting = self.pendingName, self.pendingCategory, self.paintName
        node = self.markupsNode()
        self.observeNode(node)
        selectionNode = slicer.app.applicationLogic().GetSelectionNode()
        if selectionNode and node is not None:
            selectionNode.SetActivePlaceNodeID(node.GetID())
        self.updateVisibility()
        self.refreshMarks()
        if painting:
            self.startPainting(painting, None)  # måla vidare i den nya bilden
        elif pending:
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
        if self.prov is not None and self.prov.visas():  # under övningsprovet syns bara provets punkter
            for n in self.maskNodes() + self.bv4Nodes():
                if n.GetDisplayNode():
                    n.GetDisplayNode().SetVisibility(False)
            return
        for n in self.maskNodes():
            dn = n.GetDisplayNode()
            if dn:
                dn.SetVisibility(n.GetAttribute(ATTR_BILD) == img)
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
        painted = set(self.painted.get(img, ()))
        derived = {}
        for parent, parts in DELAR.items():  # i ordning, så att härledda delar räknas (caudatus -> striatum)
            have = [p for p in parts if p in painted or p in derived]
            if have and parent not in painted:
                derived[parent] = have
        for b, names in self.painted.items():
            if b != img:
                for nm in names:
                    elsewhere.setdefault(nm, []).append(b)
        for c in range(self.tree.topLevelItemCount):
            catItem = self.tree.topLevelItem(c)
            n = catItem.childCount()
            done = 0
            for i in range(n):
                item = catItem.child(i)
                name = item.data(0, NAME_ROLE)
                tip = item.data(0, CAT_ROLE) + ": " + name
                if name in painted or name in derived:
                    item.setText(1, "■" + ("✓" if name in here else ""))
                    tip += ("\nHärledd från målade delar: " + ", ".join(derived[name])) if name in derived else "\nMålad"
                    done += 1
                elif name in here:
                    item.setText(1, "✓" if counts[name] == 1 else "✓%d" % counts[name])
                    done += 1
                elif name in elsewhere:
                    item.setText(1, "○")
                    tip += "\nUtlagd i: " + ", ".join(sorted(set(elsewhere[name])))
                    done += 1
                else:
                    item.setText(1, "")
                if name in DELAR:
                    tip += "\nBestår av: " + ", ".join(DELAR[name])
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
        if self.paintCheck.checked:
            self.startPainting(name, category)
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
        self.stopPainting()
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
        if self.pendingName and self.traceCheck.checked and caller.GetCurrentInteractionMode() != caller.Place:
            name = self.pendingName
            self.cancelPlacing()
            n = len(self.allIndices(name))
            self.statusLabel.setText("Klar: <b>%s</b>, %d punkter i <i>%s</i>." % (name, n, self.currentImageName()))

    # ------------------------------------------------------------ måla (hologram)
    def onTraceToggled(self, on):
        if on and self.paintCheck.checked:
            self.paintCheck.checked = False
        self.cancelPlacing()

    def onPaintToggled(self, on):
        if on and self.traceCheck.checked:
            self.traceCheck.checked = False
        self.cancelPlacing()

    def maskNode(self, bild=None, create=True):
        """En segmentering per bild; varje målad struktur är ett segment med strukturens namn."""
        bild = bild or self.currentImageName()
        for n in slicer.util.getNodesByClass("vtkMRMLSegmentationNode"):
            if n.GetAttribute(ATTR_MASK) and n.GetAttribute(ATTR_BILD) == bild:
                return n
        vol = self.currentVolume()
        if not create or vol is None:
            return None
        node = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLSegmentationNode", "BV4 hologram – %s" % bild)
        node.SetAttribute(ATTR_MASK, "1")
        node.SetAttribute(ATTR_BILD, bild)
        node.SetReferenceImageGeometryParameterFromVolumeNode(vol)
        self.setupMaskNode(node)
        return node

    def setupMaskNode(self, node):
        if node.GetDisplayNode() is None:
            node.CreateDefaultDisplayNodes()
        dn = node.GetDisplayNode()
        if dn:
            dn.SetOpacity2DFill(0.4)
            dn.SetOpacity2DOutline(0.9)
            dn.SetOpacity3D(0.5)
        seg = node.GetSegmentation()
        for ev in (slicer.vtkSegmentation.SegmentModified, slicer.vtkSegmentation.SegmentAdded,
                   slicer.vtkSegmentation.SegmentRemoved):
            if not self.hasObserver(seg, ev, self.onMaskModified):
                self.addObserver(seg, ev, self.onMaskModified)

    def maskNodes(self):
        return [n for n in slicer.util.getNodesByClass("vtkMRMLSegmentationNode") if n.GetAttribute(ATTR_MASK)]

    def onMaskModified(self, caller, event):
        if self.loadingSession:
            return
        self.maskDirty = True
        self.scheduleSave()

    @staticmethod
    def segmentId(node, name):
        if node is None:
            return ""
        return node.GetSegmentation().GetSegmentIdBySegmentName(name) or ""

    @staticmethod
    def colorFor(name):
        h = sum(ord(c) * (i + 1) for i, c in enumerate(name)) % 360
        c = qt.QColor.fromHsv(h, 200, 255)
        return (c.redF(), c.greenF(), c.blueF())

    def ensureEditor(self):
        if self.segEditor is not None:
            return self.segEditor
        ed = slicer.qMRMLSegmentEditorWidget()
        ed.setMRMLScene(slicer.mrmlScene)
        edNode = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLSegmentEditorNode", "BV4 pensel")
        ed.setMRMLSegmentEditorNode(edNode)
        for fn in ("setSegmentationNodeSelectorVisible", "setSourceVolumeNodeSelectorVisible",
                   "setMasterVolumeNodeSelectorVisible", "setSwitchToSegmentationsButtonVisible"):
            if hasattr(ed, fn):
                getattr(ed, fn)(False)
        ed.setEffectNameOrder(["Paint", "Draw", "Level tracing", "Erase"])
        ed.unorderedEffectsVisible = False
        for objName in ("SegmentsTableView", "AddSegmentButton", "RemoveSegmentButton", "CreateSurfaceButton",
                        "Show3DButton", "SegmentationNodeComboBox", "SourceVolumeNodeComboBox",
                        "MasterVolumeNodeComboBox", "SpecifyGeometryButton", "SegmentationNodeLabel",
                        "SourceVolumeNodeLabel", "MasterVolumeNodeLabel"):
            w = ed.findChild(qt.QWidget, objName)
            if w is not None:
                w.setVisible(False)
        self.paintLayout.addWidget(ed)
        self.segEditor = ed
        return ed

    def startPainting(self, name, category):
        self.stopPainting()
        node = self.maskNode()
        if node is None:
            return
        segId = self.segmentId(node, name)
        if not segId:
            segId = node.GetSegmentation().AddEmptySegment("", name, self.colorFor(name))
        ed = self.ensureEditor()
        self.paintBox.setVisible(True)
        self.tree.setMaximumHeight(160)  # ge plats åt verktygen under listan
        qt.QTimer.singleShot(200, self.scrollToPaintTools)
        ed.setSegmentationNode(node)
        vol = self.currentVolume()
        if hasattr(ed, "setSourceVolumeNode"):
            ed.setSourceVolumeNode(vol)
        else:
            ed.setMasterVolumeNode(vol)
        ed.setCurrentSegmentID(segId)
        self.paintName = name
        self.paintNode = node
        self.watchDrawRelease()
        self.setPaintTool("Paint")
        self.updateVisibility()
        parts = [d for d in DELAR.get(name, [])]
        extra = (" Består av %s; målar du delarna räknas %s ut automatiskt." % (", ".join(parts), name)) if parts else ""
        self.statusLabel.setText(
            "Måla: <b>%s</b> i <i>%s</i>. Pensel: håll ned vänster musknapp. Rita kontur: dra runt kanten, "
            "allt innanför fylls i när du släpper. Sudda tar bort. Klicka på Avbryt placering när du är klar.%s" % (name, self.currentImageName(), extra))

    def watchDrawRelease(self):
        """Rita kontur: fyll i konturen direkt när musknappen släpps (Slicer kräver annars högerklick)."""
        if getattr(self, "drawObservers", None):
            return
        self.drawObservers = []
        lm = slicer.app.layoutManager()
        for name in (lm.sliceViewNames() if lm else []):
            inter = lm.sliceWidget(name).sliceView().interactor()
            tag = inter.AddObserver(vtk.vtkCommand.LeftButtonReleaseEvent, self.onDrawRelease, 100.0)
            self.drawObservers.append((inter, tag))

    def unwatchDrawRelease(self):
        for inter, tag in getattr(self, "drawObservers", None) or []:
            inter.RemoveObserver(tag)
        self.drawObservers = []

    def onDrawRelease(self, caller, event):
        if self.paintName and self.toolButtons["Draw"].checked:
            qt.QTimer.singleShot(0, self.applyDraw)  # efter att Slicers ritverktyg tagit emot släppet

    def applyDraw(self):
        try:
            eff = self.segEditor.activeEffect() if self.segEditor is not None else None
            py = eff.self() if eff is not None and hasattr(eff, "self") else None
            for pl in list(getattr(py, "drawPipelines", {}).values()):
                if pl.rasPoints.GetNumberOfPoints() > 2:
                    pl.apply()
                    pl.actionState = ""
        except Exception as e:
            print("BV4: kunde inte fylla konturen (%s)" % e)

    def scrollToPaintTools(self):
        p = self.paintBox.parent()
        while p is not None and not p.inherits("QScrollArea"):
            p = p.parent()
        if p is not None:
            p.ensureWidgetVisible(self.paintBox, 0, 0)

    def setPaintTool(self, effect):
        for e, b in getattr(self, "toolButtons", {}).items():
            b.checked = (e == effect)
        if self.segEditor is None or not self.paintName:
            return
        self.segEditor.setActiveEffectByName(effect)
        if effect in ("Paint", "Erase"):
            self.brushLabel.setText("Suddstorlek (mm):" if effect == "Erase" else "Penselstorlek (mm):")
            self.brushSlider.blockSignals(True)
            self.brushSlider.value = self.toolSize(effect)
            self.brushSlider.blockSignals(False)
        self.onBrushSize(self.brushSlider.value, save=False)

    @staticmethod
    def toolSize(effect):
        key = "BV4Strukturer/sudd" if effect == "Erase" else "BV4Strukturer/pensel"
        try:
            return float(qt.QSettings().value(key) or (1.0 if effect == "Erase" else 3.0))
        except (TypeError, ValueError):
            return 3.0

    def currentTool(self):
        for e, b in getattr(self, "toolButtons", {}).items():
            if b.checked:
                return e
        return "Paint"

    def applyWholeEffect(self, effect, params):
        """Väx, krymp eller jämna hela den målade strukturen i aktuell bild."""
        if self.segEditor is None or not self.paintName:
            return
        prev = self.currentTool()
        node, name = getattr(self, "paintNode", None), self.paintName
        before = self.segmentVoxels(node, name)
        try:
            self.segEditor.setActiveEffectByName(effect)
            eff = self.segEditor.activeEffect()
            eff.setParameter("ApplyToAllVisibleSegments", "0")
            for k, v in params.items():
                eff.setParameter(k, str(v))
            eff.self().onApply()
            # Krymp/jämna verkar i 3D: en struktur som bara är målad i ett snitt kan försvinna helt
            if before and self.segmentVoxels(node, name) < 0.4 * before:
                self.segEditor.undo()
                self.statusLabel.setText("Ångrade: strukturen är för tunn (målad i för få snitt). "
                                         "Måla fler snitt eller använd Fyll mellan snitt först, eller justera med suddet.")
        except Exception as e:
            print("BV4: %s misslyckades (%s)" % (effect, e))
        self.setPaintTool(prev)

    @staticmethod
    def segmentVoxels(node, name):
        from vtk.util.numpy_support import vtk_to_numpy
        if node is None or not name:
            return 0
        s = node.GetSegmentation().GetSegment(node.GetSegmentation().GetSegmentIdBySegmentName(name) or "")
        img = s.GetRepresentation(slicer.vtkSegmentationConverter.GetSegmentationBinaryLabelmapRepresentationName()) if s else None
        if img is None or img.GetPointData() is None or img.GetPointData().GetScalars() is None:
            return 0
        value = s.GetLabelValue() if hasattr(s, "GetLabelValue") else 1
        return int((vtk_to_numpy(img.GetPointData().GetScalars()) == value).sum())

    @staticmethod
    def dilate2d(m, steps):
        """Binär dilatation i snittplanet (axlar 1, 2) utan scipy."""
        import numpy as np
        out = m.copy()
        for _ in range(int(steps)):
            g = out.copy()
            g[:, 1:, :] |= out[:, :-1, :]
            g[:, :-1, :] |= out[:, 1:, :]
            g[:, :, 1:] |= out[:, :, :-1]
            g[:, :, :-1] |= out[:, :, 1:]
            out = g
        return np.asarray(out, dtype=bool)

    def spreadToNeighbours(self):
        """Sprider strukturen från de målade snitten till närliggande snitt med Grow from seeds.
        Frön: strukturen själv + en ring runt den (bakgrund) och lock ±N mm bort, så att den inte rinner iväg."""
        import numpy as np
        node, name = getattr(self, "paintNode", None), self.paintName
        vol = self.currentVolume()
        if self.segEditor is None or node is None or not name or vol is None:
            return
        segId = self.segmentId(node, name)
        try:
            arr = slicer.util.arrayFromSegmentBinaryLabelmap(node, segId, vol) > 0
        except Exception as e:
            self.statusLabel.setText("Den här Slicer-versionen klarar inte spridningen (%s)." % e)
            return
        if not arr.any():
            self.statusLabel.setText("Måla strukturen i minst ett snitt först.")
            return
        # snittaxeln = den axel där målningen täcker minst antal plan
        spans = [len(np.unique(np.nonzero(arr)[a])) for a in range(3)]
        axis = int(np.argmin(spans))
        a = np.moveaxis(arr, axis, 0)
        spacing = vol.GetSpacing()[::-1]  # (k, j, i) som arrayen
        sp = spacing[axis]
        inplane = min(s for k, s in enumerate(spacing) if k != axis)
        planes = np.nonzero(a.any(axis=(1, 2)))[0]
        n = max(1, int(round(self.spreadSpin.value / sp)))
        lo, hi = max(0, planes.min() - n), min(a.shape[0] - 1, planes.max() + n)
        foot = a.any(axis=0)[None]
        inner = self.dilate2d(foot, max(2, round(3.0 / inplane)))[0]
        outer = self.dilate2d(foot, max(3, round(4.5 / inplane)))[0]
        bg = np.zeros(a.shape, dtype=np.uint8)
        bg[lo:hi + 1] = (outer & ~inner)
        for cap in (lo - 1, hi + 1):
            if 0 <= cap < a.shape[0]:
                bg[cap] = outer
        bg[a] = 0
        prev = self.currentTool()
        seg = node.GetSegmentation()
        dn = node.GetDisplayNode()
        self.spreadBackup = (node, name, arr.astype(np.uint8))
        bgId = seg.AddEmptySegment("", "BV4 bakgrund", (0.2, 0.2, 0.2))
        hidden = []
        try:
            slicer.util.updateSegmentBinaryLabelmapFromArray(np.moveaxis(bg, 0, axis), node, bgId, vol)
            for i in range(seg.GetNumberOfSegments()):
                sid = seg.GetNthSegmentID(i)
                if sid not in (segId, bgId) and dn is not None and dn.GetSegmentVisibility(sid):
                    dn.SetSegmentVisibility(sid, False)
                    hidden.append(sid)
            self.segEditor.setActiveEffectByName("Grow from seeds")
            py = self.segEditor.activeEffect().self()
            py.onPreview()
            py.onApply()
            self.undoSpreadButton.enabled = True
            self.statusLabel.setText("Spred <b>%s</b> ±%.0f mm. Det är ett förslag: sudda det som är fel, eller klicka "
                                     "Ångra spridning." % (name, self.spreadSpin.value))
        except Exception as e:
            print("BV4: spridning misslyckades (%s)" % e)
            self.statusLabel.setText("Spridningen misslyckades: %s" % e)
        finally:
            if seg.GetSegment(bgId) is not None:
                seg.RemoveSegment(bgId)
            for sid in hidden:
                dn.SetSegmentVisibility(sid, True)
            self.setPaintTool(prev)

    def undoSpread(self):
        backup = getattr(self, "spreadBackup", None)
        if not backup:
            return
        node, name, arr = backup
        sid = self.segmentId(node, name)
        vol = self.currentVolume()
        if sid and vol is not None:
            slicer.util.updateSegmentBinaryLabelmapFromArray(arr, node, sid, vol)
            self.statusLabel.setText("Spridningen för <b>%s</b> är ångrad." % name)
        self.spreadBackup = None
        self.undoSpreadButton.enabled = False

    def onSphereToggled(self, on):
        qt.QSettings().setValue("BV4Strukturer/klot", "1" if on else "0")
        self.onBrushSize(self.brushSlider.value, save=False)

    def fillBetweenSlices(self):
        """Fyller snitten mellan de målade snitten, bara för strukturen som målas."""
        node, name = getattr(self, "paintNode", None), self.paintName
        if self.segEditor is None or node is None or not name:
            return
        prev = self.currentTool()
        dn = node.GetDisplayNode()
        seg = node.GetSegmentation()
        cur = self.segmentId(node, name)
        hidden = []
        for i in range(seg.GetNumberOfSegments()):  # verktyget fyller alla synliga strukturer, så dölj de andra
            sid = seg.GetNthSegmentID(i)
            if sid != cur and dn is not None and dn.GetSegmentVisibility(sid):
                dn.SetSegmentVisibility(sid, False)
                hidden.append(sid)
        try:
            self.segEditor.setActiveEffectByName("Fill between slices")
            py = self.segEditor.activeEffect().self()
            py.onPreview()
            py.onApply()
            self.statusLabel.setText("Fyllde snitten mellan dina målade snitt för <b>%s</b>." % name)
        except Exception as e:
            print("BV4: fyll mellan snitt misslyckades (%s)" % e)
            self.statusLabel.setText("Kunde inte fylla. Måla strukturen i minst två snitt med mellanrum först.")
        finally:
            for sid in hidden:
                dn.SetSegmentVisibility(sid, True)
            self.setPaintTool(prev)

    def onBrushSize(self, value, save=True):
        tool = self.currentTool()
        if save and tool in ("Paint", "Erase"):
            qt.QSettings().setValue("BV4Strukturer/sudd" if tool == "Erase" else "BV4Strukturer/pensel", value)
        eff = self.segEditor.activeEffect() if self.segEditor is not None else None
        effName = getattr(eff, "name", "") if eff is not None else ""
        effName = effName() if callable(effName) else effName
        if effName == "Erase":
            eff.setParameter("EraseAllSegments", "1")  # sudda allt under penseln, oavsett struktur
        if effName in ("Paint", "Erase"):
            eff.setCommonParameter("BrushDiameterIsRelative", "N")
            eff.setCommonParameter("BrushSphere", "1" if self.sphereCheck.checked else "0")
            eff.setCommonParameter("BrushAbsoluteDiameter", str(float(value)))

    def removeMask(self, name, bild=None):
        node = self.maskNode(bild, create=False)
        sid = self.segmentId(node, name)
        if not sid:
            return False
        node.GetSegmentation().RemoveSegment(sid)
        self.maskDirty = True
        self.updatePainted()
        return True

    def onRemoveMask(self):
        name = self.paintName or self.selectedName()
        if not name:
            return
        painting = self.paintName == name
        if painting:
            self.stopPainting()
        removed = self.removeMask(name)
        self.refreshMarks()
        self.scheduleSave()
        self.statusLabel.setText(("Hologrammet för <b>%s</b> i <i>%s</i> är borttaget." if removed else
                                  "<b>%s</b> har inget hologram i <i>%s</i>.") % (name, self.currentImageName()))

    def stopPainting(self):
        if self.segEditor is not None and self.paintName:
            try:
                self.segEditor.setActiveEffect(None)
            except Exception:
                pass
        if getattr(self, "paintBox", None) is not None:
            self.paintBox.setVisible(False)
            self.tree.setMaximumHeight(16777215)
        if self.paintName:
            name, self.paintName = self.paintName, None
            node, self.paintNode = getattr(self, "paintNode", None), None
            if node is not None and node.GetScene() is not None:
                try:
                    if name not in self.paintedNames(node):
                        sid = self.segmentId(node, name)
                        if sid:
                            node.GetSegmentation().RemoveSegment(sid)
                except Exception as e:
                    print("BV4: %s" % e)
            self.updatePainted()
            self.refreshMarks()
            self.scheduleSave()

    @staticmethod
    def paintedNames(node):
        """Namn på segment som faktiskt har målade voxlar."""
        from vtk.util.numpy_support import vtk_to_numpy
        seg = node.GetSegmentation()
        rep = slicer.vtkSegmentationConverter.GetSegmentationBinaryLabelmapRepresentationName()
        out = set()
        for i in range(seg.GetNumberOfSegments()):
            s = seg.GetNthSegment(i)
            img = s.GetRepresentation(rep)
            if img is None or img.GetPointData() is None or img.GetPointData().GetScalars() is None:
                continue
            value = s.GetLabelValue() if hasattr(s, "GetLabelValue") else 1
            if (vtk_to_numpy(img.GetPointData().GetScalars()) == value).any():
                out.add(s.GetName())
        return out

    def updatePainted(self):
        self.painted = {}
        for node in self.maskNodes():
            try:
                self.painted[node.GetAttribute(ATTR_BILD)] = self.paintedNames(node)
            except Exception as e:
                print("BV4: kunde inte läsa hologram (%s)" % e)

    def maskFileName(self, sid, bild):
        return "%s__%s.seg.nrrd" % (sid, re.sub(r"[^\w\-]+", "_", bild))

    def summarizeMask(self, node, bild):
        """Mitt, volym och utspridda provpunkter per målad struktur (och härledda helheter)."""
        import numpy as np
        seg = node.GetSegmentation()
        ids = [seg.GetNthSegmentID(i) for i in range(seg.GetNumberOfSegments())]
        if not ids:
            return []
        lab = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLLabelMapVolumeNode")
        try:
            idList = vtk.vtkStringArray()
            for i in ids:
                idList.InsertNextValue(i)
            slicer.modules.segmentations.logic().ExportSegmentsToLabelmapNode(node, idList, lab)
            arr = slicer.util.arrayFromVolume(lab)
            m = vtk.vtkMatrix4x4()
            lab.GetIJKToRASMatrix(m)
            ijkToRas = np.array([[m.GetElement(r, c) for c in range(4)] for r in range(4)])
            voxelVol = abs(np.linalg.det(ijkToRas[:3, :3]))
        finally:
            slicer.mrmlScene.RemoveNode(lab)
        names = [seg.GetSegment(i).GetName() for i in ids]
        masks = {n: arr == (k + 1) for k, n in enumerate(names)}
        for parent, parts in DELAR.items():
            have = [m for p in parts for m in (masks.get(p), masks.get(p + "|härledd")) if m is not None and m.any()]
            if have and not (parent in masks and masks[parent].any()):
                u = have[0].copy()
                for h in have[1:]:
                    u |= h
                masks[parent + "|härledd"] = u
        out = []
        for key, mk in masks.items():
            kji = np.argwhere(mk)
            if len(kji) == 0:
                continue
            ijk1 = np.c_[kji[:, ::-1], np.ones(len(kji))]
            ras = (ijkToRas @ ijk1.T).T[:, :3]
            pick = ras[np.linspace(0, len(ras) - 1, min(MASK_SAMPLES, len(ras))).astype(int)]
            name, _, flag = key.partition("|")
            out.append({"namn": name, "bild": bild, "harledd": bool(flag),
                        "centrum": [round(float(x), 2) for x in ras.mean(axis=0)],
                        "volym_mm3": round(float(len(kji) * voxelVol), 1),
                        "prov": [[round(float(x), 2) for x in p] for p in pick]})
        return out

    def saveMasks(self):
        """Sparar varje bilds segmentering som fil bredvid sessionen och sammanfattar den."""
        sid = self.session["id"]
        masker = self.session.get("masker") or {}
        for node in self.maskNodes():
            bild = node.GetAttribute(ATTR_BILD)
            fn = self.maskFileName(sid, bild)
            path = os.path.join(self.sessionsDir(), fn)
            if node.GetSegmentation().GetNumberOfSegments() == 0:
                masker.pop(bild, None)
                if os.path.exists(path):
                    os.remove(path)
                continue
            slicer.util.saveNode(node, path)
            masker[bild] = {"fil": fn, "strukturer": self.summarizeMask(node, bild)}
        self.session["masker"] = masker
        self.maskDirty = False

    def loadMasks(self, data):
        for bild, info in (data.get("masker") or {}).items():
            path = os.path.join(self.sessionsDir(), info.get("fil", ""))
            if not os.path.isfile(path):
                continue
            try:
                node = slicer.util.loadSegmentation(path)
            except Exception as e:
                print("BV4: kunde inte ladda hologram %s (%s)" % (path, e))
                continue
            if node is None:
                continue
            node.SetAttribute(ATTR_MASK, "1")
            node.SetAttribute(ATTR_BILD, bild)
            node.SetName("BV4 hologram – %s" % bild)
            self.setupMaskNode(node)

    def maskStatPoints(self, s):
        """Provpunkter från målade strukturer, i samma form som vanliga punkter, för statistiken."""
        out = {}
        moduler = {}
        for modul, cats in STRUKTURER.items():
            for cat, names in cats.items():
                for n in names:
                    moduler.setdefault(n, []).append((modul, cat))
        for bild, info in (s.get("masker") or {}).items():
            for st in info.get("strukturer", []):
                for modul, cat in moduler.get(st["namn"], [])[:1]:
                    for ras in st.get("prov", []):
                        out.setdefault(modul, []).append({"namn": st["namn"], "omrade": cat, "bild": bild,
                                                          "ras": ras, "mask": True, "harledd": st.get("harledd")})
        return out

    def statPoints(self, s, limit=1900):
        """Vanliga punkter + provpunkter ur hologrammen, glesade så att servern (max 2000) tar emot dem."""
        pts = {m: list(v) for m, v in (s.get("punkter") or {}).items()}
        mask = self.maskStatPoints(s)
        room = limit - sum(len(v) for v in pts.values())
        total = sum(len(v) for v in mask.values())
        step = 1 if total <= room else -(-total // max(room, 1))
        for modul, v in mask.items():
            pts.setdefault(modul, []).extend(v[::step])
        return pts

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
        if not name:
            return
        self.cancelPlacing()
        for i in (sorted(self.pointIndices(node, name), reverse=True) if node is not None else []):
            node.RemoveNthControlPoint(i)
        tr = self.traceNode(name, create=False)
        if tr is not None:
            slicer.mrmlScene.RemoveNode(tr)
        self.removeMask(name)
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
        if not self.user or not path or self.isTempPath(path) or getattr(self, "laddarExtra", False):
            return
        acc = self.readAccount()
        if path in acc.get("extra", []):
            return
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

    def loadExtra(self, path):
        """Lägger till en .mrb ovanpå scenen utan att rensa (som Lägg till data i Slicer)."""
        self.statusLabel.setText("Laddar %s ..." % os.path.basename(path))
        slicer.app.processEvents()
        self.laddarExtra = True
        try:
            slicer.util.loadScene(path, {"clear": False})
        except Exception as e:
            slicer.util.errorDisplay("Kunde inte ladda %s: %s" % (path, e))
            return False
        finally:
            self.laddarExtra = False
        self.afterSceneLoaded()
        return True

    def loadExtras(self):
        for path in self.readAccount().get("extra", []):
            if os.path.exists(path):
                self.loadExtra(path)

    def onAddDataset(self):
        start = os.path.join(os.path.expanduser("~"), "Downloads")
        path = qt.QFileDialog.getOpenFileName(None, "Lägg till dataset", start, "Slicer-scen (*.mrb *.mrml)")
        if not path:
            return
        if self.user:
            acc = self.readAccount()
            extra = acc.get("extra", [])
            if path not in extra and path != acc.get("scen"):
                extra.append(path)
                acc["extra"] = extra
                self.writeAccount(acc)
        if self.loadExtra(path):
            self.statusLabel.setText("Lagt till <b>%s</b>.%s" % (os.path.basename(path),
                                     " Det laddas automatiskt nästa gång du loggar in." if self.user else ""))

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
        ok = self.loadSceneFile(path)
        if ok:
            self.loadExtras()
        return ok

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
            for n in self.bv4Nodes() + self.maskNodes():
                slicer.mrmlScene.RemoveNode(n)
        finally:
            self.loadingSession = False
        self.maskDirty = False
        self.painted = {}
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
            self.saveSession(force=True)
        except Exception as e:
            print("BV4: kunde inte spara sessionen: %s" % e)

    def saveSession(self, force=False):
        if not self.user or not self.session or self.loadingSession:
            return
        pts = self.collectPoints()
        path = self.sessionPath(self.session["id"])
        if self.maskDirty and (force or not self.paintName):  # hologram sparas när man målat klart
            self.saveMasks()
        if not any(pts.values()) and not self.session.get("masker") and not os.path.exists(path):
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
                     "p_punkter": self.statPoints(s), "p_version": STAT_VERSION}
                    for s in sessions if s.get("id") and (any((s.get("punkter") or {}).values()) or s.get("masker"))]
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
            self.loadMasks(data)
        finally:
            self.loadingSession = False
        self.session = data
        self.updatePainted()
        self.selectImageByName(data.get("bild"))
        best = max(STRUKTURER, key=lambda m: len(pts.get(m, [])))
        if pts.get(best) and best != self.currentModule():
            self.moduleCombo.setCurrentIndex(list(STRUKTURER).index(best))
        self.observeNode(self.markupsNode())
        self.updateVisibility()
        self.refreshMarks()
        self.refreshSessions()
        self.updateSessionLabel()
        n = sum(len(v) for v in pts.values()) + sum(len(v) for v in self.painted.values())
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
        try:
            with open(path, encoding="utf-8") as f:
                files = [m.get("fil", "") for m in (json.load(f).get("masker") or {}).values()]
        except Exception:
            files = []
        for fn in files:
            fp = os.path.join(self.sessionsDir(), os.path.basename(fn))
            if fn and os.path.exists(fp):
                os.remove(fp)
        if os.path.exists(path):
            os.remove(path)
        if self.session and self.session.get("id") == sid:
            self.startNewSession(clear=True)
        self.refreshSessions()

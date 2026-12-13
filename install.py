# Installerar eller uppdaterar BV4 Strukturer i 3D Slicer.
# Kör i Slicer: View > Python Console, klistra in raden från README och tryck Enter.
import os
import urllib.request

import qt
import slicer

URL = "https://raw.githubusercontent.com/alimaascud-alt/Slicer-anatomy-trainer/main/BV4Strukturer.py"
NAME = "BV4Strukturer"

home = slicer.app.slicerHome or ""
if home.startswith("/Volumes/") or "AppTranslocation" in home:
    slicer.util.warningDisplay(
        "Slicer körs direkt från installationsfilen (DMG) och kan då inte spara inställningar.\n\n"
        "Stäng Slicer, dra Slicer till mappen Program (Applications), öppna det därifrån "
        "och kör installationsraden igen.",
        windowTitle="BV4 Strukturer")

settings = slicer.app.revisionUserSettings()
value = settings.value("Modules/AdditionalPaths")
paths = [value] if isinstance(value, str) else list(value or [])

# Finns modulen redan? Uppdatera i samma mapp så att konton och sessioner följer med.
existing = [p for p in paths if os.path.isfile(os.path.join(p, NAME + ".py"))]
docs = os.path.join(os.path.expanduser("~"), "Documents")
target = existing[0] if existing else os.path.join(docs if os.path.isdir(docs) else os.path.expanduser("~"), "BV4Slicer")
os.makedirs(target, exist_ok=True)

code = urllib.request.urlopen(URL, timeout=60).read()
with open(os.path.join(target, NAME + ".py"), "wb") as f:
    f.write(code)

# En enda sökväg till modulen, annars krockar två kopior med samma namn
paths = [p for p in paths if p == target or not os.path.isfile(os.path.join(p, NAME + ".py"))]
if target not in paths:
    paths.append(target)
settings.setValue("Modules/AdditionalPaths", paths)

factory = slicer.app.moduleManager().factoryManager()
if NAME in factory.loadedModuleNames():
    slicer.util.reloadScriptedModule(NAME)
else:
    factory.registerModule(qt.QFileInfo(os.path.join(target, NAME + ".py")))
    factory.loadModules([NAME])
slicer.util.selectModule(NAME)
print("BV4 Strukturer är installerad i " + target)

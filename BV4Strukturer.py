# -*- coding: utf-8 -*-
"""
BV4 Strukturer - 3D Slicer-modul for att ova pa neuroanatomiska strukturer.

Sidopanelen visar strukturlistan per modul och omrade. Klicka pa ett
strukturnamn, sa far musen en markering. Klicka i en vy (2D eller 3D) for att
lagga ut den. Klickar du pa samma namn igen flyttas markeringen till dit du
klickar nasta gang.
"""
import json
import os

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
   "Stria genari"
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
   "cortex cerebelli"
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
 }
}''')

NODE_PREFIX = "BV4 "
NAME_ROLE = qt.Qt.UserRole
CAT_ROLE = qt.Qt.UserRole + 1


class BV4Strukturer(ScriptedLoadableModule):
    def __init__(self, parent):
        ScriptedLoadableModule.__init__(self, parent)
        parent.title = "BV4 Strukturer"
        parent.categories = ["BV4"]
        parent.dependencies = []
        parent.contributors = ["Slicer-anatomy-trainer"]
        parent.helpText = (
            "Klicka på en struktur i listan och sedan i en vy för att lägga ut "
            "en markering med strukturens namn. Klicka på namnet igen for att "
            "flytta markeringen. Dubbelklick hoppar till markeringen."
        )
        parent.acknowledgementText = "Strukturlistan är inbäddad i modulen."


class BV4StrukturerWidget(ScriptedLoadableModuleWidget, VTKObservationMixin):
    def __init__(self, parent=None):
        ScriptedLoadableModuleWidget.__init__(self, parent)
        VTKObservationMixin.__init__(self)
        self.pendingName = None
        self.pendingCategory = None
        self.observedNode = None
        self.updatingTree = False

    # ------------------------------------------------------------------ UI
    def setup(self):
        ScriptedLoadableModuleWidget.setup(self)

        box = ctk.ctkCollapsibleButton()
        box.text = "Strukturlista"
        self.layout.addWidget(box)
        form = qt.QVBoxLayout(box)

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
        self.tree.setMinimumHeight(450)
        self.tree.header().setStretchLastSection(False)
        self.tree.header().setSectionResizeMode(0, qt.QHeaderView.Stretch)
        self.tree.header().setSectionResizeMode(1, qt.QHeaderView.ResizeToContents)
        form.addWidget(self.tree)

        self.statusLabel = qt.QLabel("Klicka på en struktur för att placera den.")
        self.statusLabel.setWordWrap(True)
        form.addWidget(self.statusLabel)

        btnRow = qt.QHBoxLayout()
        self.jumpButton = qt.QPushButton("Hoppa till")
        self.jumpButton.toolTip = "Centrera vyerna på vald strukturs markering"
        self.deleteButton = qt.QPushButton("Ta bort")
        self.deleteButton.toolTip = "Ta bort vald strukturs markering"
        self.cancelButton = qt.QPushButton("Avbryt placering")
        btnRow.addWidget(self.jumpButton)
        btnRow.addWidget(self.deleteButton)
        btnRow.addWidget(self.cancelButton)
        form.addLayout(btnRow)

        self.hideLabelsCheck = qt.QCheckBox("Dölj namnen i vyerna (för att öva)")
        form.addWidget(self.hideLabelsCheck)

        fileRow = qt.QHBoxLayout()
        self.saveButton = qt.QPushButton("Spara markeringar ...")
        self.loadButton = qt.QPushButton("Ladda markeringar ...")
        fileRow.addWidget(self.saveButton)
        fileRow.addWidget(self.loadButton)
        form.addLayout(fileRow)

        self.layout.addStretch(1)

        self.moduleCombo.connect("currentIndexChanged(int)", self.onModuleChanged)
        self.searchEdit.connect("textChanged(QString)", self.applyFilter)
        self.tree.connect("itemClicked(QTreeWidgetItem*,int)", self.onItemClicked)
        self.tree.connect("itemDoubleClicked(QTreeWidgetItem*,int)", self.onItemDoubleClicked)
        self.jumpButton.connect("clicked()", self.onJump)
        self.deleteButton.connect("clicked()", self.onDelete)
        self.cancelButton.connect("clicked()", self.cancelPlacing)
        self.hideLabelsCheck.connect("toggled(bool)", self.onHideLabels)
        self.saveButton.connect("clicked()", self.onSave)
        self.loadButton.connect("clicked()", self.onLoad)

        self.addObserver(slicer.mrmlScene, slicer.mrmlScene.EndCloseEvent, self.onSceneClosed)

        self.onModuleChanged()

    def cleanup(self):
        self.removeObservers()

    def enter(self):
        self.observeNode(self.markupsNode())
        self.refreshMarks()

    # ------------------------------------------------------------ markups
    def currentModule(self):
        return self.moduleCombo.currentText

    def markupsNode(self, create=True):
        name = NODE_PREFIX + self.currentModule()
        node = slicer.mrmlScene.GetFirstNodeByName(name)
        if node is None and create:
            node = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLMarkupsFiducialNode", name)
            node.CreateDefaultDisplayNodes()
            dn = node.GetDisplayNode()
            if dn:
                dn.SetSelectedColor(1.0, 0.85, 0.0)
                dn.SetTextScale(3.0)
                dn.SetGlyphScale(2.5)
        return node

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
    def pointIndices(node, name):
        if node is None:
            return []
        return [i for i in range(node.GetNumberOfControlPoints())
                if node.GetNthControlPointLabel(i) == name
                and node.GetNthControlPointPositionStatus(i) == node.PositionDefined]

    def placedNames(self):
        node = self.markupsNode(create=False)
        if node is None:
            return set()
        return set(node.GetNthControlPointLabel(i) for i in range(node.GetNumberOfControlPoints())
                   if node.GetNthControlPointPositionStatus(i) == node.PositionDefined)

    # ------------------------------------------------------------ tree
    def onModuleChanged(self, *args):
        self.cancelPlacing()
        node = self.markupsNode()
        self.observeNode(node)
        self.onHideLabels(self.hideLabelsCheck.checked)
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
                item.setToolTip(0, category + ": " + name)
        self.refreshMarks()
        self.applyFilter(self.searchEdit.text)

    def refreshMarks(self):
        placed = self.placedNames()
        for c in range(self.tree.topLevelItemCount):
            catItem = self.tree.topLevelItem(c)
            n = catItem.childCount()
            done = 0
            for i in range(n):
                item = catItem.child(i)
                if item.data(0, NAME_ROLE) in placed:
                    item.setText(1, "✓")
                    done += 1
                else:
                    item.setText(1, "")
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

    # ------------------------------------------------------------ placing
    def onItemClicked(self, item, column):
        name = item.data(0, NAME_ROLE)
        if not name:
            item.setExpanded(not item.isExpanded())
            return
        self.startPlacing(name, item.data(0, CAT_ROLE))

    def onItemDoubleClicked(self, item, column):
        name = item.data(0, NAME_ROLE)
        if name and self.pointIndices(self.markupsNode(create=False), name):
            self.cancelPlacing()
            self.jumpTo(name)

    def startPlacing(self, name, category):
        node = self.markupsNode()
        self.observeNode(node)
        self.pendingName = name
        self.pendingCategory = category
        node.SetControlPointLabelFormat(name)
        selectionNode = slicer.app.applicationLogic().GetSelectionNode()
        selectionNode.SetReferenceActivePlaceNodeClassName("vtkMRMLMarkupsFiducialNode")
        selectionNode.SetActivePlaceNodeID(node.GetID())
        interactionNode = slicer.app.applicationLogic().GetInteractionNode()
        interactionNode.SetPlaceModePersistence(0)
        interactionNode.SetCurrentInteractionMode(interactionNode.Place)
        verb = "Flytta" if self.pointIndices(node, name) else "Placera"
        self.statusLabel.setText(
            "%s: <b>%s</b>. Klicka i en vy. (Högerklick eller Esc avbryter.)" % (verb, name))

    def cancelPlacing(self):
        self.pendingName = None
        self.pendingCategory = None
        interactionNode = slicer.app.applicationLogic().GetInteractionNode()
        if interactionNode and interactionNode.GetCurrentInteractionMode() == interactionNode.Place:
            interactionNode.SetCurrentInteractionMode(interactionNode.ViewTransform)
        if hasattr(self, "statusLabel"):
            self.statusLabel.setText("Klicka på en struktur för att placera den.")

    def onPointDefined(self, caller, event):
        node = caller
        if not self.pendingName:
            self.refreshMarks()
            return
        newIndex = node.GetNumberOfControlPoints() - 1
        if newIndex < 0:
            return
        name = self.pendingName
        node.SetNthControlPointLabel(newIndex, name)
        node.SetNthControlPointDescription(newIndex, self.pendingCategory or "")
        # Ta bort tidigare markering for samma struktur (flytt)
        for i in sorted(self.pointIndices(node, name), reverse=True):
            if i != newIndex:
                node.RemoveNthControlPoint(i)
        self.pendingName = None
        self.pendingCategory = None
        self.statusLabel.setText("Lagt ut: <b>%s</b>" % name)
        self.refreshMarks()

    def onPointsChanged(self, caller, event):
        self.refreshMarks()

    # ------------------------------------------------------------ buttons
    def selectedName(self):
        item = self.tree.currentItem()
        return item.data(0, NAME_ROLE) if item else None

    def jumpTo(self, name):
        node = self.markupsNode(create=False)
        idx = self.pointIndices(node, name)
        if not idx:
            self.statusLabel.setText("<b>%s</b> är inte utlagd än." % name)
            return
        slicer.modules.markups.logic().JumpSlicesToNthPointInMarkup(node.GetID(), idx[0], True)
        self.statusLabel.setText("Visar: <b>%s</b>" % name)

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
        self.statusLabel.setText("Borttagen: <b>%s</b>" % name)
        self.refreshMarks()

    def onHideLabels(self, hide):
        node = self.markupsNode(create=False)
        if node and node.GetDisplayNode():
            node.GetDisplayNode().SetPointLabelsVisibility(not hide)

    def onSave(self):
        node = self.markupsNode()
        default = os.path.join(os.path.expanduser("~"), "Documents",
                               "BV4_%s.mrk.json" % self.currentModule().replace(" ", "_").replace("–", "-"))
        path = qt.QFileDialog.getSaveFileName(None, "Spara markeringar", default, "Markups (*.mrk.json)")
        if path:
            if not path.endswith(".mrk.json"):
                path += ".mrk.json"
            if slicer.util.saveNode(node, path):
                self.statusLabel.setText("Sparat till %s" % path)
            else:
                self.statusLabel.setText("Kunde inte spara.")

    def onLoad(self):
        path = qt.QFileDialog.getOpenFileName(None, "Ladda markeringar",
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
        # Flytta in punkterna i modulens lista, ersatt samma namn
        pos = [0.0, 0.0, 0.0]
        for i in range(loaded.GetNumberOfControlPoints()):
            label = loaded.GetNthControlPointLabel(i)
            loaded.GetNthControlPointPosition(i, pos)
            for j in sorted(self.pointIndices(target, label), reverse=True):
                target.RemoveNthControlPoint(j)
            k = target.AddControlPoint(vtk.vtkVector3d(*pos), label)
            target.SetNthControlPointDescription(k, loaded.GetNthControlPointDescription(i))
        slicer.mrmlScene.RemoveNode(loaded)
        self.statusLabel.setText("Laddat %s" % os.path.basename(path))
        self.refreshMarks()

    def onSceneClosed(self, caller, event):
        self.observedNode = None
        self.pendingName = None
        self.observeNode(self.markupsNode())
        self.refreshMarks()

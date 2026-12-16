# Anatomi Strukturer i 3D Slicer

En Slicer-modul som visar en strukturlista per modul och område i sidopanelen. Du klickar på ett namn, till exempel *falx cerebri*, och klickar sedan i en vy. Då hamnar en markering med strukturens namn där. Klickar du på samma namn igen flyttas markeringen till nästa ställe du klickar på.

Modulen fungerar med vilka bilder som helst som går att öppna i Slicer, till exempel MR, CT eller egna dataset i en `.mrb`/`.mrml`-scen. Inga bilder följer med i repot.

## Installera (en gång)
1. Öppna Slicer och välj **View > Python Console**.
2. Klistra in raden nedan och tryck Enter:

```python
import urllib.request;exec(urllib.request.urlopen("https://raw.githubusercontent.com/alimaascud-alt/Slicer-anatomy-trainer/main/install.py").read())
```

Modulen laddas ner, läggs till i Slicer och öppnas direkt. Den finns kvar nästa gång du startar Slicer (under **Modules > BV4 > BV4 Strukturer**). Efter det uppdaterar modulen sig själv: den letar efter ny version när Slicer startar och sedan var 30:e minut, och laddar om sig själv direkt (inte mitt i en placering). Din session fortsätter där du var.

<details><summary>Manuell installation</summary>

1. Lägg `BV4Strukturer.py` i en egen mapp, till exempel `~/Documents/BV4Slicer/`.
2. **Slicer > Settings** (Mac) eller **Edit > Application Settings**, sedan **Modules**.
3. Under **Additional module paths**: **>>**, **Add**, välj mappen och starta om Slicer.
</details>

## Konto och sessioner
- Överst i modulen väljer du ditt konto, eller skriver ett nytt namn, och klickar på **Logga in**. Strukturlistan låses upp först efter inloggning.
- Varje gång du lägger ut, flyttar eller tar bort en markering sparas den aktiva sessionen automatiskt. Sessionen innehåller båda modulerna och namnet på bilden du arbetade i.
- Sessionslistan visar alla dina sessioner med datum, bild och hur många strukturer du har lagt ut per modul. Dubbelklicka (eller **Öppna**) för att gå igenom en session. Markeringarna laddas in igen och bilden väljs om den finns i scenen.
- **Ny session** börjar om med tomma listor. **Radera** tar bort vald session.
- Kontot kommer ihåg din datafil (scenen med dataseten, t.ex. `open_me.mrml`). Välj den en gång med **Datafil ...**, eller ladda scenen via File > Load Scene medan du är inloggad. Därefter laddas den automatiskt när du loggar in, och din senaste session öppnas.
- Allt sparas lokalt i `BV4Slicer/konton/<namn>/sessioner/` bredvid modulfilen.

## Flera bilder (dataset)
- Överst i strukturlistan väljer du **Bild**. Byt med pilknapparna ◀ ▶, med Cmd + vänster-/högerpil, eller genom att scrolla med musen över listan. Vyerna byter bild men behåller zoom och läge.
- Dataseten ligger inte i samma koordinater, så varje markering hör till bilden den lades ut i. Bara markeringarna för den bild du tittar på visas.
- ✓ betyder att strukturen är utlagd i den här bilden, ○ att den är utlagd i en annan bild. Håll musen över raden så ser du vilken.
- Du kan lägga ut samma struktur i flera bilder. Dubbelklick på en struktur med ○ byter till den bilden och hoppar till markeringen.
- Sessionerna sparar vilken bild varje markering hör till.

## Använda
- Välj **Modul 1–2**, **Modul 3** eller **Modul 4** överst. Områdena (Blood vessels, Meninges ...) fälls ut med ett klick.
- Klicka på en struktur så får musen en markering. Klicka sedan i en 2D- eller 3D-vy. Högerklick eller Esc avbryter.
- ✓ visar vilka strukturer som är utlagda. Siffran efter området visar hur många av områdets strukturer som är klara.
- Dubbelklick eller **Hoppa till** centrerar vyerna på markeringen. **Ta bort** tar bort den.
- **Dölj namnen i vyerna** tar bort etiketterna så att du kan öva och sedan kontrollera dig själv.
- Varje modul får en egen markeringslista ("BV4 Modul 3", "BV4 Modul 1–2"). **Exportera fil** skriver listan till en `.mrk.json`, och **Importera fil** läser in en sådan. Markeringarna följer också med när du sparar scenen.

Strukturerna ligger inbäddade i `BV4Strukturer.py`.

## Fler dataset
**+ Dataset ...** lägger till ännu en `.mrb` (till exempel ryggmärgsdatasetet) ovanpå bilderna som redan är laddade. Kontot kommer ihåg den och laddar den efter datafilen när du loggar in.

## Måla (hologram)
Under **Måla (hologram)** (fäll ut) kan du måla strukturer i stället för att sätta punkter: pensel, kontur, sudd, sprid till närliggande snitt och fyll mellan målade snitt. Varje bild får en egen segmentering som sparas med sessionen.

## Övningsprov
Rutan **Övningsprov** är ett övningsprov i Slicer: 7 strukturer att markera, 3 utmarkerade punkter att namnge och 3 funktionsfrågor som besvaras muntligt, på 12 minuter. Strukturerna slumpas ur hela listan eller en modul. Ryggmärgsstrukturer hamnar i en ryggmärgsbild om en sådan är laddad. Under provet döljs dina vanliga markeringar och hologram. Modulen rättar inget och sparar inget: när provet är inlämnat rättar ni varandra, med lärare eller med kursmaterialet. **Avsluta** tar bort provet.

## Anonym statistik
Varje sparad session skickas också anonymt till kursens databas: strukturnamn, bild och koordinat (även utspridda punkter ur målade strukturer), plus ett slumpat id per konto (inget namn). Inget facit eller rättning skickas tillbaka. Vill du stänga av det, lägg en tom fil som heter `ingen_statistik` i modulmappen. Databasens uppsättning finns i `statistik.sql`.

## Uppdatera
Installerat med raden ovan: inget att göra, modulen uppdaterar sig själv vid start (ny version gäller från starten efter). Vill du stänga av det, lägg en tom fil som heter `ingen_autouppdatering` i modulmappen.

Har du klonat repot med `git clone` hämtar du nya versioner med `git pull` och startar om Slicer. Dina konton och sessioner ligger i `konton/`, som git inte rör.

# BV4 Strukturer i 3D Slicer

En Slicer-modul som visar strukturlistan (BV4HT26) per modul och område i sidopanelen. Du klickar på ett namn, till exempel *falx cerebri*, och klickar sedan i en vy. Då hamnar en markering med strukturens namn där. Klickar du på samma namn igen flyttas markeringen till nästa ställe du klickar på.

## Installera (en gång)
1. Lägg `BV4Strukturer.py` i en egen mapp, till exempel `~/Documents/BV4Slicer/`.
2. Öppna Slicer och gå till **Slicer > Settings** (Mac) eller **Edit > Application Settings**, sedan **Modules**.
3. Under **Additional module paths**, klicka på **>>** och sedan **Add**. Välj mappen och starta om Slicer.
4. Modulen heter **BV4 Strukturer** och ligger under kategorin **BV4**. Du kan också söka efter den med förstoringsglaset.

## Använda
- Välj **Modul 1–2** eller **Modul 3** överst. Områdena (Blood vessels, Meninges ...) fälls ut med ett klick.
- Klicka på en struktur så får musen en markering. Klicka sedan i en 2D- eller 3D-vy. Högerklick eller Esc avbryter.
- ✓ visar vilka strukturer som är utlagda. Siffran efter området visar hur många av områdets strukturer som är klara.
- Dubbelklick eller **Hoppa till** centrerar vyerna på markeringen. **Ta bort** tar bort den.
- **Dölj namnen i vyerna** tar bort etiketterna så att du kan öva och sedan kontrollera dig själv.
- Varje modul får en egen markeringslista ("BV4 Modul 3", "BV4 Modul 1–2"). **Spara markeringar** skriver listan till en `.mrk.json`, och **Ladda markeringar** läser in den igen. Markeringarna följer också med när du sparar scenen.

Strukturerna kommer från `terminsplan/m3_strukturer.json` och `m12_strukturer.json` (grenen `terminsplan-utan-bv3`).

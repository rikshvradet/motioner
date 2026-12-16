---
id: 2025-FRE02
ar: 2025
beteckning: FRE02
typ: motion
rubrik: Materielinventera personlig utrustning digitalt
kategori: Fredsuppgifter
taggar: []
motionar: Bengtson, Magnus / Dalarådet
forband: 172 komp. / Dalarådet
datum: '2025-05-28'
beslut: Bifall
beslutskedja:
  hemvarnsradet: Bifall till Rikshemvärnstinget
  rikshemvarnsradet: Att Rikshemvärnstinget bifaller motionen
  tingsprotokollet: Bifall (Rikshemvärnsrådet föreslog bifall)
relaterade: []
original: original.docx
---

# FRE02 – Materielinventera personlig utrustning digitalt

## Förslag

Jag föreslår att…:

- inventeringar utförda digitalt accepteras inom organisationen.

- ett fristående system etableras för att underlätta för den enskilde att utföra sin inventering.

- detsamma system ska kunna rekommendera persedlar utefter aktuella kroppsmått.

## Motiv

Styrningen om att varje enskild soldat årligen ska inventera sin utrustning innebär en hel del tidsåtgång under ledig tid för att gå igenom allt, vårda och utan ersättning för tid eller resor byta felaktig materiel. Det är dessutom långt ifrån ovanligt att soldaten saknar M-nummer eller F-ben på viss materiel.

Motionären har därför tagit fram en Excel-baserad datorfil att använda till ändamålet. Efter avstämning med berörd personal på OrgE kan pilotförsök genomföras och utvärderas. Filen är mycket exakt och vid försök tog det motionären ca 2 timmar att inventera all materiel, hela vägen ner till den extra utdragarfjädern i reservdelssatsen för AK4. Ytterligare en fördel är att filen kan underlätta för SeP att beställa rätt utrustning i tid, samt underlätta pårustningar av nya soldater.

Funktionsbeskrivning och skärmdumpar bifogas som bilaga till motionen.

## Hemvärnsrådets yttrande

Förslaget innebär klara rationaliseringsvinster både för materialhanteringen och för HV-soldaterna.

## Rikshemvärnsrådets yttrande

RHS bereder frågan vidare med de som utvecklar PRIO. Mot bakgrund av detta föreslår Rikshemvärnsrådet att motionen bifalles

## Bilaga

Materielredovisningssystemet Inventor

Introduktion och funktionsbeskrivning

Bakgrund

Rikshemvärnsstaben har gett direktiv att var enskild Hemvärnssoldat årligen ska inventera sin personliga materiel. Bakgrunden är att höja stridsvärdet och tillse att soldaten bara har den utrustning som är tilldelad.

För den enskilde innebär inventeringen stor tidsåtgång och engagemang inför uppgiften. Ibland saknas benämning eller M-nummer på materielen vilket leder till att den enskilde måste söka information hos sina kamrater eller hos respektive utbildningsgrupp.

Introduktion: Inventor

I september påbörjade undertecknad arbetet med att ta fram ett digitalt system baserat på en Open Source klon av Microsoft Excel för att underlätta inventeringen. Flertalet hundra timmar och 35 underversioner av filen senare finns det inom Inventor flera olika funktioner. Förutom det huvudsakliga syftet med filen har funktionaliteten expanderats till att kunna ta emot olika kroppsmått på individen och därefter rekommendera persedlar.

Majoriteten av versionerna av Inventor baserade sig på en egen layout där respektive typ av materiel var ordnad överskådligt, främst utefter kategori men även hur den bärs på kroppen. Valet att använda den typen av layout skulle underlätta för individen att utföra uppgiften effektivt.

Layouten tillbakavisades dock av Dalregementsgruppens Logistiksektion.

Således skapades en ny layout som i princip är identisk med den utskrift PRIO matar ut.

Funktionsbeskrivning

Inventors senare layout har M-och F-nummer ordnade i bokstavs och därefter sifferföljd, precis som PRIO’s lista. Finesser som återfinns i filen är bland annat:

Så kallade dropdown-menyer för att välja storlek på aktuell persedel.

Automatisk inmatning av rätt M-nummer baserat på angiven storlek på persedeln. (De sista tre siffrorna i M-numret är reserverade för att ange storlek).

Grafisk återkoppling om tilldelning (bör-värde) och innehav (är-värde) överensstämmer.

Möjlighet att söka M-nummer eller benämning i en databas (endast provat i Libre Office).

Möjlighet att skriva ut listan när inventeringen är klar, alternativt exportera listan som en .pdf-fil (endast provat i Libre Office).

Illustrerade funktioner

Dropdown-menyer

För att underlätta arbete med systemet har dropdown-menyer lagts in på alla persedlar som har olika storlekar eller varianter.

På så sätt blir det enkelt för individen att mata in rätt data.

Systemet matar dessutom automatiskt in rätt M-nummer baserat på vad användaren anger i dropdown-menyn. Ovan illustreras Fältjacka 90 i storlek 180/95. Det detaljerade M-numret blir då M7355-026809 vilket systemet matar in av sig självt.

Grafisk feedback

Materielredovisningssystemet är, som sagt, i stort sett identiskt med det PRIO matar ut. I kolumnen BEKR KVNT (bekräftad kvantitet) återfinns färger i cellbakgrunden. Färgen ändras automatiskt baserat på om siffran under BEKR KVNT är lika eller olika siffran som återfinns i UTTG KVNT (uttagen kvantitet).

Celler som är tomma blir gula, celler där siffran avviker med över- eller underskott blir röda och celler där siffran överensstämmer blir grön.

Resultatet blir lättöverskådligt och enkelt att tolka.

Sökfunktion

De flesta avarter av Microsoft Excel har en funktion för att söka i bladet efter specifik data. I exemplet ovan har funktionen använts för att hitta alla celler där ”kängor” står. Med pilarna till höger om sökrutan kan användaren därefter bläddra mellan resultaten.

Även M- eller F-nummer kan sökas, förutsatt att de matats in genom dropdown-menyn.

Framtida utveckling

Framledes planeras filen utvecklas till att sammanställa över- eller underuttag. Tanken är även att manuella inmatningar ska kunna göras av användaren.

Eftersom filen nyttjar en medföljande databas kan filens funktionalitet utvecklas ytterligare.

Vid tidpunkten för författandet av detta dokument bedöms det att databasen omfattar varenda M-, F- och benämning som normalt är tilldelad en hemvärnssoldat. Med andra ord, allt från fältjacka till den extra utdragarfjädern till AK4.

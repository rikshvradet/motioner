# Bidra till arkivet

Tack för att du vill hjälpa till! Det finns två sätt, beroende på vad du vill göra.

## Rapportera ett fel eller skicka in material

Du behöver inte kunna något tekniskt.

- **Har du ett GitHub-konto?** Öppna ett ärende under [Issues → New issue](https://github.com/rikshvradet/motioner/issues/new/choose)
  och välj *Fel i en motion* eller *Saknat material*. Formuläret frågar efter det vi behöver.
- **Har du inget konto?** Hör av dig till kontakten på sidan [Om arkivet](https://rikshvradet.github.io/motioner/om.html).

Vi behöver särskilt:

- motioner som saknas, framför allt **2021** (bara de bifallna finns) och **2011** (bara rubriker finns)
- tingsprotokoll med bilagor för **2023 och 2025**
- **1999–2003** års motioner och protokoll
- Rikshemvärnsrådets **uppföljning** av motionerna, oftast en bilaga till nästa tings protokoll

Skicka originalfilen (PDF eller Word) om du har den, och berätta var den kommer ifrån.

## Ändra i arkivet själv

För dig som har skrivrätt till repot. Be någon av administratörerna för organisationen
[rikshvradet](https://github.com/rikshvradet) om det.

**Viktigt att veta innan du börjar**

- **Allt du pushar till `main` publiceras direkt** på webbplatsen och är publikt för alla. Det går inte att ta tillbaka
  helt, eftersom andra kan ha hunnit ladda ner det.
- Lägg **aldrig upp hemadresser eller personnummer**, och inte heller mappen `underlag/` med dina råfiler. Namn,
  förband och telefonnummer i motionerna får synas.
- **Rätta aldrig direkt i `motion.md`.** Den skrivs över nästa gång inläsningen körs. Skriv rättelsen i
  [rattelser.yml](rattelser.yml) med en kommentar om varför, och läs in året igen med `--tvinga`.

**Så går det till**

1. Installera enligt [Engångsinstallation i README](README.md#engångsinstallation).
2. Gör ändringen:
   - **nytt tingsår eller nya motioner:** [NYTT_TINGSAR.md](NYTT_TINGSAR.md)
   - **rättelse av rubrik, beslut, kategori eller motionär:** [steg 5 i NYTT_TINGSAR.md](NYTT_TINGSAR.md#5-rätta-det-som-blev-fel)
   - **notis om luckor på en årssida:** [arsnotiser.yml](arsnotiser.yml)
   - **sidan "Om arkivet":** [motioner/om.md](motioner/om.md)
3. Kontrollera lokalt:
   - `.venv/bin/python scripts/test_importera.py` ska skriva `ok`.
   - `.venv/bin/mkdocs serve` visar sidan på din dator. Titta på det du ändrat.
4. Committa och pusha. Följ bygget under fliken *Actions*. Blir det rött publiceras ingenting, och den gamla versionen
   ligger kvar. Läs felet eller fråga.
5. Bocka av i [NEXT_STEPS.md](NEXT_STEPS.md) om ändringen löste en punkt där.

Är du osäker, gör ändringen i en egen gren och öppna en pull request, så tittar någon annan på den först.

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

- **Det som kommer in på `main` publiceras direkt** på webbplatsen, och repot är publikt. Därför går alla ändringar via
  en egen gren och en pull request (PR), och pushas aldrig direkt till `main`.
- Lägg **aldrig upp hemadresser eller personnummer**, och inte heller mappen `underlag/` med dina råfiler. Namn,
  förband och telefonnummer i motionerna får synas. Även en gren är publik.
- **Rätta aldrig direkt i `motion.md`.** Den skrivs över nästa gång inläsningen körs. Skriv rättelsen i
  [rattelser.yml](rattelser.yml) med en kommentar om varför, och läs in året igen med `--tvinga`.

**Så går det till**

1. Installera enligt [Engångsinstallation i README](README.md#engångsinstallation).
2. Skapa en gren för det du ska göra, t.ex. `git switch -c tinget-2027` (eller *Current branch → New branch* i
   GitHub Desktop). Håll den kortlivad: en avgränsad uppgift per gren.
3. Gör ändringen:
   - **nytt tingsår eller nya motioner:** [NYTT_TINGSAR.md](NYTT_TINGSAR.md)
   - **rättelse av rubrik, beslut, kategori eller motionär:** [steg 5 i NYTT_TINGSAR.md](NYTT_TINGSAR.md#5-rätta-det-som-blev-fel)
   - **notis om luckor på en årssida:** [arsnotiser.yml](arsnotiser.yml)
   - **sidan "Om arkivet":** [motioner/om.md](motioner/om.md)
4. Kontrollera lokalt:
   - `.venv/bin/python scripts/test_importera.py` ska skriva `ok`.
   - `.venv/bin/mkdocs serve` visar sidan på din dator. Titta på det du ändrat.
5. Committa och pusha grenen. Öppna en pull request mot `main` och beskriv **vad** som ändrats och **varför**.
   Testerna och bygget körs automatiskt på PR:en; de ska vara gröna.
6. Någon annan granskar och slår ihop (*merge*). Då publiceras webbplatsen efter några minuter. Ta sedan bort grenen.
7. Bocka av i [NEXT_STEPS.md](NEXT_STEPS.md) om ändringen löste en punkt där.

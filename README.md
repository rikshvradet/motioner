# Motioner till Rikshemvärnstinget

Arkiv över motioner och propositioner till Rikshemvärnstinget – en motion per mapp, med text,
beslut och originalfil, och en sökbar webbplats ovanpå.

**Innehåll nu:** 1 161 motioner från tingen 2005–2025 (2011 och elva motioner från 2019 bara som förteckning, utan motionstext).
På webbplatsen har varje år också tingsprotokollet, där det finns.
Luckor och kända brister står i [NEXT_STEPS.md](NEXT_STEPS.md).
Varifrån varje års underlag kommer (Slack-canvaser, tingsprotokoll, Excel-sammanställningar) står i
[NYTT_TINGSAR.md](NYTT_TINGSAR.md#var-underlaget-kommit-ifrån).

---

## Läsa och söka

- **Webbplatsen:** [rikshvradet.github.io/motioner](https://rikshvradet.github.io/motioner/), med sökning och
  bläddring per år, kategori och beslut. Den byggs om automatiskt vid varje ändring här och flyttar senare till
  motioner.medinflytande.se.
- **Bläddra direkt på GitHub:** öppna mappen [motioner/](motioner/), välj år och motion. `motion.md` visar
  texten och besluten, `original.pdf` är originalet.
- **Sök direkt på GitHub:** klicka i sökrutan högst upp (*Type / to search*, markerad nedan) och skriv
  sökordet. Står det inte redan `repo:rikshvradet/motioner` först i rutan, välj *Search in this repository*
  i listan – annars söker du i hela GitHub. Du kan också använda en färdig länk och byta ut ordet på slutet:
  [github.com/search?q=repo:rikshvradet/motioner+värmemössa&type=code](https://github.com/search?q=repo%3Arikshvradet%2Fmotioner+v%C3%A4rmem%C3%B6ssa&type=code).
  Rutan *Go to file* längre ner söker bara i filnamn, inte i texten.

  ![GitHubs sökruta](bilder/github-sok.png)

- **Webbplatsen på den egna datorn**, för att se ändringar innan de publiceras: se
  [Engångsinstallation](#engångsinstallation) och [Visa webbplatsen](#visa-webbplatsen).

---

## Engångsinstallation

Behövs för att lägga in nya motioner eller rätta. Bara läsa och söka kräver ingen installation. Räkna med 15–30 minuter första gången.

### 1. Få skrivrätt till repot

Repot är publikt, så alla kan läsa och ladda ner det. För att spara ändringar behövs skrivrätt:

1. Skaffa ett GitHub-konto på [github.com](https://github.com) om du inte har ett.
2. Be någon som administrerar organisationen [rikshvradet](https://github.com/rikshvradet) att bjuda in ditt konto.
3. Acceptera inbjudan i mejlet från GitHub.

### 2. Hämta repot till datorn

**Enklast: GitHub Desktop** (Mac och Windows), som sköter inloggningen åt dig.

1. Ladda ner och installera [GitHub Desktop](https://desktop.github.com) och logga in med ditt GitHub-konto.
2. Välj *File → Clone repository*, sök fram `rikshvradet/motioner` och välj var mappen ska ligga,
   t.ex. `Dokument/motioner`.
3. Klicka *Clone*. Nedladdningen är ungefär 160 MB.

Senare hämtar du andras ändringar med *Fetch origin* / *Pull origin*, och sparar dina egna med
*Commit* och *Push*. Det ersätter git-kommandona i [steg 6 i NYTT_TINGSAR.md](NYTT_TINGSAR.md#6-spara-och-publicera).

<details>
<summary>Med git i terminalen i stället</summary>

```sh
git clone https://github.com/rikshvradet/motioner
```

På Windows öppnas ett inloggningsfönster första gången. På Mac fungerar det enklast om du först
installerar [GitHub CLI](https://cli.github.com) och kör `gh auth login`.
</details>

### 3. Installera Python

Python 3.12 eller senare behövs.

**Mac**

1. Ladda ner den senaste versionen från [python.org/downloads](https://www.python.org/downloads/) och installera.
2. Öppna **Terminal** (⌘ + mellanslag, skriv *Terminal*) och kontrollera:
   ```sh
   python3 --version
   ```
   Det ska stå `Python 3.12` eller högre. Står det 3.9, öppna ett nytt terminalfönster. Den äldre
   python3 som redan finns på Mac fungerar inte.

**Windows**

1. Ladda ner den senaste versionen från [python.org/downloads](https://www.python.org/downloads/).
2. Kryssa i **"Add python.exe to PATH"** längst ner i installationsrutan innan du klickar *Install Now*.
3. Öppna **PowerShell** (Start-menyn, skriv *PowerShell*) och kontrollera:
   ```powershell
   py --version
   ```
   Det ska stå `Python 3.12` eller högre.

### 4. Gå till mappen och skapa miljön

Alla kommandon nedan körs i terminalen, inifrån repots mapp. Byt sökvägen mot den du valde i steg 2.

| | Mac (Terminal) | Windows (PowerShell) |
|---|---|---|
| Gå till mappen | `cd ~/Documents/motioner` | `cd $HOME\Documents\motioner` |
| Skapa miljön | `python3 -m venv .venv` | `py -m venv .venv` |
| Installera paketen | `.venv/bin/pip install -r requirements.txt` | `.venv\Scripts\pip install -r requirements.txt` |
| Testa | `.venv/bin/python scripts/test_importera.py` | `.venv\Scripts\python scripts\test_importera.py` |

Testet ska skriva `ok`. Miljön (`.venv`) skapas bara en gång. Varje kommando anger hela vägen in i
`.venv`, så du behöver aldrig "aktivera" något.

Tips: i GitHub Desktop öppnar *Repository → Open in Terminal* (Mac) eller *Open in Command Prompt*
(Windows) en terminal som redan står i rätt mapp.

---

## Visa webbplatsen

1. Öppna terminalen och gå till repots mapp (`cd …` som i [steg 4](#4-gå-till-mappen-och-skapa-miljön)).
2. Starta webbplatsen:

   | Mac | Windows |
   |---|---|
   | `.venv/bin/mkdocs serve` | `.venv\Scripts\mkdocs serve` |

3. Vänta tills det står `Serving on http://127.0.0.1:8000`. Med över tusen motioner tar det en halv
   minut eller så.
4. Öppna **http://127.0.0.1:8000** i webbläsaren.
5. Låt terminalfönstret vara öppet så länge du använder webbplatsen. Avsluta med `Ctrl+C` i terminalen.

Det här är en lokal kopia av webbplatsen; inget publiceras förrän du pushar till GitHub. Den uppdateras av sig själv när något
ändras i `motioner/`. Har du hämtat nya motioner från GitHub syns de när du laddar om sidan.

### Om något går fel

| Problem | Lösning |
|---|---|
| `python3`/`py` hittas inte | Python är inte installerat. På Windows: installera om och kryssa i *Add python.exe to PATH*. |
| `No such file or directory: .venv/...` | Du står i fel mapp, eller har inte gjort [steg 4](#4-gå-till-mappen-och-skapa-miljön). Kontrollera med `ls` (Mac) eller `dir` (Windows) att `mkdocs.yml` syns. |
| `Address already in use` / port 8000 upptagen | Webbplatsen körs redan i ett annat fönster. Använd det, eller starta på en annan port: `mkdocs serve -a 127.0.0.1:8001` (öppna då …:8001). |
| Varning om "MkDocs 2.0" när den startar | Ofarlig, den kan ignoreras. |
| Gamla Word-filer (`.doc`) läses inte på Windows | De läses med ett verktyg som bara finns på Mac. Öppna dem i Word och spara som `.docx` först. |

---

## Hur arkivet är uppbyggt

```
motioner/
  2023/
    sammanstallning-beslut.pdf          tingets beslutslista (om den finns)
    tingsprotokoll.pdf                  tingsprotokollet, utan namnlistor (om det finns)
    MTR17B-mer-faltarbetsutrustning-till-plutoner/
      motion.md                         metadata + text, skapad av skriptet
      original.pdf                      originalet (för 2005–2019: motionens sidor ur den ihopslagna PDF:en)
  2019/kallor/                          de ihopslagna källfilerna, orörda
kategorier.yml                          fasta kategorier och vilka beteckningsprefix som hör dit
rattelser.yml                           handrättningar, läggs på vid varje inläsning
arsnotiser.yml                          notis om luckor i underlaget, överst på årssidan
motioner/om.md                          sidan "Om arkivet"
tingsbeslut/<år>.yml                    tingets beslut per motion, utläst ur tingsprotokollet (2025: ur Excel)
uppfoljning/<år>.yml                    rådets redovisning vid nästa ting av hur motionerna genomförts (2009, 2019)
scripts/las_protokoll.py, ocr.swift     läser tingsprotokollen (inskannade med macOS textigenkänning)
scripts/forteckning.py                  år utan motionstexter, ur tingets förteckning (2011)
scripts/las_excel.py                    beslutslistor och förteckningar i Excel från Slack (2025, 2019)
scripts/importera.py                    inläsning, en fil per motion (2021–)
scripts/importera_samlad.py             inläsning, ihopslagna PDF:er (2005–2019)
scripts/webb.py, mkdocs.yml             webbplatsen (overrides/: noindex under softlaunchen)
.github/workflows/pages.yml             bygger och publicerar webbplatsen på GitHub Pages vid push till main
bilder/                                 bilder till den här README:n
underlag/                               dina råfiler – laddas aldrig upp
```

### Fälten i motion.md

| Fält | Innehåll |
|---|---|
| `id` | `<år>-<beteckning>`, unikt över alla år, t.ex. `2023-MTR17B` |
| `beteckning` | kansliets beteckning. Bokstaven (A, B, C …) betyder att kansliet samlat flera motioner i samma fråga. Äldre beteckningar normaliseras: "O 1" → O01, "M 7:2"/"U 7.1"/"E 1,3" → M07B/U07A/E01C |
| `typ` | `motion` eller `proposition` (förslag från Rikshemvärnsrådet) |
| `rubrik`, `motionar`, `forband`, `datum` | ur motionen |
| `kategori` | en av [kategorier.yml](kategorier.yml). Kansliets prefix i beteckningen gäller före motionärens eget val |
| `taggar` | nyckelord; äldre kategorinamn (t.ex. "Ersättningar") sparas här |
| `beslut` | tingets utfall: `Bifall`, `Avslag`, `Besvarad` eller `Överlämnad` (2005–2009: "överlämnas till RIKSHV för fortsatt handläggning") |
| `beslutskedja` | varje leds beslut i ordning: hemvärnsrådet, rikshemvärnsrådet, utskottet, tinget, ev. tillägg och tingsprotokollets text |
| `uppfoljning` | Rikshemvärnsrådets redovisning vid nästa ting: var den finns (`redovisad`) och ev. `arbetslage` i procent. Texten står under *Uppföljning* i motionen |
| `relaterade` | andra motioner i samma fråga (samma år fylls i automatiskt) |
| `granska` | skäl till att motionen bör ses över för hand |
| `original` | originalfilens namn i mappen |

`beslut` tas i första hand från tingets beslutslista, i andra hand från tingsprotokollet
([tingsbeslut/](tingsbeslut/)) och annars ur beslutskedjan i motionen. Har varken utskottet
eller tinget fyllt i något saknas `beslut` – Rikshemvärnsrådets *förslag* räknas inte som beslut.

---

## Lägga in ett nytt tingsår

Nya motioner läggs in av den som underhåller arkivet. Instruktionen, och var underlaget hittats tidigare, finns i [NYTT_TINGSAR.md](NYTT_TINGSAR.md).

Hur man rapporterar fel, skickar in material eller själv ändrar i arkivet står i [CONTRIBUTING.md](CONTRIBUTING.md).

---

## Licens

Programkoden (`scripts/`, `overrides/`, konfigurationen) får användas fritt enligt [MIT-licensen](LICENSE).
Motionerna, yttrandena och protokollen i `motioner/` omfattas inte: de är skrivna av motionärerna, råden och tinget.

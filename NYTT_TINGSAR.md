# Lägga in ett nytt tingsår

För den som underhåller arkivet. Den som bara vill läsa och söka behöver inte det här – se [README](README.md).

## Steg för steg

Räkna med en timme eller två. Första gången behövs [engångsinstallationen](README.md#engångsinstallation).

### 1. Hitta filerna

Motionerna publiceras inte på ett fast ställe. Hittills har de kommit från **olika Slack-canvaser**,
så fråga runt i Slack och hos kansliet. Leta efter:

- [ ] **Alla motioner och propositioner**, helst i den *behandlade* versionen – där Hemvärnsrådets,
      Rikshemvärnsrådets, utskottets och tingets yttranden och beslut är ifyllda. Den inskickade
      versionen (bara motionärens text) går också, men då saknas besluten.
- [ ] **Tingets beslutslista eller protokoll** – en tabell med beteckning och beslut per motion
      (2023 hette den *Sammanställning beslut motioner*). Den är facit för besluten.
- [ ] Kontrollera att det är **rätt år**: titta i en av filerna. (Mappen för 2011 visade sig innehålla 2009 års motioner.)

Skriv in var du hittade filerna i [Var underlaget kommit ifrån](#var-underlaget-kommit-ifrån) längst ner i den här filen,
så hittar nästa person dem lättare.

### 2. Lägg filerna på plats

Skapa mappen `underlag/motioner/<år>/` (t.ex. `underlag/motioner/2027/`) och lägg alla filer där.
Mappen `underlag/` laddas aldrig upp till GitHub – den är din arbetsyta.

| Format | Så ska det se ut |
|---|---|
| **En fil per motion** (2021 och senare) | PDF eller Word. Låt kansliets beteckning stå först i filnamnet: `MTR12 Värmemössa.pdf` eller `2027 MTR12 Värmemössa.pdf`. Står beteckningen i dokumentets sidhuvud spelar filnamnet mindre roll. |
| **Beslutslistan** | Lägg den i samma mapp. Filnamnet ska innehålla ordet `Sammanställning`. |
| **Ihopslagna PDF:er per kategori** (2005–2019) | Filnamn `<år> <kategori>.pdf`, t.ex. `2019 Personal.pdf`. |
| **Tingsprotokollet** och dess bilagor | I en egen mapp: `underlag/protokoll/<år>/`. Protokollet ska heta `… <år>.pdf` (t.ex. `Protokoll fört vid rikshemvärnsting 2027.pdf`), bilagor får heta vad som helst. Lägg det *inte* bland motionerna – där skulle det läsas som en motion. |

Utkast och dubbletter (`… (1).pdf`) behöver du inte rensa bort – skriptet säger till om dem.

### 3. Läs in

Öppna terminalen i repots mapp (se [Engångsinstallation](README.md#engångsinstallation)).

**Har du tingsprotokollet**, läs det först. Det ger tingets beslut per motion till `tingsbeslut/<år>.yml`,
som inläsningen sedan använder. Inskannade protokoll läses med Macens inbyggda textigenkänning
(bara Mac; tar någon minut). Skriptet säger till om beslut det inte kunde tolka.

```sh
.venv/bin/python scripts/las_protokoll.py 2027          # Windows: .venv\Scripts\python scripts\las_protokoll.py 2027
```

Läs sedan in motionerna med det skript som passar formatet:

**Mac:**
```sh
# En fil per motion (2021 och senare):
.venv/bin/python scripts/importera.py underlag/motioner/2027

# Ihopslagna PDF:er per kategori (2005–2019):
.venv/bin/python scripts/importera_samlad.py underlag/motioner/2019
```

**Windows (PowerShell):**
```powershell
.venv\Scripts\python scripts\importera.py underlag\motioner\2027
.venv\Scripts\python scripts\importera_samlad.py underlag\motioner\2019
```

Resultatet hamnar i `motioner/<år>/`, en mapp per motion. Säger inläsningen att *tingsprotokollet säger X,
motionen Y* är det protokollet som gäller; säger den att beteckningar i protokollet *saknar motion i arkivet*
fattas motionsfiler – leta upp dem.

**Finns tingets beslut bara i Excel** (som 2025): `.venv/bin/python scripts/las_excel.py beslut 2025 "<fil>.xlsx" EK02=EK02A` ger
`tingsbeslut/<år>.yml`; avvikande beteckningar mappas med `GAMMAL=NY`. Läs sedan in året med `--tvinga`.
Lägg också Excel-filen som `motioner/<år>/sammanstallning-beslut.xlsx`, så länkas den från start- och årssidan.

**Saknas motionerna helt** men tinget har en förteckning (beteckning, rubrik, beslut, råd – som 2011 bilaga 5)
kan året läggas in som förteckning, utan motionstext. Hittas motionerna senare läses de in som vanligt med
`--tvinga` och ersätter posterna:

```sh
.venv/bin/python scripts/forteckning.py 2011 "underlag/protokoll/2011/Protokoll fört Vid rikshemvärnsting 2011 motioner bilaga 5.pdf"
```

Finns bara en sammanställning i Excel (rubrik, år, kategori, beslut, beteckning) går det med
`.venv/bin/python scripts/las_excel.py forteckning 2019 "<fil>.xlsx" EK01A MED01 …`.

**Uppföljning av förra tingets motioner.** Varje ting får en redovisning av hur förra tingets motioner
hanterats (oftast bilaga 3 eller 4 till protokollet). Skriv in den i `uppfoljning/<förra året>.yml`, per
beteckning: `redovisad` (var), och `arbetslage` (procent) eller `text`. Se 2009 och 2019. Läs sedan in
förra året med `--tvinga`.

Protokollet läggs också ut på årssidan (`motioner/<år>/tingsprotokoll.pdf`). Sidor med namnlistor
(röstlängd, utskottsindelning) tas bort via `publicera_inte_sidor` i [rattelser.yml](rattelser.yml).

### 4. Kontrollera

Skriptet skriver ut en sammanfattning:

```
2023: 115 motioner inlästa till motioner/2023/
  utan beslut (3): ...
  ⚠ 2023 MTR33 ... (1).pdf: beteckningen MTR33 finns redan (dubblett?) – hoppar över
```

- **Stämmer antalet** med beslutslistan eller med hur många motioner du laddade ner?
- **`utan beslut`** – väntat om du saknar beslutslistan och motionerna inte är behandlade. Annars: titta på dem.
- **`⚠`-rader** – läs dem. Dubbletter och utkast som hoppas över är normalt.
- **Ändrades motioner från andra år?** Avstavningar ("hemvär- net") slås ihop med hjälp av orden i hela arkivet,
  så ett nytt år kan göra att några fler rättas i äldre motioner. Det är väntat, men titta på dem.
- **Öppna webbplatsen** ([Visa webbplatsen](README.md#visa-webbplatsen)) och titta på några motioner: stämmer rubrik,
  motionär och beslut med originalet?

### 5. Rätta det som blev fel

Rätta **aldrig direkt i `motion.md`** – det skrivs över nästa gång skriptet körs. Skriv i stället i
[rattelser.yml](rattelser.yml), som läggs på varje gång:

```yaml
# Varför rättelsen behövs – skriv alltid det.
2027-MTR12:
  beslut: Bifall
  rubrik: Värmemössa 07 till alla
  granska: null          # ta bort flaggan "att granska"
```

Kör sedan om inläsningen med `--tvinga` sist på raden, så skrivs årets motioner om med rättelserna.
Motioner som skriptet tycker behöver ses över för hand har fältet `granska` med skälet; de syns på webbplatsen.

### 6. Spara och publicera

Arbeta i en egen gren (se [CONTRIBUTING.md](CONTRIBUTING.md)):

```sh
git switch -c tinget-2027        # en gång, innan du börjar
git add -A
git commit -m "Läs in tinget 2027"
git push -u origin tinget-2027
```

Öppna sedan en pull request mot `main` på GitHub och beskriv vad som lagts in och vad som saknas.
Testerna och bygget körs automatiskt. När PR:en slagits ihop publiceras webbplatsen efter några minuter;
gick något fel syns det under fliken *Actions* (röd markering), och då är den gamla versionen kvar.

Uppdatera **Innehåll nu** överst i [README.md](README.md) och bocka av i [NEXT_STEPS.md](NEXT_STEPS.md).

---

## Var underlaget kommit ifrån

Fyll på när du lägger in ett nytt år.

| Ting | Källa | Format | Anmärkning |
|---|---|---|---|
| 2005–2009 | Slack-canvas "Arkiv propositioner och motioner Rikshemvärnsting" | ihopslagna PDF:er per kategori | 2007 innehåller inga tingsbeslut |
| 2011 | tingsprotokollet, bilaga 5 | förteckning (beteckning, rubrik, beslut, råd) | motionstexterna saknas; filerna som fanns var 2009 års |
| Tingsprotokoll 1999–2021 | Slack-canvas "Protokoll från Rikshemvärnsting" (bl.a. i #hela-hv) | PDF, 2013/2019/2021 inskannade | 2023 och 2025 saknas |
| 2013–2019 | Slack-canvas "Arkiv propositioner och motioner Rikshemvärnsting" | ihopslagna PDF:er per kategori | 2013 UTBILDNING s. 5–19 är en dubblerad äldre utgåva |
| 2021–2023 | Slack-canvas "Arkiv propositioner och motioner Rikshemvärnsting" | en PDF per motion | 2023 har beslutslista |
| 2025 | Slack-canvaser "Motioner Mtr", "Motioner Org", "Motioner Eko Per" och "Motioner Med Fre Övr Utb" (uppladdade av Simon Sjögren) | en Word-fil per motion | behandlade t.o.m. Rikshemvärnsrådet |
| 2025 tingets beslut | Slack, #hv-hjälp-allmän, tråd (uppladdad av Simon Sjögren) | Excel `utfall motioner.xlsx`: beteckning, rådets förslag, tingets beslut | läst med `scripts/las_excel.py beslut` till `tingsbeslut/2025.yml`; tre beteckningar skrivna utan bokstav (EK02, FRE05, PER03) |
| 2009–2019 sammanställning | Slack, #hemvärnet-medinflytande, tråd (uppladdad av Simon Sjögren) | Excel `motioner2.xlsx`: rubrik, år, kategori, rådets förslag, tingets beslut, beteckning | gav 2019 EK01A–EK07, MED01–02, PERS14B (`las_excel.py forteckning`). Följer ibland rådets förslag där tinget beslutade annat – tingsprotokollet gäller före |

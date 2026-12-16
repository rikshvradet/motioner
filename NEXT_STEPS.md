# Nästa steg

Saker vi inte får glömma. Bocka av när de är klara. Hittar du ett fel i en enskild motion, se [CONTRIBUTING.md](CONTRIBUTING.md).

Läge 2026-12-16: 1 161 motioner från tingen 2005–2025, publicerade på [rikshvradet.github.io/motioner](https://rikshvradet.github.io/motioner/)
(softlaunch). 2011 är bara en förteckning (76 motioner utan motionstext), liksom 2019 EK01A–EK07, MED01–02 och PERS14B (ur Excel).

## Underlag att samla in
Det här ber vi Rikshemvärnsrådet om. Viktigast är 2021 (ger fel bild av året) och 2011 (alla motionstexter saknas).
- [ ] **2003 och äldre ting** – motioner och tingsprotokoll (arkivet börjar 2005)
- [ ] Be om de riktiga **2011**-motionerna (finns nu bara som förteckning ur protokollet) – mappen `underlag/motioner/2011/` innehåller 2009 års motioner
      (rubrikerna säger "Motion 2009", 1438 av 1443 textrader identiska) och läses inte in
- [ ] **Tingsprotokoll** som saknas (lägg i `underlag/protokoll/<år>/`, se [NYTT_TINGSAR.md](NYTT_TINGSAR.md)):
  - [ ] **2025** – besluten finns ur Excel-sammanställningen, men tingsprotokollet saknas
  - [ ] **2023** (har redan beslutslistan, men protokollet behövs för uppföljningen)
  - [ ] **2005 bilaga 3–4** – sammanställningen av motioner med tingsbeslut
  - [ ] **Uppföljningsbilagorna** – redovisningen av förra tingets motioner (finns inlagd för 2009 och 2019, se `uppfoljning/`):
        2001 (för 1999), 2009 bil 2 (2007), 2013 U-bil 3 (2011), 2015 och 2017 U-bil 3 (2013, 2015), 2019 bilaga 3 (2017),
        2023 (2021). Tidigare ting redovisade muntligt enligt protokollen.
- [ ] **Motioner som saknas i arkivet** men finns i tingsprotokollet:
  - [ ] **2021** – 65 av 124, i alla kategorier. Arkivet har bara bifallna motioner (59); saknas gör bl.a. alla 35 besvarade och 16 avslagna. Underlaget verkar ha varit bara bifallna – fråga efter hela motionsunderlaget.
  - [ ] **2019** – motionstexterna till EK01A–EK07, MED01–02 och PERS14B (finns nu bara som förteckningsposter)
  - [ ] 2009 MI01–MI04 (Medinflytande), 2013 M32 och M35, 2007 MI01 och IR06 (behandlade i protokollet)

## Beslut att ta
- [x] **Personuppgifter**: motionärernas namn får visas (2026-12-01).
      Telefonnummer tas bort ur fältet `motionar` vid inläsningen (2026-12-01). De står kvar i motionstexten och i original.pdf.
- [x] **Var webbplatsen ska ligga** (2026-12-16): GitHub Pages från ett publikt repo i organisationen `rikshvradet`,
      senare på motioner.medinflytande.se. Inget lösenord. Nytt repo med ren historik; hv-develop/hv-motion blir privat arkiv.
- [x] Hemadressen i 2019-MTR16A maskerad i original.pdf och källfilen (2026-12-16)
- [x] Originalfilerna ligger i git (2026-11-27)
- [x] Kategori följer kansliets prefix i beteckningen före motionärens val i formuläret (2026-11-27)

## Att granska
- [x] 2007-MT03 – rubriken "TS9000 kompatibelt hemvärn" ur sidans fot och kansliets sammanställning
- [ ] **2007 års beslut** – 30 av 72 handmatchade mot protokollet, se kommentaren i [tingsbeslut/2007.yml](tingsbeslut/2007.yml).
      Kvar: alla E (24, tematiska grupper utan ledtrådar), IR01, IR07, IR08, MT01, MT04–06, MT09–13, P13, U01–U04.
      Kräver 2007 års RiksHvR-yttranden eller utskottens handlingar, där motionerna står med protokollets nummer.
- [x] 2011-E09B – förteckningen (bilaga 5) säger avslag, tingsprotokollet besvarad
- [ ] 2009 – protokollet skriver "B" för både bifall och besvarad; där gäller motionens egen kryssruta.
      Be rådet om en beslutslista för 2009 som skiljer bifall från besvarad.
- Rättelser görs i `rattelser.yml`.

## Granskning av webbplatsen 2026-12-16
Viktigast först: punkterna som påverkar sökningen.
- [x] **Årtal i motionernas rubrik** – sökträffar och taggsidan visar "MTR12 – …" utan år, och samma beteckning finns flera år
- [x] **Sökningen visar årssidor och taggsidan som träffar** (de innehåller alla rubriker) – undanta dem från sökindexet
- [x] **"Ej beslutad" → "Beslut saknas"** – för 2007 (42 motioner) fattade tinget beslut, men arkivet saknar dem
- [x] **Avstavningsrester ur PDF:erna** ("hemvär- net", "möj- ligt"): 669 förekomster i 203 motioner, mest 2005–2015.
      Orden hittas inte av sökningen. Rättas i inläsningen (`rensa_text`); ett tankstreck som "utbildning- digital" lämnas,
      eftersom båda delarna är egna ord men sammansättningen inte förekommer i arkivet.
- [x] **Teckenfel** i 7 motioner 2023–2025: "Ɵ" för "ti", "ﬁ"-ligaturer och punktsymbolen U+F0B7. Rätta i inläsningen.
- [x] **Taggsidan "Kategorier och beslut"** blandar kategorier, beslut och gamla kategorinamn (Ersättning/Ersättningar,
      Administration, Information och rekrytering). Gamla namn visas nu vid kategorin ("Ekonomi (ursprungligen Ersättningar)").
- [x] **Länkförhandsvisning**: sätt `site_description` och `site_url` i `mkdocs.yml` (blir tom i Slack/mejl annars)
- [x] **Startsidan**: "1161" → "1 161", märk 2021 som ofullständigt i tabellen, källa för 2025 års beslut
- [x] **Sidfoten**: kontaktlänk och "Om arkivet" i stället för bara "Made with Material for MkDocs"
- [ ] Logga och flikikon (rådets logga kräver rådets tillåtelse)
- [x] Rubriker att rätta för hand i `rattelser.yml`: 6 i versaler, 2 kortare än 6 tecken; 7 motioner saknar avsnittet *Förslag*
      (2025-EK04, 2025-MTR09, 2007-E02, 2007-P01, 2009-M15A, 2009-E02, 2019-ORG08B). Förkortningar (IGR, PSG 90, AG-90) behållna;
      M15A, ORG08B och MTR09 har tomt förslagsfält i originalet; 2009-E02 fick förslaget via `falt` i rattelser.yml.
- [x] 2013: e-postadress i motionärsfältet (resten av fältet hålls fritt från kontaktuppgifter)
- [x] "Om arkivet": nämn att äldre blanketter (före 2017) ofta saknar datum och förband
- [x] Skydda `main`: PR och grönt bygge krävs, även för administratörer (2026-12-16). Kräv godkännande när fler får skrivrätt.
- [x] Säkerhet i repot och organisationen (2026-12-16): tvåstegsverifiering krävs, secret scanning med push protection,
      Dependabot-varningar och säkerhetsuppdateringar, bara squash-merge, grenen tas bort efter merge

## Lansering (motioner.medinflytande.se)
- [ ] Kontaktuppgifter på sidan "Om arkivet" (`motioner/om.md`) – helst en funktionsadress hos rådet
- [ ] Sidan Personuppgifter (`motioner/integritet.md`): Försvarsmaktens dataskyddsombud bekräftar vem som är
      personuppgiftsansvarig (Försvarsmakten eller rådet; rådet förvaltar arkivet), den rättsliga grunden (förslag: 6.1 e)
      och att arkivet får ligga hos GitHub. Rådet fyller i kontaktadress och datum. Bekräfta att GitHub finns i
      Data Privacy Framework (dataprivacyframework.gov).
- [ ] Minst en ägare till i organisationen `rikshvradet`; ev. byte till företagsvillkoren när rådet tar över
- [ ] Byt organisationens visningsnamn (nu "Motionsarkivet – Rikshemvärnstinget") till rådets när rådet tar över
- [ ] Domänen: lägg in `motioner.medinflytande.se` under Settings → Pages → Custom domain, be DNS-ansvarig om
      CNAME `motioner` → `rikshvradet.github.io`, slå sedan på *Enforce HTTPS*.
      Verifiera också domänen i organisationen (Settings → Pages, en TXT-post), så att ingen annan kan ta över subdomänen
- [ ] Ta bort `noindex: true` i `mkdocs.yml` så att sökmotorer hittar sidan
- [ ] Byt `site_url` i `mkdocs.yml` till `https://motioner.medinflytande.se/`, och den gamla adressen i README.md,
      CONTRIBUTING.md och `.github/ISSUE_TEMPLATE/` (config.yml, fel-i-motion.yml) samt repots *Website*-fält
- [ ] Länk från rådets sida "Motioner & protokoll"
- [ ] Lämna över `underlag/` (fullständiga protokoll med bilagor, ca 140 MB) till rådet

## Att bygga senare
- Besöksstatistik: ingen tills vidare (beslut 2026-12-17). Statistik som körs i webbläsaren, även kakfri som GoatCounter,
  kräver sannolikt samtycke enligt lagen om elektronisk kommunikation (9 kap. 28 §). Blir aktuellt först med
  serverbaserad statistik, om sidan flyttar till en egen server. Se PR #4 (stängd).
- [ ] Koppla motioner över år (`relaterade`) – samma fråga som återkommer ting efter ting
- [ ] Taggar per motion
- [ ] MkDocs Material når end of life 2027-05-05 – efterföljaren Zensical ska kunna läsa samma `mkdocs.yml` (ej provat)

## Klart
- [x] Inläsning 2021–2025 (`scripts/importera.py`) och 2005–2019 (`scripts/importera_samlad.py`)
- [x] Sökbar webbplats lokalt (MkDocs Material, `mkdocs serve`)
- [x] Tingsprotokollen 2009–2021 inlästa som facit för `beslut` (`scripts/las_protokoll.py`, 2026-12-01).
      Kontroll mot motionerna: 2013 94/95, 2015 130/130, 2017 103/103, 2019 124/124, 2021 53/53 lika;
      2009 32/36 (de 4 avvikande + 2009-P02 rättade efter protokollet). Gav beslut till 2009-P02, 2015-MTR35,
      2019-MTR43 och 2019-ÖVR13.

## Övrigt
- [x] Pushat till GitHub (privat repo hv-develop/hv-motion, 2026-11-27; finns kvar som arkiv med full historik)
- [x] Publikt repo rikshvradet/motioner med ren historik och webbplatsen på GitHub Pages (2026-12-16)

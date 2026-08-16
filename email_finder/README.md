# Email Contact Finder

Pronalazi javno objavljene email kontakte firmi i njihovih vlasnika/menadžera
sa sajtova samih firmi (kontakt/o-nama/impressum stranice), uz opcioni
[Hunter.io](https://hunter.io) API za bolji pogodak na imenovane kontakte.

**Ne skida podatke sa LinkedIn-a niti drugih platformi** — to je protiv
njihovih uslova korišćenja i pravno rizično (lični podaci). Alat čita samo
ono što firme same objave na svom sajtu i poštuje `robots.txt`.

## Instalacija

```bash
pip install -r email_finder/requirements.txt
```

## Korišćenje

```bash
python -m email_finder.cli --domains firma1.rs firma2.com -o results.csv
```

Ili iz fajla sa listom domena (jedan po liniji):

```bash
python -m email_finder.cli --domains-file domains.txt -o results.csv
```

Za dodatnu proveru preko Hunter.io (potreban `HUNTER_API_KEY`):

```bash
export HUNTER_API_KEY=xxxx
python -m email_finder.cli --domains firma1.rs --hunter -o results.csv
```

Izlaz je CSV sa kolonama: `domain, email, type (generic/personal), title_context, source`.

## Napomena o zakonitosti

Pronađeni email-ovi su lični podaci u smislu GDPR/ZZPL. Korišćenje za masovni
neželjeni marketing (spam) je zabranjeno u većini jurisdikcija. Koristi
podatke u skladu sa lokalnim propisima (npr. B2B kontakt u okviru legitimnog
interesa, sa mogućnošću odjave).

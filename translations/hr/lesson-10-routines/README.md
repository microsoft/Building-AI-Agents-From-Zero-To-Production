# Lekcija 10: Pokretanje agenata prema rasporedu ili događaju pomoću rutina (pretpregled)

> **Pretpregled.** Rutine i proširenje `azd ai routine` su u pretpregledu i mogu se promijeniti. Ova je lekcija provjerena u odnosu na Microsoft Learn i aktivnu uslugu 10. prosinca 2026. (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Dosad ste sami pokretali svako izvođenje agenta. A **rutina** govori usluzi Microsoft Foundry da pozove agenta kada se aktivira okidač: u određeno vrijeme, prema cron rasporedu ili kada stigne događaj. U ovoj ćete lekciji izraditi jednostavnog agenta za „sažetak dnevnog sastanka”, pokrenuti ga jednokratnom rutinom i cron rutinom, pregledati izvođenja i sve izbrisati.

## Što je provjereno

| Dio | Status |
|------|--------|
| Izvanmrežni testovi (`tests/test_routines.py`): YAML shema, minimalni cron interval, pomoćna logika, naredbe u README-u, bez identifikatora | Lokalno prolaze; CI ih pokreće pri svakom zahtjevu za povlačenjem |
| Izrada agenta i rutina pomoću Python SDK-a; jednokratna rutina i `*/5` cron rutina aktivirale su se i završile; `enable`, `disable`, `dispatch`, `list`, `delete` | Aktivno izvođenje 10. prosinca 2026. |
| `azd ai routine create --file`, `show`, `delete` | Aktivno izvođenje. `list` vratilo je „Nema pronađenih rutina” iako su rutine postojale; koristite SDK `list` (pogledajte [Otklanjanje poteškoća](#troubleshooting)) |
| Čitanje odgovora agenta za izvođenje rutine | **Nije provjereno.** Zapis izvođenja sadrži `response_id`, no dohvaćanje putem Responses API-ja u našem je testu vratilo 404 |
| Okidači događaja (`github_issue`Teams `custom`) | **Nije pokrenuto.** Potrebna im je veza s GitHubom ili Teamsom; opisani su samo na temelju Learn sadržaja |
| `azd ai routine update`, i `create` s `--trigger/--at/--time-zone` zastavicama | **Nije pokrenuto uživo** |

## Ciljevi učenja

- Objasniti što je rutina, a što nije.
- Odabrati okidač (jednokratni, ponavljajući, događaj) i poštovati njegova ograničenja.
- Zapisati rutinu u YAML datoteku ili je izraditi iz naredbenog retka ili Pythona.
- Pročitati povijest izvođenja, pauzirati rutinu i **izbrisati je** kako bi prestala trošiti tokene.

## Preduvjeti

- Lekcije 1–2 (agent s upitom) i, za hostirani slučaj, [Lekcija 4](../lesson-4-agentdeployment/README.md) i [Lekcija 5](../lesson-5-hosted-agents-production/README.md).
- Projekt Microsoft Foundry s `gpt-5.1` implementacijom u [podržanoj regiji](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (ne u UK West, Switzerland West, Japan West, UAE North ni Norway East).
- Uloga **Foundry User** ili viša (ili viša) u projektu.
- Python 3.12+, Azure CLI (`az login`) i Azure Developer CLI (`azd`) s proširenjem routines: `azd ext install azure.ai.routines`.

> **Trošak.** Rutina se stalno aktivira, a svako aktiviranje pokreće model, sve dok je ne izbrišete. Izbrišite svaku rutinu koju izradite. Odjeljak [Čišćenje](#clean-up) treba vam biti na umu od početka, a ne tek na kraju.

## 1. Što je rutina

Rutina je pohranjeno pravilo: **jedan okidač** i **jedna radnja**. Kada se okidač aktivira, Foundry poziva vašeg agenta s pohranjenim unosom. Rutina nije:

| Nije | Zašto |
|-----------|-----|
| Poziv [A2A](../lesson-7-multi-agent-a2a/README.md) poziv | A2A je jedan agent koji poziva drugi dok čekate. Rutina nema pozivatelja: pozivatelj je platforma, kasnije. |
| CI zadatak ili cron na vašem računalu | Izvodi se u Foundryju, s identitetom agenta, čak i kada je vaše prijenosno računalo isključeno. |
| Vlastita petlja hostiranog agenta | Hostirani agent pokreće vaš kod kada ga se pozove. Rutina određuje *kada* će ga pozvati. Alat za podsjetnike, dostupan samo hostiranim agentima, omogućuje agentu da sam zakaže poziv. |

### Okidači

| Okidač `type` | Aktivira se | Ograničenja |
|----------------|-------|--------|
| `schedule` | Uz cron izraz s 5 polja | Najmanje 5 minuta između izvođenja (usluga odbija `*/2 * * * *`); `time_zone` obavezno (naziv IANA ili Windows) |
| `timer` | Jednom, u vrijeme ISO 8601 s UTC pomakom | Jednokratno; ne ponavlja se |
| `github_issue` | Kada se problem otvori ili zatvori | Potrebni su veza s GitHubom, vlasnik, spremište i `issue_event` |
| `custom` (Teams) | Pri novoj poruci na kanalu | Potrebni su veza s Teamsom i pojedinosti o kanalu |

### Radnja, unos i identitet

- Radnja je `invoke_agent_responses_api` (protokol Responses) ili `invoke_agent_invocations_api`. Cilj navedite točno jednim od ovih polja: `agent_name` ili `agent_endpoint_id`. Agenti s upitom i hostirani agenti funkcioniraju; agenti tijeka rada ne funkcioniraju.
- `input` je ono što agent prima. Kod okidača događaja zamjenjuje ga sadržaj događaja.
- Rutina se prema zadanim postavkama izvodi kao **identitet agenta**. `authorization.identity: creator` izvodi je kao vi, no to možete postaviti samo pri izradi rutine.
- Neuspjela slanja ponovno se pokušavaju (do 5 pokušaja). Izvođenje se označava dovršenim kada krajnja točka agenta prihvati poziv sa statusom 2xx, a ne kada agent dovrši svoj posao.

### YAML datoteka ili naredbeni redak?

| Koristite | Kada |
|-----|------|
| YAML datoteka (`--file`ili `manage_routines.py create FILE`) | Može se pregledati i ponoviti, pohranjuje se u kontrolu izvornog koda |
| Zastavice (`azd ai routine create --trigger ...`) | Brz eksperiment |

**Nazivi polja razlikuju se ovisno o alatu.** koriste nazive u camelCaseu [`routines/`](../../../lesson-10-routines/routines) Datoteke `azd` očekuje (`cronExpression`, `timeZone`, `agentName`). `azd` odbacio snake_case u `--file` u našem testu. REST API i Python SDK koriste snake_case (`cron_expression`), pa ih `manage_routines.py` pretvara umjesto vas.

## 2. Izradite ciljnog agenta

Primjer agenta sadrži samo upute: od nekoliko bilježaka sastavlja sažetak dnevnog sastanka u tri natuknice. Postavite krajnju točku, a zatim ga izradite.

```powershell
cd lesson-10-routines
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r ..\requirements.txt
az login
$env:FOUNDRY_PROJECT_ENDPOINT = "https://<account>.services.ai.azure.com/api/projects/<project>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:AGENT_NAME = "standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

```bash
cd lesson-10-routines
python -m venv .venv && source .venv/bin/activate
pip install -r ../requirements.txt
az login
export FOUNDRY_PROJECT_ENDPOINT="https://<account>.services.ai.azure.com/api/projects/<project>"
export FOUNDRY_MODEL="gpt-5.1"
export AGENT_NAME="standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

## 3. Pregledajte rutinu bez slanja

`--dry-run` provjerava datoteku (minimalni cron interval, vremensku zonu, jedan okidač, jedno polje agenta) i ispisuje tijelo SDK zahtjeva. Ništa se ne izrađuje.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Pokrenite jednom, za pet minuta

`--run-in-minutes` zamjenjuje rezervni datum u datoteci vremenom „sada plus N minuta” u UTC-u.

```powershell
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

```bash
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

Odmah nakon izrade, `runs` već prikazuje jedno izvođenje, `Running` u fazi `queued`. Pokrenite je ponovno nakon isteka vremena: postaje `Finished` / `completed`, s `attempt_source` `timer_delivery`, jednim `response_id` i jednim `task_id`. U našem je testu izvođenje završilo otprilike jednu sekundu nakon vremena okidača.

Aktivirajte rutinu na zahtjev pomoću `dispatch`; unos se primjenjuje samo na ovo izvođenje:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Pokrenite prema rasporedu, a zatim pauzirajte

Izradite rutinu za radne dane, izlistajte je, a zatim je onemogućite pa ponovno omogućite. Onemogućena rutina nikad se ne aktivira.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

Dvije `*.disabled.yaml` datoteke prikazuju rutine izrađene pomoću `enabled: false`: tjedni sažetak petkom i jedna koja koristi `authorization.identity: creator`. Izradite ih onemogućene, pročitajte pomoću `show`, a omogućite ih samo kada to namjeravate.

## 6. Isto pomoću `azd`

`azd` čita iste datoteke. Za naredbe je potrebna krajnja točka projekta (`-p`, ili `azd ai project set`) i prijavljena `az` sesija. Na sporijem računalu prvi poziv može ne uspjeti zbog pogreške pri prijavi dok se ne predmemorira token Azure CLI-ja; jednom pokrenite `az account get-access-token` pa pokušajte ponovno.

```powershell
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

```bash
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

Zastavice služe za brze eksperimente, na primjer `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Vrsta okidača, vrsta radnje i identitet za slanje mogu se postaviti samo pri izradi; `update` mijenja ostalo. Pokrenite `azd ai routine create --help` za cijeli popis.

## Čišćenje

Najprije izbrišite **rutine, a zatim agenta**. Rutina koja ostane nastavit će se aktivirati za agenta koji više ne postoji ili će nastaviti trošiti tokene ako agent postoji. Za nazive koji nikad nisu izrađeni jednostavno će se prikazati poruka „nije pronađeno”.

```powershell
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

```bash
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

`list` prije brisanja agenta ne bi trebalo prikazivati ništa vaše.

## Testirajte izvanmrežne dijelove

U korijenskom direktoriju spremišta pokrenite: `python -m unittest discover -v -s tests -p test_routines.py`. Nije mu potreban pristup Azureu.

## Otklanjanje poteškoća

| Simptom | Uzrok i rješenje |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Cron interval kraći od 5 minuta. Upotrijebite `*/5` ili dulji interval. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Naredbi `azd` create zadali ste snake_case datoteku. Upotrijebite camelCase ili je izradite pomoću `manage_routines.py`. |
| `azd` ne uspijeva uz `AzureDeveloperCLICredential: exit status 1` | Spor dohvat `az` tokena. Pokrenite `az account get-access-token` jednom, a zatim pokušajte ponovno. |
| `azd ai routine list` prikazuje „Nema pronađenih rutina” | Zabilježeno u verziji 1.0.0 dok je usluga imala rutine. Upotrijebite `python manage_routines.py list`. |
| Jednokratna se rutina nikad ne aktivira | `at` vrijeme je u prošlosti, nema UTC pomak ili je rutina onemogućena. |
| 404 pri dohvaćanju izvođenja `response_id` | Zabilježeno u našem testu; umjesto toga pročitajte zapis izvođenja iz `runs` . |
| Pogreška dozvola | U projektu vam je potrebna uloga Foundry User ili viša. |

## Sljedeći koraci

- Pratite izvođenja rutina, troškove i pogreške u [Lekcija 12: nadzor produkcije](../lesson-12-production-monitoring/README.md).
- Usporedite s pozivima između agenata u [Lekcija 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Izvori

- [Pokretanje agenata pomoću rutina (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Alat za podsjetnike za hostirane agente (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
# Lekcija 12: Spremljanje agentov v produkciji (sledenje, KQL, neprekinjeno vrednotenje)

> **Stanje:** preverjeno 10. decembra 2026. Sledenje na strani strežnika je splošno dostopno; sledenje na strani odjemalca
> sledenje, neprekinjeno vrednotenje in opozorila vrednotenja so v **(predogledu)**. Koraki, izvedeni
> v produkcijskem projektu Microsoft Foundry, so navedeni v razdelku **Kaj je preverjeno**.

[Lekcija 3](../lesson-3-agent-evals/README.md) vas je naučila vrednotiti agenta pred zagonom in
predstavila opazljivost. Ta lekcija govori o tem, kaj se dogaja **po zagonu**: izvedeli boste, kaj doživljajo resnični uporabniki,
kako hitro in drago je to ter ali kakovost upada, ne da bi morali ročno brati dnevnike.

## Kaj se boste naučili

- Povežite vir **Application Insights** na osnovi delovnega prostora s projektom Foundry, da bo vsako izvajanje agenta ustvarilo sledi.
- Dodajte **sledenje na strani odjemalca** (predogled) da bosta vaša koda in izvajanje agenta uporabljala isti ID sledi.
- Podatke telemetrije poizvedujte z jezikom **KQL**: za nedavna izvajanja, percentile zakasnitve, stopnjo napak, porabo žetonov in stroške.
- Priključite pravilo **neprekinjenega vrednotenja** (predogled) da se vzorec odzivov v živo samodejno oceni, nato pa preglejte ocene.
- Vedite, kaj počne `azd ai agent monitor` in (samo za gostovane agente) ter kam sodijo opozorila.

## Predpogoji

- Dokončane lekcije 1–3; projekt Microsoft Foundry z `gpt-5.1` uvedbo; `az login` dokončano.
- Python 3.12+ in `pip install -r requirements.txt` v korenski mapi repozitorija ter
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- pravice za ustvarjanje vira Application Insights in delovnega prostora Log Analytics, **Log Analytics Reader**
  za izvajanje poizvedb v njih in **Foundry User** za upravljano identiteto projekta (ki jo potrebujejo pravila vrednotenja).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` ter izpolnite nadomestna mesta.

## 1. Povežite Application Insights s projektom

Ustvarite delovni prostor Log Analytics in vir Application Insights na osnovi delovnega prostora, nato pa ju povežite:
na portalu Foundry izberite **Operate > Admin** (ali **Build > Agents > Traces**) in **Connect** vir
Application Insights. Sledi strežniške strani za pozive in gostovane agente se nato samodejno pošiljajo;
kode vam ni treba dodajati.

Na portalu to naredite z enim klikom. Če želite to izvesti s skriptom, ustvarite vire z `az`, nato pa dodajte projektno
povezavo kategorije `AppInsights` (povezava je v ARM podrejena projektu):

```powershell
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

```bash
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

Vnesite povezovalni niz v `.env` kot `APPLICATIONINSIGHTS_CONNECTION_STRING` ID komponente ARM pa kot
`APPINSIGHTS_RESOURCE_ID`. Ustvarjanje vira App Insights ustvari tudi opozorilno pravilo pametnega zaznavanja *Failure Anomalies* v vaši skupini virov; ne pozabite nanj pri
čiščenju [po koncu](#clean-up).

## 2. Ustvarite agenta in oddajajte sledi

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (sledenje na strani odjemalca, **predogled**) konfigurira izvoznik Azure Monitor, zastavi tri
vprašanja prek končne točke Responses projekta in izpiše **ID sledi**. Zahteve morajo potekati prek
končne točke projekta z `agent_reference`, sicer jih neprekinjeno vrednotenje ne more zaznati.
Pozivi in odgovori se **ne** beležijo, razen če posredujete `--record-content`; to uporabite samo med razvojem.
`--entra-auth` izvaža z vašo identiteto Entra namesto s ključem povezovalnega niza (ni preverjeno v živo).

Podatki telemetrije se v Application Insights pojavijo po nekaj minutah. Enkrat počakajte, nato izvedite poizvedbo. Takoj po
povezavi Application Insights lahko traja več minut, da storitev začne vanj usmerjati razpone na strani strežnika:
pri preverjanju v živo so prva tri izvajanja, poslana takoj po vzpostavitvi povezave, ustvarila samo razpone na strani odjemalca, poznejša
izvajanja pa oboje. Če razponi na strani strežnika manjkajo, po krajšem čakanju pošljite še nekaj vprašanj.

## 3. Poizvedujte po podatkih telemetrije z jezikom KQL

```powershell
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

```bash
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

Zgornje cene so nadomestne vrednosti; uporabite aktualne podatke s strani s cenami Foundry.
Razponi agenta se zapišejo v tabelo `dependencies` . Polja, ki jih uporabljajo poizvedbe in so bila opažena pri izvajanju v živo:

| Polje v `customDimensions` | Pomen |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Kateri agent in različica sta ustvarila razpon |
| `gen_ai.request.model`, `gen_ai.response.model` | Zahtevani model in model, ki je odgovoril (odziv vsebuje datumsko pripono) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Žetoni na klic modela v razponih `chat` spanov |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Povežite sled s pogovorom ali odzivom |

Dve stvari pogosto presenetita:

- **Vsako izvajanje se pojavi dvakrat.** Storitev odda `invoke_agent <name>:<version>` ob sledenju na strani odjemalca pa tudi
  vaš proces odda `invoke_agent <name>`. Razpon storitve ima `gen_ai.agent.version`; poizvedbe za izvajanja, količino in
  napake ohranijo samo tega, tako da se vsako izvajanje šteje enkrat.
- **Imena modelov vsebujejo datumsko pripono** (na primer `gpt-5.1-2025-11-13`), zato združujte po modelu in ne po imenu uvedbe.

Pri izvajanju v živo je bilo opaženo (3 vprašanja): `chat` p50 približno 1,7 s, storitev `invoke_agent` p50 približno 2,5 s in
266 vhodnih ter 505 izhodnih žetonov. Poizvedba za napake ni vrnila nobene vrstice, ker ni prišlo do napak. Poizvedbe za napake pri klicih orodij
za napake (`execute_tool`) so zapisane na enak način, vendar niso bile **preverjene v živo**: demonstracijski agent nima orodij.

## 4. Ocenite promet v živo z neprekinjenim vrednotenjem (predogled)

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

Pravilo se sproži ob `responseCompleted`, vzorči odstotek odzivov (`--sampling-rate`) in omeji stroške z
`--max-hourly-runs` (privzeta vrednost storitve je 100 izvajanj na uro). Vsak vzorčeni odziv postane eno ovrednoteno
izvajanje, ki ga ocenijo ocenjevalniki (privzeto: relevantnost, upoštevanje naloge, nasilje). V resničnem prometu uporabite nizko
stopnjo vzorčenja. Različica `scheduled` različice (`--interval-hours`, `--max-traces`) ocenjuje nedavne sledi po časovnem razporedu; je v
**predogledu** in ni bila **preverjena v živo**.

Rezultat v živo: trije odzivi so ustvarili tri dokončana izvajanja. Zahteva, ki ni bila povezana s temo in jo je agent pravilno
zavrnil, je pri relevantnosti prejela oceno 1,0 in ni dosegla praga. To nas opominja, da je treba neuspehe pregledati, preden
ukrepate na njihovi podlagi: zavrnitev je lahko pravilno ravnanje.

**Kateri API?** Tečaj uporablja `openai_client.evals.create` in `project_client.evaluation_rules.create_or_update`
ker to trenutno navaja dokumentacija na strani Learn o neprekinjenem vrednotenju. SDK OpenAI izpiše
`DeprecationWarning` da je API Evals opuščen, Learn pa ga ne omenja. Preden začnete graditi na tej podlagi,
znova preverite stran; ta lekcija ne ugiba, kaj ga bo nadomestilo.

## 5. Spremljajte dnevnike v živo z `azd ai agent monitor`

Za **gostovanega** agenta (iz lekcij 4, 5 in 8) lahko pretakate dnevnike vsebnika:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Za pozivnega agenta iz te lekcije to ne deluje. Zastavice so bile preverjene z različico `azd ai agent monitor
--help` (azd agents 1.3.1) vendar ukaz ni bil **preverjen v živo**.

## 6. Opozorila in nadzorna plošča (kaj sledi)

Ni preverjeno v živo, razen tega, da ustvarjanje Application Insights ustvari tudi *Failure Anomalies* opozorilno pravilo.
Zavihek Foundry **Build > Agents > Monitor** prikazuje ponavljajoča se vrednotenja, načrtovano rdeče ekipno testiranje (predogled)
in opozorila vrednotenja (predogled). Naslednji korak so opozorilna pravila Azure Monitor, ki temeljijo na vaših poizvedbah KQL, (na primer stopnja napak nad
pragom) ; ustvarite jih na podlagi poizvedb v razdelku `kql_queries.py`.

## Kaj je preverjeno

Preverjeno 10. decembra 2026 z azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 in openai 3.63.0 v projektu v živo:
ustvarjanje virov, projektna povezava, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` in `errors` s končnim filtrom na `gen_ai.agent.version`, preverjeno
glede na surovo štetje obeh vrst razponov; `trace`, `latency` in `tokens` pri prejšnjem izvajanju),
`create_evaluation_rule.py` (ocenjevalniki, continuous, list, results, pause, resume, delete) in čiščenje.
Poizvedba `errors` ni vrnila nobene vrstice, ker ni prišlo do napak, zato pot za napake ni bila preizkušena v živo.
**Ni preverjeno v živo:** načrtovano pravilo, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
poizvedbe za napake pri klicih orodij, opozorilna pravila in pogledi portala. Preskusi brez povezave v
`tests/test_production_monitoring.py` ne potrebujejo omrežne povezave.

## Čiščenje

Izbrišite v tem vrstnem redu. Najprej načrtovana pravila, da se njihovo zaračunavanje ustavi:

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

## Odpravljanje težav

| Simptom | Popravek |
|---|---|
| Poizvedbe ne vrnejo nobene vrstice | Počakajte nekaj minut po izvajanju; preverite časovno okno in `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Počasen računalnik; nastavite `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Izvajanja vrednotenja se končajo kot neuspešna | Pokličite agenta prek končne točke Responses projekta z `agent_reference`. |
| Dostop do pravila vrednotenja je zavrnjen | Upravljani identiteti projekta dodelite vlogo **Foundry User** za vir Foundry. |
| Dostop do poizvedbe je zavrnjen | Dodajte vlogo **Log Analytics Reader** (in Privileged Monitoring Data Reader za zaščitene tabele). |
| HTTP 429 iz API-ja za poizvedbe | Pomožna funkcija počaka in poskusi znova; skrajšajte časovno okno. |
| Števila so podvojena | Štejete razpone odjemalca in storitve; filtrirajte po `gen_ai.agent.version`. |

## Viri

- [Nastavitev sledenja za agente Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Sledenje na strani odjemalca (predogled)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Neprekinjeno in načrtovano vrednotenje (predogled)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Nadzorna plošča za spremljanje agentov](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Naslednji koraki

- Te signale uporabite za izboljšanje agenta v [Lekciji 9](../../../lesson-9-agent-optimizer).
- Vrednotenja uporabite kot pogoj za izdajo in varno uvedite v [Lekciji 13](../../../lesson-13-agent-cicd).
- Načrtujte ponavljajoča se izvajanja ali izvajanja, ki jih sprožijo dogodki, z uporabo [Lekcija 10: rutine](../lesson-10-routines/README.md) (predogled).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
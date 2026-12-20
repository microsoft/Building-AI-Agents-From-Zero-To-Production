# AGENTS.md

Smjernice za AI agente za programiranje (i ljudske suradnike) koji rade u ovom repozitoriju. Ako ste
automatizirani agent koji ovdje unosi izmjene, najprije pročitajte ovu datoteku i slijedite njezine upute.

## O ovom repozitoriju

**Izrada AI agenata od nule do produkcije** Microsoftov je edukacijski tečaj. Poučava razvojne inženjere
kako dizajnirati, izraditi, evaluirati, implementirati i upravljati AI agentima na platformi **Microsoft Foundry** uz pomoć
**Microsoft Agent Frameworka (MAF)**. Sadržaj je organiziran kao niz lekcija, od kojih svaka sadrži
`README.md` i izvršive Python primjere.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
lesson-8-hosted-agents-on-aks/    Hosted agents on your own AKS cluster (preview) + AKS preflight check
lesson-9-agent-optimizer/         Improve an agent with the Agent Optimizer (preview)
lesson-10-routines/               Run agents on a schedule or an event with routines (preview)
lesson-11-voice-agents/           Voice agents: a managed voice agent and a no-microphone client
lesson-12-production-monitoring/  Tracing, KQL and continuous evaluation in production
lesson-13-agent-cicd/             Evaluation and smoke-test gates for agents in GitHub Actions
lesson-14-memory-and-skills/      Long-term memory and reusable skills (preview)
```

Dokumentacija u korijenu: `README.md` (započnite ovdje), `MIGRATION-GUIDE.md` (pojedinosti o migraciji SDK-a), `CHANGELOG.md`.

## Zlatna pravila

1. **Nikada ne predajte tajne.** Prate se samo `*.env.example` datoteke; stvarne `.env` datoteke su
   zanemarene u Gitu. Nemojte upisivati krajnje točke, ključeve, tokene ni nizove za povezivanje izravno u primjere ili dokumentaciju.
2. **Ne dirajte `translations/` ni `translated_images/`.** Ove datoteke automatski generira
   GitHubova akcija za prijevod. Nikada ih nemojte ručno uređivati; izmjene unesite samo u izvorne datoteke lekcija u najvišoj razini
   direktorija.
3. **Nemojte koristiti zastarjele modele.** Upotrijebite **`gpt-5.1`** za razgovor/za evaluaciju, a **`gpt-5-codex`** za programiranje.
   Nemojte **uvoditi** ni `gpt-4o`, `gpt-4.1`, ni bilo koji povučeni model, i nemojte koristiti *GitHub Models*
   (povučen 30. srpnja 2026.) — svi se modeli poslužuju putem Microsoft Foundryja. Modeli se povlače prema
   [rasporedu povlačenja koji objavljuje Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   na dan 10. prosinca 2026., `gpt-5-codex` povlači se 17. ožujka 2027., a `gpt-5.1` 13. srpnja 2027. Tjedno
   `check_model_lifecycle.py` pokretanje upozorava 180 dana unaprijed i zaustavlja se 60 dana unaprijed. Kad se to dogodi, implementirajte
   zamjenski model, promijenite zadane postavke, `.env.example` datoteke `azure.yaml` i dokumentaciju zajedno te ponovite
   provjere lekcija uživo prije spajanja promjena.
4. **Koristite aktualno sučelje SDK-a.** Primjeri su namijenjeni paketima komponenti Agent Frameworka navedenima u `requirements.txt`
   s `FoundryChatClient` i **Responses API-jem**. Nemojte ponovno uvoditi starije
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` obrasce.
5. **Koristite aktualnu terminologiju**: *Microsoft Foundry* (ne »Azure AI Foundry«), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *agent koji se poslužuje na vlastitom AKS klasteru (vlastiti AKS, pretpregled)*.

## Postavljanje

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Preduvjeti: **Python 3.12+**, sučelje **Azure CLI-ja**, i pristup projektu **Microsoft Foundry** s implementiranim modelom iz serije GPT-5. README svake lekcije navodi vlastite preduvjete i varijable okruženja
koje su joj potrebne
za svoj rad (pogledajte README na razini lekcije `.env.example` ako postoji).

## Pokretanje primjera

Većina primjera iz lekcije 2 pokreće lokalni **DevUI** na namjenskom priključku (primjerice 8090–8096); poslužitelj A2A
u lekciji 7 sluša na priključku 9000. U docstringu svakog primjera/i README-u provjerite točnu naredbu
i priključak. Budući da primjeri pozivaju krajnje točke Foundryja uživo, potreban im je valjan `.env` i `az login`.

## Provjera izmjena

Koristite [naredbe za provjeru iz README-a](./README.md#validate-the-samples).
Pokrenite svaki paket testova ugovora za Python u njegovu vlastitom okruženju `requirements.txt`.

- **Statička provjera (mora proći prije predaje izmjena):** prevedite bajtkodom svaki primjer.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  U Windows PowerShellu:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Veze u Markdownu:** CI provjerava sav izvorni Markdown pomoću lycheeja. Lokalno provjerite kotisidra izvan mreže
  i javne poveznice pomoću `.github/lychee.toml`.
- **Izvanmrežni testovi ugovora:** `tests/test_repository_contracts.py` zaustavljaju izgradnju ako azd
  `azure.yaml` upućuje na projekt, ulaznu točku ili Dockerfile koji ne postoje, čita varijablu koja nije dokumentirana u README-u ili
  `.env.example` ili ako paket testova nedostaje u CI-jevoj matrici. Provjeravaju i izvore tražeći
  povučene modele, zastarjele klijente, krajnje točke GitHub Modelsa te aktivne identifikatore ili tajne. Njihove
  poruke navode datoteku i pravilo, ali nikad pronađenu vrijednost.
- **Definicije azd-a i dokumentirane naredbe:** CI `manifests` posao instalira proširenja za azd navedena
  u `.github/azd-extensions.txt`, pokreće `azd ai agent doctor --local-only` na svakom `azure.yaml` koji pronađe i pokreće
  , koji provjerava primjere u Markdownu i `python .github/scripts/check_azd_docs.py`blokove
  GitHub Actionsa `run:` tražeći `azd` naredbe, podnaredbe i zastavice koje nedostaju u instaliranom
  CLI-ju. Za zahtjeve za povlačenje koriste se prikvačene verzije azd-a i
  proširenja; tjedno se pokreće i najnovije izdanje (`azd ext install
  microsoft.foundry`), pa se promjena uzvodno ondje uoči prije nego što stigne do polaznika. U redak prije bloka koda dodajte
  `docs-check: skip` kako biste izuzeli namjerni primjer povučene naredbe.
  Lokalno instalirajte ista proširenja, a zatim pokrenite skriptu iz korijena repozitorija.
- **Životni ciklus modela:** prema tjednom rasporedu i pri ručnim pokretanjima (ne pri zahtjevima za povlačenje, jer čita
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` pronalazi svaki naziv modela koji se upotrebljava u
  izvornim datotekama i uspoređuje ga s rasporedom povlačenja na Learnu. Upozorava 180 dana prije povlačenja i zaustavlja se
  60 dana prije povlačenja ili nakon povlačenja modela. Modeli koje tečaj zabranjuje zanemaruju se.
- **Test ispravnosti:** `.github/workflows/smoke-test-hosted-agent.yml` može pozvati postojeću implementaciju hostiranog
  zadanog upita ili upravljanog testnog okruženja (`workflow_dispatch` na `main`, OIDC-u).
  Za provjere zahtjeva za povlačenje nisu potrebne vjerodajnice ni implementacije za Azure. Lekcija o hostiranju na AKS-u
  (Lekcija 8) pokriva se samo izvan mreže: jediničnim testovima i `azd ai agent doctor --local-only`.

CI automatski otkriva `.py` datoteke i `azure.yaml` definicije, pa su obuhvaćeni i novi primjeri bez izmjena
tijeku rada. Za novi paket testova (u `tests/` mapi uz `requirements.txt`) potreban je jedan unos u
`python-samples` matrici; test ugovora neće proći dok se unos ne doda. Nemojte predavati kod koji ne prolazi
`py_compile`.

## Pravila za predaju izmjena

- Pišite male, usredotočene predaje s jasnim porukama u zapovjednom obliku.
- Predajama uz pomoć agenta dodajte završnu oznaku koautora:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Nemojte predavati generirane predmemorije, virtualna okruženja ni `.env` datoteke (koje Git zanemaruje).

## Gdje unositi određene izmjene

| Izmjena | Lokacija |
|--------|----------|
| Narativ tečaja / tekst lekcije | `lesson-*/README.md` (samo izvorne datoteke — nikad `translations/`) |
| Izvršivi kod | `lesson-*/**.py`, `setup_vector_store.py` |
| Ovisnosti | `requirements.txt` datoteke (zadržite prikvačene verzije). Dependabot otvara objedinjena tjedna ažuriranja; spojite ih samo ako tijek rada za provjeru tečaja prođe |
| Dokumentacija varijabli okruženja | `.env.example`, na razini lekcije `.env.example` |
| CI / statička provjera | `.github/workflows/` |
| Vještine tečaja za AI asistente | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
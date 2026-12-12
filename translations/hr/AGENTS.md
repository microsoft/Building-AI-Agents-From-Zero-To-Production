# AGENTS.md

Smjernice za AI agente koji programiraju (i ljudske suradnike) koji rade u ovom repozitoriju. Ako ste
automatizirani agent koji ovdje unosi izmjene, najprije pročitajte ovu datoteku i slijedite je.

## O ovom repozitoriju

**Izgradnja AI agenata od nule do produkcije** Microsoftov je obrazovni tečaj. Uči razvojne programere
dizajnirati, izraditi, procijeniti, implementirati i upravljati AI agentima na **Microsoft Foundry** koristeći
**Microsoft Agent Framework (MAF)**. Sadržaj je organiziran kao niz lekcija, od kojih svaka sadrži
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

1. **Nikada nemojte predavati tajne.** Prate se samo `*.env.example` datoteke; stvarne `.env` datoteke su
   zanemarene u Gitu. Nemojte u primjerima ili dokumentaciji tvrdo kodirati krajnje točke, ključeve, tokene ni nizove za povezivanje.
2. **Ne dirajte `translations/` ni `translated_images/`.** One se automatski generiraju putem
   GitHub Actiona za prijevod. Nikada ih nemojte uređivati ručno; izmjene izvora unosite samo u datoteke lekcija najviše razine.
   datoteke
3. **Bez zastarjelih modela.** Koristite **`gpt-5.1`** za chat/za evaluaciju i **`gpt-5-codex`** za kodiranje.
   Nemojte **nikako** uvoditi `gpt-4o`, `gpt-4.1`, ni bilo koji povučeni model, niti upotrebljavati *GitHub Models*
   (povučen 30. srpnja 2026.) — svi modeli poslužuju se putem Microsoft Foundryja. Modeli se povlače prema
   [objavljenom rasporedu Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   na dan 10. prosinca 2026., `gpt-5-codex` povlači se `gpt-5.1` 13. srpnja 2027. Tjedno
   `check_model_lifecycle.py` pokretanje upozorava 180 dana unaprijed i ne prolazi 60 dana unaprijed. Kad se to dogodi, implementirajte
   zamjenu, promijenite zadane vrijednosti, `.env.example` datoteke, `azure.yaml` i dokumentaciju zajedno te ponovite
   provjere lekcija uživo prije spajanja.
4. **Koristite aktualno SDK sučelje.** Primjeri ciljaju pakete komponenti Agent Frameworka prikvačene u `requirements.txt`
   s `FoundryChatClient` i **Responses API**. Nemojte ponovno uvoditi starije
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` obrasce.
5. **Održavajte terminologiju aktualnom**: *Microsoft Foundry* (a ne „Azure AI Foundry”), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *hostirani agent u vlastitom AKS klasteru (BYO AKS, pretpregled)*.

## Postavljanje

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Preduvjeti: **Python 3.12+**, ovaj **Azure CLI**, i pristup **Microsoft Foundry** projektu
s implementiranim modelom iz serije GPT-5. README svake lekcije navodi vlastite preduvjete i varijable okruženja
koje su joj potrebne (pogledajte README `.env.example` ako postoji).

## Pokretanje primjera

Većina primjera iz lekcije 2 pokreće lokalni **DevUI** na namjenskom portu (primjerice 8090–8096); A2A
poslužitelj iz lekcije 7 sluša na portu 9000. Provjerite docstring svakog primjera/README za točnu naredbu
i port. Budući da primjeri pozivaju aktivne krajnje točke Foundryja, potreban im je valjan `.env` i `az login`.

## Provjera valjanosti izmjena

Upotrijebite [naredbe za provjeru valjanosti u README-u](./README.md#validate-the-samples).
Pokrenite svaki Pythonov skup testova ugovora u vlastitom okruženju `requirements.txt`.

- **Statička provjera (mora proći prije predaje):** kompilirati bajtkod svakog primjera.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  U Windows PowerShellu:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown poveznice:** CI provjerava sav izvorni Markdown pomoću lychee. Lokalna sidra provjerite izvanmrežno
  a javne poveznice pomoću `.github/lychee.toml`.
- **Izvanmrežni testovi ugovora:** `tests/test_repository_contracts.py` uzrokuju neuspjeh izgradnje ako azd
  `azure.yaml` upućuje na projekt, ulaznu točku ili Dockerfile koji ne postoje, čita varijablu koju ne dokumentira nijedan README ni
  `.env.example` ne dokumentira ili ako u CI matrici nedostaje paket testova. Također pretražuje izvore radi pronalaženja
  povučenih modela, naslijeđenih klijenata, krajnjih točaka GitHub Models te aktivnih identifikatora ili tajni. Njegove
  poruke navode datoteku i pravilo, nikad podudarnu vrijednost.
- **Definicije azd i dokumentirane naredbe:** Zadatak `manifests` u CI-ju instalira proširenja azd navedena
  u `.github/azd-extensions.txt`pokreće `azd ai agent doctor --local-only` za svaki `azure.yaml` koji
  pronađe i pokreće `python .github/scripts/check_azd_docs.py`, koji provjerava primjere Markdowna i
  GitHub Actions `run:` provjerava blokove koda s `azd` naredbama, podnaredbama i zastavicama koje nisu dostupne u instaliranom CLI-ju.
  Zahtjevi za povlačenje koriste prikvačene verzije azd-a i
  proširenja; tjedni raspored pokreće i najnovije izdanje (`azd ext install
  microsoft.foundry`)pa se promjena uzvodno pokaže ondje prije nego što stigne do polaznika. Stavite
  `docs-check: skip` u redak prije bloka koda kako biste izuzeli namjerni primjer povučene naredbe.
  Lokalno instalirajte ista proširenja, a zatim pokrenite skriptu iz korijena repozitorija.
- **Životni ciklus modela:** prema tjednom rasporedu i pri ručnim pokretanjima (ne pri zahtjevima za povlačenje jer čita
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` pronalazi svaki naziv modela korišten u
  izvorima i uspoređuje ga s rasporedom povlačenja na Learnu. Upozorava 180 dana prije povlačenja i ne prolazi
  60 dana prije ili nakon povlačenja modela. Modeli zabranjeni tečajem zanemaruju se.
- **Brzi test:** `.github/workflows/smoke-test-hosted-agent.yml` može pozvati postojeći hostirani,
  zadani upit ili upravljanu implementaciju harness (`workflow_dispatch` u `main`uz OIDC).
  Za provjere PR-a nisu potrebne vjerodajnice ni implementacije Azurea. Lekcija o hostingu na AKS-u
  (Lekcija 8) pokrivena je samo izvanmrežno: jedinični testovi i `azd ai agent doctor --local-only`.

CI automatski otkriva `.py` datoteke i `azure.yaml` definicije, pa su novi primjeri obuhvaćeni bez uređivanja
tijeka rada. Novi paket testova (u `tests/` mapi uz `requirements.txt`) zahtijeva jedan unos u
`python-samples` matrici; test ugovora ne prolazi dok se ne doda. Nemojte predavati kod koji ne prolazi
`py_compile`.

## Pravila za predaju

- Pišite fokusirane predaje s jasnim, imperativnim porukama.
- Uključite završni redak suautora u predaje uz pomoć agenta:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Nemojte predavati generirane predmemorije, virtualna okruženja ni `.env` datoteke (koje su sve zanemarene u Gitu).

## Gdje unijeti određene izmjene

| Izmjena | Mjesto |
|--------|----------|
| Sadržaj tečaja / tekst lekcije | `lesson-*/README.md` (samo izvor — nikad `translations/`) |
| Izvršivi kod | `lesson-*/**.py`, `setup_vector_store.py` |
| Ovisnosti | `requirements.txt` datoteke (verzije držite prikvačenima). Dependabot otvara grupirana tjedna ažuriranja; spajajte ih samo kad tijek rada za provjeru tečaja prođe |
| Dokumentacija varijabli okruženja | `.env.example`, na razini lekcije `.env.example` |
| CI / statička provjera | `.github/workflows/` |
| Vještine tečaja za AI asistente | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
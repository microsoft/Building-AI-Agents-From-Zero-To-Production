# Pakeitimų žurnalas

Čia dokumentuojami visi reikšmingi **Dirbtinio intelekto agentų kūrimas nuo nulio iki gamybinės aplinkos** pakeitimai.

Formatas pagrįstas [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Šis kursas yra nuolat atnaujinama mokymo programa, o ne versijuojamas programinės įrangos paketas, todėl įrašai grupuojami
pagal pakeitimų įtraukimo datą, o ne pagal semantinės versijos numerį.

## 2026 m. liepos 13 d.

### Pridėta
- **Saugojimo vietos parengimas viešam bendrinimui** – patobulintas `.gitignore` pridedant atskiras
  Python / notebookų / slaptųjų duomenų / operacinės sistemos skiltis (aplinkos failų variantai, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), kartu paliekant kiekvieną `*.env.example`
  versijų kontrolėje. Pridėtas šis `CHANGELOG.md`, taip pat `AGENTS.md` prisidedančiųjų/agentų vadovas ir kurso įgūdžių
  failai.

### Pakeista
- Saugykla parengta viešam bendrinimui: iš paskelbtų dokumentų pašalinti asmeniniai ir veikiančios aplinkos identifikatoriai
  (paskyrų, projektų, išteklių grupių ir tapatybių pavadinimai) , o vidinė
  modernizavimo/spragų analizės ataskaita iškelta iš saugyklos (besimokantiesiems skirta jos santrauka pateikta šiame
  pakeitimų žurnale).

## [2026 Foundry modernisation]

Visiškai atnaujinta kurso techninė dalis, terminija ir mokymo programa, suderinant juos su
**Microsoft Foundry 2026** platforma. Žr. `MIGRATION-GUIDE.md` – ten pateikta išsami kodo migravimo informacija.

### Pridėta
- **5 pamoka – Produkcinėje aplinkoje talpinami agentai** (`lesson-5-hosted-agents-production/`): Hosted Agents ir
  Capability Hosts palyginimas, nuosavos Cosmos DB / Storage / AI Search naudojimas, atminties ir gijų duomenų išsaugojimas,
  Hosted MCP patvirtinimo darbo eigos ir valdymo kontrolinis sąrašas.
- **6 pamoka – Microsoft Toolbox** (`lesson-6-toolbox/`): vieną kartą apibrėžkite įrankius ir juos valdykite
  centralizuotai; taip pat pateiktas vykdomas naudojimo pavyzdys (`toolbox_agent.py`) , kuris pasiekia įrankių rinkinį per
  vieną MCP galinį tašką.
- **7 pamoka – Keli agentai ir A2A** (`lesson-7-multi-agent-a2a/`): suteikite prieigą prie agento per atvirą
  Agent-to-Agent (A2A) protokolą (`a2a_server.py`) ir naudokite nuotolinį agentą kaip lygiavertį
  (`a2a_client.py`). Visas veikimas patikrintas gyvoje aplinkoje.
- **Užduočių rekomendavimo agentas** (`lesson-2-agent-development/task-recommendation-agent.py`):
  įgyvendina 1 pamokos 2 scenarijų, kaip įrankį naudodamas GitHub nuotolinį MCP serverį.
- **Vektorinės saugyklos parengimo scenarijus** (`setup_vector_store.py`): sukuria ir užpildo vektorinę saugyklą,
  nuo kurios priklauso darbuotojų paieškos agentas (anksčiau minėtas, bet trūko).
- **CI bazinis patikrinimas ir statinės analizės patikros etapas** (`.github/workflows/smoke-test-hosted-agent.yml`): `static` užduotis vykdo
  `py_compile` ir markdown-link-check kiekvienam PR/push įvykiui; `smoke` užduotis vykdo AI Smoke Test
  veiksmą su įdiegtu talpinamu agentu (OIDC, `workflow_dispatch`).
- **Būtinųjų sąlygų ir parengimo gairės** pridėtos prie kiekvienos pamokos ir šakninio README
  (Python 3.12+, `az login`, modelių gairės, išlaidos ir išteklių išvalymas).
- **Naujas pagrindinis dokumentas**: `MIGRATION-GUIDE.md`.

### Pakeista
- **Pavadinimo keitimas**: *Azure AI Foundry* → **Microsoft Foundry** visame kurse.
- **SDK migravimas** į dabartinę Microsoft Agent Framework sąsają – pavyzdžiuose dabar naudojama
  `agent-framework` `1.2.0` su `FoundryChatClient` ir **Responses API**, , pakeičiant
  ankstesnius `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` šablonus.
- **Fiksuotos priklausomybių versijos**: `requirements.txt` dabar fiksuoja `agent-framework`, `agent-framework-foundry`
  ir susijusių paketų versijas, užuot diegus nefiksuotas preliminarias versijas, todėl pavyzdžius galima atkurti.
- **Aplinkos kintamieji** suvienodinti tarp `deploy.py`, `agent.yaml`, `main.py` ir
  `.env.example` failų.
- README architektūros diagramos ir agentų/scenarijų katalogas perrašyti, kad atitiktų pateiktą kodą.

### Pataisyta
- Pataisyta neveikianti šakninio README nuoroda į 4 pamoką (`lesson-4-agentdeployment`).
- Parašytas anksčiau tuščias 3 pamokos README (vertinimas ir stebimumas).
- Mokymosi rekomendacijų agente pasenęs `asyncio.get_event_loop().run_until_complete` šablonas pakeistas
  nauju.

### Nebenaudojama / Pašalinta
- Visiškai atsisakyta nebenaudojamų **GPT-4o / GPT-4.1** modelių. Pokalbių ir vertinimo pavyzdžiuose dabar naudojamas
  **gpt-5.1**; programavimo pavyzdžiuose naudojamas **gpt-5-codex**.
- Nurodyta, kad **GitHub Models** bus nebeteikiama (2026 m. liepos 30 d.); kursas visus modelius naudoja
  per Microsoft Foundry ir nepriklauso nuo GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
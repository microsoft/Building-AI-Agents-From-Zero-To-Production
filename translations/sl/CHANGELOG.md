# Dnevnik sprememb

Tukaj so zabeležene vse pomembne spremembe za **Gradnja AI Agentov od začetka do produkcije**.

Format temelji na [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Ta tečaj je živi kurikulum, ne verzioniran programski paket, zato so vnosi združeni
po datumu, ko so spremembe prišle v veljavo, ne po semantični številki verzije.

## 13. julij 2026

### Dodano
- **Higienski ukrepi za repozitorij za javno deljenje** — okrepljen `.gitignore` s namenskim
  razdelkom za Python / zvezke / skrivnosti / OS (varianti env-datotek, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), ob tem pa ohranjen vsak `*.env.example`
  sledljiv. Dodan ta `CHANGELOG.md`, `AGENTS.md` vodič za prispevalce/agente in datoteke veščin
  tečaja.

### Spremenjeno
- Pripravljen repozitorij za javno deljenje: očiščeni osebni in identifikatorji živega okolja
  (ime računa, projekta, skupine virov in identitete) iz objavljene dokumentacije, ter odstranjeno interno
  poročilo o modernizaciji/analizi vrzeli iz repozitorija (povzetek za učence je v tem
  dnevniku sprememb).

## [2026 Modernizacija Foundry]

Popolna tehnična, terminološka in kurikularna osvežitev, ki usklajuje tečaj z
**Microsoft Foundry 2026** platforma. Oglejte si `MIGRATION-GUIDE.md` za podrobnosti migracije na ravni kode.

### Dodano
- **Lekcija 5 – Produkcijsko gostujoči agenti** (`lesson-5-hosted-agents-production/`): Gostujoči agenti proti
  Capability Hosts, prinesi-svoj Cosmos DB / Storage / AI Search, vztrajanje spomina in niti,
  gostujoči MCP odobritveni poteki in kontrolni seznam upravljanja.
- **Lekcija 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): definirajte orodja enkrat in jih upravljajte
  centralno, plus vzorec za zagon potrošnje (`toolbox_agent.py`), ki dostopa do orodjarne prek
  enega MCP vmesnika.
- **Lekcija 7 – Večagentni & A2A** (`lesson-7-multi-agent-a2a/`): razkrijte agenta preko odprtega
  Agent-to-Agent (A2A) protokola (`a2a_server.py`) in porabite oddaljenega agenta kot vrstnika
  (`a2a_client.py`). Validirano v živo od začetka do konca.
- **Agent za priporočanje nalog** (`lesson-2-agent-development/task-recommendation-agent.py`):
  implementira Lekcijo 1 Scenario 2 z uporabo oddaljenega GitHub MCP strežnika kot orodja.
- **Skript za nastavitev vektor-trgovine** (`setup_vector_store.py`): ustvari in napolni vektor-trgovino,
  od katere je odvisen agent za iskanje zaposlenih (prej omenjen, a manjkajoč).
- **CI smoke + statični kontrolni portal** (`.github/workflows/smoke-test-hosted-agent.yml`): `static` opravilo izvaja
  `py_compile` in markdown-link-check ob vsakem PR/potisku; `smoke` opravilo izvaja AI Smoke Test
  dejanje proti nameščenemu gostujočemu agentu (OIDC, `workflow_dispatch`).
- Dodani **pogoji in navodila za nastavitev** k vsaki lekciji in v glavnem README
  (Python 3.12+, `az login`, navodila za modele, stroški in čiščenje).
- **Novi glavni dokument**: `MIGRATION-GUIDE.md`.

### Spremenjeno
- **Preimenovanje**: *Azure AI Foundry* → **Microsoft Foundry** po celotnem tečaju.
- **Migracija SDK** na trenutno Microsoft Agent Framework površino — vzorci zdaj uporabljajo
  `agent-framework` `1.2.0` z `FoundryChatClient` in **API odzivov**, ki nadomešča
  prej uporabljene vzorce `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient`.
- **Pripete odvisnosti**: `requirements.txt` zdaj pripenja `agent-framework`, `agent-framework-foundry`
  in sorodne pakete namesto nameščanja nepovezanih predizdaj, s čimer so vzorci reproducibilni.
- **Skladnost okolijskih spremenljivk** med `deploy.py`, `agent.yaml`, `main.py` in
  `.env.example` datotekami.
- Diagrami arhitekture v README in katalog agentov/scenarijev prepisani, da ustrezajo dostavljeni kodi.

### Popravljeno
- Popravljen pokvarjen povezava v glavnem README do Lekcije 4 (`lesson-4-agentdeployment`).
- Narejena predhodno prazna Lekcija 3 README (ocenjevanja + opazljivost).
- Zamenjan zastarel vzorec `asyncio.get_event_loop().run_until_complete` v
  agentu za priporočanje učenja.

### Zastarelo / Odstranjeno
- Odstranjena vsa uporaba upokojenih modelov **GPT-4o / GPT-4.1**. Vzorci za klepet in ocenjevanje zdaj uporabljajo
  **gpt-5.1**; vzorci kodiranja uporabljajo **gpt-5-codex**.
- Dokumentirano, da se **GitHub Models** ukinja (30. julij 2026); tečaj zagotavlja vse modele
  prek Microsoft Foundry in ni odvisen od GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
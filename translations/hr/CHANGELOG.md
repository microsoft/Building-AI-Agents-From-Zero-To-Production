# Popis promjena

Sve značajne promjene u **Building AI Agents from Zero to Production** dokumentirane su ovdje.

Format se temelji na [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Ovaj tečaj je živi kurikulum, a ne verzirani softverski paket, pa su unosi grupirani
prema datumu kada su promjene implementirane, a ne prema semantičkom broju verzije.

## 13. srpnja 2026.

### Dodano
- **Održavanje spremišta za javno dijeljenje** — učvršćeno `.gitignore` s posvećenom
  sekcijom za Python / bilježnice / tajne / OS (varijante env-file, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), pri čemu je svaki `*.env.example`
  praćen. Dodani su `CHANGELOG.md`, vodič za suradnike/ agente u `AGENTS.md`, i datoteke
  s vještinama tečaja.

### Promijenjeno
- Pripremljeno spremište za javno dijeljenje: uklonjeni osobni i identifikatori aktivnog okruženja
  (imena računa, projekta, grupe resursa i identiteta) iz objavljene dokumentacije te premješten
  interni izvještaj o modernizaciji / analizi nedostataka iz spremišta (sažetak za učenike nalazi
  se u ovom popisu promjena).

## [2026 Foundry modernizacija]

Potpuni tehnički, terminološki i kurikularni osvježivač koji usklađuje tečaj s platformom
**Microsoft Foundry 2026**. Pogledajte `MIGRATION-GUIDE.md` za detalje migracije na razini koda.

### Dodano
- **Lekcija 5 – Produkcijski hosting agenata** (`lesson-5-hosted-agents-production/`): Hostirani agenti naspram
  domaćina sposobnosti, donesi-svoj Cosmos DB / Storage / AI Search, trajnost memorije i niti,
  hosting MCP tijekovi odobrenja i kontrolni popis upravljanja.
- **Lekcija 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): definirajte alate jednom i upravljajte njima
  centralno, plus pokretni primjer konzumacije (`toolbox_agent.py`) koji pristupa alatu preko
  jednog MCP krajnjeg mjesta.
- **Lekcija 7 – Multi-Agent & A2A** (`lesson-7-multi-agent-a2a/`): izložite agenta preko otvorenog
  Agent-to-Agent (A2A) protokola (`a2a_server.py`) i konzumirajte udaljenog agenta kao kolegu
  (`a2a_client.py`). Provjereno uživo end-to-end.
- **Agent za preporuku zadataka** (`lesson-2-agent-development/task-recommendation-agent.py`):
  implementira Scenario 2 iz Lekcije 1 koristeći udaljeni GitHub MCP poslužitelj kao alat.
- **Skript za postavljanje vektorskog spremišta** (`setup_vector_store.py`): kreira i puni vektorsko spremište
  na koje ovisi agent za pretraživanje zaposlenika (ranije referencirano, ali nedostajalo).
- **CI smoke + statička kontrola** (`.github/workflows/smoke-test-hosted-agent.yml`): `static` posao se izvršava
  `py_compile` i markdown-link-check na svakom PR/push; `smoke` posao pokreće AI Smoke Test
  akciju protiv hostiranog agenta (OIDC, `workflow_dispatch`).
- **Preduvjeti i upute za postavljanje** dodani u svaku lekciju i u glavni README
  (Python 3.12+, `az login`, upute modela, troškovi i čišćenje).
- **Novi glavni dokument**: `MIGRATION-GUIDE.md`.

### Promijenjeno
- **Rebranding**: *Azure AI Foundry* → **Microsoft Foundry** kroz cijeli tečaj.
- **Migracija SDK-a** na trenutnu Microsoft Agent Framework površinu — primjeri sada koriste
  `agent-framework` `1.2.0` s `FoundryChatClient` i **Responses API**, zamjenjujući
  ranije `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` obrasce.
- **Zaključane ovisnosti**: `requirements.txt` sada zaključava `agent-framework`, `agent-framework-foundry`
  i povezane pakete umjesto instalacije nezaključanih pred-izdanja, čineći primjere reproducibilnima.
- **Varijable okruženja** usklađene su između `deploy.py`, `agent.yaml`, `main.py` i
  `.env.example` datoteka.
- Dijagrami arhitekture README-a i katalog agenata/scenarija prepisani su da odgovaraju isporučenom kodu.

### Ispravljeno
- Ispravljen je neispravan link u glavnom README-u na Lekciju 4 (`lesson-4-agentdeployment`).
- Autoriran prethodno prazan README za Lekciju 3 (evaluacije + promatranje).
- Zamijenjen je zastarjeli `asyncio.get_event_loop().run_until_complete` obrazac u
  agentu za preporuke učenja.

### Zastarjelo / Uklonjeno
- Uklonjena je sva upotreba umirovljenih modela **GPT-4o / GPT-4.1**. Primjeri chat i evaluacije sada koriste
  **gpt-5.1**; primjeri kodiranja koriste **gpt-5-codex**.
- Dokumentirano je da se **GitHub Models** povlači (30. srpnja 2026.); tečaj koristi sve modele
  preko Microsoft Foundry i ne ovisi o GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
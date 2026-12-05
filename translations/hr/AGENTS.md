# AGENTS.md

Smjernice za AI agente za kodiranje (i ljudske suradnike) koji rade u ovom spremištu. Ako ste
automatizirani agent koji ovdje unosi promjene, prvo pročitajte ovu datoteku i slijedite je.

## Što je ovo spremište

**Izgradnja AI agenata od nule do proizvodnje** je Microsoftov tečaj za učenje. Poučava programere
kako dizajnirati, izgraditi, ocijeniti, implementirati i upravljati AI agentima na **Microsoft Foundry**
koristeći **Microsoft Agent Framework (MAF)**. Sadržaj je organiziran kao niz lekcija, svaka sa
`README.md` i izvršnim Python primjerima.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
```

Root docs: `README.md` (započnite ovdje), `MIGRATION-GUIDE.md` (detalji o migraciji SDK-a), `CHANGELOG.md`.

## Zlatna pravila

1. **Nikada ne spremati tajne podatke.** Praćeni su samo `*.env.example` datoteke; prave `.env` datoteke su
   ignorirane u gitu. Nemojte hardkodirati krajnje točke, ključeve, tokene ili stringove za povezivanje u primjerima ili dokumentaciji.
2. **Nemojte dirati `translations/` ili `translated_images/`.** Oni se automatski generiraju putem
   GitHub Action za prijevod. Nikada nemojte mijenjati ih ručno; radite izmjene izvora samo u lekcijama na najvišoj razini.

3. **Bez zastarjelih modela.** Koristite **`gpt-5.1`** za chat/eval i **`gpt-5-codex`** za kodiranje.
   Ne uvodite **ne** `gpt-4o`, `gpt-4.1` ili bilo koji umirovljeni model i ne koristite *GitHub Models*
   (umirovljenje 30. srpnja 2026.) — svi se modeli posluživaju putem Microsoft Foundry.
4. **Koristite trenutni SDK sloj.** Primjere ciljaju `agent-framework` (prikvačeno u `requirements.txt`)
   s `FoundryChatClient` i **Responses API**. Nemojte ponovno uvoditi starije
   obrasce `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient`.
5. **Održavajte terminologiju ažurnom**: *Microsoft Foundry* (ne "Azure AI Foundry"), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*.

## Postavljanje

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Zahtjevi: **Python 3.12+**, **Azure CLI**, i pristup **Microsoft Foundry** projektu
s implementiranim GPT-5-serije modelom. Svaki README lekcije navodi vlastite preduvjete i varijable okoline
koje su potrebne (pogledajte lekcijski `.env.example` gdje su prisutne).

## Pokretanje primjera

Većina primjera iz lekcije 2 pokreće lokalni **DevUI** na posvećenom portu (na primjer 8090–8096); A2A
poslužitelj u lekciji 7 sluša na portu 9000. Provjerite dokumentaciju/README svakog primjera za točnu naredbu
i port. Budući da primjeri pozivaju žive Foundry krajnje točke, potrebni su važeći `.env` i `az login`.

## Provjera promjena

Ne postoji paket jediničnih testova; provjera je statička + uživo:

- **Static gate (mora proći prije komita):** byte-kompilirajte svaki primjer.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Na Windows PowerShell-u:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown linkovi:** CI `static` posao pokreće `markdown-link-check`
  (konfiguracija: `.github/workflows/markdown-link-check-config.json`). Provjerite rješavaju li se svi novi vanjski linkovi
  (HTTP 200).
- **Smoke test:** `.github/workflows/smoke-test-hosted-agent.yml` pokreće AI Smoke Test akciju
  protiv implementiranog hostanog agenta (`workflow_dispatch`, OIDC). Pokretanje živog agenta zahtijeva Azure pristup.

CI (posao `static`) automatski otkriva `.py` datoteke, tako da su novi primjeri pokriveni bez uređivanja
tijeka rada. Nemojte komitirati kod koji ne prolazi `py_compile`.

## Konvencije komita

- Pišite fokusirane komite s jasnim, imperativnim porukama.
- Uključite co-author trailer na komitima uz pomoć agent-assist:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Nemojte komitirati generirane cache-ove, virtualna okruženja ili `.env` datoteke (sve su ignorirane za git).

## Gdje raditi specifične promjene

| Promjena | Lokacija |
|--------|----------|
| Tekst kolegija / lekcije | `lesson-*/README.md` (samo izvor — nikada `translations/`) |
| Pokretni kod | `lesson-*/**.py`, `setup_vector_store.py` |
| Ovisnosti | `requirements.txt` (držati verzije prikvačene) |
| Dokumentacija varijabli okoline | `.env.example`, lekcijski `.env.example` |
| CI / statički gate | `.github/workflows/` |
| Vještine kolegija za AI asistente | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
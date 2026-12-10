# AGENTS.md

Pokyny pre AI agentov na programovanie (a ľudských prispievateľov) pracujúcich v tomto repozitári. Ak ste
automatizovaný agent vykonávajúci tu zmeny, najprv si prečítajte tento súbor a riaďte sa ním.

## Čo je tento repozitár

**Building AI Agents from Zero to Production** je vzdelávací kurz spoločnosti Microsoft. Učí vývojárov
navrhovať, vytvárať, vyhodnocovať, nasadzovať a prevádzkovať AI agentov na platforme **Microsoft Foundry** pomocou
**Microsoft Agent Framework (MAF)**. Obsah je usporiadaný do série lekcií, z ktorých každá obsahuje
`README.md` a spustiteľné ukážky v Pythone.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
```

Dokumenty v koreňovom adresári: `README.md` (začnite tu), `MIGRATION-GUIDE.md` (podrobnosti o migrácii SDK), `CHANGELOG.md`.

## Zlaté pravidlá

1. **Nikdy necommitujte tajné údaje.** Verziované sú iba `*.env.example` súbory; skutočné `.env` súbory
   Git ignoruje. V ukážkach ani dokumentácii nezapisujte napevno koncové body, kľúče, tokeny ani pripájacie reťazce.
2. **Nedotýkajte sa `translations/` ani `translated_images/`.** Tieto súbory automaticky generuje
   prekladová GitHub Action. Nikdy ich neupravujte ručne; zdrojové zmeny vykonávajte iba v súboroch lekcií
   na najvyššej úrovni.
3. **Nepoužívajte zastarané modely.** Používajte **`gpt-5.1`** na chat/vyhodnocovanie a **`gpt-5-codex`** na programovanie.
   Nezavádzajte **žiadny** model `gpt-4o`, `gpt-4.1`ani žiadny vyradený model a nepoužívajte *GitHub Models*
   (končí 30. júla 2026) — všetky modely sú dostupné cez Microsoft Foundry.
4. **Používajte aktuálne rozhranie SDK.** Ukážky sú určené pre `agent-framework` (s pevne stanovenou verziou v `requirements.txt`)
   s `FoundryChatClient` a rozhraním **Responses API**. Znovu nezavádzajte staršie
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` postupy.
5. **Udržiavajte terminológiu aktuálnu**: *Microsoft Foundry* (nie „Azure AI Foundry“), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*.

## Nastavenie

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Požiadavky: **Python 3.12+**, nástroj **Azure CLI**, a prístup k projektu **Microsoft Foundry** s nasadeným modelom
radu GPT-5. README každej lekcie uvádza vlastné predpoklady a premenné prostredia,
ktoré lekcia potrebuje (pozrite si súbor `.env.example` v danej lekcii, ak existuje).

## Spúšťanie ukážok

Väčšina ukážok v lekcii 2 spúšťa lokálne **DevUI** na vyhradenom porte (napríklad 8090–8096); A2A
server v lekcii 7 počúva na porte 9000. Presný príkaz/nájdete v dokumentačnom reťazci alebo README každej ukážky
spolu s portom. Keďže ukážky volajú živé koncové body Foundry, potrebujú platné `.env` a `az login`.

## Overovanie zmien

Neexistuje sada jednotkových testov; overovanie pozostáva zo statickej kontroly a testovania naživo:

- **Statická kontrola (musí prejsť pred commitom):** skompilujte každú ukážku do bajtkódu.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  V prostredí Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Odkazy v Markdowne:** úloha CI `static` spúšťa `markdown-link-check`
  (konfigurácia: `.github/workflows/markdown-link-check-config.json`). Overte, či sú všetky nové externé odkazy
  dostupné (HTTP 200).
- **Dymový test:** `.github/workflows/smoke-test-hosted-agent.yml` spúšťa akciu AI Smoke Test
  proti nasadenému hostovanému agentovi (`workflow_dispatch`, OIDC). Spúšťanie agentov naživo vyžaduje prístup k Azure.

CI (`static` úloha) automaticky vyhľadáva `.py` súbory, takže nové ukážky sú zahrnuté bez úpravy
workflow. Necommitujte kód, ktorý neprejde `py_compile`.

## Konvencie pre commity

- Vytvárajte tematicky sústredené commity s jasnými správami v rozkazovacom spôsobe.
- Do commitov vytvorených s pomocou agenta zahrňte údaj o spoluautorovi:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
Necommitujte vygenerované vyrovnávacie pamäte, virtuálne prostredia ani `.env` súbory (všetky Git ignoruje).

## Kde vykonávať konkrétne zmeny

| Zmena | Umiestnenie |
|--------|----------|
| Výklad kurzu / text lekcií | `lesson-*/README.md` (iba zdroj — nikdy `translations/`) |
| Spustiteľný kód | `lesson-*/**.py`, `setup_vector_store.py` |
| Závislosti | `requirements.txt` (zachovajte pevne stanovené verzie) |
| Dokumentácia premenných prostredia | `.env.example`, na úrovni lekcie `.env.example` |
| CI / statická kontrola | `.github/workflows/` |
| Zručnosti AI asistentov pre kurz | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
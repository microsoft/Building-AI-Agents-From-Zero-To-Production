# AGENTS.md

Juhised AI-koodimisagentidele (ja inimkaastöötajatele) kes selles hoidlas töötavad. Kui oled
siin muudatusi tegev automatiseeritud agent, loe kõigepealt seda faili ja järgi juhiseid.

## Mis hoidla see on

**AI-agentide loomine nullist tootmiskeskkonnani** on Microsofti õppekursus. See õpetab arendajatele
AI-agentide kavandamist, loomist, hindamist, juurutamist ja käitamist **Microsoft Foundrys** abil, kasutades
**Microsoft Agent Frameworki (MAF)**. Sisu on korraldatud õppetundide jadana, millest igaühes on
`README.md` ja käivitatavad Pythoni näited.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
```

Põhidokumendid: `README.md` (alusta siit), `MIGRATION-GUIDE.md` (SDK migreerimise üksikasjad), `CHANGELOG.md`.

## Põhireeglid

1. **Ära kunagi lisa saladusi commit'i.** Ainult `*.env.example` faile jälgitakse; päris `.env` failid on
   git eirab. Ära kirjuta näidistesse ega dokumentatsiooni kõvakodeeritult lõpp-punkte, võtmeid, tokeneid ega ühendusstringe.
2. **Ära muuda `translations/` ega `translated_images/`.** Need genereeritakse automaatselt
   tõlke GitHub Actioni abil. Ära muuda neid käsitsi; muuda lähtefaile ainult õppetundide ülemise taseme
   failides.
3. **Ära kasuta aegunud mudeleid.** Kasuta **`gpt-5.1`** vestluseks/hindamiseks ja **`gpt-5-codex`** kodeerimiseks.
   Ära **mingil juhul** kasuta `gpt-4o`, `gpt-4.1`, ega muid kasutuselt kõrvaldatud mudeleid, ning ära kasuta *GitHub Modelsi*
   (kasutamine lõpeb 30. juulil 2026) — kõiki mudeleid pakutakse Microsoft Foundry kaudu.
4. **Kasuta praegust SDK-liidest.** Näited kasutavad versiooni `agent-framework` (mis on fikseeritud failis `requirements.txt`)
   koos `FoundryChatClient` ja **Responses API-ga**. Ära too tagasi vanemaid
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` mustreid.
5. **Hoia terminoloogia ajakohasena**: *Microsoft Foundry* (mitte „Azure AI Foundry”), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*.

## Seadistamine

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Nõuded: **Python 3.12+**, nii **Azure CLI**, kui ka juurdepääs **Microsoft Foundry** projektile
kuhu on juurutatud GPT-5-seeria mudel. Iga õppetunni README loetleb oma eeltingimused ja keskkonnamuutujad,
mida see vajab (vaata õppetunni `.env.example` kui see on olemas).

## Näidiste käivitamine

Enamik 2. õppetunni näiteid käivitab kohaliku **DevUI** eraldi pordil (näiteks 8090–8096); A2A
server õppetunnis 7 kuulab pordil 9000. Täpse käsu leidmiseks vaata iga näite docstring'i/ja README-d
ning porti. Kuna näited kasutavad reaalajas Foundry lõpp-punkte, vajavad need kehtivat `.env` ja `az login`.

## Muudatuste valideerimine

Ühiktestide komplekti pole; valideerimine on staatiline ja reaalajas:

- **Staatiline kontroll (peab enne commit'i läbima):** kompileeri baidikoodiks kõik näited.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShellis:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdowni lingid:** CI `static` töö käivitab `markdown-link-check`
  (konfiguratsioon: `.github/workflows/markdown-link-check-config.json`). Kontrolli, kas kõik uued välislingid
  avanevad (HTTP 200).
- **Suitsutest:** `.github/workflows/smoke-test-hosted-agent.yml` käivitab AI Smoke Testi toimingu
  juurutatud hostitud agendi vastu (`workflow_dispatch`, OIDC). Reaalajas agendikäivitused nõuavad Azure'i juurdepääsu.

CI (`static` töö) leiab automaatselt `.py` failid, nii et uued näited kaasatakse ilma
töövoogu muutmata. Ära lisa commit'i koodi, mis ei läbi `py_compile`.

## Commit'i tavad

- Tee fokuseeritud commit'e selgete, käskivas kõneviisis sõnumitega.
- Lisa agentide abil tehtud commit'idele kaasautori trailer:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Ära lisa commit'i genereeritud vahemälusid, virtuaalkeskkondi ega `.env` faile (mida git eirab).

## Kust konkreetseid muudatusi teha

| Muudatus | Asukoht |
|--------|----------|
| Kursuse sisu / õppetunni tekst | `lesson-*/README.md` (ainult lähtefailides — mitte kunagi `translations/`) |
| Käivitatav kood | `lesson-*/**.py`, `setup_vector_store.py` |
| Sõltuvused | `requirements.txt` (hoia versioonid fikseerituna) |
| Keskkonnamuutujate dokumentatsioon | `.env.example`, õppetunni tasemel `.env.example` |
| CI / staatiline kontroll | `.github/workflows/` |
| AI-assistentide kursuseoskused | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
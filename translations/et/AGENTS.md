# AGENTS.md

Juhised tehisintellekti kasutavatele koodiagentidele (ja inimkaasautoritele) kes töötavad selles hoidlas.
Kui oled automaatne agent, kes siin muudatusi teeb, loe esmalt seda faili ja järgi selle juhiseid.

## Mis hoidla see on

**Building AI Agents from Zero to Production** on Microsofti õppekursus. See õpetab arendajatele
kavandama, looma, hindama, juurutama ja käitama tehisintellekti agente **Microsoft Foundry** abil, kasutades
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
lesson-8-hosted-agents-on-aks/    Hosted agents on your own AKS cluster (preview) + AKS preflight check
lesson-9-agent-optimizer/         Improve an agent with the Agent Optimizer (preview)
lesson-10-routines/               Run agents on a schedule or an event with routines (preview)
lesson-11-voice-agents/           Voice agents: a managed voice agent and a no-microphone client
lesson-12-production-monitoring/  Tracing, KQL and continuous evaluation in production
lesson-13-agent-cicd/             Evaluation and smoke-test gates for agents in GitHub Actions
lesson-14-memory-and-skills/      Long-term memory and reusable skills (preview)
```

Juurdokumentatsioon: `README.md` (alustage siit), `MIGRATION-GUIDE.md` (SDK migreerimise üksikasjad), `CHANGELOG.md`.

## Põhireeglid

1. **Ärge kunagi lisage sissekandesse saladusi.** Ainult `*.env.example` failid on jälgitavad; tegelikud `.env` failid on
   git-iga eiratud. Ärge kirjutage lõpp-punkte, võtmeid, tokeneid ega ühendusstringe näidistesse või dokumentatsiooni sisse.
2. **Ärge muutke `translations/` ega `translated_images/`.** Need genereeritakse automaatselt
   tõlke GitHubi toiminguga. Ärge muutke neid käsitsi; tehke lähtekoodi muudatusi ainult ülataseme õppetunni
   failides.
3. **Ärge kasutage aegunud mudeleid.** Kasutage **`gpt-5.1`** vestluseks/hindamiseks ja **`gpt-5-codex`** kodeerimiseks.
   Ärge **tooge** sisse `gpt-4o`, `gpt-4.1`, ega ühtegi aegunud mudelit, ning ärge kasutage *GitHub Modelsi*
   (aegumine toimus 30. juulil 2026) — kõiki mudeleid pakutakse Microsoft Foundry kaudu. Mudelid aeguvad
   [Learnis avaldatud ajakava järgi](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   seisuga 10. detsember 2026, `gpt-5-codex` aegub 17. märtsil 2027 ja `gpt-5.1` aegub 13. juulil 2027. Iganädalane
   `check_model_lifecycle.py` käivitus annab hoiatuse 180 päeva ette ja nurjub 60 päeva ette. Kui see juhtub, juurutage
   asendus, muutke vaikeväärtusi, `.env.example` faile, `azure.yaml` ja dokumentatsiooni koos ning korrake enne ühendamist
   õppetundide reaalajas kontrolle.
4. **Kasutage praegust SDK liidest.** Näidised sihivad failis fikseeritud versioonidega Agent Frameworki komponendipakette `requirements.txt`
   koos `FoundryChatClient` ja **Responses API-ga**. Ärge tooge uuesti sisse vanemaid
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` mustreid.
5. **Hoidke terminoloogia ajakohasena**: *Microsoft Foundry* (mitte „Azure AI Foundry”), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *hostitud agent teie enda AKS-klastris (BYO AKS, eelversioon)*.

## Seadistamine

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Nõuded: **Python 3.12+**, ja **Azure CLI**, ning juurdepääs **Microsoft Foundry** projektile
koos juurutatud GPT-5-seeria mudeliga. Iga õppetunni README loetleb oma eeltingimused ja vajalikud keskkonnamuutujad
mida see vajab (vaadake õppetunni taseme `.env.example` kui see on olemas).

## Näidiste käivitamine

Enamik õppetunni 2 näidiseid käivitab kohaliku **DevUI** spetsiaalses pordis (näiteks 8090–8096); A2A
server õppetunnis 7 kuulab pordil 9000. Täpse käsu leiate iga näidise docstringist/ja README-st. Kuna näidised kutsuvad reaalajas Foundry lõpp-punkte, vajavad need kehtivat
ja `.env` keskkonda. `az login`.

## Muudatuste valideerimine

Kasutage [README valideerimiskäske.](./README.md#validate-the-samples).
Käivitage iga Pythoni lepingutestide komplekt selle enda keskkonnas. `requirements.txt`.

- **Staatiline kontroll (peab enne sissekandmist läbima):** kompileerige iga näidis baitkoodiks.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShellis:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdowni lingid:** CI kontrollib kogu lähte-Markdowni lychee abil. Kontrollige kohalikke ankruid võrguühenduseta
  ja avalikke linke käsuga `.github/lychee.toml`.
- **Võrguühenduseta lepingutestid:** `tests/test_repository_contracts.py` nurjab järgu, kui azd
  `azure.yaml` viitab puuduvale projektile, sisenemispunktile või Dockerfile'ile, loeb muutujat, mida ükski README ega
  `.env.example` dokumentatsioon ei kirjelda, või kui CI maatriksist puudub testikomplekt. Samuti otsib see lähtefailidest
  aegunud mudeleid, pärandkliente, GitHub Modelsi lõpp-punkte ning reaalajas tunnuseid või saladusi. Selle
  teated nimetavad faili ja reeglit, mitte leitud väärtust.
- **azd määratlused ja dokumenteeritud käsud:** see `manifests` CI töö installib loetletud azd laiendused
  failis `.github/azd-extensions.txt`, käivitab `azd ai agent doctor --local-only` iga leitud `azure.yaml` selle
  ning käivitab `python .github/scripts/check_azd_docs.py`, mis kontrollib Markdowni näiteid ja
  GitHub Actionsi `run:` plokkide puhul `azd` installitud CLI-st puuduvate käskude, alamkäskude ja lippude suhtes. Pull requestid kasutavad fikseeritud azd ja
  laienduste versioone; iganädalane ajakava käivitab ka uusima väljalaske,
  nii et ülesvoolu muudatus ilmub sinna enne, kui see õppijateni jõuab. Lisage (`azd ext install
  microsoft.foundry`)koodiploki eelmisele reale
  `docs-check: skip` et jätta tahtlik aegunud käsu näide kontrollist välja.
  Kohapeal installige samad laiendused ja käivitage skript hoidla juurkataloogist.
- **Mudeli elutsükkel:** iganädalase ajakava ja käsitsi käivituste korral, (mitte pull requestide korral, sest see loeb
  Microsoft Learni), `python .github/scripts/check_model_lifecycle.py` leiab lähtefailidest kõik kasutatud mudelinimed
  ja võrdleb neid Learnis avaldatud aegumisgraafikuga. See annab hoiatuse 180 päeva enne aegumist ja nurjub
  60 päeva enne aegumist või siis, kui mudel on juba aegunud. Kursusel keelatud mudeleid eiratakse.
- **Suitsutest:** `.github/workflows/smoke-test-hosted-agent.yml` saab käivitada olemasoleva hostitud
  vaikeprompti või hallatava testkeskkonna juurutuse (`workflow_dispatch` aadressil `main`, OIDC abil).
  Pull requesti kontrollid ei vaja Azure'i mandaate ega juurutusi. AKS-i hostimise õppetund
  (8. õppetund) on kaetud ainult võrguühenduseta: ühiktestid ja `azd ai agent doctor --local-only`.

CI leiab automaatselt `.py` failid ja `azure.yaml` määratlused, nii et uued näidised on kaetud ilma
töövoogu muutmata. Uus testikomplekt (vajab `tests/` kausta kõrvale `requirements.txt`) ühte kirjet
`python-samples` maatriksis; lepingutest nurjub, kuni see on lisatud. Ärge lisage koodi, mis ei läbi
`py_compile`.

## Sissekande tavad

- Tehke sihitud sissekandeid selgete, käskivas kõneviisis sõnumitega.
- Lisage agendi abiga tehtud sissekannetele kaasautori lõputekst:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Ärge lisage genereeritud vahemälu, virtuaalkeskkondi ega `.env` faile (mis kõik on git-iga eiratud).

## Kus teha konkreetseid muudatusi

| Muudatus | Asukoht |
|--------|----------|
| Kursuse sisu / õppetunni tekst | `lesson-*/README.md` (ainult lähtefailis — mitte kunagi `translations/`) |
| Käivitatav kood | `lesson-*/**.py`, `setup_vector_store.py` |
| Sõltuvused | `requirements.txt` failid (hoidke versioonid fikseerituna). Dependabot avab iganädalased koondatud uuendused; ühendage need ainult siis, kui kursuse valideerimistöövoog läbib kontrollid |
| Keskkonnamuutujate dokumentatsioon | `.env.example`õppetunni taseme `.env.example` |
| CI / staatiline kontroll | `.github/workflows/` |
| Kursuse oskused tehisintellekti assistentidele | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
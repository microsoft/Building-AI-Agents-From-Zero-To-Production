# AGENTS.md

Juhised tehisintellekti kodeerimisagentidele (ja inimkaastöötajatele) kes töötavad selles hoidlas. Kui oled
siin muudatusi tegev automatiseeritud agent, loe kõigepealt see fail läbi ja järgi seda.

## Mis see hoidla on

**Tehisintellekti agentide loomine nullist tootmiskeskkonnani** on Microsofti õppekursus. See õpetab arendajatele
kavandama, looma, hindama, juurutama ja käitama tehisintellekti agente **Microsoft Foundry** kasutades
**Microsoft Agent Frameworki (MAF)**. Sisu on korraldatud õppetundide jadana, millest igaühes on
`README.md` ja käivitatavad Pythoni näidised.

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

Juurdokumendid: `README.md` (alusta siit), `MIGRATION-GUIDE.md` (SDK migratsiooni üksikasjad), `CHANGELOG.md`.

## Põhireeglid

1. **Ära kunagi lisa saladusi commit'idesse..** Jälgitakse ainult `*.env.example` faile; päris `.env` failid on
   git-ignored. Ära kirjuta näidistesse ega dokumentidesse lõpp-punkte, võtmeid, tokeneid ega ühendusstringe otse sisse.
2. **Ära puutu faile `translations/` ega `translated_images/`.** Need luuakse automaatselt
   tõlkimise GitHub Actioni abil. Ära neid kunagi käsitsi muuda; tee lähtekoodi muudatusi ainult õppetundide ülataseme
   failides.
3. **Ära kasuta aegunud mudeleid.** Kasuta **`gpt-5.1`** vestluse jaoks/hindamiseks ja **`gpt-5-codex`** kodeerimiseks.
   Ära **too** sisse `gpt-4o`, `gpt-4.1`, ega muid kasutuselt kõrvaldatud mudeleid, ning ära kasuta *GitHub Modelsi*
   (kasutuselt kõrvaldatud 30. juulil 2026) — kõiki mudeleid pakutakse Microsoft Foundry kaudu. Mudelid kõrvaldatakse kasutusest
   [Learni avaldatud ajakava järgi](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   10. detsembri 2026 seisuga `gpt-5-codex` kõrvaldatakse kasutusest 17. märtsil 2027 ja `gpt-5.1` 13. juulil 2027. Iganädalane
   `check_model_lifecycle.py` käivitus annab hoiatuse 180 päeva ette ja ebaõnnestub 60 päeva ette. Kui see juhtub, juuruta
   asendus, muuda vaikeväärtusi, `.env.example` faile `azure.yaml` ja dokumente koos ning korda enne ühendamist
   õppetundide aktiivseid kontrolle.
4. **Kasuta ajakohast SDK liidest.** Näidised kasutavad Agent Frameworki komponente, mille versioonid on fikseeritud failis `requirements.txt`
   koos `FoundryChatClient` ja **Responses API-ga**. Ära too tagasi vanemaid
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` mustreid.
5. **Kasuta ajakohast terminoloogiat**: *Microsoft Foundry* (mitte „Azure AI Foundry”), *Microsoft Agent
   Framework*, *majutatud agendid*, *võimekuse hostid*, *Microsoft Toolbox*, *MCP / majutatud MCP*, *A2A*,
   *majutatud agent sinu enda AKS-klastris (BYO AKS, eelvaade)*.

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
koos juurutatud GPT-5-seeria mudeliga. Iga õppetunni README loetleb oma eeltingimused ja keskkonnamuutujad,
mida see vajab (vaata õppetunni taseme `.env.example` kui see on olemas).

## Näidiste käitamine

Enamik 2. õppetunni näidiseid käivitab kohaliku **DevUI** spetsiaalsel pordil (näiteks 8090–8096); A2A
server 7. õppetunnis kuulab pordil 9000. Täpse käsu kontrollimiseks vaata iga näidise docstring'i/ja README-d ning vaata porti. Kuna näidised pöörduvad aktiivsete Foundry lõpp-punktide poole, vajavad nad kehtivat
ning porti. Kuna näidised pöörduvad aktiivsete Foundry lõpp-punktide poole, vajavad nad kehtivat `.env` ja `az login`.

## Muudatuste valideerimine

Kasuta [README valideerimiskäske](./README.md#validate-the-samples).
Käivita iga Pythoni lepingutestide komplekt selle enda keskkonnas `requirements.txt`.

- **Staatiline kontroll (peab enne commit'i läbima):** kompileeri iga näidis baidikoodiks.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShellis:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdowni lingid:** CI kontrollib kogu lähte-Markdowni lychee abil. Kontrolli kohalikke ankruid võrguühenduseta
  ja avalikke linke käsuga `.github/lychee.toml`.
- **Võrguühenduseta lepingutestid:** `tests/test_repository_contracts.py` katkestavad järgu, kui azd
  `azure.yaml` viitab puuduvale projektile, sisenemispunktile või Dockerfile'ile, loeb muutujat, mida ükski README või
  `.env.example` ei dokumenteeri, või kui testikomplekt puudub CI maatriksist. Samuti otsitakse lähtekoodist
  aegunud mudeleid, pärandkliente, GitHub Modelsi lõpp-punkte ning aktiivseid identifikaatoreid või saladusi. Selle
  teated nimetavad faili ja reeglit, mitte leitud väärtust.
- **azd-määratlused ja dokumenteeritud käsud:** CI-töö `manifests` paigaldab loetletud azd-laiendused
  failis `.github/azd-extensions.txt`, käivitab `azd ai agent doctor --local-only` iga `azure.yaml` leitud laiendi puhul käsu
  ning käivitab `python .github/scripts/check_azd_docs.py`, mis kontrollib Markdowni näiteid ja
  GitHub Actionsi `run:` plokke, otsides `azd` käske, alamkäske ja lippe, mida paigaldatud
  CLI ei toeta. Pull request'ides kasutatakse fikseeritud azd- ja
  laienduste versioone; iganädalane ajastus käivitab ka uusima väljalaske (`azd ext install
  microsoft.foundry`), nii et ülesvoolu muudatus ilmub sinna enne, kui see õppijateni jõuab. Lisa
  `docs-check: skip` koodiplokile eelnevale reale, et jätta tahtlik aegunud käsu näide kontrollist välja.
  Kohapeal paigalda samad laiendused ja käivita skript hoidla juurkaustast.
- **Mudeli elutsükkel:** iganädalase ajakava ja käsitsi käivitamise korral (mitte pull request'ide puhul, sest see loeb
  Microsoft Learnist), `python .github/scripts/check_model_lifecycle.py` leiab lähtekoodist kõik kasutatud mudelinimed
  ja võrdleb neid Learni kasutuselt kõrvaldamise ajakavaga. See annab hoiatuse 180 päeva enne kasutuselt kõrvaldamist ja ebaõnnestub
  60 päeva enne kasutuselt kõrvaldamist või pärast seda, kui mudel on kasutuselt kõrvaldatud. Kursusel keelatud mudeleid eiratakse.
- **Suitsutest:** `.github/workflows/smoke-test-hosted-agent.yml` võib käivitada olemasoleva majutatud,
  vaikeviiba või hallatava testkeskkonna juurutuse (`workflow_dispatch` asukohas `main`, OIDC).
  Pull request'ide kontrollideks pole vaja Azure'i mandaate ega juurutusi. AKS-i majutamise õppetund
  (8. õppetund) on kaetud ainult võrguühenduseta: ühiktestid ja `azd ai agent doctor --local-only`.

CI tuvastab automaatselt `.py` failid ja `azure.yaml` määratlused, seega kaetakse uued näidised töövoogu muutmata. Uus testikomplekt
vajab (näidise `tests/` kausta kõrvale `requirements.txt`) ühte kirjet
`python-samples` maatriksis; lepingutest ebaõnnestub, kuni kirje lisatakse. Ära commit'i koodi, mis ei läbi
`py_compile`.

## Commit'i kokkulepped

- Tee sihitud commit'e selgete, käskivas kõneviisis sõnumitega.
- Lisa agendi abiga tehtud commit'idele kaasautori trailer:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Ära commit'i genereeritud vahemälusid, virtuaalkeskkondi ega `.env` faile (kõik git-ignored).

## Kus teha konkreetseid muudatusi

| Muudatus | Asukoht |
|--------|----------|
| Kursuse sisu / õppetunni tekst | `lesson-*/README.md` (ainult lähtekoodis — mitte kunagi `translations/`) |
| Käivitatav kood | `lesson-*/**.py`, `setup_vector_store.py` |
| Sõltuvused | `requirements.txt` failid (hoia versioonid fikseerituna). Dependabot avab iganädalasi koondatud uuendusi; ühenda need ainult siis, kui kursuse valideerimise töövoog läbib |
| Keskkonnamuutujate dokumentatsioon | `.env.example`, õppetunni tasemel `.env.example` |
| CI / staatiline kontroll | `.github/workflows/` |
| Tehisintellekti assistentide kursuseoskused | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
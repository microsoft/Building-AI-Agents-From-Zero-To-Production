# AGENTS.md

Gairės AI programavimo agentams (ir žmogaus prisidėjėjams), dirbantiems šiame saugykloje. Jei esate
automatizuotas agentas, kuris čia daro pakeitimus, pirmiausia perskaitykite šį failą ir jo laikykitės.

## Kas yra ši saugykla

**AI agentų kūrimas nuo nulio iki gamybos** yra Microsoft mokymo kursas. Jis moko kūrėjus
projektuoti, kurti, vertinti, diegti ir valdyti AI agentus **Microsoft Foundry** naudojant
**Microsoft Agent Framework (MAF)**. Turinys pateiktas kaip pamokų seka, kiekviena turi
`README.md` ir paleidžiamus Python pavyzdžius.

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

Šakninių dokumentų rinkinys: `README.md` (pradžiai), `MIGRATION-GUIDE.md` (SDK migracijos detalės), `CHANGELOG.md`.

## Aukso taisyklės

1. **Niekada neįkelkite paslapčių į Git.** Tik `*.env.example` failai sekami; tikrieji `.env` failai yra
   ignoruojami Git. Pavyzdžiuose ar dokumentacijoje nerašykite tiesiogiai galinių taškų, raktų, prieigos žetonų ar prisijungimo eilučių.
2. **Nelieskite `translations/` arba `translated_images/`.** Juos automatiškai sugeneruoja
   vertimo GitHub Action. Niekada neredaguokite jų rankiniu būdu; keiskite tik aukščiausio lygio pamokų
   failus.
3. **Nenaudokite pasenusių modelių.** Naudokite **`gpt-5.1`** pokalbių/vertinimui ir **`gpt-5-codex`** kodavimui.
   Jokiu **būdu ne** įtraukite `gpt-4o`, `gpt-4.1`, taip pat nenaudokite jokių nebenaudojamų modelių ir nenaudokite *GitHub Models*
   (kurios veikla nutraukta 2026 m. liepos 30 d.) — visi modeliai teikiami per Microsoft Foundry. Modelių teikimas nutraukiamas pagal
   [Learn paskelbtą tvarkaraštį](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   2026 m. gruodžio 10 d. duomenimis, `gpt-5-codex` nebebus teikiamas nuo 2027 m. kovo 17 d., o `gpt-5.1` — nuo 2027 m. liepos 13 d. Kas savaitę vykdomas
   `check_model_lifecycle.py` vykdymas įspėja prieš 180 dienų ir nepavyksta, kai lieka 60 dienų. Kai taip nutinka, įdiekite
   pakaitinį modelį, pakeiskite numatytąsias reikšmes, `.env.example` failus `azure.yaml` ir dokumentaciją kartu, o prieš sujungdami pakeitimus pakartokite
   gyvąsias pamokų patikras.
4. **Naudokite dabartinę SDK sąsają.** Pavyzdžiuose naudojami Agent Framework komponentų paketai, kurių versijos nurodytos faile `requirements.txt`
   su `FoundryChatClient` ir **Responses API**. Negrąžinkite senesnių
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` šablonų.
5. **Vartokite aktualią terminiją**: *Microsoft Foundry* (ne „Azure AI Foundry“), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *jūsų AKS klasteryje talpinamas agentas (BYO AKS, peržiūros versija)*.

## Diegimas

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # pavyzdžiai prisijungia su jūsų kūrėjo tapatybe
cp .env.example .env         # tada įrašykite savo Foundry projekto galinį tašką + modelį
```

Reikalavimai: **Python 3.12+**, **Azure CLI** ir prieiga prie **Microsoft Foundry** projekto
su įdiegtu GPT-5 serijos modeliu. Kiekvienos pamokos README nurodo savo reikalavimus ir
reikalingus aplinkos kintamuosius (žr. pamokos lygmens `.env.example`, jei yra).

## Pavyzdžių paleidimas

Dauguma antros pamokos pavyzdžių paleidžia vietinį **DevUI** prievade (pvz., 8090–8096); A2A
serveris septintoje pamokoje klausosi prievade 9000. Patikrinkite kiekvieno pavyzdžio dokumentaciją/README dėl tikslios
komandos ir prievado. Kadangi pavyzdžiai kreipiasi į gyvus Foundry galutinius taškus, jiems reikalinga galiojanti `.env` ir `az login`.

## Pakeitimų tikrinimas

Naudokite [README faile pateiktas validavimo komandas](./README.md#validate-the-samples).
Paleiskite kiekvieną Python kontraktų rinkinį jam skirtoje aplinkoje `requirements.txt`.

- **Statinis patikrinimas (turi būti sėkmingas prieš commit):** baitų kompiliavimu patikrinkite kiekvieną pavyzdį.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShell aplinkoje:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown nuorodos:** CI tikrina visus šaltinio Markdown failus naudodama lychee. Vietines inkarines nuorodas tikrinkite neprisijungę
  o viešąsias nuorodas – naudodami `.github/lychee.toml`.
- **Neprisijungus vykdomi kontraktų testai:** `tests/test_repository_contracts.py` sustabdo kūrimo procesą, kai azd
  `azure.yaml` nurodo į neegzistuojantį projektą, įvesties tašką ar Dockerfile, nuskaito kintamąjį, kurio README arba
  `.env.example` dokumentuose nėra, arba kai testų rinkinio nėra CI matricoje. Taip pat ji ieško šaltinio failuose
  pasenusių modelių, senųjų klientų, GitHub Models galinių punktų ir veikiančių identifikatorių ar slaptų duomenų. Jos
  pranešimuose nurodomas failas ir taisyklė, bet niekada – aptikta reikšmė.
- **azd apibrėžtys ir dokumentuotos komandos:** CI užduotis `manifests` įdiegia azd plėtinius, išvardytus
  faile `.github/azd-extensions.txt`ir vykdo `azd ai agent doctor --local-only` su kiekvienu `azure.yaml` kurį
  randa, ir vykdo `python .github/scripts/check_azd_docs.py`, kuri tikrina Markdown pavyzdžiuose ir
  GitHub Actions `run:` blokuose esančias `azd` komandas, subkomandas ir vėliavas, kurių nėra įdiegtoje
  CLI. Pull request'uose naudojamos fiksuotos azd ir
  plėtinių versijos; pagal savaitinį tvarkaraštį taip pat naudojamas naujausias leidimas (`azd ext install
  microsoft.foundry`), todėl ankstesnės versijos pakeitimas pastebimas dar prieš jam pasiekiant besimokančiuosius. Įrašykite
  `docs-check: skip` eilutėje prieš kodo bloką, kad būtų galima netikrinti tyčinio pasenusios komandos pavyzdžio.
  Vietoje įdiekite tuos pačius plėtinius, tada paleiskite scenarijų iš saugyklos šakninio katalogo.
- **Modelio gyvavimo ciklas:** pagal savaitinį tvarkaraštį ir paleidus rankiniu būdu (nevykdomas pull request'uose, nes nuskaito
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` suranda kiekvieną modelio pavadinimą, naudojamą
  šaltinio failuose, ir palygina jį su Learn modelių pašalinimo tvarkaraščiu. Įspėja likus 180 dienų iki pašalinimo, o patikra nepraeina likus
  60 dienų iki pašalinimo arba kai modelis jau pašalintas. Kurso draudžiami modeliai ignoruojami.
- **Dūmų testas:** `.github/workflows/smoke-test-hosted-agent.yml` gali iškviesti esamą talpinamą,
  numatytąjį promptą arba valdomą harness diegimą (`workflow_dispatch` naudojant `main`, OIDC).
  PR patikroms nereikia Azure kredencialų ar diegimų. AKS talpinimo pamoka
  (8 pamoka) tikrinama tik neprisijungus: vienetų testais ir `azd ai agent doctor --local-only`.

CI automatiškai aptinka `.py` failus ir `azure.yaml` apibrėžtis, todėl nauji pavyzdžiai įtraukiami nekeičiant
darbo eigos. Naujas testų rinkinys (vienas `tests/` aplankas šalia `requirements.txt`) turi turėti vieną įrašą
`python-samples` matricoje; sutarties testas nepraeina, kol jis neįtrauktas. Neįtraukite į versijų valdymą kodo, kuris nepraeina
`py_compile`.

## Commit'o konvencijos

- Rašykite aiškius, tikslinius_commitus, turinčius imperatyvius pranešimus.
- Pridėkite ko-autoriaus antraštę prie commitų, padarytų su agentų pagalba:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Nekomituokite sugeneruotų kešų, virtualių aplinkų ar `.env` failų (visi yra git ignoruojami).

## Kur daryti konkrečius pakeitimus

| Pakeitimas | Vieta |
|--------|----------|
| Kurso tekstas / pamokos tekstas | `lesson-*/README.md` (tik šaltinyje – niekada `translations/`) |
| Paleidžiamas kodas | `lesson-*/**.py`, `setup_vector_store.py` |
| Priklausomybės | `requirements.txt` failai (versijas palikti fiksuotas). Dependabot kas savaitę atidaro sugrupuotus naujinimus; sujunkite juos tik tada, kai kurso validavimo darbo eiga sėkmingai įvykdoma |
| Aplinkos kintamųjų dokumentacija | `.env.example`, pamokos lygmens `.env.example` |
| CI / statinis patikros etapas | `.github/workflows/` |
| Kurso įgūdžiai DI asistentams | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
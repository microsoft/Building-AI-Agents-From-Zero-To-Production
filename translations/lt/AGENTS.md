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

1. **Niekada neįtraukite paslapčių į Git.** Tik `*.env.example` failai įtraukiami į versijų kontrolę; tikrieji `.env` failai ignoruojami Git.
   Niekada nerašykite galinių taškų, raktų, prieigos žetonų ar prisijungimo eilučių pavyzdžiuose ar dokumentuose.
2. **Nelieskite `translations/` arba `translated_images/`.** Juos automatiškai sugeneruoja
   vertimo „GitHub Action“. Niekada jų neredaguokite rankiniu būdu; šaltinio pakeitimus atlikite tik aukščiausio lygio pamokų
   failuose.
3. **Nenaudokite pasenusių modelių.** Naudokite **`gpt-5.1`** pokalbių/vertinimui, o **`gpt-5-codex`** kodavimui.
   Prašome **ne** įtraukti `gpt-4o`, `gpt-4.1`, taip pat nenaudokite jokių nebenaudojamų modelių ir nesinaudokite *GitHub Models*
   (kurių veikimas nutrauktas 2026 m. liepos 30 d.) — visi modeliai teikiami per Microsoft Foundry. Modelių naudojimas nutraukiamas pagal
   [„Learn“ paskelbtą tvarkaraštį](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   2026 m. gruodžio 10 d. duomenimis, `gpt-5-codex` nustos veikti 2027 m. kovo 17 d., o `gpt-5.1` — 2027 m. liepos 13 d. Savaitinis
   `check_model_lifecycle.py` paleidimas įspėja prieš 180 dienų ir nepavyksta likus 60 dienų. Kai taip nutinka, įdiekite
   pakaitinį modelį, pakeiskite numatytąsias reikšmes, `.env.example` failus, `azure.yaml` taip pat dokumentus, ir prieš sujungdami pakeitimus pakartokite
   pamokų veikiančios versijos patikras.
4. **Naudokite dabartinę SDK sąsają.** Pavyzdžiuose naudojami Agent Framework komponentų paketai, kurių versijos faile nurodytos `requirements.txt`
   kartu su `FoundryChatClient` ir **Responses API**. Negrąžinkite senesnių
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` šablonų.
5. **Vartokite aktualią terminiją**: *Microsoft Foundry* (ne „Azure AI Foundry“), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *jūsų pačių AKS klasteryje priglobtas agentas (BYO AKS, peržiūros versija)*.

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

Naudokite [README pateiktas tikrinimo komandas](./README.md#validate-the-samples).
Paleiskite kiekvieną Python kontraktų testų rinkinį jam skirtoje aplinkoje `requirements.txt`.

- **Statinis patikrinimas (turi būti sėkmingai atliktas prieš patvirtinant pakeitimus):** sukompiliuoti baitiniu kodu kiekvieną pavyzdį.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShell aplinkoje:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown nuorodos:** CI tikrina visą šaltinio Markdown naudodama lychee. Vietines nuorodas tikrinkite neprisijungę
  ir viešąsias nuorodas naudodami `.github/lychee.toml`.
- **Neprisijungus vykdomi sutarties testai:** `tests/test_repository_contracts.py` sukelia komponavimo nesėkmę, kai azd
  `azure.yaml` nurodo neegzistuojantį projektą, įvesties tašką arba Dockerfile, nuskaito kintamąjį, kurio neaprašo nei README, nei
  `.env.example` dokumentacija
  pasenusius modelius, pasenusius klientus, GitHub Models galinius taškus ir tikrus identifikatorius ar slaptus duomenis. Pranešimuose
  nurodomas failas ir taisyklė, bet niekada neatskleidžiama atitikusi reikšmė.
- **azd apibrėžtys ir dokumentuotos komandos:** Ši `manifests` CI užduotis įdiegia azd plėtinius, nurodytus
  faile `.github/azd-extensions.txt`paleidžia `azd ai agent doctor --local-only` kiekvienam `azure.yaml` jo
  randa, ir paleidžia `python .github/scripts/check_azd_docs.py`kuris tikrina Markdown pavyzdžius ir
  GitHub Actions `run:` blokus, ieškodamas `azd` komandų, papildomų komandų ir vėliavėlių, kurių nėra įdiegtoje
  CLI. Pull requestuose naudojamos užfiksuotos azd ir
  plėtinių versijos; pagal savaitinį tvarkaraštį taip pat naudojamas naujausias leidimas (`azd ext install
  microsoft.foundry`)todėl pakeitimas iš ankstesnės versijos aptinkamas dar prieš pasiekiant besimokančiuosius. Prieš kodo bloką esančioje eilutėje įrašykite
  `docs-check: skip` kad būtų leista pateikti sąmoningai naudojamą pasenusios komandos pavyzdį.
  Vietoje įdiekite tuos pačius plėtinius, tada paleiskite scenarijų iš saugyklos šakninio katalogo.
- **Modelio gyvavimo ciklas:** pagal savaitinį tvarkaraštį ir paleidžiant rankiniu būdu (nevykdomas pull requestuose, nes nuskaito
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` suranda visus šaltiniuose naudojamus modelių pavadinimus
  ir palygina juos su Learn numatytu pašalinimo tvarkaraščiu. Apie pašalinimą įspėjama prieš 180 dienų, o patikra nepavyksta likus
  60 dienų arba modeliui jau pašalinus. Kursui draudžiami modeliai ignoruojami.
- **Dūmų testas:** `.github/workflows/smoke-test-hosted-agent.yml` gali iškviesti esamą priglobtą
  numatytosios užklausos arba valdomos testavimo aplinkos diegimą (`workflow_dispatch` naudodamas `main`OIDC).
  PR patikroms nereikia Azure kredencialų ar diegimų. AKS prieglobos pamoka
  (8-oji pamoka) apimama tik neprisijungus: vienetų testais ir `azd ai agent doctor --local-only`.

CI automatiškai aptinka `.py` failus ir `azure.yaml` apibrėžimus, todėl nauji pavyzdžiai įtraukiami nekeičiant
darbo eigos. Naujam testų rinkiniui (vienas `tests/` aplankas šalia `requirements.txt`) reikia vieno įrašo
`python-samples` matricoje; kontrakto testas nepraeina, kol įrašas neįtrauktas. Neįtraukite kodo, kuris neišlaiko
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
| Kurso pasakojimas / pamokos tekstas | `lesson-*/README.md` (tik šaltinyje — niekada `translations/`) |
| Vykdomas kodas | `lesson-*/**.py`, `setup_vector_store.py` |
| Priklausomybės | `requirements.txt` failai (versijas palikite fiksuotas). Dependabot atidaro grupuotus savaitinius atnaujinimus; sujunkite juos tik tada, kai kurso tikrinimo darbo eiga sėkmingai baigiasi |
| Aplinkos kintamųjų dokumentacija | `.env.example`, pamokos lygmens `.env.example` |
| CI / statinis patikros barjeras | `.github/workflows/` |
| Kurso įgūdžiai AI asistentams | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
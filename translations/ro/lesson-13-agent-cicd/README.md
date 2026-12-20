# Lecția 13: Livrarea agenților cu CI/CD

În lecțiile 4 și 5 ai implementat manual agentul Developer Onboarding folosind `azd deploy`. Este în regulă pentru prima versiune. Nu funcționează însă la a zecea: nimeni nu-și amintește ce versiune este live, nimeni nu rerulează verificările, iar o modificare greșită a promptului ajunge la utilizatori înainte să o citească cineva.

În această lecție vei crea un pipeline pentru același agent. Fiecare pull request este evaluat. Fiecare îmbinare este construită, testată, implementată în staging, testată cu smoke test și promovată în producție numai după aprobarea unei persoane. Vei primi două workflow-uri GitHub Actions gata de copiat, un fișier de smoke test pe care îl poți rula din nou pe laptop, o evaluare simplă și un ghid de procedură pentru rollback.

> **Stare:** verificat la 10 decembrie 2026. Extensia `azd ai eval` comanda (extensiei `azure.ai.evaluations` 1.0.0-beta.2) iar acțiunea `microsoft/ai-agent-evals` GitHub sunt **în versiune beta**, iar unele părți din ghidul Learn despre CI/CD pentru agenții găzduiți sunt marcate ca **(versiune preliminară)**. Comenzile și rezultatele se pot schimba. Paginile Learn sunt enumerate în [Surse](#sources).

> **Ce a fost validat:** testele offline din `tests/test_agent_cicd.py` și `actionlint` verifică ambele șabloane de workflow. Comenzile rulate de workflow-uri au fost executate manual din nou împotriva unui proiect Microsoft Foundry temporar, cu azd 1.40.2 și `azure.ai.agents` 1.3.1. **Nu a fost rulat niciun workflow găzduit de GitHub, iar `azd pipeline config` nu a fost rulat.** Lista completă se află în [Ce a fost validat](#what-is-validated).

## Obiective de învățare

După această lecție vei putea:

- Să explici prin ce diferă livrarea unui agent de livrarea unei aplicații obișnuite.
- Să configurezi autentificarea fără parolă între GitHub și Azure (OIDC), și să știi exact ce `azd pipeline config` creează.
- Să condiționezi acceptarea pull request-urilor de rata de promovare a evaluării cu `azd ai eval`.
- Să implementezi în staging, să efectuezi un smoke test și să promovezi în producție după aprobare, fără a direcționa traficul către o versiune netestată.
- Să faci rollback direcționând endpoint-ul către o versiune despre care se știe că funcționează.
- Să menții pipeline-ul ieftin, sigur pentru pull request-urile din fork-uri și protejat împotriva atacurilor asupra lanțului de aprovizionare.

## Cerințe preliminare

| Ai nevoie de | De ce |
| --- | --- |
| Agentul găzduit din lecția 4, implementat cel puțin o dată | Pipeline-ul implementează `lesson-4-agentdeployment/hosted-agent`. |
| [Lecția 3](../lesson-3-agent-evals/README.md) (evaluări) | Poarta reutilizează ideea evaluatorilor cu punctaj acordat de un evaluator. |
| Un depozit GitHub pe care îl poți administra, cu medii configurate | Mediile găzduiesc aprobările și variabilele specifice fiecărei etape. În planul GitHub Free, mediile sunt disponibile numai pentru depozitele publice. |
| Azure Developer CLI (`azd`) 1.40.2 sau o versiune ulterioară | Șabloanele fixează versiunea 1.40.2. |
| Extensia `azure.ai.agents` extensie (1.3.1) | Instaleaz-o cu `azd extension install azure.ai.agents --version 1.3.1`. |
| Extensia `azure.ai.evaluations` extensie (**versiune beta**, 1.0.0-beta.2) | Instaleaz-o cu `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. Pachetul extensiei `microsoft.foundry` nu o include, așa că instaleaz-o explicit. |
| Python 3.13 | Testele agentului din lecția 4 rulează pe versiunea 3.13 în CI. |
| GitHub CLI (`gh`) | Setează variabilele și verifică fixarea versiunilor acțiunilor. |
| `jq` și `yq` (opțional) | Execută din nou pașii workflow-ului pe calculatorul tău. Șabloanele folosesc copiile deja disponibile pe runner-ele găzduite de GitHub. |
| Permisiunea de a crea o înregistrare de aplicație Microsoft Entra și de a atribui roluri în proiectul Foundry | OIDC are nevoie de o identitate pentru pipeline. Cere ajutorul unui administrator dacă nu poți face acest lucru. |

Șabloanele citesc numele implementării modelului din variabila `MODEL_DEPLOYMENT` , iar cursul folosește `gpt-5.1` pentru chat și pentru evaluatorul evaluării. Modelele ajung la sfârșitul ciclului de viață conform unui program publicat, așa că verifică [programul de retragere a modelelor](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) înainte de a alege o implementare pentru un pipeline care va rula luni de zile.

## Prin ce diferă livrarea unui agent de livrarea unei aplicații

Pipeline-ul unui agent are aceleași etape ca oricare altul: construire, testare, implementare, lansare. Diferența constă în ceea ce poate garanta fiecare etapă.

| Aspect | Pipeline pentru o aplicație obișnuită | Pipeline pentru un agent |
| --- | --- | --- |
| Ce înseamnă că un test a trecut | Aceeași intrare, același rezultat. Verifici egalitatea. | Același prompt primește de fiecare dată o formulare diferită. **Cazurile de smoke test** verifică subșiruri aproximative, fără diferențiere între majuscule și minuscule, pentru a dovedi că agentul funcționează și respectă domeniul. O **evaluare** măsoară calitatea: un model evaluator notează răspunsurile pe un set de date, iar poarta se bazează pe rata de promovare, nu pe „toate sunt verzi”. |
| Ce se schimbă fără o modificare în commit | Aproape nimic: dependențele sunt blocate la versiuni. | Versiunile implementării modelului (ajung la sfârșitul ciclului de viață, cotele se modifică), la fel și endpoint-urile instrumentelor și conținutul depozitelor vectoriale. Același commit se poate comporta diferit săptămâna viitoare, așa că rulează și verificări conform unui program ([Lecția 12](../lesson-12-production-monitoring/README.md)). |
| Implementare versus lansare | Implementarea este lansarea. | `azd deploy` creează o versiune nouă și imuabilă a agentului **versiune**. Endpoint-ul agentului deservește cea mai recentă versiune, dacă nu fixezi una anume. Lansarea este o modificare de rutare, așa că fixează mai întâi versiunea pentru producție. |
| Rollback | Reimplementează versiunea veche. | Direcționează endpoint-ul către o versiune mai veche. Versiunile rămân disponibile până când le ștergi, iar numerele de versiune nu se reutilizează niciodată. |
| Identități | O singură identitate de implementare. | Identitatea pipeline-ului face implementarea. Identitatea proprie a fiecărui agent apelează modelele și instrumentele în timpul execuției. Acordă fiecăreia doar rolurile de care are nevoie. |
| Medii | Adesea, o singură aplicație cu mai multe sloturi. | Learn recomandă câte un proiect Foundry pentru fiecare mediu. |
| Costul unei rulări de test | Minute CPU. | Și tokenuri de model. O evaluare cu cinci rânduri a folosit aproximativ 10–12 mii de tokenuri pentru evaluator și a durat cam un minut la rerularea din această lecție. |

## Ce conține această lecție

| Cale | Descriere |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push către `main`: construiește și testează, implementează în staging, efectuează smoke test, apoi promovează în producție după aprobare. |
| `workflows/evaluate-agent.yml` | Poarta pentru pull request: verificări offline pentru toți, evaluare live pentru pull request-urile din același depozit. |
| `smoke-cases.json` | Cinci cazuri de smoke test care pot fi rulate din nou, în formatul folosit de workflow-ul de smoke test al cursului. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Definiția evaluării și setul de date cu cinci rânduri. |
| `evals/evidence.jq` | Construiește artefactul de dovezi pe baza unei liste de elemente permise, astfel încât răspunsurile agentului să nu părăsească rularea. |
| `rollback.md` | Ghidul de procedură pentru rollback. |

Workflow-urile se află în acest dosar, nu în `.github/workflows/`, așa că nu rulează niciodată în depozitul cursului. Copiază-le în propriul depozit pentru a le folosi ([pasul 5](#step-5-copy-and-adapt-the-templates)).

## Prezentarea generală a pipeline-ului

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Poartă | Unde | Pipeline-ul se oprește când |
| --- | --- | --- |
| Teste unitare | `build-test`, `offline-checks` | Orice test al agentului eșuează sau agentul nu are teste. |
| `azd ai agent doctor --local-only` | `build-test` | Definiția proiectului sau fișierele de împachetare sunt defecte. Nu este necesară autentificarea în Azure. |
| Cazuri de smoke test | `deploy-staging`, `promote-production` | O versiune implementată nu răspunde sau își depășește rolul. |
| Rata de promovare a evaluării | `live-eval` | Mai puțin de 80% dintre rânduri trec. |
| Aprobarea mediului | `evaluation`, `production` | Un evaluator obligatoriu nu a aprobat. |
| Verificarea versiunii deservite | `promote-production` | Endpoint-ul nu deservește versiunea pe care tocmai ai promovat-o. |

## Pasul 1: Rulează verificările pe calculatorul tău

Rulează ce rulează jobul `build-test` , astfel încât un pipeline roșu să nu te ia niciodată prin surprindere.

**PowerShell**

```powershell
cd lesson-4-agentdeployment\hosted-agent
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

**bash**

```bash
cd lesson-4-agentdeployment/hosted-agent
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

Apoi rulează verificarea offline a proiectului. Nu necesită autentificare: valorile substituente țin locul proiectului Foundry.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

Comanda se termină cu 0 dacă a trecut cel puțin o verificare și niciuna nu a eșuat, cu 1 dacă a eșuat vreo verificare și cu 2 dacă toate verificările au fost omise. `azd env new` setează noul mediu ca mediu implicit, așa că, după ce termini, șterge dosarul `.azure/offline` și rulează `azd env select <your-environment>` pentru a reveni la al tău.

## Pasul 2: Rulează din nou cazurile de smoke test

`smoke-cases.json` are același format ca fișierul folosit de workflow-ul de smoke test al cursului. Fiecare caz trimite un prompt către endpoint-ul Responses al agentului și verifică răspunsul:

| Verificare | Semnificație |
| --- | --- |
| `status` | Codul de stare HTTP trebuie să corespundă. |
| `contains_any` | Trebuie să apară cel puțin unul dintre cuvinte. |
| `contains_all` | Trebuie să apară fiecare cuvânt. |
| `contains_none` | Nu trebuie să apară niciunul dintre cuvinte. |

Potrivirea nu ține cont de majuscule și minuscule, așa că permite agentului să reformuleze răspunsul. `save_response_id_as` și `use_previous_response_id` leagă două schimburi, ceea ce permite `threading-turn-2` să verifice dacă agentul își amintește ce ai spus.

Păstrează cazurile de smoke test puține și ieftine. Ele dovedesc că agentul funcționează și respectă domeniul. Evaluarea judecă nivelul de calitate.

Pipeline-ul rulează aceste cazuri cu acțiunea `JFolberth/ai-smoketest` . Poți rula același script runner, fixat la același commit, de pe laptopul tău. Mai întâi implementează agentul și citește versiunea pe care a creat-o:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

Rezultatul `show` include ID-uri, așa că citește doar câmpurile de care ai nevoie: `name`, `version` și `status`.

**PowerShell**

```powershell
curl.exe -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
$env:FOUNDRY_TOKEN = az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv
python smoke-tests.py --project-endpoint $env:FOUNDRY_PROJECT_ENDPOINT --agent-name dev-onboarding --agent-version 1 --tests-file ..\..\lesson-13-agent-cicd\smoke-cases.json --timeout 180
Remove-Item Env:FOUNDRY_TOKEN
```

**bash**

```bash
curl -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
export FOUNDRY_TOKEN="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv)"
python smoke-tests.py --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --agent-name dev-onboarding --agent-version 1 --tests-file ../../lesson-13-agent-cicd/smoke-cases.json --timeout 180
unset FOUNDRY_TOKEN
```

Înlocuiește `--agent-version 1` cu versiunea `show` raportată. Omite indicatorul pentru a testa versiunea deservită de endpoint. Setează `FOUNDRY_PROJECT_ENDPOINT` la `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Șterge `smoke-tests.py` când ai terminat. Este o copie descărcată, nu face parte din lecție.

## Pasul 3: Permite-i GitHub să se autentifice în Azure fără un secret

OpenID Connect (OIDC) permite unui workflow să schimbe un token GitHub cu durată scurtă de viață pe un token Azure. Nu stochezi nicio parolă. Azure are încredere într-o **acreditare federată** care specifică faptul că tokenurile din acest depozit, cu acest subiect, pot acționa ca această aplicație. Acțiunea `azure/login` realizează schimbul. `azd config set auth.useAzCliAuth true` apoi face ca azd să reutilizeze sesiunea Azure CLI.

Ai două modalități de a crea identitatea:

| | `azd pipeline config` | Manuală (portal sau `az`) |
| --- | --- | --- |
| Efort | O singură comandă interactivă. | Mai mulți pași. |
| Roluri | Acordă implicit rolurile Contributor și User Access Administrator. `--principal-role` modifică rolurile. | Acorzi rolurile recomandate de Learn: **Foundry User** și **Contributor** în proiectul Foundry. |
| Acreditări federate | Doar subiecte pentru ramuri și pull request-uri. | Câte una pentru fiecare subiect pe care îl folosești, inclusiv pentru medii. |
| Variabile | Scrie variabilele depozitului. | Le scrii tu. |
| Potrivit pentru | Învățare într-un abonament sandbox. | Abonamente partajate și de producție. |

### Ce `azd pipeline config` face

`azd pipeline config` este interactivă. Nu poate rula cu `--no-prompt`, chiar și atunci când azd activează automat modul fără solicitări în CI. Deoarece modifică tenantul, această lecție **nu a** rulat-o. Descrierea de mai jos provine din ajutorul comenzii și din codul sursă azd 1.40.2.

```bash
azd pipeline config
```

Comanda:

1. Creează sau reutilizează (`--principal-id`, `--principal-name`), o înregistrare de aplicație Microsoft Entra și un principal de serviciu.
2. Îi atribuie roluri. În mod implicit, atribuie Contributor și User Access Administrator la nivelul abonamentului, mult mai mult decât are nevoie un pipeline de implementare.
3. Adaugă acreditări federate cu emitentul `https://token.actions.githubusercontent.com` și audiența `api://AzureADTokenExchange`. Subiectele sunt `repo:<owner>/<repo>:pull_request`, ramura ta curentă și `main`.
4. Setează variabilele depozitului **variabile**, nu secrete: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` și `AZURE_CLIENT_ID`. Aceste ID-uri nu sunt acreditări. Secretele provin numai din `pipeline.secrets` din `azure.yaml`.
5. Adaugă un fișier inițial `.github/workflows/azure-dev.yml` dacă depozitul tău nu are unul. Nu este fixat la o versiune și are un element la nivel superior `id-token: write`, așa că folosește în schimb șabloanele din această lecție.

Acesta **nu** creează acreditări federate pentru mediile GitHub. Dacă ai folosit o versiune mai veche de azd, iar parametrii Bicep sau Terraform conțin ghilimele, bare oblice inverse sau caractere de linie nouă, rulează din nou după actualizarea la azd 1.40.2, deoarece această versiune a schimbat modul în care sunt stocate acele valori (consultă notele de lansare din [Surse](#sources)).

Nu folosi `--auth-type client-credentials` pentru acest flux de lucru. Creează un secret cu durată lungă, exact ceea ce OIDC evită.

### Adaugă acreditările mediilor

O activitate care declară `environment:` primește subiectul OIDC `repo:<owner>/<repo>:environment:<name>`. Fiecare dintre cele trei medii din șabloane are nevoie de propria acreditare federată:

| Activitate | Mediu | Subiect |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Salvează acest fișier ca `credential-production.json`, apoi repetă pentru celelalte două, cu propriul nume și propriul subiect. Acest pas nu a fost executat pentru lecție:

```json
{
  "name": "github-production",
  "issuer": "https://token.actions.githubusercontent.com",
  "subject": "repo:<owner>/<repo>:environment:production",
  "description": "GitHub Actions, production environment",
  "audiences": ["api://AzureADTokenExchange"]
}
```

```bash
az ad app federated-credential create --id <client-id> --parameters credential-production.json
```

Apoi acordă identității rolurile pe care Learn le enumeră pentru implementarea codului, **Utilizator Foundry** și **Colaborator**, în proiectul Foundry țintă. Atribuie rolul la nivelul proiectului, nu al abonamentului. Implementările containerelor necesită roluri suplimentare pentru Azure Container Registry. Folosește un proiect Foundry separat și, în mod ideal, o identitate separată pentru producție.

## Pasul 4: Creează mediile și variabilele

Creează mediile în **Setări** > **Medii**:

| Mediu | Folosit de | Protecție |
| --- | --- | --- |
| `evaluation` | Evaluarea activă a cererii de integrare | Aprobatori obligatorii. O cerere de integrare din același depozit poate modifica fișierul fluxului de lucru, așa că această aprobare împiedică accesul codului neverificat la Azure. |
| `staging` | Implementare în staging | Ramuri de implementare: `main` numai. |
| `production` | Promovare în producție | Aprobatori obligatorii (până la șase), **Împiedică autoaprobarea**, ramuri de implementare: `main` numai. |

O activitate `environment:` stabilește variabilele și secretele din mediul pe care îl citește, iar secretele mediului sunt disponibile unei activități numai după aprobarea acesteia. De aceea, șabloanele citesc valorile Foundry din fiecare mediu. Singura excepție este `AGENT_EVAL_ENABLED`: activitatea `live-eval` activității `if:` este evaluată înainte de a se cunoaște mediul, așa că acea comutare trebuie să fie o variabilă de **depozit** .

Adaugă aceste variabile în **fiecare** mediu, cu valorile proprii acelui mediu. Folosește `gh variable set` sau pagina de setări:

| Nume | Valoare |
| --- | --- |
| `AZURE_CLIENT_ID` | identificatorul de aplicație al înregistrării aplicației (clientului) . |
| `AZURE_TENANT_ID` | ID-ul entității găzduite Entra. |
| `AZURE_SUBSCRIPTION_ID` | Abonamentul care conține proiectul Foundry. |
| `AZURE_LOCATION` | Regiunea proiectului, de exemplu `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | ID-ul resursei Azure a proiectului, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | Numele implementării modelului din proiect, de exemplu `gpt-5.1`. |
| `VECTOR_STORE_ID` | Magazinul de vectori în care caută agentul din Lecția 4. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Apoi activează evaluarea activă. Este dezactivată până când setezi această variabilă a depozitului:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Secrete sau variabile?

| Valoare | Stocheaz-o ca | Motiv |
| --- | --- | --- |
| ID-uri de client, de entitate găzduită și de abonament | Variabilă (sau ca secret de mediu, dacă organizația ta preferă) | Identifică identitatea. Nu sunt acreditări: subiectul acreditării federate stabilește cine se poate conecta. Șabloanele citesc `secrets.X || vars.X`, deci oricare variantă funcționează. |
| Punctul final Foundry, ID-ul proiectului, numele modelului | Variabilă | Configurație. |
| Parole, chei, secrete de client | Nicăieri. | OIDC le elimină. Dacă adaugi unul, stochează-l ca secret de mediu și nu-l afișa niciodată. |

## Pasul 5: Copiază și adaptează șabloanele

**PowerShell**

```powershell
New-Item -ItemType Directory -Force .github\workflows | Out-Null
Copy-Item lesson-13-agent-cicd\workflows\*.yml .github\workflows\
```

**bash**

```bash
mkdir -p .github/workflows
cp lesson-13-agent-cicd/workflows/*.yml .github/workflows/
```

Modifică următoarele înainte de a trimite modificările:

| Unde | Ce |
| --- | --- |
| `env:` în partea de sus a fiecărui fișier | `AGENT_DIR`, `SERVICE` (numele serviciului din `azure.yaml`), `SMOKE_CASES`, precum și versiunile fixate. |
| `paths:` filtrează | Filtrele nu pot citi `env`, așa că modifică și căile literale. |
| `PASS_RATE`, `MAX_ROWS` | Pragul porții și limita de dimensiune a setului de date din `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` și propriul set de date. |

Fiecare acțiune din șabloane este fixată la un SHA complet de commit, iar versiunea este menționată într-un comentariu de la final. Verifică tu fiecare fixare. Comanda afișează commitul către care indică eticheta:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Pentru `actions/checkout` la `v7.0.1` afișează `3d3c42e5aac5ba805825da76410c181273ba90b1`, valoarea din șabloane.

## Cum funcționează fluxul de lucru pentru implementare

`deploy-hosted-agent.yml` rulează la trimiterea modificărilor în `main` care modifică agentul, cazurile de testare rapidă sau fluxul de lucru, precum și la cerere. Câmpurile de nivel superior `permissions` sunt goale. Fiecare activitate solicită doar permisiunile necesare, iar numai cele două activități de implementare primesc `id-token: write`.

### Compilare și testare

`build-test` nu are acces la Azure. Instalează dependențele agentului, rulează testele unitare (și eșuează dacă nu există niciunul, deoarece un flux de lucru fără teste nu verifică nimic), validează `smoke-cases.json` cu `jq`, apoi rulează `azd ai agent doctor --local-only` cu valori substituente.

### Implementare în staging

`deploy-staging` rulează în mediul `staging` , pe rând (`cancel-in-progress: false`, astfel încât o rulare mai nouă să aștepte, în loc să întrerupă o implementare la jumătate). Se autentifică prin OIDC, apoi:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` rulează pe un executor nou, așa că fluxul de lucru setează fiecare valoare de care are nevoie `azure.yaml` agentului: entitatea găzduită, punctul final și ID-ul proiectului, implementarea modelului și magazinul de vectori. Fluxul de lucru scrie ieșirea `show` într-un fișier din `$RUNNER_TEMP` și afișează doar versiunea și starea. Starea trebuie să fie `active`. Apoi, cazurile de testare rapidă rulează exact pe acea versiune.

Înainte de implementare, fluxul de lucru se asigură că `azure.yaml` este listat în `.agentignore`agentului. azd împachetează `azure.yaml` împreună cu codul, dacă nu îl excluzi, iar activitatea de producție modifică `azure.yaml` în spațiul de lucru al executorului. Fără această excludere, o modificare de rutare ar schimba pachetul și ar crea o versiune nouă.

### Promovare în producție

`promote-production` așteaptă aprobarea unui examinator. Un examinator poate aproba la câteva ore după trimiterea modificărilor, așa că activitatea începe cu o verificare: dacă `main` are un commit mai nou decât cel compilat de această rulare, se oprește. Aprobă în schimb rularea mai nouă. Apoi:

1. **Găsește versiunea servită acum în producție.** Un executor nou nu are nicio stare azd pentru agent, așa că activitatea interoghează API-ul REST Foundry pentru a afla ce versiune servește punctul final. Un răspuns 404 înseamnă că aceasta este prima lansare.
2. **Fixează producția la acea versiune.** Punctul final urmează cea mai nouă versiune dacă nu este specificată o versiune, iar `azd deploy` aplică selectorul în `azure.yaml`. Așadar, activitatea scrie în `azure.yaml`o regulă de 100% pentru versiunea curentă, apoi rulează `azd ai agent endpoint update "$SERVICE" --force --no-prompt` și verifică rezultatul cu `azd ai agent endpoint show "$SERVICE" -o json`. Nu se creează nicio versiune nouă.
3. **Implementează versiunea candidată.** `azd deploy --no-prompt` creează versiunea nouă. Producția continuă să servească versiunea fixată.
4. **Testează rapid versiunea candidată** printr-o sesiune fixată la o versiune. O sesiune fixată rămâne pe versiunea candidată cât timp rulează procesul de calcul. După expirarea perioadei de inactivitate (15 minute în mod implicit) aceasta reia execuția pe versiunea punctului final.
5. **Promovează.** Scrie o regulă de 100% pentru versiunea candidată și rulează `endpoint update` din nou.
6. **Verifică.** O solicitare nouă, fără sesiune, trebuie să primească răspuns de la versiunea promovată. Răspunsul indică versiunea în `agent_reference.version`.
7. **Testează din nou, așa cum o văd clienții**, fără o versiune specificată.
8. **Anulează modificarea în caz de eșec.** Dacă vreun pas de după promovare eșuează, activitatea fixează din nou versiunea anterioară. Nu șterge niciodată versiunea candidată. Consultă [rollback.md](rollback.md).

Trei detalii sunt importante, iar reluarea pentru această lecție le-a confirmat pe toate:

- Selectorul este literal. azd nu extinde `${VAR}` în `agentEndpoint`, așa că activitatea modifică fișierul în spațiul de lucru al executorului. Modificarea nu este niciodată trimisă în depozit.
- Selectorul acceptă o singură regulă la 100%. O împărțire în două reguli a fost respinsă cu HTTP 400, așa că șabloanele direcționează tot traficul către o singură versiune.
- Prima lansare nu poate fi protejată printr-o poartă. Nu există nimic de fixat, iar selectorul implicit servește cea mai nouă versiune. Aprobarea și testul rapid din staging o protejează totuși.

## Pasul 6: Protejează cererile de integrare cu o evaluare

`evaluate-agent.yml` are două activități.

**`offline-checks`** rulează pentru fiecare cerere de integrare, inclusiv pentru cele din forkuri. Rulează testele agentului, validează cazurile de testare rapidă, verifică dacă definiția evaluării are o țintă de agent și cel puțin un evaluator și eșuează dacă setul de date este gol, conține un rând fără `query`sau are mai mult de `MAX_ROWS` rânduri. Nu consumă tokenuri.

**`live-eval`** rulează numai atunci când sunt îndeplinite toate condițiile următoare: variabila depozitului `AGENT_EVAL_ENABLED` este `true`, cererea de integrare provine din același depozit, nu este o cerere de tip draft, iar autorul nu este Dependabot. Cererile de integrare din forkuri și cele create de Dependabot nu primesc secrete sau un token OIDC, așa că nu ajung niciodată la această activitate. Activitatea:

1. Implementează codul cererii de integrare ca un **agent temporar** numit `<agent>-pr<number>-<run id>`, atribuind serviciului un nume nou în copia `azure.yaml`din executor. Fiecare cerere de integrare își testează propriul cod și nu atinge niciodată agentul real.
2. Testează rapid agentul temporar. Cinci solicitări cu cost redus verifică dacă implementarea funcționează înainte ca evaluarea să consume tokenuri pentru evaluatori.
3. Înregistrează evaluarea cu un nume unic pentru rulare, o pornește și așteaptă:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Construiește un artefact de **dovezi** cu `evals/evidence.jq`, scrie un tabel rezumativ în activitate și eșuează verificarea dacă poarta nu a fost trecută.
5. Întotdeauna, chiar și în caz de eșec sau anulare, șterge evaluarea și agentul temporar:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Cum funcționează rata de promovare

`--fail-on "pass-rate=0.8"` împarte numărul de rânduri promovate la numărul total de rânduri. Rândurile eșuate, cu erori sau omise sunt toate luate în calcul, așa că un singur rând defect afectează rata de promovare la fel de mult ca un răspuns greșit.

Definiția din `evals/azure.eval.yaml` folosește evaluatorul `builtin.relevance` încorporat, care acordă fiecărui răspuns un scor de la 1 la 5. Un rând este promovat atunci când scorul său atinge pragul evaluatorului, care este 3 dacă nu setezi `initializationParameters.threshold`. Reluarea a confirmat că pragul per evaluator este respectat. Modelul evaluatorului provine din `MODEL_DEPLOYMENT`, așa că rularea nu are nevoie de nicio altă implementare.

Două detalii au consumat timp la reluare:

- **Asociază răspunsul la `{{sample.output_text}}`.** Asocierea implicită trimite `sample.output_items`, ceea ce produce erori pentru rândurile în care agentul a apelat instrumentul MCP găzduit. Rândurile cu erori afectează rata de promovare.
- **Folosește numele evaluării, nu ID-ul, pentru prima rulare.** `azd ai eval run start` necesită `--eval <name>` și `--path`. Comanda `create` a unui executor nou creează întotdeauna un grup de evaluare nou, motiv pentru care fiecare rulare primește propriul nume și îl șterge.

### Coduri de ieșire

Learn spune că această comandă returnează codul 1 în cazul unei încălcări a calității și al unei erori operaționale. La reluare, azd 1.40.2 cu `azure.ai.evaluations` 1.0.0-beta.2 a returnat codul **2** pentru o încălcare a calității și codul **1** pentru o eroare operațională. Fluxul de lucru tratează orice cod de ieșire diferit de zero ca pe un eșec, așa că nu depinde de diferență. Scripturile tale ar trebui să facă la fel.

### Ce conține dovada

Exportul brut conține răspunsurile complete ale agentului, un link către raport și un nume de utilizator, așa că fluxul de lucru nu îl încarcă niciodată. `evals/evidence.jq` copiază doar o listă de elemente permise: setările porții de control, starea rulării și numărul de elemente, utilizarea tokenurilor și, pentru fiecare rând, interogarea, versiunea agentului, evaluatorul, scorul, pragul, eticheta și motivul evaluatorului, limitat la 300 de caractere. Motivul poate cita câteva cuvinte din răspuns, așa că tratează artefactul ca fiind sensibil. Este păstrat timp de 14 zile. Fișierele brute sunt șterse în pasul de curățare.

### Rulează singur poarta de control

Înainte să ai încredere în CI, rulează poarta de control pentru agentul implementat. `evals/azure.eval.yaml` ținte `dev-onboarding`.

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2 --no-prompt
cd lesson-13-agent-cicd/evals
azd ai eval create dev-onboarding-pr-gate --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run start --eval dev-onboarding-pr-gate --path azure.eval.yaml --name local-check --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run show <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
azd ai eval run output export <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --format json --output-file export.json --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
jq --arg threshold 0.8 --arg gate_exit 0 --arg agent dev-onboarding -f evidence.jq export.json
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
```

Preia `<run-id>` din ieșirea `run start` Transmite codul de ieșire al porții de control către `--arg gate_exit`. `export.json` conține răspunsuri complete și un link către raport, așa că este ignorat de git. Șterge-l când ai terminat. În PowerShell, înlocuiește `"$FOUNDRY_PROJECT_ENDPOINT"` cu `$env:FOUNDRY_PROJECT_ENDPOINT` și folosește `cd lesson-13-agent-cicd\evals`.

### Alternative (Beta)

Learn descrie și `microsoft/ai-agent-evals` GitHub Action (`v3-beta`)care primește ID-urile agenților drept `name:version`. Este **Beta**, este o etichetă mobilă, iar această lecție nu a rulat-o. Dacă o adopți, fixeaz-o la un commit verificat, la fel ca orice altă acțiune de aici.

### O notă despre API-ul Evals

SDK-ul Python OpenAI afișează o notificare conform căreia API-ul Evals al platformei OpenAI este depreciat, cu data de închidere 30 noiembrie 2026. Rulările evaluărilor din această lecție au reușit totuși pe 10 decembrie 2026, iar paginile Learn pentru `azd ai eval` și GitHub Action, verificate în acea zi, nu menționează deprecierea. Lecția folosește `azd ai eval`, calea documentată de Learn pentru fluxurile de lucru de integrare continuă. Recitește paginile Learn din [Surse](#sources) înainte să te bazezi pe aceasta și urmărește eventualele modificări.

## Protejarea ramurilor

Protejează `main` din **Settings** > **Branches** (sau un set de reguli):

- Solicită o cerere de tragere înainte de îmbinare și aprobarea Code Owners. Adaugă o `CODEOWNERS` intrare pentru `.github/workflows/` astfel încât modificările fluxului de lucru să fie revizuite de persoanele care dețin conducta.
- Solicită verificările de stare **Verificările offline** și **Evaluează agentul cererii de tragere**.
- Solicită ca ramurile să fie actualizate înainte de îmbinare.
- Blochează forțările de push și ștergerile.

O lucrare obligatorie care este **omisă** raportează `Success` și nu blochează îmbinarea. Astfel trec porțile de control active cererile de tragere din fork-uri, cererile de tragere de tip draft și cele cu `AGENT_EVAL_ENABLED` nesetat. Pentru contribuțiile din fork-uri, revizuiește modificarea, apoi împinge ramura în depozitul tău, astfel încât cererea de tragere să provină din același depozit și să ruleze poarta de control. Tratează un `AGENT_EVAL_ENABLED` lipsă ca pe o poartă de control dezactivată, nu ca pe una trecută.

## Controlul costurilor

| Măsură | Cum o folosesc șabloanele |
| --- | --- |
| Filtre de cale | Ambele fluxuri de lucru rulează numai când se modifică agentul, evaluarea, cazurile de testare simplă sau fișierul fluxului de lucru. |
| Concurență | Evaluarea anulează o rulare mai veche pentru aceeași cerere de tragere. Lucrările de implementare sunt puse la coadă, astfel încât o implementare să nu fie întreruptă la jumătate. |
| Reguli de omitere | Cererile de tragere de tip draft, cele din fork-uri și cele ale Dependabot nu pornesc niciodată lucrarea activă. |
| Un comutator | Lucrarea activă rămâne dezactivată până când `AGENT_EVAL_ENABLED` este `true`. |
| O limită de rânduri | `MAX_ROWS` (25) eșuează lucrarea offline înainte să fie consumate tokenuri. |
| Seturi mici de date | O evaluare cu cinci rânduri a folosit aproximativ 10–12 mii de tokenuri de evaluator și a durat între 50 și 75 de secunde. |

Apelurile către evaluator se scad din cota de tokenuri pe minut a implementării, așa că două cereri de tragere evaluate simultan pot primi HTTP 429 pe o implementare mică. Dacă se întâmplă asta, folosește o implementare separată pentru CI. Dacă un runner se oprește înaintea pasului de curățare, agentul și evaluarea temporare rămân. Șterge din când în când elementele rămase: agenții se numesc `<agent>-pr<number>-<run id>`, iar evaluările `pr<number>-<run id>-<attempt>`. Ștergerea unei evaluări nu șterge setul de date pe care l-a citit: după rerularea comenzilor din această lecție, seturile de date denumite `eval-data-<timestamp>` care se potriveau cu `evals/dataset.jsonl` erau încă în proiect, așa că șterge-le și pe acestea (consultă [Curățare](#clean-up)). Nu rerula porțile de control ale cererilor de tragere după un program. Evaluarea continuă a producției este [Lecția 12](../lesson-12-production-monitoring/README.md).

## Revenire la versiunea anterioară

`rollback.md` este procedura de operare. Pe scurt: o revenire la o versiune anterioară este o modificare de rutare, nu o redeployare. Fixează endpointul la ultima versiune funcțională cu `azd ai agent endpoint update`, apoi verifică ce versiune răspunde. Nu șterge în grabă versiunea defectă. Learn precizează clar că ștergerea nu este o revenire la o versiune anterioară.

## Întărește conducta

| Practică | De ce |
| --- | --- |
| Fixează fiecare acțiune la un SHA complet de commit, cu versiunea într-un comentariu la final | Etichetele se schimbă. O etichetă compromisă rulează în conducta ta cu permisiunile tale. |
| Lasă Dependabot să actualizeze fixările | Vezi fragmentul de mai jos. Actualizează împreună SHA-ul și comentariul. |
| Activează politica depozitului care impune SHA-uri complete de commit pentru acțiuni | Astfel, platforma respinge o acțiune nefixată, în loc să se bazeze pe revizuire. |
| `permissions: {}` în partea de sus, apoi pentru fiecare lucrare | O lucrare nu primește nimic ce nu a solicitat. `id-token: write` apare numai în lucrările care se autentifică în Azure. |
| `persist-credentials: false` la checkout | Tokenul lucrării nu rămâne în depozitul extras. |
| Nu folosi niciodată `pull_request_target` cu codul din cererea de tragere | Rulează cu secrete. Aceste șabloane folosesc `pull_request`. |
| Nu introduce niciodată text de `${{ github.event.* }}` în interiorul `run:` | Titlurile și numele ramurilor care nu sunt de încredere devin cod shell. Transmite-le prin `env:`. |
| Nu afișa `azd env get-values` sau ieșirea brută `azd ai agent show` a | Acestea includ ID-uri și endpointuri. Afișează cele două câmpuri de care ai nevoie. |
| Păstrează ID-urile în afara blocurilor `env:` de pași pe care nu le poți ascunde | GitHub afișează valorile unui pas `env:` în partea de sus a jurnalului, așa că șabloanele transmit ID-urile rulărilor prin fișiere din `$RUNNER_TEMP`. |
| Revizuiește modificările aduse la `.github/workflows/` prin Code Owners | O cerere de tragere din același depozit poate modifica fluxul de lucru care primește acces la Azure. Aprobarea pentru `evaluation` mediu este al doilea control. |

Dependabot citește doar fluxurile de lucru din `.github/workflows/`, așa că mai întâi copiază șabloanele. Salvează acest lucru ca `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## Depanare

| Simptom | Cauză | Remediere |
| --- | --- | --- |
| `azure/login` eșuează cu `AADSTS70021`, nu există nicio înregistrare de identitate federată potrivită | Subiectul OIDC al lucrării nu are nicio acreditare federată. Lucrările cu `environment:` folosesc un subiect de mediu, iar `azd pipeline config` nu le creează. | Adaugă o acreditare pentru `repo:<owner>/<repo>:environment:<name>` ([pasul 3](#add-the-environment-credentials)). |
| `azure/login` nu poate obține un token ID | Lucrarea nu are `id-token: write`. | Adaugă permisiunea doar acelei lucrări. |
| `azd deploy` sau `azd ai agent delete` eșuează cu o eroare de autorizare (de obicei HTTP 403) | Identitatea nu are rolul Foundry User sau Contributor în proiect. | Atribuie ambele roluri la nivelul proiectului. |
| `azd ai agent show` eșuează într-un mediu azd nou | `show` citește valori pe care `azd deploy` le scrie în mediul azd, iar un runner nou nu are încă niciuna. | Rulează `show` după `azd deploy` în aceeași lucrare. `azd ai agent endpoint show` funcționează într-un mediu nou. |
| `azd ai agent doctor` (fără `--local-only`) eșuează pe **Agenții găzduiți sunt activi** | Agentul nu a fost încă implementat în proiectul respectiv. | Rulează `azd deploy`. Conducta folosește doar `--local-only` înainte de implementare. |
| „Oprește-te dacă a ajuns un commit mai nou” | Ai aprobat sau rerulat o rulare mai veche. | Aprobă cea mai nouă rulare. Revenirea la o versiune anterioară înseamnă refixare, nu rerulare ([rollback.md](rollback.md)). |
| Un caz de testare simplă eșuează la `contains_any` | Fie există o regresie reală, fie formularea s-a modificat. | Citește răspunsul din jurnalul lucrării, rulează același caz de pe laptop ([pasul 2](#step-2-replay-the-smoke-cases)), apoi corectează instrucțiunile sau lărgește formulările acceptate. |
| Evaluarea are `errored` rânduri | Maparea implicită a răspunsului dă erori pentru rândurile cu apeluri de instrumente. | Mapează `response` la `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` eșuează | Prima rulare necesită numele evaluării și `--path`. | Transmite numele, așa cum face fluxul de lucru. |
| Pasul porții de control se încheie cu codul 2 | O încălcare a calității (consultă [Coduri de ieșire](#exit-codes)). | Citește tabelul cu rezumatul lucrării, apoi corectează agentul sau pragul. |
| `azd ai eval` avertizează că starea extensiei nu a putut fi citită | `delete` a fost rulat în afara unui proiect azd. Avertismentul nu este o problemă. | Ignoră-l. Verifică dacă evaluarea a fost eliminată. |
| Evaluarea primește HTTP 429 | Cota implementării evaluatorului este epuizată. | Așteaptă și rerulează, mărește cota sau folosește o implementare separată pentru CI. |
| Eroare „Nu există teste/test_*.py” | Agentul nu are teste unitare. | Adaugă teste. O conductă fără teste nu verifică nimic. |
| Au rămas agenți cu numele `<agent>-pr<number>-<run id>` | Pasul de curățare nu a rulat. | Șterge-i din portalul Foundry. |

## Curățare

Dacă ai creat o conductă reală pentru exercițiu, elimină ce ai creat:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

Prima comandă șterge agentul pe care îl `dev-onboarding` descrie serviciul din `azure.yaml` , împreună cu toate versiunile sale. Ruleaz-o din dosarul agentului: azd caută numele serviciului în `azure.yaml`, așa că un nume de agent diferit de numele serviciului este respins. Adaugă `--version <number>` pentru a șterge o singură versiune. `azd ai eval delete` elimină evaluarea și rulările acesteia, nu setul de date pe care l-a citit. Seturile de date denumite `eval-data-<timestamp>` ale căror rânduri corespund cu `evals/dataset.jsonl` rămân în proiect, așa că listează-le și șterge-le și pe acestea. Comenzile pentru seturi de date provin din extensia Beta separată `azure.ai.dataset` , iar [Lecția 9](../lesson-9-agent-optimizer/README.md#clean-up) arată cum se instalează, care sunt comenzile și de ce trebuie să verifici rândurile unui set de date înainte să-l ștergi după prefix. Apoi șterge mediile din **Settings** > **Environments** și variabila `AGENT_EVAL_ENABLED` , apoi elimină fluxurile de lucru copiate. Ștergerea înregistrării aplicației elimină acreditările federate ale acesteia.

## Ce este validat

Verificat pe 10 decembrie 2026 cu azd 1.40.2, `azure.ai.agents` 1.3.1 și `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Rulare activă** într-un proiect Microsoft Foundry temporar, executând manual, cu identitatea unui dezvoltator, comenzile pe care le rulează fluxurile de lucru:

- Adoptarea elementului Lesson 4 `azure.yaml` într-un dosar temporar cu `azd ai agent init --template`, apoi `azd deploy --no-prompt`.
- Cele cinci cazuri de testare simplă (5 din 5 au trecut), atât prin scriptul runner din [Pasul 2](#step-2-replay-the-smoke-cases) cât și ca solicitare simplă în [`rollback.md`](rollback.md), în bash și PowerShell.
- Fixarea endpointului la o versiune, implementarea unei versiuni noi, promovarea acesteia, verificarea versiunii servite prin `agent_reference.version`, revenirea la versiunea anterioară și `azd ai agent delete --version`.
- Modificarea `.agentignore` : propriul `.agentignore`, `azd package` al Lecției 4 `azure.yaml` include `azure.yaml` în pachetul de cod. Cu `azd deploy --no-prompt` exclus, modificarea selectorului de versiune și o nouă rulare a
- nu a creat nicio versiune nouă. `create`, `run start`, `run show --wait --fail-on`, `run output export`Poarta de control a evaluării: `delete`, și
- , inclusiv filtrul de evidențe, un prag per evaluator și codurile de ieșire.
- `azd ai agent doctor --local-only` (Fluxul cu agent temporar pentru fiecare cerere de tragere, cu pas de curățare.).

**Verificat offline:** `tests/test_agent_cicd.py` analizează ambele fluxuri de lucru și verifică versiunile fixate, permisiunile, declanșatoarele, cazurile de testare smoke, fișierele de evaluare, filtrul de dovezi și comenzile și opțiunile din acest README. `actionlint` 1.7.12 nu a raportat nimic pentru niciunul dintre șabloane, conform ShellCheck.

**Neverificat:**

- O rulare a fluxului de lucru găzduită de GitHub, așadar aprobările de mediu, autentificarea OIDC de pe un runner, comportamentul concurenței în timp ce o activitate așteaptă aprobarea și încărcarea artefactelor nu sunt testate.
- `azd pipeline config` și `az ad app federated-credential create`. Descrierile lor provin din textul de ajutor și din codul sursă azd.
- Acțiunea `microsoft/ai-agent-evals` Acțiunea.
- Setul minim de roluri Azure. Reluarea a folosit o identitate de dezvoltator.
- Dacă ștergerea unui agent elimină și identitatea agentului din Entra.
- Proiecte separate pentru staging și producție. Reluarea a folosit un singur proiect pentru ambele etape.

## Surse

- [Configurarea CI/CD pentru agenți găzduiți cu Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (versiune preliminară)
- [Configurarea CI/CD pentru un agent găzduit](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Cum se rulează o evaluare în GitHub Actions](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (versiune preliminară)
- [Rularea evaluărilor agenților cu CLI-ul azd](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (versiune preliminară)
- [Prezentarea generală a extensiei Microsoft Foundry pentru evaluări](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Promovarea agenților găzduiți în producție cu Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Gestionarea agenților găzduiți](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Ciclul de dezvoltare a agenților în Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Agenți găzduiți în Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Calendarul retragerii modelelor](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Autentificarea în Azure din GitHub Actions prin OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Explorarea suportului Azure Developer CLI pentru CI/fluxuri CI/CD](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Note de lansare azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Despre consolidarea securității cu OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Gestionarea mediilor pentru implementare](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Referință pentru utilizarea în siguranță](https://docs.github.com/en/actions/reference/security/secure-use)
- [Menținerea acțiunilor la zi cu Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Utilizarea condițiilor pentru a controla execuția activităților](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) și [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Pașii următori

- Monitorizați agentul după lansare: [Lecția 12: monitorizarea în producție](../lesson-12-production-monitoring/README.md).
- Îmbunătățiți agentul pe baza urmelor sale înainte de următoarea lansare: [Lecția 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Rulați activități programate pentru agentul dvs.: [Lecția 10: rutine](../lesson-10-routines/README.md).
- Oferiți agentului memorie și competențe: [Lecția 14: memorie și competențe](../lesson-14-memory-and-skills/README.md).
- Revedeți implementarea propriu-zisă: [Lecția 4](../lesson-4-agentdeployment/README.md) și [Lecția 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
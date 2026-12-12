# Lecția 13: Livrarea agenților cu CI/CD

În lecțiile 4 și 5 ai implementat manual agentul Developer Onboarding cu `azd deploy`. Asta funcționează pentru o primă versiune. Nu funcționează pentru a zecea: nimeni nu-și amintește ce versiune este activă, nimeni nu rulează din nou verificările, iar o modificare defectuoasă a promptului ajunge la utilizatori înainte să o citească cineva.

În această lecție vei configura o conductă pentru același agent. Fiecare cerere de extragere este evaluată. Fiecare îmbinare este compilată, testată, implementată în mediul de staging, verificată printr-un test de bază și promovată în producție numai după aprobarea unei persoane. Vei obține două fluxuri de lucru GitHub Actions gata de copiat, un fișier de testare de bază pe care îl poți rula din nou pe laptop, o evaluare simplă și un ghid de proceduri pentru revenire.

> **Stare:** verificat la 10 decembrie 2026. Extensia `azd ai eval` comandă (extensie `azure.ai.evaluations` 1.0.0-beta.2) iar `microsoft/ai-agent-evals` GitHub Action sunt **în versiune beta**, iar părți din îndrumările Learn despre CI/CD pentru agenții găzduiți sunt marcate ca **(versiune preliminară)**. Comenzile și rezultatele se pot schimba. Paginile Learn sunt enumerate la [Surse](#sources).

> **Ce este validat:** testele offline din `tests/test_agent_cicd.py` și `actionlint` verifică ambele șabloane de flux de lucru. Comenzile rulate de fluxurile de lucru au fost executate manual împotriva unui proiect Microsoft Foundry temporar, cu azd 1.40.2 și `azure.ai.agents` 1.3.1. **Nu a fost executat niciun flux de lucru găzduit de GitHub, iar `azd pipeline config` nu a fost rulat.** Lista completă se află la [Ce este validat](#what-is-validated).

## Obiective de învățare

După această lecție, vei putea să:

- Explici prin ce diferă livrarea unui agent de livrarea unei aplicații obișnuite.
- Configurezi autentificarea fără parolă între GitHub și Azure (OIDC)și să știi exact ce `azd pipeline config` creează.
- Blochezi cererile de extragere dacă rata de promovare a evaluării este prea mică, folosind `azd ai eval`.
- Implementezi în mediul de staging, rulezi testele de bază și promovezi în producție cu aprobarea cuiva, fără a trimite trafic către o versiune netestată.
- Revii la o versiune anterioară redirecționând punctul final către o versiune despre care știi că funcționează.
- Menții conducta ieftină, sigură pentru cererile de extragere din fork-uri și protejată împotriva atacurilor asupra lanțului de aprovizionare.

## Cerințe preliminare

| Ai nevoie de | Motiv |
| --- | --- |
| Agentul găzduit din lecția 4, implementat cel puțin o dată | Conducta implementează `lesson-4-agentdeployment/hosted-agent`. |
| [Lecția 3](../lesson-3-agent-evals/README.md) (evaluări) | Poarta reutilizează ideea evaluatoarelor cu scoruri acordate de un evaluator. |
| Un depozit GitHub pe care îl poți administra, cu medii | Mediile conțin aprobările și variabilele specifice fiecărei etape. În planul GitHub Free, mediile sunt disponibile numai pentru depozitele publice. |
| Azure Developer CLI (`azd`) 1.40.2 sau o versiune ulterioară | Șabloanele fixează versiunea 1.40.2. |
| Extensia `azure.ai.agents` extensie (1.3.1) | Instaleaz-o cu `azd extension install azure.ai.agents --version 1.3.1`. |
| Extensia `azure.ai.evaluations` extensie (**în versiune beta**, 1.0.0-beta.2) | Instaleaz-o cu `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. Pachetul extensiei `microsoft.foundry` nu o include, așa că instaleaz-o separat. |
| Python 3.13 | Testele agentului din lecția 4 rulează cu versiunea 3.13 în CI. |
| GitHub CLI (`gh`) | Setează variabile și verifică fixarea versiunilor acțiunilor. |
| `jq` și `yq` (opțional) | Rulează din nou pașii fluxului de lucru pe calculatorul tău. Șabloanele folosesc copiile deja disponibile pe executatoarele găzduite de GitHub. |
| Permisiunea de a crea o înregistrare de aplicație Microsoft Entra și de a atribui roluri în proiectul Foundry | OIDC are nevoie de o identitate pentru conductă. Cere ajutorul unui administrator dacă nu poți face acest lucru. |

Șabloanele citesc numele implementării modelului din variabila `MODEL_DEPLOYMENT` iar cursul folosește `gpt-5.1` pentru conversații și pentru evaluatorul evaluării. Modelele sunt retrase conform unui program publicat, așa că verifică [programul de retragere a modelelor](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) înainte să alegi o implementare pentru o conductă care va rula luni întregi.

## Prin ce diferă livrarea unui agent de livrarea unei aplicații

O conductă pentru agenți are aceleași etape ca oricare alta: compilare, testare, implementare, lansare. Diferența constă în ceea ce poate garanta fiecare etapă.

| Aspect | Conductă obișnuită pentru aplicații | Conductă pentru agenți |
| --- | --- | --- |
| Ce înseamnă un test promovat | Aceeași intrare, același rezultat. Verifici egalitatea. | Același prompt primește de fiecare dată o formulare diferită. **Cazurile de testare de bază** verifică fragmente de text aproximative, fără diferențiere între majuscule și minuscule, pentru a confirma că agentul funcționează și rămâne în domeniul său. O **evaluare** măsoară calitatea: un model evaluator acordă răspunsurilor note pe baza unui set de date, iar condiția de promovare este o rată de promovare, nu „totul este în regulă”. |
| Ce se schimbă fără o îmbinare | Aproape nimic: dependențele sunt blocate la versiuni fixe. | Versiunile implementării modelului (sunt retrase, cotele se modifică), la fel și punctele finale ale instrumentelor și conținutul depozitelor vectoriale. Același commit se poate comporta diferit săptămâna viitoare, așa că rulează verificări și conform unui program ([Lecția 12](../lesson-12-production-monitoring/README.md)). |
| Implementare versus lansare | Implementarea este lansarea. | `azd deploy` creează un agent nou și imuabil **versiune**. Punctul final al agentului deservește cea mai nouă versiune, dacă nu fixezi una anume. Lansarea este o modificare de rutare, așa că fixează mai întâi versiunea din producție. |
| Revenire la o versiune anterioară | Reimplementezi versiunea veche. | Redirecționezi punctul final către o versiune mai veche. Versiunile rămân disponibile până când le ștergi, iar numerele lor nu se reutilizează niciodată. |
| Identități | O singură identitate de implementare. | Identitatea conductei face implementarea. Identitatea proprie a fiecărui agent apelează modelele și instrumentele în timpul execuției. Acordă fiecăreia doar rolurile de care are nevoie. |
| Medii | Adesea, o singură aplicație cu mai multe sloturi. | Learn recomandă câte un proiect Foundry pentru fiecare mediu. |
| Costul unei rulări de testare | Minute CPU. | Și tokenuri pentru modele. O evaluare cu cinci rânduri a folosit aproximativ 10–12 mii de tokenuri pentru evaluator și a durat aproximativ un minut la reluarea din această lecție. |

## Ce conține această lecție

| Cale | Descriere |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Împinge modificările în `main`: compilare și testare, implementare în mediul de staging, testare de bază, apoi promovare în producție după o aprobare. |
| `workflows/evaluate-agent.yml` | Poarta pentru cererile de extragere: verificări offline pentru toată lumea, evaluare live pentru cererile de extragere din același depozit. |
| `smoke-cases.json` | Cinci cazuri de testare de bază care pot fi rulate din nou, în formatul folosit de fluxul de lucru de testare de bază al cursului. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Definiția evaluării și setul de date cu cinci rânduri. |
| `evals/evidence.jq` | Construiește artefactul de dovezi pornind de la o listă de permisiuni, astfel încât răspunsurile agentului să nu părăsească niciodată execuția. |
| `rollback.md` | Ghidul de proceduri pentru revenire la o versiune anterioară. |

Fluxurile de lucru se află în acest dosar, nu în `.github/workflows/`, așa că nu rulează niciodată în depozitul cursului. Copiază-le în propriul depozit pentru a le folosi ([pasul 5](#step-5-copy-and-adapt-the-templates)).

## Conducta pe scurt

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Poartă | Unde | Oprește conducta dacă |
| --- | --- | --- |
| Teste unitare | `build-test`, `offline-checks` | Un test al agentului eșuează sau agentul nu are teste. |
| `azd ai agent doctor --local-only` | `build-test` | Definiția proiectului sau fișierele de împachetare sunt defecte. Nu este necesară autentificarea în Azure. |
| Cazuri de testare de bază | `deploy-staging`, `promote-production` | O versiune implementată nu răspunde sau iese din domeniul său. |
| Rata de promovare a evaluării | `live-eval` | Promovează mai puțin de 80% dintre rânduri. |
| Aprobare pentru mediu | `evaluation`, `production` | Un recenzent obligatoriu nu a aprobat. |
| Verificarea versiunii deservite | `promote-production` | Punctul final nu deservește versiunea pe care tocmai ai promovat-o. |

## Pasul 1: Rulează verificările pe calculatorul tău

Rulează ceea ce rulează `build-test` jobul, astfel încât o conductă marcată cu roșu să nu te ia prin surprindere.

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

Comanda se încheie cu codul 0 dacă cel puțin o verificare a trecut și niciuna nu a eșuat, cu 1 dacă a eșuat vreo verificare și cu 2 dacă toate verificările au fost omise. `azd env new` setează noul mediu ca mediu implicit, așa că, după ce termini, șterge dosarul `.azure/offline` și rulează `azd env select <your-environment>` pentru a reveni la propriul mediu.

## Pasul 2: Rulează din nou cazurile de testare de bază

`smoke-cases.json` are același format ca fișierul folosit de fluxul de lucru de testare de bază al cursului. Fiecare caz trimite un prompt la punctul final Responses al agentului și verifică răspunsul:

| Verificare | Semnificație |
| --- | --- |
| `status` | Codul de stare HTTP trebuie să corespundă. |
| `contains_any` | Trebuie să apară cel puțin unul dintre cuvinte. |
| `contains_all` | Trebuie să apară toate cuvintele. |
| `contains_none` | Nu trebuie să apară niciunul dintre cuvinte. |

Potrivirea ignoră majusculele și minusculele, așa că permite agentului să reformuleze un răspuns. `save_response_id_as` și `use_previous_response_id` leagă două interacțiuni, ceea ce îi permite lui `threading-turn-2` să verifice dacă agentul își amintește ce ai spus.

Păstrează puține și ieftine cazurile de testare de bază. Ele confirmă că agentul funcționează și rămâne în domeniul său. Evaluarea măsoară calitatea.

Conducta rulează aceste cazuri cu `JFolberth/ai-smoketest` acțiunea. Poți rula același script de execuție, fixat la același commit, de pe laptop. Mai întâi implementează agentul și citește versiunea pe care a creat-o:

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

Înlocuiește `--agent-version 1` cu versiunea `show` raportată. Omite indicatorul pentru a testa versiunea deservită de punctul final. Setează `FOUNDRY_PROJECT_ENDPOINT` la `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Șterge `smoke-tests.py` când ai terminat. Este o copie descărcată, nu face parte din lecție.

## Pasul 3: Permite-i lui GitHub să se autentifice în Azure fără un secret

OpenID Connect (OIDC) permite unui flux de lucru să schimbe un token GitHub cu durată scurtă de viață pe un token Azure. Nu stochezi nicio parolă. Azure are încredere într-o **acreditare federată** care precizează că tokenurile din acest depozit, cu acest subiect, pot acționa ca această aplicație. Acțiunea `azure/login` face schimbul. `azd config set auth.useAzCliAuth true` apoi configurează azd să reutilizeze sesiunea Azure CLI.

Ai două modalități de a crea identitatea:

| | `azd pipeline config` | Manual (portal sau `az`) |
| --- | --- | --- |
| Efort | O singură comandă interactivă. | Mai mulți pași. |
| Roluri | Acordă implicit rolurile Contributor și User Access Administrator. `--principal-role` modifică rolurile. | Acordă rolurile indicate de Learn: **Foundry User** și **Contributor** în proiectul Foundry. |
| Acreditări federate | Doar subiecte pentru ramuri și cereri de extragere. | Câte una pentru fiecare subiect pe care îl folosești, inclusiv pentru medii. |
| Variabile | Scrie variabilele depozitului. | Le scrii tu. |
| Potrivit pentru | Învățare într-un abonament de testare. | Abonamente partajate și de producție. |

### Ce `azd pipeline config` face

`azd pipeline config` este interactiv. Nu poate rula cu `--no-prompt`, chiar și atunci când azd activează de la sine modul fără solicitări în CI. Deoarece modifică tenantul, această lecție **nu** a rulat comanda. Descrierea de mai jos provine din ajutorul comenzii și din codul sursă azd 1.40.2.

```bash
azd pipeline config
```

Comanda:

1. Creează sau reutilizează (`--principal-id`, `--principal-name`), o înregistrare de aplicație Microsoft Entra și un principal de serviciu.
2. Îi atribuie roluri. În mod implicit, atribuie rolurile Contributor și User Access Administrator în abonamentul tău, cu mult mai multe permisiuni decât are nevoie o conductă de implementare.
3. Adaugă acreditări federate cu emitentul `https://token.actions.githubusercontent.com` și audiența `api://AzureADTokenExchange`. Subiectele sunt `repo:<owner>/<repo>:pull_request`, ramura curentă și `main`.
4. Setează variabilele **de depozit**, nu secrete: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` și `AZURE_CLIENT_ID`. Aceste ID-uri nu sunt acreditări. Secretele provin numai din `pipeline.secrets` în `azure.yaml`.
5. Adaugă un flux de lucru inițial `.github/workflows/azure-dev.yml` dacă depozitul tău nu are niciunul. Acesta nu are versiunea fixată și are la nivelul superior `id-token: write`, așa că folosește în schimb șabloanele din această lecție.

Acest lucru **nu** creează acreditări federate pentru mediile GitHub. Dacă ați folosit o versiune mai veche de azd, iar parametrii Bicep sau Terraform conțin ghilimele, bare oblice inverse sau linii noi, rulați din nou după actualizarea la azd 1.40.2, deoarece versiunea a schimbat modul în care sunt stocate aceste valori (consultați notele de lansare din [Surse](#sources)).

Nu utilizați `--auth-type client-credentials` pentru acest pipeline. Creează un secret cu durată lungă de viață, exact ceea ce OIDC evită.

### Adăugați acreditările mediului

O activitate care declară `environment:` primește subiectul OIDC `repo:<owner>/<repo>:environment:<name>`. Fiecare dintre cele trei medii din șabloane are nevoie de propria acreditare federată:

| Activitate | Mediu | Subiect |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Salvați acest lucru ca `credential-production.json`, apoi repetați pentru celelalte două, folosind propriul nume și propriul subiect. Acest pas nu a fost executat pentru lecție:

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

Apoi acordați identității rolurile pe care Learn le indică pentru implementarea codului, **Foundry User** și **Contributor**, în proiectul Foundry țintă. Limitați atribuirea la proiect, nu la abonament. Implementările containerelor necesită roluri suplimentare pentru Azure Container Registry. Folosiți un proiect Foundry separat și, ideal, o identitate separată pentru producție.

## Pasul 4: Creați mediile și variabilele

Creați mediile în **Setări** > **Medii**:

| Mediu | Utilizat de | Protecție |
| --- | --- | --- |
| `evaluation` | Evaluarea activă a solicitării de extragere | Aprobatori obligatorii. O solicitare de extragere din același depozit poate modifica fișierul fluxului de lucru, așadar această aprobare este controlul care împiedică accesul codului neverificat la Azure. |
| `staging` | Implementare în testare | Ramuri de implementare: `main` numai. |
| `production` | Promovare în producție | Aprobatori obligatorii (până la șase), **Împiedicați autoaprobarea**, ramuri de implementare: `main` numai. |

Proprietatea `environment:` unei activități determină variabilele și secretele mediului pe care le citește, iar secretele mediului ajung la o activitate numai după aprobarea acestora. De aceea, șabloanele citesc valorile Foundry din fiecare mediu. Singura excepție este `AGENT_EVAL_ENABLED`: `live-eval` proprietatea activității `if:` este evaluată înainte să fie cunoscut mediul acesteia, așa că acea comutare trebuie să fie o variabilă a **depozitului** .

Adăugați aceste variabile în **fiecare** mediu, cu propriile valori ale acelui mediu. Folosiți `gh variable set` sau pagina de setări:

| Nume | Valoare |
| --- | --- |
| `AZURE_CLIENT_ID` | ID-ul aplicației din înregistrarea aplicației (client) . |
| `AZURE_TENANT_ID` | ID-ul locatarului Entra. |
| `AZURE_SUBSCRIPTION_ID` | Abonamentul care conține proiectul Foundry. |
| `AZURE_LOCATION` | Regiunea proiectului, de exemplu `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | ID-ul resursei Azure a proiectului, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | Numele implementării modelului din proiectul respectiv, de exemplu `gpt-5.1`. |
| `VECTOR_STORE_ID` | Depozitul vectorial în care caută agentul din Lecția 4. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Apoi activați evaluarea live. Aceasta este dezactivată până când setați această variabilă a depozitului:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Secrete sau variabile?

| Valoare | Stocați ca | Motiv |
| --- | --- | --- |
| ID-urile clientului, locatarului și abonamentului | Variabilă (sau secret de mediu, dacă organizația preferă) | Acestea identifică identitatea. Nu sunt acreditări: subiectul acreditării federate determină cine se poate autentifica. Șabloanele citesc `secrets.X || vars.X`, deci oricare dintre variante funcționează. |
| Endpointul Foundry, ID-ul proiectului, numele modelului | Variabilă | Configurare. |
| Parole, chei, secrete de client | Nicăieri. | OIDC le elimină. Dacă adăugați unul, stocați-l ca secret de mediu și nu îl afișați niciodată. |

## Pasul 5: Copiați și adaptați șabloanele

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

Modificați următoarele înainte să faceți push:

| Locație | Ce |
| --- | --- |
| `env:` în partea de sus a fiecărui fișier | `AGENT_DIR`, `SERVICE` (numele serviciului din `azure.yaml`), `SMOKE_CASES`și versiunile fixate. |
| `paths:` filtre | Filtrele nu pot citi `env`, așadar modificați și căile literale. |
| `PASS_RATE`, `MAX_ROWS` | Pragul porții și limita dimensiunii setului de date din `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` și propriul set de date. |

Fiecare acțiune din șabloane este fixată la un SHA complet de commit, cu versiunea într-un comentariu la final. Verificați personal fiecare fixare. Comanda afișează commitul către care indică eticheta:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Pentru `actions/checkout` la `v7.0.1` afișează `3d3c42e5aac5ba805825da76410c181273ba90b1`, valoarea din șabloane.

## Cum funcționează fluxul de lucru pentru implementare

`deploy-hosted-agent.yml` se execută la un push care modifică agentul, cazurile de testare rapidă sau fluxul de lucru, precum și la cerere. Secțiunile sale de nivel superior `main` sunt goale. Fiecare activitate solicită doar ce îi trebuie, iar numai cele două activități de implementare primesc `permissions` . `id-token: write`.

### Compilare și testare

`build-test` nu are acces la Azure. Instalează dependențele agentului, îi execută testele unitare (și eșuează dacă nu există niciun test, deoarece un pipeline fără teste nu verifică nimic), validează `smoke-cases.json` cu `jq`, apoi rulează `azd ai agent doctor --local-only` cu valori substituente.

### Implementare în testare

`deploy-staging` rulează în mediul `staging` , pe rând (`cancel-in-progress: false`, astfel încât o rulare mai nouă așteaptă în loc să întrerupă o implementare la jumătate). Se autentifică prin OIDC, apoi:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` rulează pe un runner nou, așa că fluxul de lucru setează fiecare valoare de care are nevoie `azure.yaml` agentul: locatarul, endpointul și ID-ul proiectului, implementarea modelului și depozitul vectorial. Fluxul de lucru scrie rezultatul `show` într-un fișier din `$RUNNER_TEMP` și afișează doar versiunea și starea. Starea trebuie să fie `active`. Apoi cazurile de testare rapidă rulează exact pe acea versiune.

Înainte de implementare, fluxul de lucru se asigură că `azure.yaml` este listat în `.agentignore`agentului. azd împachetează `azure.yaml` împreună cu codul, dacă nu îl excludeți, iar activitatea de producție modifică `azure.yaml` în spațiul de lucru al runnerului. Fără această excludere, o modificare de rutare ar schimba pachetul și ar crea o versiune nouă.

### Promovare în producție

`promote-production` așteaptă aprobarea unui evaluator. Acesta poate aproba la câteva ore după push, așa că activitatea începe cu o verificare: dacă `main` are un commit mai nou decât cel compilat de această rulare, se oprește. Aprobați rularea mai nouă. Apoi:

1. **Identificați versiunea servită acum în producție.** Un runner nou nu are starea azd pentru agent, așa că activitatea întreabă API-ul REST Foundry ce versiune servește endpointul. Un răspuns 404 înseamnă că aceasta este prima lansare.
2. **Fixați producția la acea versiune.** Endpointul urmează cea mai nouă versiune, cu excepția cazului în care un selector de versiune indică altceva, iar `azd deploy` aplică selectorul în `azure.yaml`. Așadar, activitatea scrie o regulă de 100% pentru versiunea curentă în `azure.yaml`, apoi rulează `azd ai agent endpoint update "$SERVICE" --force --no-prompt` și verifică rezultatul cu `azd ai agent endpoint show "$SERVICE" -o json`. Nu se creează nicio versiune nouă.
3. **Implementați versiunea candidat.** `azd deploy --no-prompt` creează versiunea nouă. Producția continuă să servească versiunea fixată.
4. **Testați rapid versiunea candidat** printr-o sesiune fixată la o versiune. Sesiunea fixată rămâne pe candidat cât timp rulează procesarea aferentă. După expirarea perioadei de inactivitate (15 minute în mod implicit) aceasta reia utilizarea versiunii endpointului.
5. **Promovare.** Scrieți o regulă de 100% pentru candidat și rulați `endpoint update` din nou.
6. **Verificare.** O solicitare nouă, fără sesiune, trebuie să primească un răspuns de la versiunea promovată. Răspunsul o indică în `agent_reference.version`.
7. **Rulați din nou testele rapide, așa cum le văd clienții**, fără o versiune specificată.
8. **Revenire în caz de eșec.** Dacă un pas de după promovare eșuează, activitatea fixează din nou versiunea anterioară. Nu șterge niciodată candidatul. Consultați [rollback.md](rollback.md).

Trei detalii sunt importante, iar reluarea pentru această lecție le-a confirmat pe toate:

- Selectorul este literal. azd nu expandează `${VAR}` în `agentEndpoint`, așa că activitatea modifică fișierul din spațiul de lucru al runnerului. Modificarea nu este niciodată comisă.
- Selectorul acceptă o singură regulă la 100%. O împărțire în două reguli a fost respinsă cu HTTP 400, așa că șabloanele direcționează tot traficul către o singură versiune.
- Prima lansare nu poate fi verificată prin această poartă. Nu există nicio versiune de fixat, iar selectorul implicit servește cea mai nouă versiune. Aprobarea și testul rapid în mediul de testare o protejează în continuare.

## Pasul 6: Condiționați solicitările de extragere de o evaluare

`evaluate-agent.yml` are două activități.

**`offline-checks`** rulează pentru fiecare solicitare de extragere, inclusiv cele din fork-uri. Rulează testele agentului, validează cazurile de testare rapidă, verifică dacă definiția evaluării are o singură țintă de agent și cel puțin un evaluator și eșuează dacă setul de date este gol, conține un rând fără `query`sau are mai mult de `MAX_ROWS` de rânduri. Nu consumă tokenuri.

**`live-eval`** rulează numai când sunt adevărate toate condițiile următoare: variabila depozitului `AGENT_EVAL_ENABLED` este `true`, solicitarea de extragere provine din același depozit, nu este o versiune ciornă, iar autorul nu este Dependabot. Solicitările de extragere din fork-uri și cele de la Dependabot nu primesc secrete și nici token OIDC, deci nu ajung niciodată la această activitate. Activitatea:

1. Implementează codul solicitării de extragere ca un agent **temporar** numit `<agent>-pr<number>-<run id>`, atribuind serviciului un nume nou în copia din runner a fișierului `azure.yaml`. Fiecare solicitare de extragere își testează propriul cod și nu afectează niciodată agentul real.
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

`--fail-on "pass-rate=0.8"` împarte rândurile promovate la numărul total de rânduri. Rândurile eșuate, cu erori și omise sunt toate luate în calcul împotriva rulării, așa că un singur rând defect afectează rata la fel de mult ca un răspuns greșit.

Definiția din `evals/azure.eval.yaml` folosește evaluatorul încorporat `builtin.relevance` , care notează fiecare răspuns de la 1 la 5. Un rând este promovat când scorul său atinge pragul evaluatorului, care este 3 dacă nu setați `initializationParameters.threshold`. Reluarea a confirmat că este respectat pragul pentru fiecare evaluator. Modelul evaluatorului provine din `MODEL_DEPLOYMENT`, deci rularea nu necesită nicio altă implementare.

Două detalii au consumat timp în timpul reluării:

- **Maparea răspunsului la `{{sample.output_text}}`.** Maparea implicită trimite `sample.output_items`, ceea ce generează erori pentru rândurile în care agentul a apelat instrumentul MCP găzduit. Rândurile cu erori afectează rata de promovare.
- **Folosiți numele evaluării, nu ID-ul, pentru prima rulare.** `azd ai eval run start` necesită `--eval <name>` și `--path`. Comanda `create` a unui runner nou creează întotdeauna un grup de evaluare nou, motiv pentru care fiecare rulare primește propriul nume și îl șterge.

### Coduri de ieșire

Learn spune că această comandă se încheie cu 1 pentru o încălcare a calității și pentru o eroare operațională. În timpul reluării, azd 1.40.2 cu `azure.ai.evaluations` 1.0.0-beta.2 s-a încheiat cu **2** pentru o încălcare a calității și cu **1** pentru o eroare operațională. Fluxul de lucru tratează orice cod de ieșire diferit de zero ca pe un eșec, deci nu depinde de diferență. Scripturile proprii ar trebui să facă la fel.

### Ce conțin dovezile

Exportul brut conține răspunsurile complete ale agentului, un link către raport și un nume de utilizator, așa că fluxul de lucru nu îl încarcă. `evals/evidence.jq` copiază doar o listă de valori permise: setările porții de verificare, starea rulării și numărul de elemente, utilizarea tokenurilor și, pentru fiecare rând, interogarea, versiunea agentului, evaluatorul, scorul, pragul, eticheta și un motiv al evaluatorului scurtat la 300 de caractere. Motivul poate cita câteva cuvinte din răspuns, așa că tratează artefactul ca fiind sensibil. Este păstrat timp de 14 zile. Fișierele brute sunt șterse în etapa de curățare.

### Rulează tu verificarea

Înainte să ai încredere în CI, rulează verificarea împotriva agentului tău implementat. `evals/azure.eval.yaml` țintește `dev-onboarding`.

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

Preia `<run-id>` din `run start` ieșire. Transmite codul de ieșire al verificării către `--arg gate_exit`. `export.json` conține răspunsuri complete și un link către raport, așa că este ignorat de git. Șterge-l când ai terminat. În PowerShell, înlocuiește `"$FOUNDRY_PROJECT_ENDPOINT"` cu `$env:FOUNDRY_PROJECT_ENDPOINT` și folosește `cd lesson-13-agent-cicd\evals`.

### Alternative (Beta)

Learn descrie și `microsoft/ai-agent-evals` GitHub Action (`v3-beta`), care primește ID-urile agenților ca `name:version`. Este **Beta**, este o etichetă care se poate modifica, iar această lecție nu a rulat-o. Dacă o adopți, fixeaz-o la un commit verificat, la fel ca orice altă acțiune de aici.

### O notă despre API-ul Evals

SDK-ul Python OpenAI afișează o notificare conform căreia API-ul Evals al platformei OpenAI este depreciat și va fi dezactivat la 30 noiembrie 2026. Rulările de evaluare pentru această lecție au reușit totuși pe 10 decembrie 2026, iar paginile Learn pentru `azd ai eval` și GitHub Action, verificate în acea zi, nu menționează deprecierea. Această lecție folosește `azd ai eval`, calea documentată de Learn pentru pipeline-uri. Recitește paginile Learn din [Surse](#sources) înainte să te bazezi pe aceasta și urmărește eventualele modificări.

## Protejarea ramurilor

Protejează `main` în **Setări** > **Ramuri** (sau un set de reguli):

- Solicită o cerere de extragere înainte de îmbinare și aprobarea Code Owners. Adaugă o `CODEOWNERS` intrare pentru `.github/workflows/` astfel încât modificările fluxului de lucru să necesite o verificare din partea celor responsabili de pipeline.
- Solicită verificările de stare **Verificări offline** și **Evaluează agentul din cererea de extragere**.
- Solicită ca ramurile să fie actualizate înainte de îmbinare.
- Blochează împingerile forțate și ștergerile.

O activitate obligatorie care este **omisă** raportează `Success` și nu blochează îmbinarea. Astfel trec verificarea live cererile de extragere din fork-uri, cererile de extragere de tip schiță și cele pentru care `AGENT_EVAL_ENABLED` nu este setat. Pentru contribuțiile din fork-uri, verifică modificarea, apoi împinge ramura în depozitul tău, astfel încât cererea de extragere să provină din același depozit și să ruleze verificarea. Tratează lipsa lui `AGENT_EVAL_ENABLED` ca pe o verificare dezactivată, nu ca pe una trecută.

## Controlul costurilor

| Mecanism | Cum îl folosesc șabloanele |
| --- | --- |
| Filtre de cale | Ambele fluxuri de lucru rulează numai când se modifică agentul, evaluarea, cazurile de testare rapidă sau fișierul fluxului de lucru. |
| Concurență | Evaluarea anulează o rulare mai veche a aceleiași cereri de extragere. Activitățile de implementare intră în coadă, astfel încât o implementare nu este întreruptă la jumătate. |
| Reguli de ignorare | Cererile de extragere de tip schiță, cele din fork-uri și cele Dependabot nu pornesc niciodată activitatea live. |
| Un comutator | Activitatea live rămâne dezactivată până când `AGENT_EVAL_ENABLED` este `true`. |
| O limită de rânduri | `MAX_ROWS` (25) face ca activitatea offline să eșueze înainte să fie consumate tokenuri. |
| Seturi de date mici | O evaluare cu cinci rânduri a folosit aproximativ 10–12 mii de tokenuri de evaluator și a durat între 50 și 75 de secunde. |

Apelurile evaluatorului sunt contorizate în limita de tokenuri pe minut a implementării, așa că două cereri de extragere evaluate simultan pot primi HTTP 429 pe o implementare mică. Dacă se întâmplă asta, folosește o implementare separată pentru CI. Dacă un executant se oprește înainte de etapa de curățare, agentul temporar și evaluarea rămân în urmă. Șterge din când în când elementele rămase: agenții se numesc `<agent>-pr<number>-<run id>`, iar evaluările `pr<number>-<run id>-<attempt>`. Ștergerea unei evaluări nu șterge setul de date pe care l-a citit: după ce au fost reluate comenzile din această lecție, seturile de date numite `eval-data-<timestamp>` care corespundeau cu `evals/dataset.jsonl` erau încă în proiect, așa că șterge-le și pe acestea (consultă [Curățare](#clean-up)). Nu rula din nou, după un program, verificările cererilor de extragere. Evaluarea continuă a producției este [Lecția 12](../lesson-12-production-monitoring/README.md).

## Revenire

`rollback.md` este procedura operațională. Pe scurt: revenirea este o modificare de rutare, nu o redeployare. Fixează endpointul la ultima versiune funcțională cu `azd ai agent endpoint update`, apoi verifică ce versiune răspunde. Nu șterge în grabă versiunea problematică. Learn precizează clar că ștergerea nu este o revenire.

## Consolidează pipeline-ul

| Practică | De ce |
| --- | --- |
| Fixează fiecare acțiune la un SHA complet de commit, cu versiunea într-un comentariu la final | Etichetele se pot modifica. O etichetă compromisă rulează în pipeline-ul tău cu permisiunile tale. |
| Lasă Dependabot să actualizeze referințele fixate | Vezi fragmentul de mai jos. Acesta actualizează împreună SHA-ul și comentariul. |
| Activează politica depozitului care impune SHA-uri de commit de lungime completă pentru acțiuni | Platforma respinge astfel acțiunile care nu sunt fixate, în loc să se bazeze pe verificare. |
| `permissions: {}` la început, apoi pentru fiecare activitate | O activitate nu primește nimic ce nu a solicitat. `id-token: write` apare numai în activitățile care se autentifică în Azure. |
| `persist-credentials: false` la checkout | Tokenul activității nu rămâne în depozitul extras. |
| Nu folosi niciodată `pull_request_target` cu cod din cererea de extragere | Rulează cu secrete. Aceste șabloane folosesc `pull_request`. |
| Nu introduce niciodată `${{ github.event.* }}` text în `run:` | Titlurile și numele ramurilor neîncredibile devin cod shell. Transmite-le prin `env:`. |
| Nu afișa `azd env get-values` sau `azd ai agent show` ieșire brută | Acestea includ ID-uri și endpointuri. Afișează cele două câmpuri de care ai nevoie. |
| Păstrează ID-urile în afara blocurilor `env:` de pași pe care nu le poți ascunde | GitHub afișează valorile `env:` unui pas în partea de sus a jurnalului, așa că șabloanele transmit ID-urile rulărilor prin fișiere în `$RUNNER_TEMP`. |
| Verifică modificările la `.github/workflows/` prin Code Owners | O cerere de extragere din același depozit poate modifica fluxul de lucru care primește acces la Azure. Mediul `evaluation` este al doilea control. |

Dependabot citește numai fluxurile de lucru din `.github/workflows/`, așa că mai întâi copiază șabloanele. Salvează acest lucru ca `.github/dependabot.yml`:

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
| `azure/login` eșuează cu `AADSTS70021`, nu există nicio înregistrare de identitate federată corespunzătoare | Subiectul OIDC al activității nu are nicio acreditare federată. Activitățile cu `environment:` folosesc un subiect de mediu, iar `azd pipeline config` nu le creează. | Adaugă o acreditare pentru `repo:<owner>/<repo>:environment:<name>` ([pasul 3](#add-the-environment-credentials)). |
| `azure/login` nu poate obține un token ID | Activității îi lipsește `id-token: write`. | Adaugă permisiunea numai pentru activitatea respectivă. |
| `azd deploy` sau `azd ai agent delete` eșuează cu o eroare de autorizare (de obicei HTTP 403) | Identității îi lipsește rolul Foundry User sau Contributor în proiect. | Atribuie ambele roluri la nivelul proiectului. |
| `azd ai agent show` eșuează într-un mediu azd nou | `show` citește valori pe care `azd deploy` le scrie în mediul azd, iar un executant nou nu le are încă. | Rulează `show` după `azd deploy` în aceeași activitate. `azd ai agent endpoint show` funcționează într-un mediu nou. |
| `azd ai agent doctor` (fără `--local-only`) eșuează pe **Agenții găzduiți sunt activi** | Agentul nu a fost încă implementat în acel proiect. | Rulează `azd deploy`. Pipeline-ul folosește doar `--local-only` înainte de implementare. |
| „Oprește-te dacă a fost integrat un commit mai nou” | Ai aprobat sau ai rulat din nou o rulare mai veche. | Aprobă cea mai nouă rulare. Revenirea înseamnă refixarea versiunii, nu rerularea ([rollback.md](rollback.md)). |
| Un caz de testare rapidă eșuează pe `contains_any` | Fie există o regresie reală, fie formularea s-a modificat. | Citește răspunsul din jurnalul activității, rulează același caz de pe laptopul tău ([pasul 2](#step-2-replay-the-smoke-cases)), apoi corectează instrucțiunile sau lărgește lista de cuvinte. |
| Evaluarea are `errored` rânduri | Maparea implicită a răspunsurilor dă erori pentru rândurile cu apeluri de instrumente. | Mapează `response` la `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` eșuează | Prima rulare necesită numele evaluării și `--path`. | Transmite numele, așa cum face fluxul de lucru. |
| Pasul porții de verificare iese cu codul 2 | O încălcare a calității (consultă [Coduri de ieșire](#exit-codes)). | Citește tabelul rezumat al activității, apoi corectează agentul sau pragul. |
| `azd ai eval` avertizează că starea extensiei nu a putut fi citită | `delete` a rulat în afara unui proiect azd. Avertismentul este inofensiv. | Ignoră-l. Verifică dacă evaluarea a fost ștearsă. |
| Evaluarea primește HTTP 429 | Cota implementării evaluatorului este epuizată. | Așteaptă și rulează din nou, mărește cota sau folosește o implementare separată pentru CI. |
| Eroare „Nu există teste/test_*.py” | Agentul nu are teste unitare. | Adaugă teste. Un pipeline fără teste nu verifică nimic. |
| Au rămas agenți numiți `<agent>-pr<number>-<run id>` | Etapa de curățare nu a rulat. | Șterge-i din portalul Foundry. |

## Curățare

Dacă ai creat un pipeline real pentru exercițiu, elimină ceea ce ai creat:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

Prima comandă șterge agentul pe care `dev-onboarding` serviciul din `azure.yaml` îl descrie, împreună cu toate versiunile sale. Ruleaz-o în dosarul agentului: azd caută numele serviciului în `azure.yaml`, așa că un nume de agent diferit de numele serviciului este respins. Adaugă `--version <number>` pentru a șterge o singură versiune. `azd ai eval delete` elimină evaluarea și rulările sale, nu setul de date pe care l-a citit. Seturile de date numite `eval-data-<timestamp>` ale căror rânduri corespund cu `evals/dataset.jsonl` rămân în proiect, așa că listează-le și șterge-le și pe acestea. Comenzile pentru seturile de date provin din extensia Beta separată `azure.ai.dataset` , iar [Lecția 9](../lesson-9-agent-optimizer/README.md#clean-up) arată cum se instalează, care sunt comenzile și de ce trebuie să verifici rândurile unui set de date înainte de a-l șterge după prefix. Apoi șterge mediile din **Setări** > **Medii** și variabila `AGENT_EVAL_ENABLED` , apoi elimină fluxurile de lucru copiate. Ștergerea înregistrării aplicației elimină acreditările federate ale acesteia.

## Ce a fost validat

Verificat pe 10 decembrie 2026 cu azd 1.40.2, `azure.ai.agents` 1.3.1 și `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Rulează în direct** împotriva unui proiect Microsoft Foundry temporar, executând manual comenzile rulate de fluxurile de lucru, cu o identitate de dezvoltator:

- Adoptarea elementului din Lecția 4 `azure.yaml` într-un dosar de lucru temporar cu `azd ai agent init --template`, apoi `azd deploy --no-prompt`.
- Cele cinci cazuri de testare rapidă (5 din 5 au trecut), atât prin scriptul de rulare din [Pasul 2](#step-2-replay-the-smoke-cases) cât și ca solicitare simplă în [`rollback.md`](rollback.md), în bash și PowerShell.
- Fixarea endpointului la o versiune, implementarea unei versiuni noi, promovarea acesteia, verificarea versiunii servite prin `agent_reference.version`, revenirea și `azd ai agent delete --version`.
- Modificarea `.agentignore` : cu propriul `.agentignore`, `azd package` din Lecția 4 se introduce `azure.yaml` în pachetul de cod. Cu `azure.yaml` exclus, modificarea selectorului de versiune și rularea din nou a `azd deploy --no-prompt` nu a creat nicio versiune nouă.
- Poarta de evaluare: `create`, `run start`, `run show --wait --fail-on`, `run output export`, și `delete`, inclusiv filtrul de dovezi, un prag pentru fiecare evaluator și codurile de ieșire.
- Fluxul de lucru cu agent temporar pentru fiecare cerere de extragere, inclusiv curățarea.
- `azd ai agent doctor --local-only` (7 au trecut, 0 au eșuat, 8 au fost omise).

**Verificat offline:** `tests/test_agent_cicd.py` analizează ambele fluxuri de lucru și verifică referințele fixate, permisiunile, declanșatoarele, testele smoke, fișierele de evaluare, filtrul de dovezi și comenzile și opțiunile din acest README. `actionlint` ShellCheck 1.7.12 nu a raportat probleme pentru niciunul dintre șabloane.

**Nerulat:**

- O rulare a unui flux de lucru găzduit de GitHub, așadar aprobările de mediu, autentificarea OIDC de pe un runner, comportamentul de concurență în timp ce un job așteaptă aprobarea și încărcarea artefactelor nu sunt testate.
- `azd pipeline config` și `az ad app federated-credential create`. Descrierile lor provin din textul de ajutor și din codul sursă azd.
- Acțiunea `microsoft/ai-agent-evals` acțiune.
- Setul minim de roluri Azure. Reproducerea a folosit o identitate de dezvoltator.
- Dacă ștergerea unui agent elimină și identitatea agentului din Entra.
- Proiecte separate pentru staging și producție. Reproducerea a folosit un singur proiect pentru ambele etape.

## Surse

- [Configurarea CI/CD pentru agenți găzduiți cu Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (previzualizare)
- [Configurarea CI/CD pentru un agent găzduit](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Cum se rulează o evaluare într-o acțiune GitHub](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (previzualizare)
- [Rularea evaluărilor agenților cu azd CLI](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (previzualizare)
- [Prezentare generală a extensiei de evaluări Microsoft Foundry](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Promovarea agenților găzduiți în producție cu Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Gestionarea agenților găzduiți](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Ciclul de viață al dezvoltării agenților în Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Agenți găzduiți în Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Programul de retragere a modelelor](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Autentificarea la Azure din GitHub Actions prin OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Explorarea suportului Azure Developer CLI pentru CI/pipeline-urile CD](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Note de lansare azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Despre consolidarea securității cu OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Gestionarea mediilor pentru implementare](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Referință privind utilizarea securizată](https://docs.github.com/en/actions/reference/security/secure-use)
- [Menținerea acțiunilor la zi cu Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Utilizarea condițiilor pentru a controla execuția joburilor](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) și [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Pașii următori

- Monitorizați agentul după lansare: [Lecția 12: monitorizarea în producție](../lesson-12-production-monitoring/README.md).
- Îmbunătățiți agentul pe baza urmăririlor sale înainte de următoarea lansare: [Lecția 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Rulați activități programate cu agentul: [Lecția 10: rutine](../lesson-10-routines/README.md).
- Oferiți agentului memorie și competențe: [Lecția 14: memorie și competențe](../lesson-14-memory-and-skills/README.md).
- Revedeți implementarea propriu-zisă: [Lecția 4](../lesson-4-agentdeployment/README.md) și [Lecția 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
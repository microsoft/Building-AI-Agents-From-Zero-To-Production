# Revenirea la versiunea anterioară a unui agent găzduit

O versiune a unui agent găzduit este imuabilă, iar numerele versiunilor nu se reutilizează niciodată. Prin urmare, revenirea la o versiune anterioară este o **modificare de rutare**: care direcționează punctul final al agentului către ultima versiune funcțională. Nimic nu este recompilat sau redeployat, iar versiunea problematică rămâne disponibilă pentru diagnosticare.

> **Stare:** verificat la 10 decembrie 2026 cu azd 1.40.2 și extensia `azure.ai.agents` 1.3.1. Unele părți din îndrumările Learn pentru CI-ul agenților găzduiți/CD sunt marcate ca **(previzualizare)**, așadar, comenzile și rezultatele se pot schimba. Acest ghid de operare face parte din [Lecția 13](README.md).

## Înainte de a începe

Ai nevoie de trei lucruri:

- Numele **agentului** (câmpul `name` al serviciului din `azure.yaml`) și numele **serviciului** (cheia din `services:`). În lecție, acestea sunt `dev-onboarding` aceleași `azd ai agent` pentru ambele. Comenzile folosesc numele serviciului. azd se oprește cu `no azure.ai.agent service named '<agent-name>' found in azure.yaml` dacă îi dai un nume de agent diferit de numele serviciului. Adresele URL ale solicitărilor de mai jos folosesc numele agentului.
- Numărul **ultimei versiuni funcționale**. Rezumatul activității pentru rularea eșuată îl indică drept `Previous version`. Îl poți citi și în portalul Foundry.
- Mediul azd pentru etapa pe care o remediezi, creat cu `azd env new` sau selectat cu `azd env select <environment>`, și acreditările autentificate pentru proiect.

## 1. Fixează punctul final la versiunea funcțională

Punctul final servește cea mai nouă versiune, cu excepția cazului în care un selector de versiune indică altceva. Adaugă un selector la serviciul din `azure.yaml`. Folosește un număr literal de versiune, o singură regulă și 100% din trafic. azd nu extinde referințele `${VAR}` din acest bloc.

```yaml
services:
  dev-onboarding:
    agentEndpoint:
      versionSelector:
        versionSelectionRules:
          - type: FixedRatio
            agentVersion: "3"
            trafficPercentage: 100
```

Aplică modificarea. Aceasta nu creează o versiune nouă:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

Pasul din pipeline **Restabilește versiunea anterioară** face automat același lucru când un pas ulterior promovării eșuează și raportează un avertisment. Pasul respectiv restabilește doar versiunea anterioară. Nu șterge niciodată versiunea candidată.

## 2. Verifică ce versiune servește punctul final

Citește selectorul pentru a-l verifica. Rezultatul trebuie să indice o singură regulă, pentru versiunea funcțională, cu 100% din trafic:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Apoi confirmă cu o solicitare reală. Trimite una **fără** o sesiune, deoarece o sesiune fixată la o versiune rămâne pe acea versiune cât timp resursele de calcul ale acesteia rulează. Răspunsul indică versiunea care a răspuns în `agent_reference.version`:

**bash**

```bash
token="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv)"
curl --silent --show-error --fail-with-body --max-time 300 \
  --header @- --header 'Content-Type: application/json' \
  --data '{"input":"Reply with one short sentence."}' \
  "$FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1" \
  <<< "Authorization: Bearer $token" | jq -r '.agent_reference.version'
```

**PowerShell**

```powershell
$token = az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv
$uri = "$env:FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1"
$reply = Invoke-RestMethod -Method Post -Uri $uri -Headers @{ Authorization = "Bearer $token" } `
  -ContentType "application/json" -Body '{"input":"Reply with one short sentence."}' -TimeoutSec 300
$reply.agent_reference.version
```

În final, reia cazurile de testare rapidă în același mod ca pipeline-ul ([Pasul 2 al lecției](README.md#step-2-replay-the-smoke-cases)). Acestea nu trimit nicio versiune, deci testează ruta folosită de clienții tăi.

## 3. Înțelege cine folosește încă versiunea problematică

- **Solicitările noi** urmează punctul final, așadar ajung la versiunea funcțională imediat ce actualizarea reușește.
- **Sesiunile fixate la o versiune** continuă să ruleze pe aceasta. După expirarea perioadei de inactivitate (15 minute în mod implicit) o astfel de sesiune reia activitatea pe versiunea indicată de punctul final.

## 4. Remediază definitiv problema

Fixarea din nou a versiunii este o soluție temporară. După ce afli cauza, livrează remedierea prin pipeline:

1. Revino asupra modificării sau remediaz-o în `main`. Apoi pipeline-ul implementează o **nouă** versiune, fixează producția la versiunea activă în acel moment, testează rapid versiunea candidată și o promovează după aprobare.
2. Nu relansa rularea fluxului de lucru pentru un commit mai vechi. Primul său pas se oprește intenționat atunci când `main` există un commit mai nou, astfel încât o rulare învechită să nu poată suprascrie niciodată o versiune mai nouă.
3. Notează numărul versiunii și motivul în înregistrarea versiunii (solicitarea de extragere sau o problemă). O fixare manuală din nou a versiunii nu este salvată în git, deoarece pipeline-ul modifică `azure.yaml` doar copia din runner.

## Șterge o versiune problematică doar ca operațiune de curățare

Ștergerea unei versiuni nu înseamnă revenirea la o versiune anterioară, deoarece nu schimbă versiunea servită de punctul final. După ce punctul final este fixat în siguranță, iar versiunea nu mai este necesară, șterge doar versiunea respectivă:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Fără `--version`, comanda șterge întregul agent și toate versiunile acestuia. `--force` încheie sesiunile active și este necesară drept consimțământ când rulezi cu `--no-prompt`.

## Când ruta nu se schimbă

| Simptom | Cauză probabilă | Ce trebuie făcut |
| --- | --- | --- |
| `endpoint update` îți cere să confirmi o modificare | azd îți cere consimțământul pentru o modificare incompatibilă. `--force` omite confirmarea. | Citește mesajul, apoi transmite `--force` dacă modificarea este cea pe care o dorești. |
| `endpoint show` încă afișează versiunea problematică | Regula nu a fost salvată în `azure.yaml` citit de azd. | Verifică dacă ești în folderul agentului și dacă numele serviciului corespunde, apoi actualizează din nou. |
| Solicitările provin în continuare de la versiunea problematică | Apelantul folosește o sesiune fixată la acea versiune. | Începe o sesiune nouă sau așteaptă expirarea perioadei de inactivitate. |
| `azd ai agent show` eșuează | Citește valori pe care `azd deploy` le scrie în mediul azd, iar acest mediu încă nu conține niciuna. | Folosește `azd ai agent endpoint show`. Funcționează într-un mediu nou. |
| Pipeline-ul nu a restabilit versiunea | Eșecul s-a produs înainte de promovare, deci versiunea din producție nu a fost schimbată. | Nu trebuie să faci nimic. Verifică punctul final, ca să fii sigur. |

## Vezi și

- [Lecția 13: Livrează agenți cu CI/CD](README.md)
- [Gestionează agenții găzduiți](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Promovează agenții găzduiți în producție cu Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
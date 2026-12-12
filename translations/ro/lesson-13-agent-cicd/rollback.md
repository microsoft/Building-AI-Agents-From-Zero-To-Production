# Reveniți la o versiune anterioară a unui agent găzduit

O versiune a unui agent găzduit este imuabilă, iar numerele versiunilor nu se reutilizează niciodată. Prin urmare, revenirea la o versiune anterioară este o **schimbare de rutare**: care direcționează punctul final al agentului către ultima versiune funcțională. Nimic nu este reconstruit sau redeployed, iar versiunea cu probleme rămâne disponibilă pentru diagnosticare.

> **Stare:** verificat la 10 decembrie 2026 cu azd 1.40.2 și `azure.ai.agents` extensia 1.3.1. Unele părți din îndrumările Learn pentru CI-ul agenților găzduiți/CD sunt marcate ca **(previzualizare)**, așadar, comenzile și rezultatele se pot schimba. Acest ghid operațional face parte din [Lecția 13](README.md).

## Înainte de a începe

Aveți nevoie de trei lucruri:

- Numele **agentului** (numele `name` serviciului din `azure.yaml`) și **numele serviciului** (cheia din `services:`). În lecție, acestea sunt `dev-onboarding` pentru ambele. Comenzile `azd ai agent` folosesc numele serviciului. azd se oprește cu `no azure.ai.agent service named '<agent-name>' found in azure.yaml` dacă îi dați un nume de agent diferit de numele serviciului. Adresele URL de solicitare de mai jos folosesc numele agentului.
- Numărul **ultimei versiuni funcționale**. Rezumatul activității rulării eșuate îl indică drept `Previous version`. Îl puteți citi și în portalul Foundry.
- Mediul azd pentru etapa pe care o remediați, creat cu `azd env new` sau selectat cu `azd env select <environment>`, și acreditările de conectare pentru proiect.

## 1. Fixați punctul final la versiunea funcțională

Punctul final furnizează cea mai nouă versiune, dacă selectorul de versiune nu indică altceva. Adăugați un selector la serviciul din `azure.yaml`. Folosiți un număr de versiune literal, o singură regulă și 100% din trafic. azd nu extinde referințele `${VAR}` din acest bloc.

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

Aplicați modificarea. Aceasta nu creează o versiune nouă:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

Pasul **Restabiliți versiunea anterioară** din pipeline face automat același lucru dacă un pas de după promovare eșuează și raportează un avertisment. Acest pas doar restabilește versiunea anterioară. Nu șterge niciodată candidatul.

## 2. Verificați ce versiune furnizează punctul final

Citiți selectorul. Rezultatul trebuie să indice o singură regulă, pentru versiunea funcțională, cu 100% din trafic:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Apoi confirmați printr-o solicitare reală. Trimiteți o solicitare **fără** o sesiune, deoarece o sesiune fixată la o versiune rămâne pe acea versiune cât timp procesul ei de calcul rulează. Răspunsul indică versiunea care a răspuns în `agent_reference.version`:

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

În cele din urmă, reluați cazurile de testare rapidă în același mod ca pipeline-ul ([Pasul 2 al lecției](README.md#step-2-replay-the-smoke-cases)). Acestea nu trimit nicio versiune, așadar testează ruta pe care o folosesc clienții.

## 3. Înțelegeți cine folosește încă versiunea cu probleme

- **Solicitările noi** urmează punctul final, așadar ajung la versiunea funcțională imediat ce actualizarea reușește.
- **Sesiunile fixate la o versiune** continuă să ruleze pe aceasta. După expirarea perioadei de inactivitate (15 minute în mod implicit) o astfel de sesiune reia activitatea pe versiunea indicată de punctul final.

## 4. Remediați definitiv problema

Fixarea din nou este o soluție temporară. După ce aflați cauza, livrați remedierea prin pipeline:

1. Reveniți asupra modificării sau remediați-o în `main`. Apoi pipeline-ul implementează o **nouă** versiune, fixează producția la versiunea activă în acel moment, testează rapid candidatul și îl promovează după aprobare.
2. Nu rulați din nou fluxul de lucru pentru o rulare bazată pe un commit mai vechi. Primul pas se oprește intenționat când `main` există un commit mai nou, astfel încât o rulare învechită să nu poată suprascrie niciodată o versiune mai nouă.
3. Notați numărul versiunii și motivul în evidența versiunilor (solicitarea de extragere sau o problemă). Fixarea manuală nu este stocată în git, deoarece pipeline-ul modifică `azure.yaml` doar copia din runner.

## Ștergeți o versiune cu probleme doar ca operațiune de curățare

Ștergerea unei versiuni nu este o revenire la o versiune anterioară, deoarece nu schimbă versiunea furnizată de punctul final. După ce punctul final este fixat în siguranță și versiunea nu mai este necesară, ștergeți doar acea versiune:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Fără `--version`, comanda șterge întregul agent și toate versiunile sale. `--force` încheie sesiunile active și este necesar ca acord atunci când rulați cu `--no-prompt`.

## Dacă ruta nu se schimbă

| Simptom | Cauză probabilă | Ce trebuie făcut |
| --- | --- | --- |
| `endpoint update` vă solicită să confirmați o modificare | azd solicită acordul pentru o modificare incompatibilă. `--force` omite confirmarea. | Citiți mesajul, apoi transmiteți `--force` dacă aceasta este modificarea dorită. |
| `endpoint show` afișează în continuare versiunea cu probleme | Regula nu a fost salvată în `azure.yaml` pe care l-a citit azd. | Asigurați-vă că vă aflați în folderul agentului și că numele serviciului este corect, apoi actualizați din nou. |
| Solicitările provin în continuare de la versiunea cu probleme | Apelantul folosește o sesiune fixată la acea versiune. | Începeți o sesiune nouă sau așteptați expirarea perioadei de inactivitate. |
| `azd ai agent show` eșuează | Citește valori pe care `azd deploy` le scrie în mediul azd, iar acest mediu încă nu conține niciuna. | Folosiți `azd ai agent endpoint show`. Funcționează într-un mediu nou. |
| Pipeline-ul nu a restabilit versiunea | Eșecul s-a produs înainte de promovare, așadar versiunea din producție nu a fost schimbată. | Nu este nevoie de nicio acțiune. Verificați punctul final pentru a vă asigura. |

## Consultați și

- [Lecția 13: Livrați agenți cu CI/CD](README.md)
- [Gestionarea agenților găzduiți](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Promovați agenți găzduiți în producție cu Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
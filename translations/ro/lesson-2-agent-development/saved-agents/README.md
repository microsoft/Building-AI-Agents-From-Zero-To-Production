# Execută aceeași sarcină de integrare inițială cu două runtime-uri Foundry pentru prompturi

Un [agent de prompt salvat](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) are un nume și o versiune în proiectul tău Foundry. Foundry îi execută instrucțiunile. Acesta diferă de un exemplu DevUI din Lecția 2, în care Python orchestrează apelurile modelului, și de [agentul găzduit din Lecția 4](../../lesson-4-agentdeployment/README.md), în care Foundry execută **codul tău**.

| Încearcă acest lucru | La ce să fii atent |
| --- | --- |
| [Runtime implicit pentru prompturi](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Un agent cu versiune răspunde la o întrebare dintr-o listă de verificare. Fără container, orchestrare personalizată sau instrumente harness. |
| [harness-ul Microsoft Copilot (versiune preliminară)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Tot un agent de prompt. Poate scrie lista de verificare în spațiul de lucru gestionat și o poate citi la următoarea interacțiune. Nu este nevoie de o imagine Docker sau de un harness local. |

## 1. Creează un agent de prompt implicit

Instalează [dependințele din directorul rădăcină](../../../../requirements.txt), autentifică-te cu `az login`și copiază [`.env.example`](../../../../.env.example) în `.env` în rădăcina depozitului. Setează `FOUNDRY_PROJECT_ENDPOINT` și `FOUNDRY_MODEL` la **proiect** punctul final și **numele implementării**. Identitatea ta are nevoie de acces **Foundry User** la acel proiect.

Din directorul rădăcină al depozitului:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Caută `Created onboarding-…, version …` urmat de o listă de verificare care nu este goală. Scriptul creează un agent cu un nume unic, începe o conversație, apelează punctul final Responses al agentului și șterge conversația și agentul eșantion la ieșire. SDK-ul `allow_preview=True` activează **clientul cu acces limitat la agent**; nu activează harness-ul Copilot. Acest apel generează costuri de utilizare a modelului. Dacă întrerupi procesul înainte de curățare, șterge numai agentul eșantion afișat în Foundry.

## 2. Încearcă harness-ul Copilot gestionat (versiune preliminară publică)

Folosește un **nume nou pentru agent**: în această versiune preliminară, nu poți adăuga sau elimina harness-ul modificând o versiune existentă a agentului. Verifică mai întâi [regiunile și modelele acceptate](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) . Implementarea trebuie să accepte raționamentul și apelarea instrumentelor; implementările cu model propriu nu sunt acceptate. Această versiune preliminară nu beneficiază de un SLA pentru producție.

Folosește un **proiect de învățare existent** și o implementare de model existente. Instalează [azd și extensiile Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), autentifică-te cu `azd auth login`și deschide `managed-harness` într-un terminal. Activează versiunea preliminară pentru acel shell:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

În Bash, folosește `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Setează explicit mediul azd: acesta este separat de `.env`Python din depozit. Înlocuiește valorile substituente de mai jos cu valorile existente. Dacă `onboarding-checklist` este deja folosit, schimbă `name` serviciului în `azure.yaml` cu un nume nou înainte de implementare.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Verifică versiunea publicată: definiția sa ar trebui să aibă `kind: prompt`, `harness.type: microsoft_copilot_preview`, iar doar citirea fișierelor/și scrierea activate în setul de instrumente al harness-ului. Exemplul nu are nevoie de shell, acces web, subagenți sau de o conexiune la un instrument.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Caută operațiile asupra fișierelor în urma execuției, nu doar o afirmație că s-a scris un fișier. În rezultatul SDK, acestea sunt `function_call` elemente precum `create` și `view`, fiecare urmat de o `function_call_output`. A doua interacțiune trebuie să folosească aceeași **conversație**. O conversație nouă primește un spațiu de lucru separat și nu poate vedea fișierul; acesta nu este un spațiu de stocare durabil pentru documente. În codul SDK, folosește punctul final **Responses al agentului** și specifică o conversație pentru fiecare solicitare. Punctul final Responses la nivel de proiect nu poate fi folosit în locul acestuia.

Citirea listei de verificare înapoi ca text diferă de returnarea unui fișier descărcabil. Pentru a returna fișiere generate sau a folosi un Toolbox, **identitatea agentului** are nevoie și de rolul Foundry User în proiect; acordarea acestuia doar dezvoltatorului nu este suficientă. Acest laborator nu are nevoie de niciuna dintre aceste funcționalități.

La final, execută `azd ai agent delete` în directorul acestui exemplu. Verifică numele țintei la solicitarea de confirmare; asigură-te că **nu** ștergi proiectul partajat sau grupul de resurse. Într-un script, `--no-prompt` necesită și `--force` drept consimțământ explicit. Consultă [Folosește harness-ul Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) pentru limitele actuale privind instrumentele, fișierele, identitatea și versiunea preliminară.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
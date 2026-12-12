# Rulați aceeași activitate de integrare cu două runtime-uri Foundry pentru prompturi

Un [agent de prompt salvat](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) are un nume și o versiune în proiectul dvs. Foundry. Foundry îi execută instrucțiunile. Acesta diferă de un exemplu DevUI din Lecția 2, în care Python orchestrează apelurile către model, și de [agentul găzduit din Lecția 4](../../lesson-4-agentdeployment/README.md), în care Foundry execută **codul dvs.**.

| Încercați acest lucru | La ce să vă uitați |
| --- | --- |
| [Runtime implicit pentru prompturi](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Un agent cu versiune răspunde la o întrebare despre o listă de verificare. Fără container, orchestrare personalizată sau instrumente harness. |
| [Harness Microsoft Copilot (previzualizare)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Tot un agent de prompt. Poate scrie lista de verificare în spațiul de lucru gestionat și o poate citi la următoarea tură. Nu este nevoie de o imagine Docker sau de un harness local de rulat. |

## 1. Creați un agent de prompt implicit

Instalați [dependențele din rădăcina proiectului](../../../../requirements.txt)autentificați-vă cu `az login`și copiați [`.env.example`](../../../../.env.example) în `.env` în rădăcina depozitului. Setați `FOUNDRY_PROJECT_ENDPOINT` și `FOUNDRY_MODEL` la propriul dvs. **proiect** endpointul și **numele deploymentului**. Identitatea dvs. trebuie să aibă rolul **Foundry User** pentru acces la proiectul respectiv.

Din rădăcina depozitului:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Urmăriți apariția `Created onboarding-…, version …` urmat de o listă de verificare care nu este goală. Scriptul creează un agent cu un nume unic, începe o conversație, apelează endpointul Responses al agentului și șterge conversația și agentul demonstrativ la ieșire. SDK-ul `allow_preview=True` activează **clientul cu domeniul de aplicare al agentului**; ; nu activează harness-ul Copilot. Acest apel generează utilizare a modelului. Dacă întrerupeți procesul înainte de curățare, ștergeți din Foundry doar agentul demonstrativ indicat.

## 2. Încercați harness-ul Copilot gestionat (previzualizare publică)

Folosiți un **nume nou pentru agent**: nu puteți adăuga sau elimina harness-ul modificând versiunea unui agent existent în timpul acestei previzualizări. Verificați mai întâi [regiunile și modelele acceptate](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) . Deploymentul trebuie să accepte raționamentul și apelarea instrumentelor; deploymenturile cu model propriu nu sunt acceptate. Această previzualizare nu are un SLA de producție.

Folosiți un **proiect de învățare existent** și un deployment de model. Instalați [azd și extensiile Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions)autentificați-vă cu `azd auth login`și deschideți `managed-harness` într-un terminal. Activați previzualizarea pentru acel shell:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

În Bash, folosiți `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Setați explicit mediul azd: acesta este separat de mediul Python al depozitului `.env`. Înlocuiți substituenții de mai jos cu valorile existente. Dacă `onboarding-checklist` este deja utilizat, schimbați `name` serviciului din `azure.yaml` cu un nume nou înainte de deployment.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Verificați versiunea publicată: definiția sa ar trebui să aibă `kind: prompt`, `harness.type: microsoft_copilot_preview`, iar numai citirea fișierelor și/scrierea acestora să fie activate în setul de instrumente al harness-ului. Exemplul nu are nevoie de shell, acces web, subagenți sau o conexiune la instrumente.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Urmăriți operațiile asupra fișierelor în urma execuției răspunsului, nu doar afirmația că a fost scris un fișier. În rezultatul SDK, acestea sunt `function_call` elemente precum `create` și `view`, fiecare urmat de un `function_call_output`. A doua tură trebuie să folosească **aceeași conversație**. . O conversație nouă primește un spațiu de lucru separat și nu poate vedea fișierul; acesta nu este un spațiu de stocare durabilă a documentelor. În codul SDK, folosiți endpointul Responses al **agentului** și specificați explicit o conversație la fiecare cerere. Endpointul Responses la nivel de proiect nu este interschimbabil în acest caz.

Citirea listei de verificare înapoi sub formă de text diferă de returnarea unui fișier descărcabil. Pentru a returna fișiere generate sau a utiliza un Toolbox, **identitatea agentului** are nevoie, de asemenea, de rolul Foundry User în proiect; acordarea acestuia doar dezvoltatorului nu este suficientă. Acest laborator nu are nevoie de niciuna dintre aceste capacități.

Când ați terminat, rulați `azd ai agent delete` în directorul acestui exemplu. Verificați numele țintei la solicitarea de confirmare; **nu** ștergeți proiectul partajat sau grupul de resurse. Într-un script, `--no-prompt` este necesar și `--force` consimțământul explicit. Consultați [Utilizarea harness-ului Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) pentru limitele actuale privind instrumentele, fișierele, identitatea și previzualizarea.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
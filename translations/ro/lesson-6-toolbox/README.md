# Lecția 6: Microsoft Toolbox — instrumente guvernate pentru agenți

De la [Lecția 5](../lesson-5-hosted-agents-production/README.md) agentul găzduit rulează în
producție, cu configurația de stocare și guvernanță de care are nevoie organizația ta. Dar privește din nou
agentul din Lecția 4: fiecare instrument era **codificat direct** în `main.py` — URL-ul MCP Microsoft Learn, depozitul de vectori pentru căutarea fișierelor și așa mai departe. Funcționează pentru un singur agent. Dar
nu se **extinde** la nivelul unei
organizații cu zeci de agenți și echipe.

Această lecție prezintă **Microsoft Toolbox**: modul în care Foundry îți permite să definești un set selectat de
instrumente **o singură dată,**, să le gestionezi **centralizat**, și să le expui oricărui agent printr-un **singur
punct final guvernat**. Serviciul [Toolbox este disponibil în general](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
instrumentele individuale și integrările client pot avea un statut diferit de lansare.

## Obiective de învățare

La sfârșitul acestei lecții vei putea să:

- Explici problema proliferării instrumentelor pe care o rezolvă Toolbox.
- Descrii cum se construiesc, descoperă, utilizează și guvernează instrumentele toolbox.
- **Construiești** o versiune de toolbox cu Foundry SDK.
- **Utilizezi** un toolbox dintr-un agent local Microsoft Agent Framework printr-un singur punct final MCP.
- Folosești **versiunile** pentru a lansa modificări ale instrumentelor fără modificări de cod ale agentului sau redeploy-uri.
- Aplici **guvernanța**: RBAC, injectarea acreditărilor și politici de protecție (RAI) .

---

## Cerințe preliminare

1. Ai parcurs [Lecția 4](../lesson-4-agentdeployment/README.md) și, de preferință,
   [Lecția 5](../lesson-5-hosted-agents-production/README.md).
2. Un proiect **Microsoft Foundry** cu permisiunea de a crea și gestiona resurse toolbox.
3. **Azure CLI** autentificat: `az login`. Exemplul solicită tokenuri pentru
   `https://ai.azure.com/.default` folosind identitatea ta de dezvoltator.
4. **Python 3.12+** cu dependențele cursului instalate (`python -m pip install -r requirements.txt`
   din rădăcina depozitului).
5. O implementare de model (de exemplu `gpt-5.1`). În rădăcina depozitului `.env`, setează `FOUNDRY_PROJECT_ENDPOINT`
   la punctul final al proiectului și `FOUNDRY_MODEL` la numele **implementării**.

---

## 1. Problema: proliferarea instrumentelor

Un singur agent poate depinde de multe instrumente — API-uri REST, servere MCP, conectori și fluxuri — fiecare
cu propriul model de autentificare și propria echipă responsabilă. Pe măsură ce extinzi utilizarea la nivelul unei organizații:

- Echipele **reimplementează aceleași instrumente** în mod independent.
- **Acreditările sunt duplicate** între agenți și depozite.
- **Guvernanța devine inconsistentă** — fiecare agent aplică (sau ignoră) politica în mod independent.
- Există **puțină vizibilitate** asupra instrumentelor existente și a celor care le folosesc.

Dezvoltatorii se blochează — nu pentru că modelele nu sunt capabile, ci pentru că **integrarea instrumentelor devine
blocajul**.

```mermaid
flowchart LR
    subgraph BEFORE["❌ Without Toolbox"]
        A1[Agent A] --> W1[Web API + creds]
        A1 --> M1[MCP server + creds]
        A2[Agent B] --> W2[Web API + creds again]
        A2 --> S1[AI Search + creds]
        A3[Agent C] --> M2[MCP server + creds again]
    end

    subgraph AFTER["✅ With Toolbox"]
        B1[Agent A] --> TB
        B2[Agent B] --> TB
        B3[Agent C] --> TB
        TB["Toolbox<br/>(single MCP endpoint)"] --> T1[Web Search]
        TB --> T2[MCP server]
        TB --> T3[Azure AI Search]
        TB -.governed by default.-> G[(Credentials · Policy · Observability)]
    end
```

Întreprinderile au deja infrastructura — gateway-uri, seifuri de acreditări, politici, observabilitate.
Ce lipsea era o experiență de dezvoltare care să o împacheteze într-un element **reutilizabil,
ușor de descoperit și guvernat în mod implicit**. Acesta este Toolbox.

---

## 2. Ce este un Toolbox

Un **Toolbox** este o **resursă Foundry gestionată**. Definești o singură dată un set selectat de instrumente, le gestionezi
centralizat în Foundry și le expui prin **un singur punct final compatibil cu MCP** pe care orice
agent îl poate utiliza. În timpul execuției, platforma gestionează **injectarea acreditărilor, reîmprospătarea tokenurilor și
aplicarea politicilor de întreprindere**.

Deoarece un toolbox este o resursă gestionată, poți adăuga, elimina sau reconfigura instrumente **fără să
modifici codul agentului** — agentul se conectează întotdeauna la același punct final.

Prezentarea generală [Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
descrie patru moduri de a lucra cu instrumentele:

| Componentă | Ce permite |
|--------|-----------------|
| **Construire** | Selectează instrumente, configurează conexiunile acestora și publică o versiune. |
| **Descoperire** | Folosește căutarea instrumentelor pentru a găsi instrumente relevante fără a lista fiecare definiție în fiecare solicitare către model. |
| **Utilizare** | Conectează un agent la un singur punct final compatibil cu MCP pentru a descoperi și apela instrumente. |
| **Guvernanță** | Gestionează centralizat accesul, politicile și promovarea versiunilor. |

Suprafața de utilizare este **deschisă:**: orice runtime sau client compatibil cu MCP poate utiliza un toolbox —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio sau
cod personalizat.

Toolbox-urile sunt partajate între tipurile de agenți, nu sunt rezervate agenților găzduiți.
Un agent cu prompt care folosește harness-ul Microsoft Copilot **(în versiune preliminară)** poate apela un toolbox, dar propria sa
identitate de instanță are nevoie de rolul **Foundry User** în proiect, separat de rolul utilizatorului tău.
Atribuie acest rol numai după ce agentul există; consultă
[cerințele preliminare privind identitatea harness-ului](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Tipuri de instrumente pe care le poate conține un toolbox

Căutare web · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-la-agent
(A2A)** · Fabric IQ · Căutare instrumente · Work IQ · Automatizarea browserului · Referințe la competențe (în versiune preliminară), precum și o
**barieră de protecție (RAI) politică** aplicată la nivelul toolbox-ului.

> **Sfat:** Folosește nume distincte și descrieri clare, astfel încât modelul să poată distinge instrumente similare.
> Consultă [ghidul toolbox-ului](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> pentru informații despre compatibilitatea cu instrumentele, regiunile, modelele și clienții.

---

## 3. Construiește un toolbox

Cu `azure-ai-projects` pachetul cursului, folosește `project.toolboxes.create_version` și o clasă de instrument specifică toolbox-ului. Exemplul următor publică o versiune care conține căutarea în documentația Microsoft Learn, disponibilă doar pentru citire.
Căutare în documentația Microsoft Learn.
Executarea acestuia scrie în proiectul tău Foundry **Dacă deja**. ai un toolbox, omite acest pas și folosește punctul final pentru consumatori.
Serverul public MCP Learn nu necesită acreditări în serviciul din aval. Pentru un server protejat,

```python
import os

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPToolboxTool
from azure.identity import AzureCliCredential
from dotenv import load_dotenv

load_dotenv()
with AzureCliCredential() as credential, AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential
) as project:
    version = project.toolboxes.create_version(
        name="agent-tools",
        tools=[
            MCPToolboxTool(
                server_label="learn",
                server_url="https://learn.microsoft.com/api/mcp",
                allowed_tools=["microsoft_docs_search"],
                require_approval="always",
            )
        ],
    )
    print(version.name, version.version)
```

configurează o
conexiune **Foundry** și fă referire la aceasta prin `project_connection_id`; nu pune o cheie API
în agentul tău. Poți gestiona toolbox-urile și cu API-ul REST, `azd`, sau cu Foundry Toolkit.

---

## 4. Utilizează un toolbox din agentul tău

Un toolbox expune un **punct final MCP**. Există două modele:

| Rol | Punct final | Când se folosește |
|------|----------|-------------|
| **Consumator de toolbox** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Conectează agenți. Oferă întotdeauna **versiunea implicită**. |
| **Dezvoltator de toolbox** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Testează o anumită versiune înainte de a o promova. |

> **Conectează agenții la punctul final pentru *consumatori* Deoarece oferă întotdeauna versiunea implicită, poți.** promova versiuni noi
> fără a modifica codul agentului sau a-l redeplasa **Conectează agentul local**.

### folosește

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) , furnizat de pachetul `FoundryToolbox`în versiune preliminară
. Spre deosebire de un instrument MCP găzduit și apelat de serviciul modelului, `agent-framework-foundry-hosting` acest adaptor rulează în procesul agentului tău. Autentifică
atât **descoperirea instrumentelor, cât și apelurile către instrumente** și transformă setările de aprobare pentru fiecare instrument din toolbox în solicitări de aprobare Agent Framework.
Setează aceste variabile în rădăcina depozitului

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

. Folosește punctul final HTTPS de încredere al propriului toolbox: `.env`adaptorul trimite un token bearer Foundry către acel URL.
Verifică mai întâi

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Folosește un client MCP autentificat cu punctul final specific versiunii.** și **pentru a inspecta numele instrumentelor. Listarea confirmă descoperirea, nu accesul la serviciile din aval: testează un** apel de instrument doar pentru citire înainte de a promova versiunea.
> `tools/list` Rulează exemplul de utilizare
> Din rădăcina depozitului:

### Deschide URL-ul DevUI local afișat pentru portul

Dacă ți se solicită, folosește tokenul DevUI afișat în

```bash
python lesson-6-toolbox/toolbox_agent.py
```

terminal; acesta este valabil numai pentru această sesiune locală. Pentru exemplul de mai sus, solicită „Caută în Microsoft **8096**. Learn condițiile preliminare pentru un toolbox Foundry.” Verifică numele și argumentele instrumentului înainte de
a aproba căutarea. Dacă descoperirea sau apelul returnează
sau
, verifică ce identitate accesează toolbox-ul și, separat, ce conexiune accesează serviciul din aval. `401` Pentru a verifica configurația exemplului `403`fără Azure,
rulează

Acesta folosește un server MCP cu loopback și un token sintetic, nu un proiect Foundry. **Pentru a verifica configurarea exemplului**, fără Azure, rulează `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Folosește un server MCP cu loopback și un token sintetic, nu un proiect Foundry.

---

## 5. Controlul versiunilor: lansează în siguranță modificări ale instrumentelor

Versiunile Toolbox îți oferă control explicit asupra momentului în care intră în vigoare modificările:

1. **Creează** o versiune nouă de toolbox cu setul actualizat de instrumente.
2. **Testeaz-o** folosind punctul final specific versiunii pentru (dezvoltatori) .
3. **Promoveaz-o** la `default_version` când ești gata.

Fiecare agent conectat la punctul final pentru **consumatori** preia automat versiunea promovată — **fără
modificări de cod și fără redeploy**. (Prima versiune pe care o creezi este promovată automat la versiunea implicită.)

Acesta este echivalentul guvernanței instrumentelor cu o implementare albastră/și verde: validezi o modificare în izolare,
apoi schimbi versiunea implicită pentru toți consumatorii deodată.

---

## 6. Guvernanță: cum îmbunătățește Toolbox controlul

Toolbox este **guvernat în mod implicit**. Mecanismele de guvernanță pe care trebuie să le cunoști:

- **RBAC.** Acordă rolul **Foundry User** în proiectul toolbox-ului **dezvoltatorului** care
  gestionează versiunile și, pentru fluxurile OAuth, fiecărui **utilizator final** a cărui identitate este intermediată.
  Agenții cu prompt au nevoie de această atribuire și pentru propria identitate de instanță. Pentru agenții găzduiți,
  verifică identitatea apelantă și cerințele de autentificare ale conexiunii, în loc să presupui
  că permisiunile tale de dezvoltator se aplică și în runtime.
- **Acreditări centralizate.** Acreditările instrumentelor sunt păstrate în **conexiunile**, Foundry, nu în codul agentului
  sau în `.env` fișiere. Platforma le injectează și reîmprospătează tokenurile în timpul execuției.
- **Bariere de protecție (Politica RAI).** Atașează o politică de inteligență artificială responsabilă, cu nume, unei versiuni de toolbox prin
  `policies.rai_config.rai_policy_name`. Aceasta rulează la **nivelul toolbox-ului**, independent de orice
  filtru de conținut la nivel de model, verificând intrările și ieșirile instrumentelor.
- **Aprobarea MCP.** `tools/list` raportează politica aplicată fiecărui instrument. Punctul final toolbox **nu**
  blochează `tools/call` apelurile `require_approval="always"`: **runtime-ul agentului** trebuie să se oprească și să aștepte
  decizia utilizatorului înainte de fiecare apel. Nu suprascrie politica de metadate a adaptorului cu opțiunea generală „nu solicita niciodată”. Consultă
  Aplicarea aprobării instrumentelor [Rețelistică privată](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Toolbox acceptă configurații de rețea virtuală pentru întreprinderile care.** își mențin traficul în interiorul rețelei.
  Vizibilitate
- **Deoarece instrumentele sunt catalogate centralizat, ai în sfârșit un inventar al elementelor care.** există și al utilizatorilor acestora.
  Exerciții practice

---

## Refactorizează Lecția 4

1. **Agentul din Lecția 4 codifică direct instrumentul MCP Microsoft Learn. Schițează cum ai.** muta instrumentul într-un
   toolbox și ai redirecționa `agent-tools` către punctul final pentru consumatori al toolbox-ului `main.py` . Ce se schimbă în
   ? Ce nu mai este păstrat acolo? `main.py`Proiectează o actualizare de versiune
2. **Trebuie să adaugi un instrument Căutare web într-un toolbox activ folosit de cinci.** agenți. Descrie secvența creare → testare → promovare și explică de ce niciunul dintre cei cinci agenți
   nu trebuie redeplasat.
   Alege identitățile de autentificare
3. **Pentru un agent găzduit care apelează un instrument MCP bazat pe OAuth printr-un.** toolbox, enumeră identitățile care au nevoie de rolul
   Foundry User **și explică de ce.** Amplasarea barierei de protecție
4. **Explică diferența dintre un filtru de conținut la nivel de model și o.** barieră de protecție toolbox și oferă un scenariu în care ai nevoie în mod special de bariera de protecție toolbox.
   Legat de: competențe

---

## Un toolbox partajează

instrumente **acțiuni pe care le poate apela un agent** (. O)competență **partajează** instrucțiuni **un pachet versionat de cunoștințe pe care agentul îl urmează** (Lecția 14). [în versiune preliminară](../lesson-14-memory-and-skills/README.md) (compară cele două și arată cum se creează și se versionează o competență.) Resurse

---

## Creează, testează și implementează un toolbox în Foundry

- [Catalog de instrumente — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Microsoft Agent Framework — furnizor Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [instrumente (Prezentarea generală a barierelor de protecție)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Începe să folosești Foundry în VS Code](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Foundry Toolkit (Model Context Protocol)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Prezentarea generală a Foundry Agent Service](https://modelcontextprotocol.io/)
- [Agenți cu prompt în Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Folosește harness-ul Microsoft Copilot cu agenți cu prompt](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [în versiune preliminară (Anunțul Microsoft Copilot harness și reziliența agenților găzduiți)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Agenți bazați pe Microsoft Copilot harness în Copilot Studio](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenți bazați pe Microsoft Copilot harness în Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparați agenții declarativi și agenții cu motor personalizat pentru Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrarea Microsoft Agent Framework cu Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Anterior:** [Lecția 5 — Agenți găzduiți pentru producție](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Următorul:** [Lecția 7 — Multi-Agent & A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
# Lecția 6: Microsoft Toolbox — Instrumente guvernate pentru agenți

De la [Lecția 5](../lesson-5-hosted-agents-production/README.md) agentul găzduit rulează în
producție, cu configurația de stocare și guvernanță de care are nevoie organizația ta. Dar uită-te la
agentul din Lecția 4: fiecare instrument era **codificat direct** în `main.py` — URL-ul Microsoft Learn MCP,
magazinul vectorial pentru căutarea în fișiere și așa mai departe. Este potrivit pentru un singur agent. Dar **nu** se scalează la o
organizație cu zeci de agenți și echipe.

Această lecție introduce **Microsoft Toolbox**: modalitatea prin care Foundry îți permite să definești un set atent selectat de
instrumente **o singură dată**, să le gestionezi **centralizat**, și să le expui oricărui agent printr-un **singur
punct final guvernat**. Serviciul [Toolbox este disponibil în general](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
instrumentele individuale și integrările cu clienții pot avea un statut de lansare diferit.

## Obiective de învățare

La sfârșitul acestei lecții vei putea să:

- Explici problema proliferării instrumentelor pe care o rezolvă Toolbox.
- Descrii cum să creezi, să descoperi, să utilizezi și să guvernezi instrumentele toolbox.
- **Creezi** o versiune de toolbox cu Foundry SDK.
- **Utilizezi** un toolbox de la un agent local Microsoft Agent Framework printr-un singur punct final MCP.
- Folosești **gestionarea versiunilor** pentru a lansa modificări ale instrumentelor fără schimbări de cod sau redeployări ale agentului.
- Aplici **guvernanța**: RBAC, injectarea acreditărilor și politici de control (RAI) .

---

## Cerințe preliminare

1. Ai parcurs [Lecția 4](../lesson-4-agentdeployment/README.md) și, ideal,
   [Lecția 5](../lesson-5-hosted-agents-production/README.md).
2. Un **proiect Microsoft Foundry** cu permisiunea de a crea și gestiona resurse toolbox.
3. **Azure CLI** autentificat: `az login`. Exemplul solicită tokenuri pentru
   `https://ai.azure.com/.default` folosind identitatea ta de dezvoltator.
4. **Python 3.12+** cu dependențele cursului instalate (`python -m pip install -r requirements.txt`
   din rădăcina depozitului).
5. O implementare de model (de exemplu `gpt-5.1`). În rădăcină, `.env`setează `FOUNDRY_PROJECT_ENDPOINT`
   la punctul final al proiectului și `FOUNDRY_MODEL` la numele **implementării**.

---

## 1. Problema: proliferarea instrumentelor

Un singur agent poate depinde de multe instrumente — API-uri REST, servere MCP, conectori și fluxuri — fiecare
cu propriul model de autentificare și propria echipă responsabilă. Pe măsură ce extinzi utilizarea în organizație:

- Echipele **reimplementează aceleași instrumente** în mod independent.
- **Acreditările se duplică** între agenți și depozite.
- **Guvernanța devine neuniformă** — fiecare agent aplică (sau ignoră) politicile pe cont propriu.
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
Ce lipsea era o experiență pentru dezvoltatori care să le împacheteze într-un instrument **reutilizabil,
ușor de descoperit și guvernat în mod implicit**. Acesta este Toolbox.

---

## 2. Ce este un Toolbox

Un **Toolbox** este o **resursă Foundry gestionată**. Definești o singură dată un set atent selectat de instrumente, le gestionezi
centralizat în Foundry și le expui printr-un **singur punct final compatibil MCP** pe care orice
agent îl poate utiliza. În timpul execuției, platforma gestionează **injectarea acreditărilor, reîmprospătarea tokenurilor și
aplicarea politicilor la nivel de întreprindere**.

Deoarece un toolbox este o resursă gestionată, poți adăuga, elimina sau reconfigura instrumente **fără să
modifici codul agentului** — agentul se conectează întotdeauna la același punct final.

Prezentarea generală a [Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
descrie patru moduri de a lucra cu instrumentele:

| Rol | Ce permite |
|--------|-----------------|
| **Creare** | Selectează instrumente, configurează conexiunile acestora și publică o versiune. |
| **Descoperire** | Folosește căutarea de instrumente pentru a găsi instrumente relevante fără să enumeri fiecare definiție în fiecare solicitare către model. |
| **Utilizare** | Conectează un agent la un singur punct final compatibil MCP pentru a descoperi și apela instrumente. |
| **Guvernanță** | Gestionează centralizat accesul, politicile și promovarea versiunilor. |

Suprafața de utilizare este **deschisă**: orice client sau mediu de execuție compatibil MCP poate folosi un toolbox —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio sau
cod personalizat.

Toolbox-urile sunt partajate între tipurile de agenți, nu sunt rezervate agenților găzduiți.
Un agent prompt care folosește Microsoft Copilot harness **(în previzualizare)** poate apela un toolbox, dar propria sa
identitate de instanță are nevoie de rolul **Foundry User** în proiect, separat de rolul tău de utilizator.
Atribuie rolul doar după ce agentul există; consultă
[cerințele preliminare pentru identitatea harness](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Tipuri de instrumente pe care le poate conține un toolbox

Căutare web · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-la-agent
(A2A)** · Fabric IQ · Căutare de instrumente · Work IQ · Automatizare browser · Referințe la competențe (în previzualizare), plus o
**politică (RAI) de control** aplicată la nivelul toolbox-ului.

> **Sfat:** Folosește nume distincte și descrieri clare, astfel încât modelul să poată deosebi instrumentele similare.
> Consultă [ghidul toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> pentru informații despre compatibilitatea instrumentelor, regiunilor, modelelor și clienților.

---

## 3. Creează un toolbox

Cu `azure-ai-projects` pachetul cursului, folosește `project.toolboxes.create_version` și o clasă de instrument specifică toolbox-ului. Exemplul următor publică o versiune care conține căutarea doar în citire a documentației
Microsoft Learn.
Rularea acestuia scrie în proiectul tău Foundry. **Dacă ai deja**. un toolbox, sari peste acest pas și folosește punctul final de consum al acestuia.
Serverul public Microsoft Learn MCP nu necesită acreditări pentru serviciul din aval. Pentru un server protejat,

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
conexiune Foundry **și fă referire la aceasta prin** ; nu introduce o cheie API `project_connection_id`în agent. Poți gestiona toolbox-urile și cu REST API,
, sau cu Foundry Toolkit. `azd`4. Utilizează un toolbox de la agentul tău

---

## Un toolbox expune un

punct final MCP **. Există două modele:**. Rol

| Punct final | Când se folosește | Consumator de toolbox |
|------|----------|-------------|
| **Conectează agenți. Furnizează întotdeauna** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | versiunea implicită **Dezvoltator de toolbox**. |
| **Testează o anumită versiune înainte de a o promova.** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Conectează agenții la punctul final al |

> **consumatorului *Deoarece furnizează întotdeauna versiunea implicită, poți* promova versiuni noi.** fără să modifici codul agentului sau să îl redeployezi
> Conectează agentul local **folosește**.

### , furnizat de pachetul

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) prelansare `FoundryToolbox`. Spre deosebire de un instrument MCP găzduit și invocat de serviciul de model,
acest adaptor rulează în procesul agentului tău. Autentifică `agent-framework-foundry-hosting` atât
descoperirea instrumentelor, cât și apelurile către acestea **și mapează setările de aprobare per instrument ale toolbox-ului la solicitările de aprobare din Agent Framework.** Setează aceste variabile în rădăcina fișierului
. Folosește punctul final HTTPS de încredere al propriului toolbox:

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

adaptorul trimite un token purtător Foundry către URL-ul respectiv. `.env`Verifică mai întâi
Folosește un client MCP autentificat cu punctul final specific

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **versiunii.** și **pentru a inspecta numele instrumentelor. Enumerarea confirmă descoperirea, nu accesul la serviciul din aval: testează un apel de instrument** doar în citire înainte de a promova versiunea.
> `tools/list` Rulează exemplul de utilizare
> Din rădăcina depozitului:

### Deschide URL-ul DevUI local afișat pentru portul

Dacă ți se solicită, folosește tokenul DevUI afișat în

```bash
python lesson-6-toolbox/toolbox_agent.py
```

terminal; acesta este valabil doar pentru această sesiune locală. Pentru exemplul de mai sus, întreabă „Caută în Microsoft **8096**. Learn condițiile preliminare pentru un toolbox Foundry.” Verifică numele instrumentului și argumentele înainte de
a aproba căutarea. Dacă descoperirea sau apelul returnează
sau
, verifică ce identitate `401` accesează toolbox-ul și, separat, ce conexiune accesează serviciul din aval. `403`Pentru a verifica configurarea exemplului
fără Azure,

rulează **Acesta folosește un server MCP loopback și un token sintetic, nu un proiect Foundry.**, 5. Gestionarea versiunilor: lansează modificări ale instrumentelor în siguranță `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Gestionarea versiunilor Toolbox îți oferă control explicit asupra momentului în care intră în vigoare modificările:

---

## Creează

o versiune nouă de toolbox cu setul de instrumente actualizat.

1. **Testeaz-o** folosind punctul final
2. **pentru dezvoltatori** specific versiunii. (Promoveaz-o) în
3. **când ești gata.** Fiecare agent conectat la punctul final al `default_version` consumatorului

preia automat versiunea promovată — **fără** modificări de cod și fără redeployare **Prima versiune pe care o creezi este promovată automat la versiunea implicită.
Aceasta este echivalentul pentru guvernanța instrumentelor al unei implementări blue**. (green: validezi o modificare izolat,)

apoi schimbi versiunea implicită pentru toți consumatorii deodată./6. Guvernanța: cum îmbunătățește Toolbox controlul
Toolbox este

---

## guvernat în mod implicit

Pârghiile de guvernanță pe care trebuie să le cunoști: **RBAC**. Acordă rolul

- **Foundry User.** în proiectul toolbox-ului **dezvoltatorului** care **gestionează versiunile și, pentru fluxurile OAuth, fiecărui** utilizator final
  a cărui identitate este folosită ca intermediar. **Agenții prompt au nevoie de această atribuire și pentru propria identitate de instanță. Pentru agenții găzduiți,** verifică identitatea apelantă și cerințele de autentificare ale conexiunii, în loc să presupui că
  permisiunile tale de dezvoltator se aplică și în timpul execuției.
  Acreditări centralizate
  Acreditările instrumentelor se află în
- **conexiunile.** Foundry, **nu în codul agentului**, sau în
  fișiere. Platforma le injectează și reîmprospătează tokenurile în timpul execuției. `.env` Controale
- **politica RAI (Atașează o politică numită de inteligență artificială responsabilă unei versiuni de toolbox prin).** . Aceasta rulează la
  `policies.rai_config.rai_policy_name`nivelul toolbox-ului **independent de orice**, filtru de conținut la nivel de model, examinând intrările și ieșirile instrumentelor.
  Aprobarea MCP
- **raportează politica per instrument. Punctul final al toolbox-ului.** `tools/list` nu **blochează**
  apelurile către instrumente `tools/call` pentru `require_approval="always"`: mediul de execuție al **agentului** trebuie să se oprească și să aștepte
  decizia utilizatorului înainte de fiecare apel. Nu suprascrie politica de metadate a adaptorului cu „nu solicita niciodată aprobare” pentru toate cazurile. Consultă
  Aplicarea aprobării pentru instrumente [Rețelistică privată](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Toolbox acceptă configurații de rețea virtuală pentru întreprinderile care.** păstrează traficul în interiorul rețelei lor.
  Vizibilitate
- **Deoarece instrumentele sunt catalogate centralizat, în sfârșit poți vedea ce.** există și cine le utilizează.
  Exerciții practice

---

## Refactorizează Lecția 4

1. **Agentul din Lecția 4 codifică direct instrumentul Microsoft Learn MCP. Schițează cum ai.** muta instrumentul într-un
   toolbox și ai redirecționa `agent-tools` către punctul final de consum al toolbox-ului. Ce se schimbă în `main.py` ? Ce nu mai este inclus acolo?
   Proiectează o actualizare de versiune `main.py`Trebuie să adaugi un instrument de căutare web într-un toolbox activ folosit de cinci
2. **agenți. Descrie secvența creare → testare → promovare și explică de ce nu este nevoie să redeployezi niciunul dintre cei cinci agenți..** Alege identitățile de autentificare
   Pentru un agent găzduit care apelează un instrument MCP bazat pe OAuth printr-un
   toolbox, enumeră identitățile care au nevoie de rolul
3. **Foundry User.** și explică de ce.
   Amplasarea controalelor **Explică diferența dintre un filtru de conținut la nivel de model și un** control toolbox și oferă un scenariu în care ai nevoie în mod special de controlul toolbox.
4. **Asociat: competențe.** Un toolbox partajează
   instrumente

---

## lucruri pe care un agent le poate apela

. O **competență** (partajează)instrucțiuni **un pachet de cunoștințe cu versiuni, pe care îl urmează un agent** Lecția 14 **în previzualizare** (compară cele două și arată cum să creezi și să gestionezi versiunile unei competențe.). [Resurse](../lesson-14-memory-and-skills/README.md) (Creează, testează și implementează un toolbox în Foundry) Catalog de instrumente — Foundry Agent Service

---

## Microsoft Agent Framework — furnizorul Microsoft Foundry

- [instrumente](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Prezentare generală a controalelor](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Începe să folosești Foundry în VS Code (Foundry Toolkit)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Model Context Protocol](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Prezentare generală a Foundry Agent Service (Agenți prompt în Foundry Agent Service)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Folosește Microsoft Copilot harness cu agenți prompt](https://modelcontextprotocol.io/)
- [în previzualizare](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Anunț Microsoft Copilot harness și reziliența agenților găzduiți](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Agenți susținuți de Microsoft Copilot harness în Copilot Studio (Agenți bazați pe Microsoft Copilot harness în Copilot Studio)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenți bazați pe Microsoft Copilot harness în Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparați agenții cu motor declarativ și personalizat pentru Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrarea Microsoft Agent Framework cu Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Anterior:** [Lecția 5 — Agenți găzduiți pentru producție](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Următorul:** [Lecția 7 — Multi-agent și A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
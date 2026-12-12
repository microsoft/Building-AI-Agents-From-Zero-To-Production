# Lekcija 6: Microsoft Toolbox — upravljana orodja za agente

Avtor [Lekcija 5](../lesson-5-hosted-agents-production/README.md) vaš gostovani agent deluje v
produkciji s konfiguracijo shranjevanja in upravljanja, ki jo potrebuje vaša organizacija. Toda poglejte agenta iz
4. lekcije: vsako orodje je bilo **trdo kodirano** v `main.py` — URL MCP za Microsoft Learn,
vektorsko shrambo za iskanje datotek in tako naprej. To deluje za enega agenta. Vendar se **ne** razširi na
organizacijo z več deset agenti in ekipami.

V tej lekciji predstavljamo **Microsoft Toolbox,**: način, kako vam Foundry omogoča, da določite izbran nabor
orodij **enkrat,**, jih upravljate **centralno**, in jih prek **ene same,
upravljane končne točke izpostavite kateremu koli agentu.**. Storitev [Toolbox je splošno razpoložljiva](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
stanje izdaje posameznih orodij in integracij odjemalcev pa se lahko razlikuje.

## Cilji učenja

Ob koncu te lekcije boste znali:

- Pojasniti težavo s preobiljem orodij, ki jo rešuje Toolbox.
- Opisati, kako graditi, odkrivati, uporabljati in upravljati orodja toolboxa.
- **Zgraditi** različico toolboxa s SDK-jem Foundry.
- **Uporabiti** toolbox iz lokalnega agenta Microsoft Agent Framework prek ene končne točke MCP.
- Uporabiti **različice** za uvedbo sprememb orodij brez sprememb kode agenta ali ponovne uvedbe.
- Uveljaviti **upravljanje**: z RBAC, vstavljanjem poverilnic in pravilnikom (RAI) .

---

## Zahteve

1. Opravljena [4. lekcija](../lesson-4-agentdeployment/README.md) in po možnosti
   [5. lekcija](../lesson-5-hosted-agents-production/README.md).
2. Projekt **Microsoft Foundry** z dovoljenjem za ustvarjanje virov toolboxa in upravljanje z njimi.
3. **Azure CLI** z opravljeno avtentikacijo: `az login`. Vzorčna koda zahteva žetone za
   `https://ai.azure.com/.default` z uporabo vaše identitete razvijalca.
4. **Python 3.12+** z nameščenimi odvisnostmi tečaja (`python -m pip install -r requirements.txt`
   iz korenske mape repozitorija).
5. Uvedba modela (na primer `gpt-5.1`). V korenski mapi `.env`nastavite `FOUNDRY_PROJECT_ENDPOINT`
   na končno točko svojega projekta in `FOUNDRY_MODEL` na **ime uvedenega modela**.

---

## 1. Težava: preobilje orodij

En sam agent je lahko odvisen od številnih orodij — API-jev REST, strežnikov MCP, povezovalnikov in potekov — pri čemer ima vsako
svoj model avtentikacije in ekipo, ki zanj skrbi. Ko se organizacija širi:

- Ekipe **znova implementirajo ista orodja** vsaka zase.
- **Poverilnice se podvajajo** med agenti in repozitoriji.
- **Upravljanje postane nedosledno** — vsak agent sam uveljavlja pravilnik (ali pa ga pozabi) .
- Razvijalci imajo **slab pregled** nad tem, katera orodja obstajajo in kdo jih uporablja.

Razvijalci obtičijo — ne zato, ker modeli ne bi bili zmogljivi, temveč ker **integracija orodij postane
ozko grlo.**.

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

Podjetja že imajo infrastrukturo — prehode, shrambe poverilnic, pravilnike in opazljivost.
Manjka pa razvijalska izkušnja, ki bi vse to združila v nekaj **za ponovno uporabo,
kar je mogoče odkriti in je privzeto upravljano.**. To je Toolbox.

---

## 2. Kaj je Toolbox

» **Toolbox** « je **upravljan vir Foundry.**. Enkrat določite izbran nabor orodij, jih upravljate
centralno v Foundryju in jih izpostavite prek **ene končne točke, združljive z MCP,** ki jo lahko uporablja kateri koli
agent. Med izvajanjem platforma poskrbi za **vstavljanje poverilnic, osveževanje žetonov in
uveljavljanje pravilnikov za podjetja.**.

Ker je toolbox upravljan vir, lahko dodajate, odstranjujete ali znova konfigurirate orodja **ne da bi
spreminjali kodo agenta** — agent se vedno poveže z isto končno točko.

Pregled [Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
opisuje štiri načine dela z orodji:

| Steber | Kaj omogoča |
|--------|-----------------|
| **Gradnja** | Izberite orodja, konfigurirajte njihove povezave in objavite različico. |
| **Odkrivanje** | Z iskanjem orodij poiščite ustrezna orodja, ne da bi morali v vsaki zahtevi modelu navesti vse definicije. |
| **Uporaba** | Povežite agenta z eno končno točko, združljivo z MCP, da odkriva orodja in jih kliče. |
| **Upravljanje** | Centralno upravljajte dostop, pravilnike in uveljavljanje različic. |

Površina za uporabo je **odprta:**: toolbox lahko uporablja kateri koli izvajalni sistem ali odjemalec, združljiv z MCP —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio ali
koda po meri.

Toolboxi so na voljo različnim vrstam agentov in niso namenjeni samo gostovanim agentom.
Agent s pozivom, ki uporablja ogrodje Microsoft Copilot, **(v predogledu)** lahko kliče toolbox, vendar mora njegova lastna
identiteta primerka imeti v projektu vlogo **Foundry User,** ločeno od vloge vašega uporabnika.
To vlogo dodelite šele, ko agent obstaja; glejte
[predpogoje za identiteto ogrodja](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Vrste orodij, ki jih lahko vsebuje toolbox

Spletno iskanje · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-to-Agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · reference veščin (v predogledu), pa tudi
**pravilnik (RAI) Guardrail,** uveljavljen na ravni toolboxa.

> **Nasvet:** Uporabite različna imena in jasne opise, da bo model lahko razlikoval podobna orodja.
> Za informacije o podpori za posamezna orodja, regije, modele in odjemalce glejte [vodnik za toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> .

---

## 3. Ustvarjanje toolboxa

S paketom iz tečaja `azure-ai-projects` uporabite `project.toolboxes.create_version` in razred orodij, namenjen toolboxu. Naslednji primer objavi različico, ki vsebuje iskanje dokumentacije Microsoft Learn samo za branje.
Microsoft Learn
Iskanje dokumentacije **Z zagonom se v vaš projekt Foundry zapišejo podatki.**. Če že
imate toolbox, preskočite ta korak in uporabite njegovo končno točko za odjemalce.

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

Javni strežnik MCP za Learn ne potrebuje poverilnic za nadaljnjo storitev. Za zaščiten strežnik
konfigurirajte povezavo Foundry **in se sklicujte nanjo z** ; ključa API ne vstavljajte v agenta. Toolboxe lahko upravljate tudi z REST API-jem, `project_connection_id`, ali s Foundry Toolkitom.
ali s Foundry Toolkitom. `azd`ali s Foundry Toolkitom.

---

## 4. Uporaba toolboxa v agentu

Toolbox izpostavi **končno točko MCP.**. Na voljo sta dva načina:

| Vloga | Končna točka | Kdaj uporabiti |
|------|----------|-------------|
| **Uporabnik toolboxa** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Povežite agente. Vedno ponuja **privzeto različico.**. |
| **Razvijalec toolboxa** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Pred uveljavitvijo preizkusite določeno različico. |

> **Agente povežite s *končno točko za* odjemalce..** Ker vedno ponuja privzeto različico, lahko
> uveljavite nove različice **brez spreminjanja kode agenta ali ponovne uvedbe.**.

### Povežite lokalnega agenta

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) uporablja `FoundryToolbox`, ki ga zagotavlja paket
predizdaje `agent-framework-foundry-hosting` . Za razliko od gostovanega orodja MCP, ki ga prikliče storitev modela,
ta adapter deluje v procesu vašega agenta. Avtenticira **tako** odkrivanje orodij kot klice orodij
ter nastavitve odobritve za posamezna orodja v toolboxu preslika v zahteve za odobritev Agent Frameworka.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Te spremenljivke nastavite v korenski mapi `.env`. Uporabite zaupanja vredno končno točko HTTPS svojega toolboxa:
adapter na ta URL pošlje žeton bearer za Foundry.

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Najprej preverite.** Z avtenticiranim odjemalcem MCP uporabite **končno točko za določeno različico** in
> `tools/list` ter preverite imena orodij. Seznam potrjuje odkrivanje, ne pa dostopa do nadaljnje storitve: pred uveljavitvijo različice preizkusite klic orodja samo za branje.
> klic orodja samo za branje pred uveljavitvijo različice.

### Zaženite vzorčni primer uporabe

Iz korenske mape repozitorija:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Odprite lokalni URL DevUI, izpisan za vrata **8096**. Če se prikaže poziv, uporabite žeton DevUI, izpisan v
terminalu; velja samo za to lokalno sejo. V zgornjem primeru vprašajte »Search Microsoft Learn for the prerequisites for a Foundry toolbox.« Pred
odobritvijo iskanja preverite ime orodja in argumente. Če odkrivanje ali klic vrne
ali `401` , preverite, katera identiteta `403`dostopa do toolboxa in ločeno, katera povezava dostopa do njegove nadaljnje storitve.
dostopa do njegove nadaljnje storitve.

Če želite preveriti povezavo vzorčnega primera **brez Azure**, zaženite `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Uporablja lokalni strežnik MCP in sintetični žeton, ne pa projekta Foundry.

---

## 5. Različice: varna uvedba sprememb orodij

Različice toolboxa vam omogočajo natančen nadzor nad tem, kdaj spremembe začnejo veljati:

1. **Ustvarite** novo različico toolboxa s posodobljenim naborom orodij.
2. **Preizkusite** jo na končni točki za določeno različico, namenjeni (razvijalcem) .
3. **Uveljavite** jo v `default_version` ko ste pripravljeni.

Vsak agent, povezan s končno točko za **odjemalce,** samodejno prevzame uveljavljeno različico — **brez
sprememb kode in brez ponovne uvedbe.**. (Prva ustvarjena različica se samodejno uveljavi kot privzeta.)

To je enakovredno uvedbi orodij z modro/in zeleno različico: spremembo preverite ločeno,
nato pa privzeto različico hkrati preklopite za vse odjemalce.

---

## 6. Upravljanje: kako Toolbox izboljšuje nadzor

Toolbox je **privzeto upravljan.**. To so vzvodi upravljanja, ki jih morate poznati:

- **RBAC.** Dodelite vlogo **Foundry User** v projektu toolboxa **razvijalcu,** ki
  upravlja različice, pri potekih OAuth pa tudi vsakemu **končnemu uporabniku,** čigar identiteta se posreduje naprej.
  Agenti s pozivom potrebujejo dodelitev tudi svoji identiteti primerka. Pri gostovanih agentih
  preverite zahteve za avtentikacijo klicne identitete in povezave, namesto da predpostavite,
  da se dovoljenja razvijalca prenesejo tudi v izvajalno okolje.
- **Centralizirane poverilnice.** Poverilnice orodij so shranjene v **povezavah Foundry,**, ne v kodi agenta
  ali `.env` datotekah. Platforma jih vstavi in med izvajanjem osvežuje žetone.
- **Zaščitni mehanizmi (Pravilnik RAI).** Pripnite poimenovani pravilnik odgovorne umetne inteligence različici toolboxa prek
  `policies.rai_config.rai_policy_name`. Deluje na **ravni toolboxa**, neodvisno od katerega koli
  filtra vsebine na ravni modela ter preverja vhode in izhode orodij.
- **Odobritev MCP.** `tools/list` poroča o pravilniku za posamezno orodje. Končna točka toolboxa **ne**
  blokira `tools/call` za `require_approval="always"`: **izvajalno okolje agenta** mora pred vsakim klicem počakati
  na odločitev uporabnika. Metapodatkovnega pravilnika adapterja ne preglasite z nastavitvijo, ki nikoli ne zahteva odobritve. Glejte
  uveljavljanje odobritve orodij [Uveljavite odobritev orodij](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Zasebno omrežje.** Toolbox podpira konfiguracije navideznega omrežja za podjetja, ki želijo
  ohraniti promet znotraj svojega omrežja.
- **Vidljivost.** Ker so orodja centralno katalogizirana, končno dobite pregled nad tem, kaj
  obstaja in kdo to uporablja.

---

## Praktične vaje

1. **Preoblikujte agenta iz 4. lekcije.** Agent iz 4. lekcije ima orodje MCP za Microsoft Learn trdo kodirano. Opišite, kako bi
   to orodje premaknili v `agent-tools` toolbox in preusmerili `main.py` na končno točko toolboxa za odjemalce. Kaj bi spremenili v
   ? Kaj ne bi bilo več shranjeno tam? `main.py`? Kaj ne bi bilo več shranjeno tam?
2. **Načrtujte nadgradnjo različice.** V delujoč toolbox, ki ga uporablja pet agentov, morate dodati orodje za spletno iskanje.
   Opišite zaporedje ustvarjanje → preizkus → uveljavitev in pojasnite, zakaj nobenega od petih agentov
   ni treba znova uvesti.
3. **Izberite identitete za avtentikacijo.** Za gostovani agent, ki prek toolboxa kliče orodje MCP, osnovano na OAuth, navedite, katere identitete potrebujejo vlogo
   Foundry User **in zakaj.** in zakaj.
4. **Umestitev zaščitnih mehanizmov.** Pojasnite razliko med filtrom vsebine na ravni modela in
   zaščitnim mehanizmom toolboxa ter navedite primer, ko potrebujete prav zaščitni mehanizem toolboxa.

---

## Sorodna tema: veščine

Toolbox deli **orodja** (stvari, ki jih agent lahko pokliče). **Veščina** deli **navodila** (različico paketa znanja, ki mu agent sledi). [Lekcija 14](../lesson-14-memory-and-skills/README.md) (v predogledu) primerja oboje ter pokaže, kako ustvariti veščino in upravljati njene različice.

---

## Viri

- [Ustvarjanje, preizkušanje in uvedba toolboxa v Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Katalog orodij — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — ponudnik Microsoft Foundry (orodja)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Pregled zaščitnih mehanizmov](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Uvod v Foundry v VS Code (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Pregled storitve Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti s pozivi v Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Uporaba ogrodja Microsoft Copilot z agenti s pozivi (v predogledu)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Obvestilo o ogrodju Microsoft Copilot in odpornosti gostovanih agentov](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti, ki jih poganja ogrodje Microsoft Copilot v Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Primerjajte deklarativne agente in agente z mehanizmom po meri za Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integracija ogrodja Microsoft Agent Framework s storitvijo Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Prejšnja:** [Lekcija 5 — Gostovani agenti za produkcijsko okolje](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Naslednja:** [Lekcija 7 — Večagentni sistemi in A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
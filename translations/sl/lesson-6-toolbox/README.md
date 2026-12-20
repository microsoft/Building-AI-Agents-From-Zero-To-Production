# Lekcija 6: Microsoft Toolbox — upravljana orodja za agente

Avtor [Lekcija 5](../lesson-5-hosted-agents-production/README.md) vaš gostovani agent deluje v
produkciji z načinom shranjevanja in upravljanja, ki ga potrebuje vaša organizacija. Toda poglejte agenta iz
Lekcije 4: vsako orodje je bilo **hardkodirano** v `main.py` — URL MCP za Microsoft Learn,
vektorsko zbirko za iskanje datotek in tako naprej. To deluje za enega agenta. Vendar se **ne** razširi na
organizacijo z več deset agenti in ekipami.

Ta lekcija predstavlja **Microsoft Toolbox**: način, na katerega vam Foundry omogoča, da določite izbran nabor
orodij **enkrat**, jih upravljate **centralno**, in jih prek **ene
upravljane končne točke ponudite kateremu koli agentu**. Storitev [Toolbox je splošno dostopna](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
posamezna orodja in integracije odjemalcev imajo lahko drugačen status izdaje.

## Učni cilji

Ob koncu te lekcije boste znali:

- Razložiti težavo razraščanja orodij, ki jo rešuje Toolbox.
- Opisati, kako izdelati, odkriti, uporabljati in upravljati orodja Toolbox.
- **Izdelati** različico orodjarne s SDK-jem Foundry.
- **Uporabljati** orodjarno iz lokalnega agenta Microsoft Agent Framework prek ene končne točke MCP.
- Uporabiti **različice** za uvedbo sprememb orodij brez sprememb kode agenta ali ponovne uvedbe.
- Uporabiti **upravljanje**: RBAC, vstavljanje poverilnic in pravilnike varoval (RAI) .

---

## Predpogoji

1. Opravljena [Lekcija 4](../lesson-4-agentdeployment/README.md) in po možnosti
   [Lekcija 5](../lesson-5-hosted-agents-production/README.md).
2. Projekt **Microsoft Foundry** z dovoljenjem za ustvarjanje virov Toolbox in njihovo upravljanje.
3. **Azure CLI** prijavljen: `az login`. Vzorec zahteva žetone za
   `https://ai.azure.com/.default` z uporabo vaše razvojne identitete.
4. **Python 3.12+** z nameščenimi odvisnostmi za tečaj (`python -m pip install -r requirements.txt`
   iz korenske mape repozitorija).
5. Razmestitev modela (na primer `gpt-5.1`). V korenski mapi `.env`nastavite `FOUNDRY_PROJECT_ENDPOINT`
   na končno točko vašega projekta in `FOUNDRY_MODEL` na **ime razmestitve**.

---

## 1. Težava: razraščanje orodij

En sam agent je lahko odvisen od številnih orodij — API-jev REST, strežnikov MCP, povezovalnikov in tokov — vsako
z lastnim modelom preverjanja pristnosti in odgovorno ekipo. Ko obseg razširite na celotno organizacijo:

- Ekipe **znova implementirajo ista orodja** neodvisno.
- **Poverilnice se podvojijo** med agenti in repozitoriji.
- **Upravljanje postane nedosledno** — vsak agent pravilnik uveljavlja (ali pa nanj pozabi) samostojno.
- Obstaja **le malo preglednosti** nad tem, katera orodja obstajajo in kdo jih uporablja.

Razvijalci obstanejo — ne zato, ker modeli ne bi bili zmogljivi, temveč zato, ker **integracija orodij postane
ozko grlo**.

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

Podjetja že imajo infrastrukturo — prehode, trezorje poverilnic, pravilnike in opazljivost.
Manjkala je uporabniška izkušnja za razvijalce, ki bi vse to zapakirala v nekaj **za ponovno uporabo,
kar je mogoče odkriti in je privzeto upravljano**. To je Toolbox.

---

## 2. Kaj je Toolbox

Orodjarna **Toolbox** je **upravljani vir v Foundryju**. Enkrat določite izbran nabor orodij, upravljajte
jih centralno v Foundryju in jih ponudite prek **ene končne točke, združljive z MCP** ki jo lahko uporablja kateri koli
agent. Med izvajanjem platforma poskrbi za **vstavljanje poverilnic, osveževanje žetonov in
uveljavljanje pravilnikov podjetja**.

Ker je orodjarna upravljani vir, lahko dodajate, odstranjujete ali znova konfigurirate orodja **ne da bi
spreminjali kodo v agentu** — agent se vedno poveže z isto končno točko.

Pregled [Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
opisuje štiri načine dela z orodji:

| Steber | Kaj omogoča |
|--------|-----------------|
| **Izdelava** | Izberite orodja, konfigurirajte njihove povezave in objavite različico. |
| **Odkrivanje** | Z iskanjem orodij poiščite ustrezna orodja, ne da bi morali v vsaki zahtevi modelu navesti vse definicije. |
| **Uporaba** | Povežite agenta z eno končno točko, združljivo z MCP, da lahko odkriva in kliče orodja. |
| **Upravljanje** | Centralno upravljajte dostop, pravilnike in promocijo različic. |

Površina za uporabo je **odprta**: orodjarno lahko uporablja katero koli okolje izvajanja ali odjemalec, združljiv z MCP —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio ali
koda po meri.

Orodjarne so na voljo različnim vrstam agentov in niso namenjene samo gostovanim agentom.
Pozivni agent, ki uporablja ogrodje Microsoft Copilot **(predogled)** lahko kliče orodjarno, vendar njegova lastna
identiteta primerka potrebuje vlogo **Foundry User** v projektu, ločeno od vloge vašega uporabnika.
To vlogo dodelite šele, ko agent obstaja; glejte
[predpogoje za identiteto ogrodja](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Vrste orodij, ki jih lahko vsebuje orodjarna

Spletno iskanje · MCP · Azure AI Search · Code Interpreter · Iskanje datotek · OpenAPI · **Od agenta do agenta
(A2A)** · Fabric IQ · Iskanje orodij · Work IQ · Avtomatizacija brskalnika · sklici na veščine (predogled), pa tudi
**varovalni (RAI) pravilnik** uveljavljen na ravni orodjarne.

> **Namig:** Uporabite različna imena in jasne opise, da bo model lahko razlikoval med podobnimi orodji.
> Za informacije o [vodniku za Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> glede podpore za posamezna orodja, regije, modele in odjemalce.

---

## 3. Izdelava orodjarne

Z uporabo tečajnega `azure-ai-projects` paketa uporabite `project.toolboxes.create_version` in razred orodij, specifičen za Toolbox. Naslednji primer objavi različico, ki vsebuje iskanje dokumentacije Microsoft Learn, ki omogoča samo branje.
Microsoft Learn
Iskanje dokumentacije. **Z izvajanjem se zapisuje v vaš projekt Foundry.**. Če že
imate orodjarno, ta korak preskočite in uporabite njeno končno točko za odjemalce.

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

Javni strežnik Learn MCP ne potrebuje poverilnic za dostop do nadaljnje storitve. Za zaščiten strežnik
konfigurirajte povezavo v Foundryju **povezavo** in se sklicujte nanjo z uporabo `project_connection_id`; v agenta ne vstavite ključa API
. Orodjarne lahko upravljate tudi z API-jem REST, `azd`ali z orodjem Foundry Toolkit.

---

## 4. Uporaba orodjarne iz agenta

Orodjarna ponuja **končno točko MCP**. Obstajata dva vzorca:

| Vloga | Končna točka | Kdaj uporabiti |
|------|----------|-------------|
| **Odjemalec orodjarne** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Povezovanje agentov. Vedno ponuja **privzeto različico**. |
| **Razvijalec orodjarne** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Preizkusite določeno različico, preden jo promovirate. |

> **Povežite agente s *končno točko za odjemalce* Ker vedno ponuja privzeto različico, lahko.** promovirate nove različice
> brez spreminjanja kode agenta ali njegove ponovne uvedbe **Priključite lokalnega agenta**.

### uporablja

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) ki jo zagotavlja `FoundryToolbox`predizdajni
paket. V nasprotju z gostovanim orodjem MCP, ki ga prikliče storitev modela, `agent-framework-foundry-hosting` ta prilagodilnik deluje v procesu vašega agenta. Preverja pristnost pri
odkrivanju orodij in klicih orodij **ter nastavitve odobritve za posamezna orodja v orodjarni preslika v zahteve za odobritev Agent Framework.** v korenski mapi nastavite te spremenljivke
. Uporabite zaupanja vredno končno točko HTTPS lastne orodjarne:

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

prilagodilnik na ta URL pošlje žeton nosilca Foundry: `.env`Najprej preverite
Z overjenim odjemalcem MCP uporabite

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **končno točko za določeno različico in.** preverite imena orodij. Seznam potrjuje odkrivanje, ne pa dostopa do nadaljnje storitve: pred promocijo različice preizkusite **klic orodja samo za branje.** Zaženite primer uporabe
> `tools/list` Iz korenske mape repozitorija:
> Odprite lokalni URL DevUI, izpisan za vrata

### Če se prikaže poziv, uporabite žeton DevUI, izpisan v

vašem terminalu; namenjen je samo tej lokalni seji. V zgornjem primeru vprašajte »Poišči v Microsoft

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Learn predpogoje za orodjarno Foundry.« Preden odobrite iskanje, preglejte ime orodja in argumente. Če odkrivanje ali klic vrne **8096**. ali
, preverite, katera identiteta dostopa do orodjarne in ločeno, katera povezava dostopa do njene nadaljnje storitve.
Če želite preveriti povezavo vzorca
brez Azure `401` zaženite `403`Uporablja strežnik MCP na naslovu loopback in sintetični žeton, ne pa projekta Foundry.
5. Različice: varna uvedba sprememb orodij

Različice orodjarne vam omogočajo izrecno nadzorovanje, kdaj spremembe začnejo veljati: **Ustvarite**, novo različico orodjarne s posodobljenim naborom orodij. `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Preizkusite

---

## jo na končni točki za razvijalce, specifični za različico

razvijalec

1. **.** Promovirajte
2. **jo v** , ko boste pripravljeni. (Vsak agent, usmerjen na končno točko za) odjemalce
3. **samodejno prevzame promovirano različico —** brez `default_version` sprememb kode in brez ponovne uvedbe

Prva ustvarjena različica je samodejno promovirana v privzeto različico. **To je enakovredno upravljanju orodij z uvedbo modro-** zelene **: spremembo preverite ločeno,
nato pa privzeto različico zamenjate za vse odjemalce hkrati.**. (6. Upravljanje: kako Toolbox izboljšuje nadzor)

Toolbox je/privzeto upravljan
Vzvodi upravljanja, ki jih morate poznati:

---

## RBAC

Dodelite vlogo **Foundry User**. v projektu orodjarne

- **razvijalcu.** ki **upravlja različice in pri tokovih OAuth tudi vsakemu** končnemu uporabniku **katerega identiteta se posreduje.** Pozivni agenti potrebujejo dodelitev tudi za lastno identiteto primerka. Pri gostovanih agentih
  preverite zahteve za preverjanje pristnosti identitete klicatelja in povezave, namesto da predpostavljate, da se vaša razvijalska dovoljenja prenesejo v izvajalno okolje. **Centralizirane poverilnice** Poverilnice orodij so shranjene v
  povezavah Foundry
  , ne v kodi agenta
  ali
- **datotekah. Platforma jih vstavi in med izvajanjem osvežuje žetone..** Varovala **Pravilnik RAI**, Priložite imenovan pravilnik odgovorne umetne inteligence različici orodjarne prek
  . Izvaja se na `.env` ravni orodjarne
- **neodvisno od katerega koli (filtra vsebine na ravni modela ter preverja vhode in izhode orodij.).** Odobritev MCP
  `policies.rai_config.rai_policy_name`poroča o pravilniku za posamezno orodje. Končna točka orodjarne **ne**, blokira
  klicev za
- **: izvajalno okolje agenta.** `tools/list` se mora ustaviti in počakati **na uporabnikovo odločitev pred vsakim klicem. Metapodatkovnega pravilnika prilagodilnika ne preglasite z vsesplošno nastavitvijo »nikoli ne zahtevaj«. Glejte**
  Uveljavljanje odobritve orodij `tools/call` Zasebno omrežje `require_approval="always"`Toolbox podpira konfiguracije navideznih omrežij za podjetja, ki želijo **ohraniti promet znotraj svojega omrežja.** Preglednost
  Ker so orodja centralno katalogizirana, končno dobite pregled nad tem, kaj
  obstaja in kdo to uporablja. [Praktične vaje](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Predelajte Lekcijo 4.** Agent iz Lekcije 4 ima orodje Microsoft Learn MCP vdelano v kodo. Načrtujte, kako bi
  to orodje prenesli v
- **orodjarno in preusmerili.** na odjemalsko končno točko orodjarne. Kaj se spremeni v
  ? Kaj ne bo več shranjeno tam?

---

## Načrtujte nadgradnjo različice

1. **V orodjarno v živo, ki jo uporablja pet.** agentov, morate dodati orodje za spletno iskanje. Opišite zaporedje ustvarjanje → preizkus → promocija in pojasnite, zakaj nobenega od petih agentov ni
   treba znova uvesti. `agent-tools` Izberite identitete za preverjanje pristnosti `main.py` Za gostovanega agenta, ki prek
   orodjarne kliče orodje MCP, ki temelji na OAuth, navedite, katere identitete potrebujejo vlogo `main.py`Foundry User
2. **in zakaj..** Umestitev varoval
   Pojasnite razliko med filtrom vsebine na ravni modela in
   varovalom orodjarne ter navedite primer, v katerem potrebujete prav varovalo orodjarne.
3. **Povezano: veščine.** Orodjarna omogoča skupno rabo
   orodij **stvari, ki jih agent lahko pokliče** .
4. **Veščina.** omogoča skupno rabo
   navodil

---

## — različice paketa znanja, ki mu agent sledi

Lekcija 14 **predogled** (primerja oboje ter pokaže, kako ustvariti in različicati veščino.)Viri **Ustvarjanje, preizkušanje in uvedba orodjarne v Foundryju** Katalog orodij — Foundry Agent Service **Microsoft Agent Framework — ponudnik Microsoft Foundry** (orodja). [Pregled varoval](../lesson-14-memory-and-skills/README.md) (Začnite uporabljati Foundry v VS Code) Foundry Toolkit

---

## Model Context Protocol

- [Pregled storitve Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Pozivni agenti v storitvi Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Uporaba ogrodja Microsoft Copilot s pozivnimi agenti (predogled)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Obvestilo o ogrodju Microsoft Copilot in odpornosti gostovanih agentov](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Agenti, ki uporabljajo ogrodje Microsoft Copilot v Copilot Studio (Microsoft Copilot)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [uvoz poverilnic in osveževanje žetonov med izvajanjem.](https://modelcontextprotocol.io/)
- [Obstajata dva vzorca:](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Razvijalec orodjarne](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Preizkusite določeno različico, preden jo promovirate. (Testiranje)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [jo na končni točki za razvijalce, specifični za različico](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [ko boste pripravljeni.](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Primerjajte deklarativne agente in agente z lastnim mehanizmom za Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integracija ogrodja Microsoft Agent Framework s storitvijo Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Prejšnja:** [Lekcija 5 — Gostovani agenti za produkcijsko okolje](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Naslednja:** [Lekcija 7 — Več agentov in A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
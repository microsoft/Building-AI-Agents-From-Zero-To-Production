# Õppetund 6&#58; Microsoft Toolbox — agentidele mõeldud hallatud tööriistad

Selleks ajaks, kui jõuate [Õppetund 5](../lesson-5-hosted-agents-production/README.md) töötab teie majutatud agent
tootmises koos teie organisatsiooni jaoks vajaliku salvestus&#45; ja halduslahendusega&#46; Vaadake aga tagasi
Õppetunni 4 agendi juurde&#58; iga tööriist oli **kõvakodeeritud** — `main.py` sellesse&#58; Microsoft Learn MCP URL, failiotsingu vektorpood jne&#46; See sobib ühele agendile&#46; See aga
ei **ulatu** organisatsioonini, kus on kümneid agente ja meeskondi&#46;
See õppetund tutvustab

Microsoft Toolboxi **viisina, kuidas Foundry võimaldab määratleda kureeritud komplekti**: tööriistu
üks kord **neid hallata**, keskselt **ning teha need igale agendile kättesaadavaks ühe**, hallatud **lõpp&#45;punkti kaudu
&#46;**. Teenus [Toolbox on üldiselt saadaval](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
üksikutel tööriistadel ja kliendiintegratsioonidel võib olla erinev väljalaskeolek&#46;

## Õpieesmärgid

Selle õppetunni lõpuks oskad&#58;

- Selgitada, millist tööriistade vohamise probleemi Toolbox lahendab&#46;
- Kirjeldada, kuidas Toolboxi tööriistu luua, avastada, kasutada ja hallata&#46;
- **Luua** Foundry SDK abil Toolboxi versiooni&#46;
- **Kasutada** Toolboxi kohaliku Microsoft Agent Frameworki agendi kaudu ühe MCP&#45;lõpp&#45;punkti kaudu&#46;
- Kasutada **versioonimist** tööriistamuudatuste väljalaskmiseks ilma agendi koodi muutmata või seda uuesti juurutamata&#46;
- Rakendada **halduse**: RBAC&#45;i, mandaatide sisestamist ja kaitsemeetmete (RAI) poliitikaid&#46;

---

## Eeltingimused

1. Läbitud [Õppetund 4](../lesson-4-agentdeployment/README.md) ja soovitatavalt ka
   [Õppetund 5](../lesson-5-hosted-agents-production/README.md).
2. Microsoft Foundry **projekt, mille puhul on sul õigus Toolboxi ressursse luua ja hallata&#46;** Autenditud Azure CLI&#58;
3. **Näidis küsib kasutamiseks lube** sinu arendajaidentiteedi kaudu&#46; `az login`Python 3&#46;12
   `https://ai.azure.com/.default` koos kursuse sõltuvustega, mis on installitud hoidla juurkataloogist
4. **Mudeli juurutus+** näiteks (`python -m pip install -r requirements.txt`
   &#46; Hoidla juurkataloogis määra).
5. oma projekti lõpp&#45;punktiks ja (juurutuse nimeks `gpt-5.1`)1&#46; Probleem&#58; tööriistade vohamine `.env`Üks agent võib sõltuda paljudest tööriistadest — REST API&#45;dest, MCP&#45;serveritest, konnektoritest ja voogudest — ning igaühel `FOUNDRY_PROJECT_ENDPOINT`
   on oma autentimismudel ja omanikmeeskond&#46; Organisatsioonis skaleerimisel&#58; `FOUNDRY_MODEL` Meeskonnad **rakendavad samu tööriistu uuesti**.

---

## iseseisvalt&#46;

Mandaate dubleeritakse
agentide ja hoidlate vahel&#46;

- Haldus muutub ebaühtlaseks **— iga agent jõustab** või unustab
- **poliitika omal käel&#46;** Samuti on
- **nähtavus piiratud** selle osas, millised tööriistad olemas on ja kes neid kasutab&#46; (Arendajate töö takerdub — mitte mudelite suutmatuse tõttu, vaid seepärast, et) tööriistade integreerimine muutub
- kitsaskohaks **&#46;** Ettevõtetel on infrastruktuur juba olemas — lüüsid, mandaatide hoidlad, poliitikad, jälgitavus&#46;

Puudu oli arendajakogemus, mis pakiks selle millekski **taaskasutatavaks,
avastatavaks ja vaikimisi hallatuks**.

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

See ongi Toolbox&#46;
2&#46; Mis on Toolbox **Toolbox
on**. hallatav Foundry ressurss

---

## &#46; Määratled kureeritud tööriistakomplekti ühe korra, haldad

seda Foundrys keskselt ja teed selle kättesaadavaks **ühe MCP&#45;ga ühilduva lõpp&#45;punkti kaudu** mida saab kasutada iga **agent&#46; Käituse ajal tegeleb platvorm**. mandaatide sisestamise, tokenite värskendamise ja
ettevõttepoliitika jõustamisega **&#46;** Kuna Toolbox on hallatav ressurss, saad tööriistu lisada, eemaldada või ümber seadistada
ilma **agendi koodi muutmata
— agent loob alati ühenduse sama lõpp&#45;punktiga&#46;**.

Ülevaates **Toolbox
kirjeldatakse nelja viisi tööriistadega töötamiseks&#58;** Sammas

Võimaldatav tegevus [Loomine](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
Vali tööriistad, konfigureeri nende ühendused ja avalda versioon&#46;

| Avastamine | Otsi tööriistu, et leida sobivad tööriistad, ilma et peaksid igas mudelipäringus kõiki määratlusi loetlema&#46; |
|--------|-----------------|
| **Kasutamine** | Ühenda agent ühe MCP&#45;ga ühilduva lõpp&#45;punktiga, et tööriistu avastada ja kutsuda&#46; |
| **Haldus** | Halda juurdepääsu, poliitikaid ja versioonide edutamist keskselt&#46; |
| **Kasutajaliides on** | avatud |
| **— Toolboxi saab kasutada iga MCP&#45;ga ühilduv käituskeskkond või klient, näiteks** | Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio või |

kohandatud kood&#46; **Toolboxe saavad jagada eri tüüpi agendid, need pole reserveeritud majutatud agentidele&#46;**: Prompt&#45;agent, mis kasutab Microsoft Copiloti keskkonda
eelvaates
saab kutsuda Toolboxi, kuid selle enda

eksemplari identiteedil peab olema projektis roll
Foundry User **(— see on sinu kasutajarollist eraldi&#46;)** Määra see roll alles pärast agendi loomist; vt
keskkonna identiteedi eeltingimusi **&#46;** Toolboxi kuuluda võivad tööriistatüübid
Veebiotsing · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI ·
[Agentidevaheline suhtlus](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### A2A

· Fabric IQ · Tool Search · Work IQ · Browser Automation · oskusteviited **eelvaates
(, lisaks)** kaitsemeede (RAI)poliitika
**rakendatuna Toolboxi kihis&#46; (Nõuanne) Kasuta erinevaid nimesid ja selgeid kirjeldusi, et mudel oskaks sarnaseid tööriistu eristada&#46;** Kontrolli

> **Toolboxi juhendist:** tööriistade, piirkondade, mudelite ja klientide tuge&#46;
> 3&#46; Toolboxi loomine [Kasuta kursuse](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> paketti, käsku

---

## ja Toolboxi jaoks mõeldud tööriistaklassi&#46; Järgmine näide avaldab versiooni, mis sisaldab kirjutuskaitstud

Microsoft Learni dokumentatsiooniotsingut&#46; `azure-ai-projects` Selle käivitamine kirjutab sinu Foundry projekti `project.toolboxes.create_version` &#46; Kui sul on juba
Toolbox olemas, jäta see samm vahele ja kasuta selle tarbija lõpp&#45;punkti&#46;
Avalik Learn MCP server ei vaja allavoolu mandaati&#46; Kaitstud serveri puhul **konfigureeri Foundrys**. ühendus
ja viita sellele väljale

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

; ära lisa API
võtit oma agenti&#46; Toolboxe saab hallata ka REST API kaudu, **või Foundry Toolkitiga&#46;** 4&#46; Toolboxi kasutamine oma agendis `project_connection_id`Toolbox pakub
MCP&#45;lõpp&#45;punkti `azd`&#46; Selleks on kaks võimalust&#58;

---

## Roll

Lõpp&#45;punkt **Millal kasutada**. Toolboxi tarbija

| Ühenda agendid&#46; Pakub alati | vaikeversiooni | Toolboxi arendaja |
|------|----------|-------------|
| **Katseta konkreetset versiooni enne selle edutamist&#46;** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Ühenda agendid **tarbija**. |
| **lõpp&#45;punktiga** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | &#46; Kuna see pakub alati vaikeversiooni, saad |

> **uusi versioone edutada *agendi koodi muutmata või seda uuesti juurutamata* Ühenda kohalik agent.** kasutab
> , mis on saadaval **eelväljalaske**.

### paketis&#46; Erinevalt majutatud MCP&#45;tööriistast, mida kutsub mudeliteenus,

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) käivitub see adapter sinu agendiprotsessis&#46; See autentib `FoundryToolbox`nii
tööriistade avastamise kui ka tööriistakutsed `agent-framework-foundry-hosting` ning teisendab Toolboxi tööriistapõhised kinnitussätted Agent Frameworki kinnitamispäringuteks&#46;
Määra need muutujad hoidla juurkataloogis **&#46; Kasuta enda Toolboxi usaldatud HTTPS&#45;lõpp&#45;punkti&#58;** adapter saadab sellele URL&#45;ile Foundry kandjatokeni&#46;
Kontrolli esmalt

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Kasuta autenditud MCP&#45;klienti koos `.env`versioonipõhise
lõpp&#45;punktiga ja

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **tööriistanimede kontrollimiseks&#46; Loendi kuvamine tõestab avastamist, mitte allavoolu juurdepääsu&#58; enne versiooni edutamist katseta.** kirjutuskaitstud tööriistakutset&#46; **Käivita kasutusnäidis** Hoidla juurkataloogist&#58;
> `tools/list` Ava kohalik DevUI URL, mis kuvatakse pordi
> jaoks&#46; Kui küsitakse, kasuta DevUI tokenit, mis kuvatakse

### sinu terminalis; see kehtib ainult selle kohaliku seansi ajal&#46; Ülaltoodud näite puhul palu&#58; „Otsi Microsoft

Learnist Foundry Toolboxi eeltingimusi&#46;” Vaata tööriista nime ja argumente enne

```bash
python lesson-6-toolbox/toolbox_agent.py
```

otsingu kinnitamist&#46; Kui avastamine või kutse tagastab **8096**. või
, kontrolli, milline identiteet
pääseb Toolboxile juurde ja eraldi seda, milline ühendus pääseb juurde selle allavooluteenusele&#46;
Näidise ühenduse kontrollimiseks `401` ilma Azure&#39;ita `403`käivita
&#46; See kasutab loopback&#45;MCP&#45;serverit ja sünteetilist tokenit, mitte Foundry projekti&#46;

5&#46; Versioonimine&#58; tööriistamuudatuste turvaline väljalase **Toolboxi versioonimine annab selgesõnalise kontrolli selle üle, millal muudatused jõustuvad&#58;**, Loo `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
uuendatud tööriistakomplektiga uus Toolboxi versioon&#46;

---

## Testi

seda versioonipõhises

1. **arendaja** lõpp&#45;punktis&#46;
2. **Eduta** see versiooniks (kui oled valmis&#46;) Kõik agendid, mis kasutavad
3. **tarbija** lõpp&#45;punkti, võtavad edutatud versiooni automaatselt kasutusele — `default_version` ilma

koodimuudatuste ja uuesti juurutamiseta **&#46;** Esimene loodud versioon edutatakse automaatselt vaikeversiooniks&#46; **See on tööriistahalduse vaste sinise&#45;rohelisele juurutusele&#58; muudatust kontrollitakse eraldi,
seejärel lülitatakse kõigi tarbijate jaoks korraga vaikeversioon ümber&#46;**. (6&#46; Haldus&#58; kuidas Toolbox kontrolli parandab)

Toolbox on/vaikimisi hallatud
&#46; Olulised haldusvahendid&#58;

---

## RBAC

Määra Toolboxi projekti roll **Foundry User**. arendajale, kes

- **haldab versioone, ning OAuthi voogude puhul igale.** lõppkasutajale **, kelle identiteeti vahendatakse&#46;** Prompt&#45;agendid vajavad rollimäärangut ka oma eksemplari identiteedile&#46; Majutatud agentide puhul **kontrolli kutsuva identiteedi ja ühenduse autentimisnõudeid, selle asemel et eeldada,** et sinu arendajaõigused kanduvad käituskeskkonda üle&#46;
  Tsentraliseeritud mandaadid **Tööriistade mandaadid asuvad Foundry** ühendustes,
  mitte agendi koodis
  ega
  failides&#46; Platvorm sisestab need ja värskendab tokeneid käituse ajal&#46;
- **Kaitsemeetmed.** RAI&#45;poliitika **Seo Toolboxi versiooniga nimetatud vastutustundliku tehisintellekti poliitika, kasutades**, &#46; See töötab
  Toolboxi kihis `.env` sõltumata mis tahes
- **mudelitaseme sisufiltrist, kontrollides tööriistade sisendeid ja väljundeid&#46; (MCP&#45;kinnitus).** annab teada tööriistapõhise poliitika&#46; Toolboxi lõpp&#45;punkt
  `policies.rai_config.rai_policy_name`ei **blokeeri**, kutseid
  &#58;
- **agendi käituskeskkond.** `tools/list` peab enne iga kutset peatuma ja ootama **kasutaja otsust&#46; Ära tühista adapteri metaandmetes määratud poliitikat üldise sättega „never require”&#46; Vt**
  Tööriistakinnituse jõustamine `tools/call` &#46; `require_approval="always"`Privaatvõrgundus **Toolbox toetab virtuaalvõrgu konfiguratsioone ettevõtetele, kes soovivad** hoida liiklust oma võrgus&#46;
  Nähtavus
  Kuna tööriistad on keskselt kataloogitud, saad lõpuks ülevaate sellest, mis [on olemas ja kes seda kasutab&#46;](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Praktilised harjutused.** Refaktoreeri õppetund 4
  Õppetunni 4 agent kodeerib Microsoft Learn MCP&#45;tööriista otse sisse&#46; Mõtle läbi, kuidas sa
- **viiksid selle tööriista.** Toolboxi ja suunaksid
  selle Toolboxi tarbija

---

## lõpp&#45;punkti&#46; Mis muutub

1. **s? Mis sinna enam ei kuulu?.** Kavanda versiooniuuendus
   Peate lisama veebotsingu tööriista aktiivsesse Toolboxi, mida kasutab viis `agent-tools` agenti&#46; Kirjelda loomise → testimise → edutamise järjestust ja selgita, miks ükski viiest agendist `main.py` ei vaja uuesti juurutamist&#46;
   Vali autentimisidentiteedid `main.py`Loetle majutatud agendi puhul, mis kutsub Toolboxi kaudu OAuthi&#45;põhist MCP&#45;tööriista, millistele identiteetidele tuleb määrata
2. **Foundry User.** roll ja miks&#46;
   Kaitsemeetme paigutus
   Selgita mudelitaseme sisufiltri ja
3. **Toolboxi kaitsemeetme erinevust ning too näide olukorrast, kus vajad kindlasti Toolboxi kaitsemeedet&#46;.** Seotud teema&#58; oskused
   Toolbox jagab **tööriistu** — asju, mida agent saab kutsuda
4. **&#46;.** Oskus
   jagab

---

## juhiseid

— versioonitud oskusteabe paketti, mida agent järgib **&#46;** (Õppetund 14)eelvaates **võrdleb neid kahte ning näitab, kuidas oskust luua ja versioonida&#46;** Ressursid **Toolboxi loomine, katsetamine ja juurutamine Foundrys** (Tööriistakataloog — Foundry Agent Service). [Microsoft Agent Framework — Microsoft Foundry pakkuja](../lesson-14-memory-and-skills/README.md) (tööriistad) Kaitsemeetmete ülevaade

---

## Foundry kasutamise alustamine VS Code&#39;is

- [Foundry Toolkit](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Model Context Protocol](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Foundry Agent Service&#39;i ülevaade (Prompt&#45;agendid Foundry Agent Service&#39;is)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Microsoft Copiloti keskkonna kasutamine prompt&#45;agentidega](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [eelvaade (Microsoft Copiloti keskkonna teadaanne ja majutatud agentide vastupidavus)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Microsoft Copiloti keskkonna toel töötavad agendid Copilot Studios](https://modelcontextprotocol.io/)
- [Tööriistade vohamise probleem, mille Toolbox lahendab&#46;](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Kirjeldada, kuidas Toolboxi tööriistu luua, avastada, kasutada ja hallata&#46;](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Foundry SDK abil Toolboxi versiooni&#46; (Toolboxi kasutamine kohaliku Microsoft Agent Frameworki agendi kaudu ühe MCP&#45;lõpp&#45;punkti kaudu&#46;)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Tööriistamuudatuste väljalaskmiseks ilma agendi koodi muutmata või seda uuesti juurutamata&#46;](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [RBAC&#45;i, mandaatide sisestamist ja kaitsemeetmete RAI&#45;poliitikaid&#46;](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copiloti deklaratiivsete ja kohandatud mootoriga agentide võrdlus](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Frameworki integreerimine Foundry Agent Service’iga](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Eelmine:** [Õppetund 5 — tootmiskeskkonnas majutatud agendid](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Järgmine:** [Õppetund 7 — mitme agendi süsteem ja A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
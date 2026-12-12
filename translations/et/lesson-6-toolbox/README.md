# Õppetund 6: Microsoft Toolbox — agentide juhitud tööriistad

Autor [5. õppetund](../lesson-5-hosted-agents-production/README.md) teie majutatud agent töötab
tootmiskeskkonnas, kasutades teie organisatsiooni vajadustele vastavat salvestus- ja halduslahendust. Vaadake aga tagasi
4. õppetunni agendi juurde: kõik tööriistad olid **otse koodi kirjutatud** — `main.py` Microsoft Learn MCP URL,
failiotsingu vektorpood jne. See toimib ühe agendi puhul. See **ei** skaleeru
organisatsioonile, kus on kümneid agente ja meeskondi.

Selles õppetunnis tutvustame **Microsoft Toolboxi**: — Foundry võimalust määratleda kureeritud
tööriistakomplekt **ühe korra,**, hallata neid **keskselt**, ja teha need igale agendile kättesaadavaks ühe **ühise
juhitud lõpp-punkti kaudu**. Teenus [Toolbox on üldiselt saadaval](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
üksikute tööriistade ja kliendipõhiste integratsioonide väljalaskestaatus võib erineda.

## Õpieesmärgid

Selle õppetunni lõpuks oskate:

- Selgitada tööriistade vohamise probleemi, mida Toolbox lahendab.
- Kirjeldada, kuidas Toolboxi tööriistu luua, leida, kasutada ja hallata.
- **Luua** Foundry SDK abil Toolboxi versioon.
- **Kasutada** Toolboxi kohalikust Microsoft Agent Frameworki agendist ühe MCP-lõpp-punkti kaudu.
- Kasutada **versioonimist** tööriistamuudatuste tarnimiseks ilma agendi koodi muutmata või seda uuesti juurutamata.
- Rakendada **halduse**: RBAC-i, mandaatide sisestamist ja kaitsepiirde (RAI) eeskirju.

---

## Eeltingimused

1. Läbitud [4. õppetund](../lesson-4-agentdeployment/README.md) ja võimaluse korral ka
   [5. õppetund](../lesson-5-hosted-agents-production/README.md).
2. Microsoft Foundry **projekt, mille puhul teil on luba Toolboxi ressursse luua ja hallata.** Microsoft Foundry
3. **Autenditud Azure CLI:** Näidis küsib märke `az login`kasutades teie arendaja identiteeti.
   `https://ai.azure.com/.default` oma arendaja identiteeti.
4. **Python 3.12+** ja kursuse sõltuvused installitud (`python -m pip install -r requirements.txt`
   hoidla juurkaustast).
5. Mudeli juurutus (näiteks `gpt-5.1`). Määra juurkaustas `.env`oma projekti lõpp-punktiks ja `FOUNDRY_PROJECT_ENDPOINT`
   oma projekti lõpp-punktiks ning `FOUNDRY_MODEL` väärtuseks **juurutuse nimi**.

---

## 1. Probleem: tööriistade vohamine

Üks agent võib sõltuda paljudest tööriistadest — REST API-dest, MCP-serveritest, konnektoritest ja voogudest — millest igaühel on
oma autentimismudel ja vastutav meeskond. Organisatsiooniüleselt skaleerimisel:

- Meeskonnad **rakendavad samu tööriistu uuesti** üksteisest sõltumatult.
- **Mandaadid dubleeritakse** agentide ja hoidlate vahel.
- **Haldus muutub ebaühtlaseks** — iga agent jõustab (või unustab) eeskirju omal moel.
- Tööriistade olemasolu ja nende kasutajate kohta **on vähe ülevaadet** .

Arendajad jäävad toppama — mitte seepärast, et mudelid poleks võimekad, vaid seepärast, et **tööriistade integreerimisest saab
kitsaskoht**.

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

Ettevõtetel on taristu juba olemas — lüüsid, mandaatide hoidlad, eeskirjad ja jälgitavus.
Puudu oli arendajakogemus, mis koondaks selle millekski **korduskasutatavaks,
leitavaks ja vaikimisi juhituks**. See ongi Toolbox.

---

## 2. Mis on Toolbox

Toolbox **Toolbox** on **hallatav Foundry ressurss**. Määratlete kureeritud tööriistakomplekti ühe korra, haldate
seda Foundrys keskselt ja teete selle kättesaadavaks **ühe MCP-ga ühilduva lõpp-punkti kaudu** mida iga
agent saab kasutada. Käitusajal haldab platvorm **mandaatide sisestamist, märkide värskendamist ja
ettevõtte eeskirjade jõustamist**.

Kuna Toolbox on hallatav ressurss, saate tööriistu lisada, eemaldada või ümber seadistada **ilma
agendi koodi muutmata** — agent ühendub alati sama lõpp-punktiga.

Ülevaade [Toolboxi ülevaade](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
kirjeldab nelja tööriistadega töötamise viisi:

| Sammas | Võimalus |
|--------|-----------------|
| **Loomine** | Valige tööriistad, seadistage nende ühendused ja avaldage versioon. |
| **Avastamine** | Kasutage tööriistaotsingut asjakohaste tööriistade leidmiseks, selle asemel et loetleda iga mudelipäringuga kõik määratlused. |
| **Kasutamine** | Ühendage agent ühe MCP-ga ühilduva lõpp-punktiga, et tööriistu leida ja kutsuda. |
| **Haldus** | Hallake keskselt juurdepääsu, eeskirju ja versioonide kasutuselevõttu. |

Kasutusliides on **avatud**: Toolboxi saab kasutada iga MCP-ga ühilduv käituskeskkond või klient —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio või
kohandatud kood.

Toolboxe jagatakse eri tüüpi agentide vahel; need pole mõeldud ainult majutatud agentidele.
Microsoft Copilot harnessi kasutav prompt-agent **(eelversioonis)** saab Toolboxi kutsuda, kuid tema enda
eksemplari identiteedil peab olema projekti jaoks **Foundry User** roll, mis on teie kasutajarollist eraldi.
Määrake see roll alles pärast agendi loomist; vaadake jaotist
[harnessi identiteedi eeltingimused](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Toolboxi kuuluda võivad tööriistatüübid

Veebiotsing · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **agentidevaheline
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · oskuste viited (eelversioonis), lisaks
**kaitsepiire (RAI) eeskiri** mis rakendatakse Toolboxi tasemel.

> **Nõuanne:** Kasutage eristuvaid nimesid ja selgeid kirjeldusi, et mudel suudaks sarnaseid tööriistu eristada.
> Vaadake [Toolboxi juhendist](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> teavet tööriistade, piirkondade, mudelite ja klientide toe kohta.

---

## 3. Toolboxi loomine

Kursuse `azure-ai-projects` paketiga kasutage `project.toolboxes.create_version` ja
Toolboxi tööriista eriklassi. Järgmine näide avaldab versiooni, mis sisaldab kirjutuskaitstud
Microsoft Learni dokumentatsiooniotsingut. **Selle käivitamisel kirjutatakse teie Foundry projekti**. Kui teil on juba
Toolbox olemas, jätke see samm vahele ja kasutage selle tarbija lõpp-punkti.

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

Avalik Learn MCP server ei vaja allavoolu mandaati. Kaitstud serveri puhul
seadistage Foundry **ühendus** ja viidake sellele `project_connection_id`; ärge lisage API
võtit oma agenti. Toolboxe saate hallata ka REST API abil, `azd`või Foundry Toolkitiga.

---

## 4. Toolboxi kasutamine oma agendis

Toolbox pakub **MCP-lõpp-punkti**. Selleks on kaks võimalust:

| Roll | Lõpp-punkt | Millal kasutada |
|------|----------|-------------|
| **Toolboxi tarbija** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Agentide ühendamine. Pakub alati **vaikeversiooni**. |
| **Toolboxi arendaja** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Konkreetse versiooni testimine enne selle kasutusele võtmist. |

> **Ühendage agendid *tarbija* lõpp-punktiga.** Kuna see pakub alati vaikeversiooni, saate
> uusi versioone kasutusele võtta **ilma agendi koodi muutmata või seda uuesti juurutamata**.

### Kohaliku agendi ühendamine

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) kasutab `FoundryToolbox`, mille pakub
eelväljalaske `agent-framework-foundry-hosting` pakett. Erinevalt majutatud MCP-tööriistast, mille kutsub mudeliteenus,
töötab see adapter teie agendiprotsessis. See autentib **nii** tööriistade avastamise kui ka tööriistakutsed
ning teisendab Toolboxi tööriistapõhised heakskiiduseaded Agent Frameworki heakskiidupäringuteks.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Määra need muutujad oma juurkaustas `.env`. Kasuta enda Toolboxi usaldatud HTTPS-lõpp-punkti:
adapter saadab sellele URL-ile Foundry kandjamärgise.

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Kontrollige esmalt.** Kasutage autentitud MCP-klienti koos **versioonipõhise** lõpp-punktiga ja
> `tools/list` et kontrollida tööriistade nimesid. Loendi nägemine tõendab avastamist, mitte allavoolu juurdepääsu: enne versiooni kasutuselevõttu katsetage
> kirjutuskaitstud tööriista kutsumist.

### Käivitage kasutamise näidis

Hoidla juurkaustast:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Avage kohalik DevUI URL, mis väljastati pordi **8096**. jaoks. Kui küsitakse, kasutage DevUI märgist, mis väljastati
teie terminalis; see kehtib ainult selle kohaliku seansi jaoks. Eeltoodud näite puhul paluge: „Otsi Microsoft
Learnist Foundry Toolboxi eeltingimusi.” Kontrollige tööriista nime ja argumente enne
otsingu heakskiitmist. Kui avastamine või kutsumine tagastab `401` või `403`, kontrollige, milline identiteet
pääseb Toolboxile juurde ja eraldi ka seda, milline ühendus pääseb juurde selle allavoolu teenusele.

Näidise ühenduse kontrollimiseks **ilma Azure'ita**, käivitage `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
See kasutab tagasisideaadressiga MCP-serverit ja sünteetilist märgist, mitte Foundry projekti.

---

## 5. Versioonimine: tarnige tööriistamuudatusi turvaliselt

Toolboxi versioonimine annab teile selgesõnalise kontrolli muudatuste rakendumise üle:

1. **Looge** värskendatud tööriistakomplektiga uus Toolboxi versioon.
2. **Testige** seda versioonipõhises (arendaja) lõpp-punktis.
3. **Võtke** see kasutusele `default_version` kui olete valmis.

Iga agent, mis on suunatud **tarbija** lõpp-punktile, saab kasutusele võetud versiooni automaatselt — **ilma
koodimuudatuste ja uuesti juurutamiseta**. (Esimene loodud versioon võetakse vaikeversioonina automaatselt kasutusele.)

See on tööriistahalduse vaste sinise ja/rohelise keskkonna juurutusele: valideerite muudatuse eraldi keskkonnas,
seejärel muudate korraga kõigi tarbijate vaikeversiooni.

---

## 6. Haldus: kuidas Toolbox parandab kontrolli

Toolbox on **vaikimisi juhitud**. Olulised haldusvõimalused:

- **RBAC.** Andke Toolboxi projekti puhul **Foundry User** roll **arendajale,** kes
  haldab versioone, ning OAuth-voogude puhul igale **lõppkasutajale,** kelle identiteeti vahendatakse.
  Prompt-agendid vajavad rollimäärangut ka oma eksemplari identiteedile. Majutatud agentide puhul
  kontrollige kutsuva identiteedi ja ühenduse autentimisnõudeid, selle asemel et eeldada,
  et teie arendajaõigused kanduvad käituskeskkonda üle.
- **Kesksed mandaadid.** Tööriistade mandaadid asuvad Foundry **ühendustes,**, mitte agendi koodis
  ega `.env` failides. Platvorm sisestab need ja värskendab käitusajal märke.
- **Kaitsepiirded (RAI eeskiri).** Lisage Toolboxi versioonile nimega vastutustundliku tehisintellekti eeskiri, kasutades
  `policies.rai_config.rai_policy_name`funktsiooni. See töötab **Toolboxi tasemel**, sõltumatult mis tahes
  mudelitaseme sisufiltrist ning sõelub tööriista sisendeid ja väljundeid.
- **MCP heakskiit.** `tools/list` teavitab tööriistapõhisest eeskirjast. Toolboxi lõpp-punkt **ei**
  blokeeri `tools/call` seda `require_approval="always"`: **agendi käituskeskkond** peab enne iga kutset peatuma ja kasutaja otsust ootama. Ärge tühistage adapteri metaandmete eeskirja üldise valikuga „never require”. Vaadake
  üldist „never require” seadet. Vaadake
  Lisateavet leiate jaotisest [Tööriista heakskiidu jõustamine](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Privaatvõrgundus.** Toolbox toetab virtuaalvõrgu konfiguratsioone ettevõtetele, kes soovivad
  hoida liiklust oma võrgu piires.
- **Nähtavus.** Kuna tööriistad on keskselt kataloogitud, saate lõpuks ülevaate sellest, mis
  on olemas ja kes neid kasutab.

---

## Praktilised harjutused

1. **4. õppetunni ümbertöötamine.** 4. õppetunni agent määratleb Microsoft Learn MCP tööriista otse koodis. Joonistage skeem, kuidas
   viiksite selle tööriista `agent-tools` Toolboxi ja suunaksite `main.py` selle Toolboxi tarbija
   lõpp-punkti. Mis muutub `main.py`kohas? Mis sinna enam ei kuulu?
2. **Versiooni uuenduse kavandamine.** Peate lisama veebiotsingu tööriista aktiivsesse Toolboxi, mida kasutavad viis
   agenti. Kirjeldage loomise → testimise → kasutuselevõtu järjestust ja selgitage, miks ükski viiest agendist
   ei vaja uuesti juurutamist.
3. **Valige autentimise identiteedid.** OAuth-põhist MCP-tööriista kutsuva majutatud agendi puhul, mis kasutab
   Toolboxi, loetlege, millistele identiteetidele on vaja **Foundry User** rolli ja miks.
4. **Kaitsepiirde paigutus.** Selgitage mudelitaseme sisufiltri ja
   Toolboxi kaitsepiirde erinevust ning tooge üks olukord, kus vajate just Toolboxi kaitsepiiret.

---

## Seotud teema: oskused

Toolbox jagab **tööriistu** (asju, mida agent saab kutsuda). **Oskus** jagab **juhiseid** (teadmiste versioonitud paketti, mida agent järgib). [14. õppetund](../lesson-14-memory-and-skills/README.md) (eelversioonis) võrdleb neid kahte ning näitab, kuidas oskust luua ja versioonida.

---

## Ressursid

- [Toolboxi loomine, testimine ja juurutamine Foundrys](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Tööriistakataloog — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry pakkuja (tööriistad)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Kaitsepiirete ülevaade](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Foundry kasutamise alustamine VS Code'is (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service'i ülevaade](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-agendid Foundry Agent Service'is](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copilot harnessi kasutamine prompt-agentidega (eelversioonis)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harnessi teadaanne ja majutatud agentide töökindlus](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft Copilot harnessi toel töötavad agendid Copilot Studios](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Võrdle Microsoft 365 Copiloti deklaratiivseid ja kohandatud mootoriga agente](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Frameworki integreerimine Foundry Agent Service’iga](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Eelmine:** [Õppetund 5 — tootmiskeskkonnas majutatud agendid](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Järgmine:** [Õppetund 7 — mitmeagendilised süsteemid ja A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
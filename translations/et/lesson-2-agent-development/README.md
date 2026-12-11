# Õppetund 2: agentide arendamine

Õppetunnis 1 seostasid sisseelamisega seotud küsimused tööriistadega. Siin seadistad oma esimese kohaliku agendi, kontrollid vastust töötajate kataloogi põhjal ja vaatad, kuidas koordinaator suunab päringu spetsialistile.

## Tööriistad ja seadistusjuhised

### Microsoft Foundry

Näited töötavad sinu Python-protsessis ja kasutavad [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) mudeli järelduste tegemiseks ja majutatud tööriistade kasutamiseks. Nende DevUI avamine ei juuruta agenti. Sõnumite saatmise ja failide talletamisega võivad kaasneda tasud.

### OpenAI mudelid

Selle kursuse agendikoodinäited on seadistatud kasutama OpenAI mudeleid järgmise kaudu: [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Järgi juhiseid [Microsoft Foundry ressursside seadistamine](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) järgmise juurutamiseks: `gpt-5.1` vestluse jaoks. Koodimisülesannete jaoks juuruta samas projektis ka `gpt-5-codex` Kirjuta üles **juurutuste nimed**, need ei pea olema mudelite nimed.

### Microsoft Agent Framework

Nagu varem mainitud, kasutame [Microsoft Agent Frameworki](https://github.com/microsoft/agent-framework) nii tehisintellekti agentide loomiseks kui ka nende orkestreerimiseks.

Loo hoidla juurkaustas virtuaalkeskkond, kasutades **Python 3.12 või uuemat versiooni** ja aktiveeri see. Seejärel installi kursuse jaoks fikseeritud versioonidega paketid:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Azure'is autentimine

Agendid autendivad end Microsoft Foundrys Azure CLI mandaatidega
(`AzureCliCredential`)seega pead enne mis tahes näite käivitamist sisse logima:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Veendu, et sinu kontol oleks Foundry projektis roll **Foundry User** et see saaks agente luua
ja testida. Varem kandis see roll nime **Azure AI User**; selle rolli ID ja põhiõigused
pole muutunud. Vaata [Foundry rollipõhine juurdepääsu reguleerimine](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
kui portaalis kuvatakse ümbernimetamise käigus endiselt vana nimi.

### .env-muutujate seadistamine

Selle kursuse koodinäidete käivitamiseks pead looma `.env` faili selle projekti juurkausta. 

Lihtsamaks tegemiseks võid kopeerida kaasasoleva `.env.example` faili:

```bash
cp .env.example .env
``` 

Täida need juurutuse sätted:

| Muutuja | Mis see on | Kust see leida |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Sinu Foundry **projekti** lõpp-punkt, mis lõpeb väärtusega `/api/projects/<project>` | Foundry portaal → sinu projekt → **Ülevaade** → *Lõpp-punktid* |
| `FOUNDRY_MODEL` | Mudelijuurutuse nimi, millel sinu agendid töötavad (näiteks `gpt-5.1`) | Foundry portaal → **Mudelid ja lõpp-punktid** |
| `FOUNDRY_CODING_MODEL` | Koodimiseks kasutatav juurutus (vaikimisi on `gpt-5-codex`) | Sama projekt → **Mudelid ja lõpp-punktid** |

### Töötajate vektorsalve loomine

Töötajaagent, üleandmise töövoog ja 3. õppetund otsivad töötajate kataloogist, mida hoitakse
Microsoft Foundry **vektorsalves**. Loo see üks kord ja kopeeri väljastatud ID oma `.env`
sisse järgmiselt: `VECTOR_STORE_ID` (käivita hoidla juurkaustast, et see leiaks sinu `.env`):

```bash
python setup_vector_store.py
```

Mõlemad seadistamise käivituskohad laadivad üles sama [`data/employees.md`](../data/employees.md) uude salve; käivita neist ainult üks. Kui kasutad enda salvestuskontot, kontrolli [failiotsingu õigusi](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)sealhulgas õigust **Storage Blob Data Contributor** üleslaadimiseks.

### Näite käivitamine

Iga agent käivitab oma kohaliku DevUI. Näiteks:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Ava `http://localhost:8090`. Kui DevUI küsib kandjatõendit, kleebi sinna terminalist saadud **kohaliku DevUI tunnus** mitte oma Azure'i ega GitHubi mandaate. Proovi küsida „Who manages the AI Engineering Team?” ja võrdle vastust järgmisega: [`data/employees.md`](../data/employees.md). Peata server klahvikombinatsiooniga Ctrl+C. Kasuta vektorsalvet uuesti 3. õppetunnis; kursuse lõpetamisel eemalda see ja üles laaditud fail projektist.

## Selle õppetunni agendid

Iga näidis on Microsoft Agent Frameworkiga loodud eraldiseisev agent. Koos
rakendavad need sinu kujundatud stsenaariume [1. õppetunnis](../lesson-1-agent-design/README.md):

| Näidis | 1. õppetunni stsenaarium | Kasutatav tööriist | Port |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Stsenaarium 1 — töötajate otsing | Foundrys majutatud **failiotsing** vektorsalves | 8090 |
| `task-recommendation-agent.py` | Stsenaarium 2 — ülesannete soovitamine | **GitHubi MCP** server (majutatud MCP-tööriist) | 8095 |
| `azure-learning-agent.py` | Stsenaarium 3 — koodiassistent (uurimine) | **Microsoft Learni MCP** server (majutatud MCP-tööriist) | 8092 |
| `coding-agent.py` | Stsenaarium 3 — koodiassistent (kood) | Koodimudel otse; Code Interpreteri tööriista pole | 8093 |
| `learning-recommendation-agent.py` | Tugiagent | Learn MCP + arutlus | 8091 |
| `agent-orchestration.py` | Suunab inimeste, õppimise ja koodimisega seotud küsimusi (ei kutsu GitHubi) | mitme agendi **üleandmise** orkestreerimine | 8094 |

Üleandmise proovimiseks käivita `python lesson-2-agent-development/agent-orchestration.py` ja ava port 8094. Küsi „Show me a Python example of an HTTP-triggered Azure Function.” Jälgi, kuidas triaaž suunab päringu dokumentatsiooni jaoks õppimisagendile ja seejärel koodilõigu saamiseks koodiagendile. Vaata loodud kood enne selle ise käivitamist üle.

> **Märkus ülesannete soovitamise agendi kohta.** `task-recommendation-agent.py` vajab
> `GITHUB_PERSONAL_ACCESS_TOKEN` sinu `.env` (loo see aadressil
> <https://github.com/settings/personal-access-tokens/new>). See loeb arendaja hiljutisi
> GitHubi commit'e ja avatud probleeme sinu määratud hoidlas. Kasuta piiratud õigustega lühiajalist
> luba, millel on kirjutuskaitstud **sisu** ja **probleemide** juurdepääs ainult soovitud hoidlatele.
> Agent edastab loa Foundry kaudu GitHubi. Ära kleebi seda DevUIsse.

Kui soovid võrrelda neid protsessisiseseid agente Foundry versioonitud ressursiga, jätka teemaga [salvestatud prompt-agent ja Microsoft Copiloti harness'i näited](./saved-agents/README.md). Kui soovid, et kasutaja saaks agendiga rääkida, selle asemel et teksti sisestada, vaata [11. õppetund: häälagendid](../lesson-11-voice-agents/README.md).

## Ressursid

- [Foundry Agent Service'i ülevaade](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-agendid Foundry Agent Service'is](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copiloti harness'i kasutamine prompt-agentidega (eelversioon)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copiloti harness'i teadaanne ja majutatud agentide vastupidavus](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft Copiloti harness'i toega agendid Copilot Studios](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copiloti deklaratiivsete ja kohandatud mootoriga agentide võrdlus](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Frameworki integreerimine Foundry Agent Service'iga](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Rollipõhine juurdepääsu reguleerimine Microsoft Foundrys](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
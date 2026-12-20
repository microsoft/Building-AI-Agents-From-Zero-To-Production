# Õppetund 2: agentide arendamine

Õppetunnis 1 sidusite sisseelamisküsimused tööriistadega. Siin seadistate oma esimese kohaliku agendi, kontrollite vastust töötajate kataloogi põhjal ja näete, kuidas koordinaator suunab päringu spetsialistile.

## Tööriistad ja seadistusjuhised

### Microsoft Foundry

Näidised käitatakse teie Python-protsessis ning need kasutavad [Microsoft Foundryt](https://azure.microsoft.com/en-us/products/ai-foundry) mudeli käitamiseks ja hostitud tööriistade kasutamiseks. Nende DevUI avamine ei juuruta agenti. Sõnumite saatmine ja failide salvestamine võib olla tasuline.

### OpenAI mudelid

Selle kursuse agendikoodinäidised on seadistatud kasutama OpenAI mudeleid kaudu [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Järgige juhiseid [Microsoft Foundry ressursside seadistamine](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) et juurutada `gpt-5.1` vestluse jaoks. Koodipäringute korral juurutage lisaks `gpt-5-codex` samas projektis. Märkige üles **juurutuste nimed**, mis ei pea olema mudelite nimed.

### Microsoft Agent Framework

Nagu varem mainitud, kasutame [Microsoft Agent Frameworki](https://github.com/microsoft/agent-framework) nii oma tehisintellekti agentide loomiseks kui ka nende orkestreerimiseks.

Looge hoidla juurkaustas virtuaalkeskkond, kasutades **Python 3.12 või uuemat versiooni** ja aktiveerige see. Seejärel installige kursuse fikseeritud paketiversioonid:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Azure'iga autentimine

Agendid autentivad end Microsoft Foundrys Azure CLI mandaatide abil
(`AzureCliCredential`), seega peate enne näidiste käivitamist sisse logima:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Veenduge, et teie kontol oleks Foundry projektis roll **Foundry kasutaja** et see saaks agente luua
ja testida. Selle rolli varasem nimi oli **Azure AI kasutaja**; selle rolli ID ja põhi
õigused on samad. Lisateavet leiate teemast [Foundry rollipõhine juurdepääsukontroll](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
kui portaalis kuvatakse nimemuutuse järkjärgulise kasutuselevõtu ajal endiselt vana nimi.

### .env muutujate seadistamine

Selle kursuse koodinäidiste käivitamiseks peate looma `.env` faili selle projekti juurkaustas. 

Asja lihtsustamiseks saate kopeerida kaasasoleva `.env.example` faili:

```bash
cp .env.example .env
``` 

Täitke need juurutussätted:

| Muutuja | Mis see on | Kust selle leida |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Teie Foundry **projekti** lõpp-punkt, mis lõpeb tekstiga `/api/projects/<project>` | Foundry portaal → teie projekt → **Ülevaade** → *Lõpp-punktid* |
| `FOUNDRY_MODEL` | Mudeli juurutuse nimi, millel teie agendid töötavad (näiteks `gpt-5.1`) | Foundry portaal → **Mudelid ja lõpp-punktid** |
| `FOUNDRY_CODING_MODEL` | Koodikirjutamiseks kasutatav juurutus (vaikimisi on `gpt-5-codex`) | Sama projekt → **Mudelid ja lõpp-punktid** |

### Töötajate vektorsalve loomine

Töötajaagent, üleandmise töövoog ja õppetund 3 otsivad töötajate kataloogist, mis asub
Microsoft Foundry **vektorsalves**. Looge see üks kord ning kopeerige selle väljastatud ID oma `.env`
-i kui `VECTOR_STORE_ID` (käivitage hoidla juurkaustast, et see leiaks teie `.env`):

```bash
python setup_vector_store.py
```

Mõlemad seadistuse käivituskohad laadivad üles sama [`data/employees.md`](../data/employees.md) uude salve; käivitage ainult üks neist. Kui kasutate oma salvestuskontot, kontrollige [failiotsingu õigusi](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), sealhulgas **Storage Blob Data Contributor** üleslaadimiste jaoks.

### Näidise käivitamine

Iga agent käitab oma kohalikku DevUI-d. Näiteks:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Avage `http://localhost:8090`. Kui DevUI küsib kandja luba, kleepige sinna terminalist saadud **kohaliku DevUI luba** mitte oma Azure'i või GitHubi mandaate. Küsige „Kes juhib tehisintellekti insenerimeeskonda?” ja kontrollige vastust [`data/employees.md`](../data/employees.md)põhjal. Peatage server klahvikombinatsiooniga Ctrl+C. Kasutage vektorsalvet uuesti õppetunnis 3; kursuse lõpus eemaldage see ja projektist üles laaditud fail.

## Selle õppetunni agendid

Iga näidis on eraldiseisev agent, mis on loodud Microsoft Agent Frameworkiga. Üheskoos
rakendavad need stsenaariume, mille kavandasite [õppetunnis 1](../lesson-1-agent-design/README.md):

| Näidis | Õppetunni 1 stsenaarium | Kasutatav tööriist | Port |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Stsenaarium 1 — töötajate otsing | Foundry hostitud **failiotsing** vektorsalvest | 8090 |
| `task-recommendation-agent.py` | Stsenaarium 2 — ülesannete soovitamine | **GitHub MCP** server (hostitud MCP-tööriist) | 8095 |
| `azure-learning-agent.py` | Stsenaarium 3 — koodiassistent (uurimine) | **Microsoft Learn MCP** server (hostitud MCP-tööriist) | 8092 |
| `coding-agent.py` | Stsenaarium 3 — koodiassistent (kood) | Koodimudel otse; Code Interpreteri tööriista ei kasutata | 8093 |
| `learning-recommendation-agent.py` | Tugiagent | Learn MCP + arutlus | 8091 |
| `agent-orchestration.py` | Suunab inimeste, õppimise ja kodeerimisega seotud küsimusi (ei kasuta GitHubi) | Mitme agendi **üleandmise** orkestreerimine | 8094 |

Üleandmise proovimiseks käivitage `python lesson-2-agent-development/agent-orchestration.py` ja avage port 8094. Küsige „Näita mulle Pythoni näidet HTTP-päästikuga Azure'i funktsioonist.” Jälgige, kuidas päring suunatakse dokumentatsiooni saamiseks õppimisagendile ja seejärel koodilõigu saamiseks kodeerimisagendile. Enne koodi käivitamist vaadake see üle.

> **Märkus ülesannete soovitamise agendi kohta.** `task-recommendation-agent.py` vajab
> `GITHUB_PERSONAL_ACCESS_TOKEN` oma `.env` (looge see aadressil
> <https://github.com/settings/personal-access-tokens/new>). See loeb arendaja hiljutisi
> GitHubi sissekandeid ja hoidlas avatud probleeme. Kasutage täppisõigustega lühiajalist
> kirjutuskaitstud luba, millel on ainult soovitud hoidlates juurdepääs **sisule** ja **probleemidele** .
> Agent edastab loa Foundry kaudu GitHubile. Ärge kleepige seda DevUI-sse.

Et võrrelda neid protsessisiseseid agente Foundry versioonitud ressursiga, jätkake teemadega [salvestatud viibaagent ning Microsoft Copiloti keskkonna näited](./saved-agents/README.md). Et kasutaja saaks agendiga rääkida, mitte tippida, vaadake [õppetundi 11: häälagendid](../lesson-11-voice-agents/README.md).

## Ressursid

- [Foundry Agent Service'i ülevaade](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Viibaagendid Foundry Agent Service'is](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copiloti keskkonna kasutamine viibaagentidega (eelversioon)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copiloti keskkonna teadaanne ja hostitud agentide töökindlus](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft Copiloti keskkonnal põhinevad agendid Copilot Studios](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copiloti deklaratiivsete ja kohandatud mootoriga agentide võrdlus](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Frameworki integreerimine Foundry Agent Service'iga](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Rollipõhine juurdepääsukontroll Microsoft Foundrys](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
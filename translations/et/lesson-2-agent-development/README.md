# 2. õppetund: tehisintellekti agentide arendamine

Tere tulemast kursuse „Tehisintellekti agendi loomine nullist tootmiskeskkonnani“ teise õppetundi!

Selles õppetunnis käsitleme järgmist:

- tööriistad tehisintellekti agentide loomiseks
  
- arenduskeskkonna ressursside seadistamise juhised

- tehisintellekti agentide arendamise parimad tavad
  
- koodi ülevaade tehisintellekti agentide loomisest
  
Alustame sellest, milliseid tööriistu kasutame oma tehisintellekti agentide loomiseks.

## Tööriistad ja seadistamise juhised

### Microsoft Foundry

Juurdepääsuks suurtele keelemudelitele (LLM-id) kasutame [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry). Foundry kasutamisega kaasnevad kulud, seega järgige konto seadistamise juhiseid, kui teil veel juurdepääsu pole.

### OpenAI mudelid

Selle kursuse agendi koodinäited on seadistatud kasutama OpenAI mudeleid teenuse [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry).

Kasutage seda juhendit, et õppida, kuidas Foundrys mudelit juurutada: [Microsoft Foundry mudelite juurutamine Foundry portaalis](https://learn.microsoft.com/azure/ai-foundry/foundry-models/how-to/deploy-foundry-models?view=foundry-classic)

Valige üks GPT-5 seeria mudel (näiteks `gpt-5.1`) selle kursuse jaoks. Vältige kasutuselt kõrvaldatud mudeleid, nagu GPT-4o ja GPT-4.1, mille kasutusiga lõpeb 2026. aastal.

### Microsoft Agent Framework

Nagu varem mainitud, kasutame [Microsoft Agent Frameworki](https://github.com/microsoft/agent-framework) nii tehisintellekti agentide loomiseks kui ka nende orkestreerimiseks.

Teil on vaja **Python 3.12 või uuemat versiooni**. Microsoft Agent Frameworki ja muude vajalike pakettide installimiseks käivitage projekti juurkataloogis järgmine käsk:

```bash
pip install -r requirements.txt
```

### Azure’is autentimine

Agendid autendivad Microsoft Foundrys Azure CLI mandaatide abil
(`AzureCliCredential`), seega peate enne mis tahes näite käivitamist sisse logima:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Veenduge, et teie kontol oleks **Azure AI User** roll (või samaväärne roll) Foundry
projektis, et see saaks kasutada mudeli ja agendi API-sid.

### .env-muutujate seadistamine

Selle kursuse koodinäidete käivitamiseks peate looma `.env` faili selle projekti juurkataloogis. 

Asja lihtsustamiseks saate kopeerida kaasasoleva `.env.example` faili:

```bash
cp .env.example .env
``` 

Seejärel täitke kaks muutujat, mida agendid loevad (fail `FoundryChatClient` leiab need
automaatselt):

| Muutuja | Mis see on | Kust see leida |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Teie Foundry **projekti** lõpp-punkt, mis lõpeb `/api/projects/<project>` | Foundry portaal → teie projekt → **Ülevaade** → *Lõpp-punktid* |
| `FOUNDRY_MODEL` | Mudeli juurutuse nimi, millel teie agendid töötavad (näiteks `gpt-5.1`) | Foundry portaal → **Mudelid + lõpp-punktid** |

### Töötajate vektorandmehoidla loomine

Üks näide — **Employee Search Agent** — otsib töötajate kataloogist, mida hoitakse
Microsoft Foundry **vektorandmehoidlas**. Looge see üks kord ja kopeerige väljastatav ID oma `.env`
muutujana `VECTOR_STORE_ID` (käivitage hoidla juurkataloogist, et see leiaks teie `.env`):

```bash
python lesson-2-agent-development/setup_vector_store.py
```

### Näite käivitamine

Iga agent käivitab oma kohaliku DevUI. Näiteks:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Seejärel avage kuvatud `http://localhost:<port>` URL brauseris, et agendiga vestelda.

## Selle õppetunni agendid

Iga näide on Microsoft Agent Frameworkiga loodud iseseisev agent. Koos nad
rakendavad stsenaariume, mille kavandasite [1. õppetunnis](../lesson-1-agent-design/README.md):

| Näide | 1. õppetunni stsenaarium | Kasutatav tööriist | Port |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Stsenaarium 1 — töötajate otsing | Foundrys hostitud **failide otsing** vektorandmehoidla kaudu | 8090 |
| `task-recommendation-agent.py` | Stsenaarium 2 — ülesannete soovitamine | **GitHub MCP** server (hostitud MCP-tööriist) | 8095 |
| `azure-learning-agent.py` | Stsenaarium 3 — koodiassistent (uurimistöö) | **Microsoft Learn MCP** server (hostitud MCP-tööriist) | 8092 |
| `coding-agent.py` | Stsenaarium 3 — koodiassistent (kood) | **Code Interpreter** | 8093 |
| `learning-recommendation-agent.py` | Abistav agent | Learn MCP + arutlus | 8091 |
| `agent-orchestration.py` | Seob stsenaariumid kokku | Mitme agendi **üleandmise** orkestreerimine | 8094 |

> **Märkus ülesannete soovitamise agendi kohta.** `task-recommendation-agent.py` vajab
> `GITHUB_PERSONAL_ACCESS_TOKEN` teie `.env` (looge see siin:
> <https://github.com/settings/personal-access-tokens/new>). See loeb arendaja hiljutist
> GitHubi tegevust ja soovitab 1–3 sobivat avatud ülesannet — täpselt nii, nagu on kavandatud 2. stsenaariumis.
> See on ainus näide, mis kasutab GitHubi; teised vajavad ainult teie Foundry projekti.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
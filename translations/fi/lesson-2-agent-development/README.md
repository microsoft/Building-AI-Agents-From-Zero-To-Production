# Oppitunti 2 Agenttien kehitys

Oppitunnissa 1 yhdistit perehdytyskysymykset työkaluihin. Tässä määrität ensimmäisen paikallisen agenttisi, tarkistat vastauksen työntekijähakemistosta ja näet, miten koordinaattori välittää pyynnön asiantuntijalle.

## Työkalut ja asennusohjeet

### Microsoft Foundry

Esimerkit suoritetaan Python-prosessissasi, ja ne käyttävät [Microsoft Foundrya](https://azure.microsoft.com/en-us/products/ai-foundry) mallien päättelyyn ja isännöityihin työkaluihin. Niiden DevUI:n avaaminen ei ota agenttia käyttöön. Viestien lähettämisestä ja tiedostojen tallentamisesta voi aiheutua kuluja.

### OpenAI-mallit

Tämän kurssin agenttikoodiesimerkit on määritetty käyttämään OpenAI-malleja käyttäen [Microsoft Foundrya](https://azure.microsoft.com/en-us/products/ai-foundry).

Noudata [Microsoft Foundry -resurssien määritysohjeita](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) ottaaksesi käyttöön `gpt-5.1` keskustelua varten. Koodauspyyntöjä varten ota käyttöön myös `gpt-5-codex` samassa projektissa. Merkitse muistiin **käyttöönottojen nimet**, joiden ei tarvitse olla mallien nimiä.

### Microsoft Agent Framework

Kuten aiemmin mainittiin, käytämme [Microsoft Agent Frameworkia](https://github.com/microsoft/agent-framework) AI-agenttiemme luomiseen ja orkestrointiin.

Luo tietovaraston juuressa virtuaaliympäristö, jossa käytetään **Python 3.12:ta tai uudempaa** versiota, ja aktivoi se. Asenna sitten kurssin lukitut paketit:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Todentuminen Azureen

Agentit todentuvat Microsoft Foundryyn Azure CLI -tunnuksillasi
(`AzureCliCredential`), joten sinun tulee kirjautua sisään ennen minkään esimerkin suorittamista:

```bash
az login
# Jos sinulla on useampi kuin yksi tilaus, valitse se, jossa on Foundry-projektisi:
az account set --subscription "<your-subscription-id>"
```

Varmista, että tililläsi on **Foundry User** rooli Foundry-projektissa, jotta se voi luoda
ja testata agentteja. Tätä roolia kutsuttiin aiemmin nimellä **Azure AI User**; sen roolitunnus ja keskeiset
käyttöoikeudet ovat ennallaan. Katso [Foundryn roolipohjainen käyttöoikeuksien hallinta](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
jos portaalissa näkyy edelleen vanha nimi uudelleennimeämisen käyttöönoton aikana.

### .env-muuttujien asetus

Kun haluat suorittaa tämän kurssin koodiesimerkit, sinun täytyy luoda `.env`-tiedosto tämän projektin juurihakemistoon. 

Helpottaaksesi voit kopioida valmiin `.env.example` -tiedoston:

```bash
cp .env.example .env
``` 

Täytä nämä käyttöönoton asetukset:

| Muuttuja | Mikä se on | Mistä sen löytää |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Foundry- **projektisi** päätepiste, joka päättyy merkkiin `/api/projects/<project>` | Foundry-portaali → projektisi → **Yleiskatsaus** → *Päätepisteet* |
| `FOUNDRY_MODEL` | Mallin käyttöönoton nimi, jota agenttisi käyttävät (esimerkiksi `gpt-5.1`) | Foundry-portaali → **Mallit + päätepisteet** |
| `FOUNDRY_CODING_MODEL` | Koodaukseen käytettävä käyttöönotto (oletusarvo on `gpt-5-codex`) | Sama projekti → **Mallit + päätepisteet** |

### Luo työntekijöiden vektoritietovarasto

Työntekijäagentti, handoff-työnkulku ja oppitunnin 3 haku etsivät työntekijähakemistoa, joka sijaitsee
Microsoft Foundryn **vektoritietovarastossa**. Luo se kerran ja kopioi sen tulostama tunnus omaan `.env`
arvolla `VECTOR_STORE_ID` (suorita repositorion juuresta, jotta se löytää käyttämäsi `.env`):

```bash
python setup_vector_store.py
```

Molemmat määrityksen käynnistystavat lataavat saman [`data/employees.md`](../data/employees.md) uuteen tietovarastoon; suorita vain toinen. Jos käytät omaa tallennustiliäsi, tarkista [tiedostohakuun tarvittavat käyttöoikeudet](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), mukaan lukien **Storage Blob Data Contributor** latauksia varten.

### Suorita esimerkki

Jokainen agentti ajaa oman paikallisen DevUI:nsa. Esimerkiksi:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Avaa `http://localhost:8090`. Jos DevUI pyytää bearer-tunnusta, liitä **paikallinen DevUI-tunnus** päätteestä, älä Azure- tai GitHub-tunnuksiasi. Kokeile kysymystä ”Kuka johtaa AI Engineering -tiimiä?” ja tarkista vastaus [`data/employees.md`](../data/employees.md). Pysäytä palvelin painamalla Ctrl+C. Käytä vektoritietovarastoa uudelleen oppitunnilla 3; poista se ja ladattu tiedosto projektista, kun olet suorittanut kurssin.

## Tässä oppitunnissa esitellyt agentit

Jokainen esimerkki on itsenäinen agentti, joka on rakennettu Microsoft Agent Frameworkilla. Yhdessä ne
toteuttavat [Oppitunti 1](../lesson-1-agent-design/README.md) suunnittelemat skenaariot:

| Esimerkki | Oppitunnin 1 skenaario | Käytetty työkalu | Portti |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Skenaario 1 — työntekijähaku | Foundryn isännöimä **tiedostohaku** vektorivaraston päällä | 8090 |
| `task-recommendation-agent.py` | Skenaario 2 — tehtäväsuositus | **GitHub MCP** palvelin (isännöity MCP-työkalu) | 8095 |
| `azure-learning-agent.py` | Skenaario 3 — koodiassistentti (tutkimus) | **Microsoft Learn MCP** palvelin (isännöity MCP-työkalu) | 8092 |
| `coding-agent.py` | Skenaario 3 — koodiassistentti (koodi) | Koodausmalli suoraan; ei Code Interpreter -työkalua | 8093 |
| `learning-recommendation-agent.py` | Tukiagentti | Learn MCP + päättely | 8091 |
| `agent-orchestration.py` | Reitittää henkilöihin, oppimiseen ja koodaukseen liittyvät kysymykset (ei kutsu GitHubia) | Usean agentin **siirtojen** orkestrointi | 8094 |

Kokeillaksesi tehtävän luovutusta, käynnistä `python lesson-2-agent-development/agent-orchestration.py` ja avaa portti 8094. Pyydä: ”Näytä minulle Python-esimerkki HTTP-käynnisteisestä Azure Functionista.” Tarkista, että tehtävän ohjaus luovuttaa sen dokumentaatiota varten oppimisagentille ja sitten koodikatkelmaa varten koodausagentille. Tarkista luotu koodi ennen kuin suoritat sen itse.

> **Huomautus Task Recommendation Agentista.** `task-recommendation-agent.py` tarvitsee
> `GITHUB_PERSONAL_ACCESS_TOKEN` tililläsi `.env` (luo sellainen osoitteessa
> <https://github.com/settings/personal-access-tokens/new>). Se lukee kehittäjän viimeaikaisia
> GitHub-commit-teja ja avoimia ongelmia määrittämässäsi repositoriossa. Käytä tarkkarajaista, lyhytikäistä
> tunnusta, jonka käyttöoikeudet kohteisiin **Contents** ja **Issues** ovat vain lukuoikeudet, ja ne on rajattu haluttuihin repositorioihin.
> Agentti välittää tunnuksen Foundryn kautta GitHubiin. Älä liitä sitä DevUI:hin.

Jos haluat verrata näitä prosessin sisäisiä agentteja Foundryn versioituun resurssiin, jatka kohtaan [tallennetun kehotteen agentin ja Microsoft Copilot -testikehyksen esimerkit](./saved-agents/README.md). Jos haluat antaa käyttäjän puhua agentille kirjoittamisen sijaan, katso [Oppitunti 11: ääniagentit](../lesson-11-voice-agents/README.md).

## Resurssit

- [Foundry Agent Servicen yleiskatsaus](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Kehoteagentit Foundry Agent Servicessä](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Käytä Microsoft Copilot -harnessia kehotteisiin perustuvien agenttien kanssa (esiversio)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot -harnessin julkistus ja isännöityjen agenttien vikasietoisuus](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft Copilot -harnessin käyttämät agentit Copilot Studiossa](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Vertaa Microsoft 365 Copilotin deklaratiivisia ja mukautetun moottorin agentteja](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Frameworkin integrointi Foundry Agent Serviceen](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Roolipohjainen käyttöoikeuksien hallinta Microsoft Foundryssa](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
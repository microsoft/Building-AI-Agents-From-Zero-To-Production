# Oppitunti 2: agenttien kehittäminen

Oppitunnilla 1 yhdistit perehdytyskysymykset työkaluihin. Tässä määrität ensimmäisen paikallisen agenttisi, tarkistat vastauksen työntekijähakemistoa vasten ja näet, miten koordinaattori välittää pyynnön erikoistuneelle agentille.

## Työkalut ja asennusohjeet

### Microsoft Foundry

Esimerkit suoritetaan Python-prosessissasi, ja niissä käytetään [Microsoft Foundrya](https://azure.microsoft.com/en-us/products/ai-foundry) mallien päättelyyn ja isännöityihin työkaluihin. DevUI:n avaaminen ei ota agenttia käyttöön. Viestien lähettämisestä ja tiedostojen tallentamisesta voi aiheutua kuluja.

### OpenAI-mallit

Tämän kurssin agenttikoodiesimerkit on määritetty käyttämään OpenAI-malleja seuraavan kautta: [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Noudata ohjeita [Määritä Microsoft Foundry -resurssit](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) ottaaksesi käyttöön `gpt-5.1` keskusteluja varten. Ota koodauspyyntöjä varten käyttöön samassa projektissa myös `gpt-5-codex` ja kirjaa muistiin **käyttöönottojen nimet**, joiden ei tarvitse olla mallien nimiä.

### Microsoft Agent Framework

Kuten aiemmin mainittiin, käytämme [Microsoft Agent Frameworkia](https://github.com/microsoft/agent-framework) sekä tekoälyagenttien luomiseen että niiden orkestrointiin.

Luo virtuaaliympäristö repositorion juuresta käyttämällä versiota **Python 3.12 tai uudempaa** ja aktivoi se. Asenna sitten kurssin lukitut paketit:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Todentaminen Azureen

Agentit todentavat Microsoft Foundryyn Azure CLI -tunnistetiedoillasi
(`AzureCliCredential`), joten sinun on kirjauduttava sisään ennen esimerkkien suorittamista:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Varmista, että tililläsi on Foundry-projektissa rooli **Foundry User** jotta voit luoda ja
testata agentteja. Tämän roolin nimi oli aiemmin **Azure AI User**; ; sen roolitunnus ja keskeiset
käyttöoikeudet ovat ennallaan. Katso [Foundryn roolipohjainen käyttöoikeuksien hallinta](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
jos portaalissa näkyy edelleen vanha nimi nimenmuutoksen käyttöönoton aikana.

### Määritä .env-muuttujat

Tämän kurssin koodiesimerkkien suorittamista varten sinun on luotava `.env` tiedosto tämän projektin juurihakemistoon.

Voit helpottaa tätä kopioimalla mukana toimitetun `.env.example` tiedoston:

```bash
cp .env.example .env
``` 

Täytä nämä käyttöönottoasetukset:

| Muuttuja | Kuvaus | Mistä se löytyy |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Foundry-projektisi **projektin** päätepiste, jonka lopussa on `/api/projects/<project>` | Foundry-portaali → projektisi → **Yleiskatsaus** → *Päätepisteet* |
| `FOUNDRY_MODEL` | Mallin käyttöönoton nimi, jota agenttisi käyttävät (esimerkiksi `gpt-5.1`) | Foundry-portaali → **Mallit ja päätepisteet** |
| `FOUNDRY_CODING_MODEL` | Koodaukseen käytettävä käyttöönotto (oletusarvo on `gpt-5-codex`) | Sama projekti → **Mallit ja päätepisteet** |

### Luo työntekijöiden vektoritietovarasto

Työntekijäagentti, luovutustyönkulku ja oppitunti 3 hakevat työntekijähakemistosta, joka on tallennettu
Microsoft Foundryn **vektoritietovarastoon**. Luo se kerran ja kopioi sen tulostama tunnus tiedostoon `.env`
arvona `VECTOR_STORE_ID` (suoritetaan repositorion juuresta, jotta se löytää `.env`):

```bash
python setup_vector_store.py
```

Molemmat määrityksen käynnistyskohdat lataavat saman [`data/employees.md`](../data/employees.md) uuteen tietovarastoon; suorita vain toinen. Jos käytät omaa tallennustiliäsi, tarkista [tiedostohakuoikeudet](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), mukaan lukien **Storage Blob Data Contributor** lataamista varten.

### Suorita esimerkki

Jokaisella agentilla on oma paikallinen DevUI. Esimerkiksi:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Avaa `http://localhost:8090`. Jos DevUI pyytää haltijatunnusta, liitä siihen päätteessä näkyvä **paikallisen DevUI:n tunnus** äläkä Azure- tai GitHub-tunnistetietojasi. Kokeile kysymystä ”Kuka johtaa AI Engineering Teamia?” ja tarkista vastaus seuraavasta: [`data/employees.md`](../data/employees.md). Pysäytä palvelin näppäinyhdistelmällä Ctrl+C. Käytä samaa vektoritietovarastoa oppitunnilla 3; poista se ja ladattu tiedosto projektista, kun olet suorittanut kurssin.

## Tämän oppitunnin agentit

Jokainen esimerkki on itsenäinen Microsoft Agent Frameworkilla rakennettu agentti. Yhdessä ne
toteuttavat suunnittelemasi tilanteet [oppitunnilla 1](../lesson-1-agent-design/README.md):

| Esimerkki | Oppitunnin 1 tilanne | Käytetty työkalu | Portti |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Tilanne 1 — työntekijähaku | Foundryn isännöimä **tiedostohaku** vektoritietovarastossa | 8090 |
| `task-recommendation-agent.py` | Tilanne 2 — tehtäväsuositus | **GitHub MCP** palvelin (isännöity MCP-työkalu) | 8095 |
| `azure-learning-agent.py` | Tilanne 3 — koodausavustaja (tutkimus) | **Microsoft Learn MCP** palvelin (isännöity MCP-työkalu) | 8092 |
| `coding-agent.py` | Tilanne 3 — koodausavustaja (koodi) | suoraan koodausmallilla; ei Code Interpreter -työkalua | 8093 |
| `learning-recommendation-agent.py` | Tukiagentti | Learn MCP + päättely | 8091 |
| `agent-orchestration.py` | Välittää ihmis-, oppimis- ja koodauskysymykset eteenpäin (ei kutsu GitHubia) | Moniagenttinen **luovutus** orkestrointi | 8094 |

Kokeile luovutusta käynnistämällä `python lesson-2-agent-development/agent-orchestration.py` ja avaamalla portin 8094. Kysy ”Näytä Python-esimerkki HTTP-käynnisteisestä Azure-funktiosta.” Tarkista, että pyyntö ohjataan ensin dokumentaatiota varten oppimisagentille ja sitten koodausagentille koodikatkelman luomista varten. Tarkista luotu koodi ennen kuin suoritat sen itse.

> **Huomautus tehtäväsuositusagentista.** `task-recommendation-agent.py` tarvitsee
> `GITHUB_PERSONAL_ACCESS_TOKEN` omaasi `.env` (luo sellainen osoitteessa
> <https://github.com/settings/personal-access-tokens/new>). Se lukee kehittäjän viimeaikaiset
> GitHub-commitit ja avoimet ongelmat määrittämässäsi repositoriossa. Käytä hienojakoista, lyhytikäistä
> vain luku -käyttöoikeuksilla varustettua tunnusta, jolla on **Contents-** ja **Issues-** käyttöoikeudet vain haluamiisi repositorioihin.
> Agentti välittää tunnuksen Foundryn kautta GitHubiin. Älä liitä sitä DevUI:hin.

Jos haluat verrata näitä prosessin sisäisiä agentteja Foundryssa versioituun resurssiin, jatka kohtaan [tallennetun kehotteen agentti ja Microsoft Copilot -halliesimerkit](./saved-agents/README.md). Jos haluat käyttäjän puhuvan agentille kirjoittamisen sijaan, katso [Oppitunti 11: puheagentit](../lesson-11-voice-agents/README.md).

## Resurssit

- [Foundry Agent Servicen yleiskatsaus](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Kehoteagentit Foundry Agent Servicessä](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copilot -hallin käyttäminen kehoteagenttien kanssa (esiversio)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot -hallin esittely ja isännöityjen agenttien vikasietoisuus](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft Copilot -hallilla toimivat agentit Copilot Studiossa](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilotin deklaratiivisten ja mukautetun suoritusympäristön agenttien vertailu](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Frameworkin integrointi Foundry Agent Serviceen](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Roolipohjainen käyttöoikeuksien hallinta Microsoft Foundryssa](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
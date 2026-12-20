# Oppitunti 14: Pitkäkestoinen muisti ja uudelleenkäytettävät taidot Foundry-agenteille (esikatselu)

> **Tila: esikatselu. Learn tarkistettu 10. joulukuuta 2026.** Muistivarastot, muistin hakutyökalu, Foundryn
> taidot ja Microsoft Copilot -harness ovat kaikki esikatselutoimintoja. Nimet, rajoitukset ja alueet voivat
> muuttua. Katso [Microsoft Azuren esikatselupalveluiden lisäkäyttöehdot](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Mitä opit

- Miten **muistivarasto** säilyttää käyttäjää koskevia tietoja keskustelujen välillä ja miten se eroaa
  keskustelujen tallennuksesta, josta kerrotaan [oppitunnissa 5](../lesson-5-hosted-agents-production/README.md).
- Miten muistin rajaus tehdään käyttäjäkohtaisesti, liitetään se agenttiin muistin hakutyökalulla ja poistetaan
  käyttäjän muistot.
- Miten luodaan **taito** (versioitu `SKILL.md` paketti), julkaistaan versio 2 ja liitetään agenttiin tietty
  versio.
- Miten taidot eroavat työkaluista ja MCP-palvelimista, joiden hallintaa käsiteltiin [oppitunnissa 6](../lesson-6-toolbox/README.md).

## Edellytykset

| Tarve | Tiedot |
|------|--------|
| Foundry-projekti | Microsoft Foundry -projekti alueella, joka tukee muistia (sekä Copilot-harness, jotta taito voidaan liittää). Tarkista Learn-sivut kohdasta [Lähteet](#sources). |
| Rooli | Foundry User -rooli projektissa |
| Keskustelumalli | Käytössä oleva `gpt-5.1` käyttöönotto (`FOUNDRY_MODEL`) |
| Upotusmalli | Upotusten käyttöönotto samassa projektissa (`MEMORY_EMBEDDING_MODEL`). Learn-esimerkissä käytetään mallia `text-embedding-3-small`. Tarkista mallien käytöstäpoistoaikataulu ennen valintaa. |
| Työkalut | Python 3.12+, Azure CLI:hin kirjautuneena (`az login`), `azd` 1.40.2 tai uudempi sekä `azure.ai.skills` 1.0.1-laajennus |
| Paketit | `pip install -r requirements.txt` (käyttää `azure-ai-projects` 2.11.0) |
| Kustannukset | Upotusten käyttöönotosta, mallikutsuista ja muistin poiminnasta veloitetaan. Pidä kapasiteetti pienenä ja siivoa lopuksi. |

## 1. Käsitteet

### Muisti ja keskusteluhistoria

| | Keskustelujen tallennus (oppitunti 5) | Muistivarasto (tämä oppitunti, esikatselu) | Itse tallentamasi historia |
|---|---|---|---|
| Sisältää | yhden keskustelun kaikki vuorot | tiivistettyjä käyttäjätietoja, yhteenvetoja ja opittuja ohjeita | sen mukaan, miten sen suunnittelet |
| Kesto | yksi keskustelu | Keskustelujen välillä avaimena `scope` | kunnes poistat sen |
| Poiminta | Ei mitään (toistaminen) | chat-malli tekee tämän puolestasi, minkä jälkeen tiedot upotetaan hakua varten | Sinä kirjoitat sen |
| Tarvitsee | keskustelutunnuksen | chat-mallin, upotusmallin ja käyttäjäkohtaisen rajauksen | tietokannan ja noutokoodin |
| Poistaminen | Poista keskustelu | `delete_scope` yhden käyttäjän osalta tai poista varasto | oma koodisi |

Käytä muistia tietoihin, jotka agentti on *oppinut* henkilöstä. Käytä kuratoituun
yritystietoon Foundry IQ:ta tai AI Searchia ja käyttäjän omiin asiakirjoihin tiedostohakua.

### Taidot, työkalut ja MCP

| | Työkalu tai MCP-palvelin ([oppitunti 6](../lesson-6-toolbox/README.md)) | Taito (tämä oppitunti, esikatselu) |
|---|---|---|
| Mikä se on | Kutsuttava päätepiste, joka *suorittaa* jonkin toiminnon | Kansio, jossa on `SKILL.md` mallille ohjeet siitä, *miten* jokin tehdään |
| Versiointi | Työkalupakin versiot | Muuttumattomat taitoversiot ja vaihdettava oletusversio |
| Suorittaa koodia | Kyllä, palvelimella | Ei, se sisältää ohjeita (sekä valinnaisia viitetiedostoja) |

Taidon voi kiinnittää kehoteagenttiin, joka käyttää Microsoft Copilot -harnessia (esikatselu), liittää
työkalupakkiin tai ladata agenttiprojektiin.

## 2. Muisti

### Luo upotusten käyttöönotto

Muistivarasto tarvitsee upotusten käyttöönoton. Luo sellainen Foundry-tililläsi (käyttöönotot sijaitsevat
tilillä, eivät tilauksessa). Kapasiteetti 1 riittää tähän oppituntiin. Jos `Standard` ei ole tarjolla
alueellasi, käytä `GlobalStandard`.

**PowerShelliä**

```powershell
az cognitiveservices account deployment create `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding --model-name text-embedding-3-small `
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

**bashia**

```bash
az cognitiveservices account deployment create \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding --model-name text-embedding-3-small \
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

### Määritä ympäristö

Kopioi `.env.example`, täydennä tiedot ja vie ne ympäristömuuttujiksi. Esimerkki yhtä istuntoa varten:

**PowerShell**

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:MEMORY_EMBEDDING_MODEL = "lesson14-embedding"
$env:MEMORY_STORE_NAME = "lesson14-memory"
$env:MEMORY_AGENT_NAME = "lesson14-memory-agent"
```

**bash**

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export FOUNDRY_MODEL="gpt-5.1"
export MEMORY_EMBEDDING_MODEL="lesson14-embedding"
export MEMORY_STORE_NAME="lesson14-memory"
export MEMORY_AGENT_NAME="lesson14-memory-agent"
```

### Luo varasto ja agentti ja suorita sitten esittely

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` luo muistivaraston (`MemoryStoreDefaultDefinition` chat- ja upotusmalleillasi,
käyttäjäprofiilin ja chat-yhteenvedon ollessa käytössä) sekä kehotusagentin, jolla on `MemorySearchPreviewTool`. Työkalun
laajuus on `{{$userId}}`, jonka Foundry täyttää kussakin kutsussa lähettämästäsi `x-memory-user-id` otsakkeesta.

`demo` suorittaa kolme keskustelua:

1. Alice kertoo olevansa kasvissyöjä, pitävänsä tummapaahtoisesta kahvista ja työskentelevänsä Pythonilla.
2. Komentosarja odottaa **kerran** (oletusarvoisesti 70 s) koska poiminta on asynkronista ja viiveellä ajoitettua
   `update_delay`.
3. Alicelle aloitetaan aivan uusi keskustelu ja kysytään, mitä tilata. Agentti muistaa hänen tietonsa.
4. Bobille aloitetaan uusi keskustelu ja kysytään sama kysymys. Agentti ei tiedä hänestä mitään.

Havaittu tuloste (lyhennetty):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### Tarkastele ja poista käyttäjän muistoja

```text
python memory_agent.py show alice
python memory_agent.py forget alice
python memory_agent.py show alice
```

```text
5 memories for alice
Deleted all memories for alice
0 memories for alice
```

Viisi kohdetta sisälsivät profiilitietoja, chat-yhteenvedon ja kaksi *toiminnallista* kohdetta (opittuja
ohjeita). Toiminnallinen muisti on oletusarvoisesti käytössä, joten tietoja on odotettavissa enemmän kuin kirjoittamasi faktat.

### Tietosuoja ja turvallisuus

- Muistivarastoihin tallennetaan henkilötietoja. Kerro käyttäjille, mitä säilytetään, ja tarjoa heille mahdollisuus poistaa tiedot
  (`delete_scope` käyttäjäkohtaisesti; varaston poistamista ei voi perua).
- Käytä `user_profile_details` arkaluonteisten tietojen poissulkemiseen ja `default_ttl_seconds` (luomisen yhteydessä määritettyä)
  automaattista vanhenemista.
- Kehoteruiskutus voi saastuttaa muistin. Käytä Content Safetya ja testaa järjestelmää hyökkäävillä syötteillä.
- Rajoitukset: 100 laajuutta varastoa kohti ja 10 000 muistoa laajuutta kohti. Ei tuettu VNet-verkossa.

## 3. Taidot

Tässä kansiossa olevat kaksi taitoversiota ovat `skills/dev-onboarding/v1` ja `v2`. Versio 2 lisää
pakollisen tietoturvakoulutusvaiheen. Kummassakin kansiossa on `SKILL.md` ja `name` sekä `description` front
matter (molemmat ilman lainausmerkkejä; nimessä saa olla pieniä kirjaimia, numeroita ja yhdysmerkkejä, enintään 64 merkkiä).

### azd:n avulla

Komentoryhmä on `azd ai skill` (yksikössä). Front matterin `name` on vastattava taidon nimeä,
joten käytä kopiota kansiosta, jonka `name` vastaa luomaasi taitoa.

**PowerShell**

```powershell
azd ai skill create dev-onboarding --file .\skills\dev-onboarding\v1 --no-prompt
azd ai skill update dev-onboarding --file .\skills\dev-onboarding\v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir .\downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

**bash**

```bash
azd ai skill create dev-onboarding --file ./skills/dev-onboarding/v1 --no-prompt
azd ai skill update dev-onboarding --file ./skills/dev-onboarding/v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir ./downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

`update` ei koskaan muuta olemassa olevaa versiota, vaan luo seuraavan version. `--set-default-version` asettaa
oletusversion palautusta varten.

### SDK:n avulla

`manage_skill.py` käyttää `project.beta.skills`. Se pakkaa kansion ZIP-tiedostoksi (siten, että `SKILL.md` on arkiston
juuressa), tarkistaa nimen ja lataa tiedoston.

```text
python manage_skill.py create dev-onboarding skills/dev-onboarding/v1
python manage_skill.py version dev-onboarding skills/dev-onboarding/v2
python manage_skill.py versions dev-onboarding
python manage_skill.py default dev-onboarding 1
python manage_skill.py list
```

```text
uploaded version 1, default version 1
uploaded version 2, default version 2
default version is now 1
dev-onboarding  default=1  latest=2
```

Version lataamisesta tuli samalla oletusversio, joten suorita `default` kun haluat palauttaa aiemman version.

### Liitä agenttiin ja kysy

Liittäminen edellyttää aluetta ja projektia, jotka tukevat Microsoft Copilot -harnessia (esikatselu). Kiinnitä
versio, jotta agentti ei vaihdu oletusversion vaihtuessa:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

Vastaus noudatti taidon tarkistuslistaa, mukaan lukien version 2 tietoturvavaiheen. Harness-agentit ovat
käytettävissä vain oman agenttipäätepisteensä kautta, ja ne tarvitsevat keskustelun jokaisella kutsulla; tämän
`ask` hoitaa.

## 4. Siivoaminen

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Poista taitoagentti agents-rajapinnalla (`force`)ja poista sitten upotusten käyttöönotto:

**PowerShell**

```powershell
az cognitiveservices account deployment delete `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding
```

**bash**

```bash
az cognitiveservices account deployment delete \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding
```

## Vianmääritys

| Oire | Korjaus |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | Käytä `--sku-name GlobalStandard`. |
| Alicen toinen istunto ei muista tietoja | Poiminta on asynkronista. Odota kauemmin kuin `MEMORY_UPDATE_DELAY`tai suurenna arvoa `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` epäonnistuu todennusvirheeseen | azd ylläpitää omaa kirjautumistaan: suorita `azd auth login`. SDK-komentosarja käyttää `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Käytä `get_openai_client(agent_name=...)` arvona `manage_skill.py ask` toimii. |
| `conversation parameter is required` | Luo ensin keskustelu ja välitä sen tunnus. |
| Taidon lataus hylättiin | Ilman lainausmerkkejä `name` ja `description`, nimen on vastattava taidon nimeä, enintään 512 tiedostoa. |

## Mitä on validoitu

**Livenä (10. joulukuuta 2026, kertakäyttöprojekti, North Central US):** upotusten käyttöönoton luominen,
muistivarasto ja agentti; tietojen muistaminen yhden käyttäjän keskustelujen välillä ja eristäminen toisen käyttäjän osalta;
`search_memories`, `delete_scope`, varaston ja agentin poistaminen; SDK:lla taidon luominen, toisen version tekeminen, luettelointi,
versiot, oletusversion vaihtaminen, liittäminen Copilot-harness-agenttiin, yksi `ask`sekä upotusten
käyttöönoton poistaminen.

**Ei varmennettu livenä:** komennot `azd ai skill` komennot (azd-todennus epäonnistui testiympäristössä
joten ne tarkistettiin offline-tilassa vain CLI-ohjeesta), `azd ai skill download`, ja
taidon liittäminen työkalupakkiin.

**Offline-tilassa:** `tests/test_memory_and_skills.py` tarkistetaan taidon front matter ja versiot, README
komennot ja esimerkin apufunktiot ilman verkkoyhteyttä.

<a id="sources"></a>

## Lähteet

- [Muisti Foundry Agent Servicessä](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Luo ja käytä muistia](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Taidot](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Käytä työkaluja ja taitoja Copilot-harnessin kanssa](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Mallien käytöstäpoistoaikataulu](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skills -muoto](https://agentskills.io)

## Seuraavat vaiheet

Palaa kohtaan [Oppitunti 5](../lesson-5-hosted-agents-production/README.md) keskustelujen tallennusta varten tai
siirry [oppituntiin 6](../lesson-6-toolbox/README.md) työkalujen hallintaa ja taitojen liittämistä työkalupakkiin varten.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
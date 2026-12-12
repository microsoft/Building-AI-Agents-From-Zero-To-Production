# Oppitunti 14: Pitkäkestoinen muisti ja uudelleenkäytettävät taidot Foundry-agenteille (esikatselu)

> **Tila: esikatselu. Learn tarkistettu 10. joulukuuta 2026.** Muistivarastot, muistin hakutyökalu, Foundry
> -taidot ja Microsoft Copilot -harness ovat kaikki esikatseluominaisuuksia. Nimet, rajoitukset ja alueet voivat
> muuttua. Katso [Microsoft Azure -esikatselujen lisäkäyttöehdot](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Mitä opit

- Miten **muistivarasto** säilyttää käyttäjää koskevia tietoja keskustelujen välillä ja miten se eroaa oppitunnin
  keskustelutallennuksesta [5](../lesson-5-hosted-agents-production/README.md).
- Miten muisti rajataan käyttäjäkohtaiseksi, liitetään agenttiin muistin hakutyökalulla ja poistetaan
  käyttäjän muistot.
- Miten luodaan **taito** (versioitu `SKILL.md` paketti), julkaistaan versio 2 ja liitetään agenttiin kiinnitetty
  versio.
- Miten taidot eroavat työkaluista ja MCP-palvelimista, joita hallitsit oppitunnilla [6](../lesson-6-toolbox/README.md).

## Edellytykset

| Tarve | Tiedot |
|------|--------|
| Foundry-projekti | Microsoft Foundry -projekti muistia tukevalla alueella (ja Copilot-harness taitovaihetta varten). Tarkista Learn-sivut kohdasta [Lähteet](#sources). |
| Rooli | Foundry User -rooli projektissa |
| Keskustelumalli | Malli `gpt-5.1` käyttöönotto (`FOUNDRY_MODEL`) |
| Upotusmalli | Upotusten käyttöönotto samassa projektissa (`MEMORY_EMBEDDING_MODEL`). Learnin esimerkissä käytetään `text-embedding-3-small`. Tarkista mallien käytöstäpoistoaikataulu ennen valintaa. |
| Työkalut | Python 3.12+, Azure CLI kirjautuneena (`az login`), `azd` 1.40.2 tai uudempi sekä `azure.ai.skills` 1.0.1-laajennus |
| Pakettien | `pip install -r requirements.txt` (käyttö `azure-ai-projects` 2.11.0) |
| Kustannukset | Upotusten käyttöönotosta, mallikutsuista ja muistin poiminnasta veloitetaan. Pidä kapasiteetti pienenä ja siivoa lopuksi. |

## 1. Käsitteet

### Muisti ja keskusteluhistoria

| | Keskustelutallennus (oppitunti 5) | Muistivarasto (tämä oppitunti, esikatselu) | Itse tallentamasi historia |
|---|---|---|---|
| Sisältö | Yhden keskustelun jokainen vuoro | Tiivistetyt käyttäjätiedot, yhteenvedot ja opitut ohjeet | Kaikki itse määrittelemäsi |
| Kesto | Yksi keskustelu | Keskustelujen välillä, avaimena `scope` | kunnes poistat sen |
| Poiminta | Ei mitään (uudelleentoisto) | Tehdään puolestasi keskustelumallilla ja upotetaan sitten hakua varten | Sinä kirjoitat sen |
| Tarpeet | Keskustelun tunnus | Keskustelumalli, upotusmalli ja käyttäjäkohtainen rajaus | Tietokanta ja noutokoodi |
| Poistaminen | Poista keskustelu | `delete_scope` yhdeltä käyttäjältä tai poista varasto | Koodisi |

Käytä muistia henkilön tietojen tallentamiseen, jotka agentti on *oppinut* hänestä. Käytä kuratoituun
yritystietoon Foundry IQ:ta tai AI Searchia ja käyttäjän omien asiakirjojen hakuun tiedostohakua.

### Taidot, työkalut ja MCP

| | Työkalu tai MCP-palvelin ([oppitunti 6](../lesson-6-toolbox/README.md)) | Taito (tämä oppitunti, esikatselu) |
|---|---|---|
| Mikä se on | Kutsuttava päätepiste, joka *suorittaa* jonkin toiminnon | Kansio, jossa on `SKILL.md` mallille kerrottavat ohjeet *siitä, miten* jokin tehdään |
| Versiointi | Työkalupakin versiot | Muuttumattomat taitoversiot sekä vaihdettava oletusversio |
| Suorittaa koodia | Kyllä, palvelimella | Ei, se sisältää ohjeita (sekä valinnaisia viitetiedostoja) |

Taito voidaan kiinnittää Microsoft Copilot -harnessia käyttävään prompt-agenttiin (esikatselu), liittää
työkalupakkiin tai ladata agenttiprojektiin.

## 2. Muisti

### Luo upotusten käyttöönotto

Muistivarasto tarvitsee upotusten käyttöönoton. Luo sellainen Foundry-tililläsi (käyttöönotot ovat tilitasolla, eivät
tilauksen tasolla). Tämän oppitunnin kapasiteetti 1 riittää. Jos `Standard` ei ole tarjolla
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

Kopioi `.env.example`, täytä tiedot ja vie muuttujat. Esimerkki yhtä istuntoa varten:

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

`setup` luo muistivaraston (`MemoryStoreDefaultDefinition` keskustelu- ja upotusmalleillasi,
käyttäjäprofiili ja keskusteluyhteenveto käytössä) sekä prompt-agentin, jolla on `MemorySearchPreviewTool`. Työkalun
rajaus on `{{$userId}}`, jonka Foundry täyttää jokaisesta kutsusta lähettämäsi `x-memory-user-id` otsakkeen perusteella.

`demo` suorittaa kolme keskustelua:

1. Alice kertoo olevansa kasvissyöjä, pitävänsä tummapaahtoisesta kahvista ja työskentelevänsä Pythonin parissa.
2. Skripti odottaa **kerran** (oletusarvoisesti 70 s) koska poiminta on asynkronista ja viiveellä
   `update_delay`.
3. Aivan uudessa Alicen keskustelussa kysytään, mitä tilata. Agentti muistaa hänen tietonsa.
4. Bobin uudessa keskustelussa kysytään samaa. Agentti ei tiedä hänestä mitään.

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

Viiteen kohteeseen sisältyi profiilitietoja, keskusteluyhteenveto ja kaksi *toiminnallista* kohdetta (opittuja
ohjeita). Toiminnallinen muisti on oletusarvoisesti käytössä, joten odotettavissa on enemmän kuin itse kirjoittamasi tiedot.

### Tietosuoja ja turvallisuus

- Muistivarastoihin tallennetaan henkilötietoja. Kerro käyttäjille, mitä säilytetään, ja tarjoa heille mahdollisuus poistaa tiedot
  (`delete_scope` käyttäjäkohtaisesti; varaston poistamista ei voi peruuttaa).
- Käytä `user_profile_details` arkaluonteisten tietojen poissulkemiseen sekä `default_ttl_seconds` (luonnin yhteydessä asetettua)
  automaattista vanhenemista.
- Kehoteruiskutus voi myrkyttää muistia. Käytä Content Safetya ja testaa hyökkäystilanteita.
- Rajoitukset: 100 laajuutta varastoa kohti ja 10 000 muistoa laajuutta kohti. VNet-verkkoa ei tueta.

## 3. Taidot

Tässä kansiossa olevat kaksi taitoversiota ovat `skills/dev-onboarding/v1` ja `v2`. Versio 2 lisää
pakollisen tietoturvakoulutusvaiheen. Kummassakin kansiossa on `SKILL.md` tiedosto, jossa on `name` ja `description` front
matter (molemmat ilman lainausmerkkejä; nimen tulee sisältää pieniä kirjaimia, numeroita ja yhdysmerkkejä, enintään 64 merkkiä).

### azd:n avulla

Komentoryhmä on `azd ai skill` (yksikkömuodossa). Front matterin `name` on vastattava taidon nimeä,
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

`update` ei koskaan muuta olemassa olevaa versiota, vaan luo seuraavan version. `--set-default-version` vaihtaa
oletusversion palautusta varten.

### SDK:n avulla

`manage_skill.py` käyttää `project.beta.skills`. Se pakkaa kansion ZIP-tiedostoksi (niin, että `SKILL.md` on arkiston
juuressa), tarkistaa nimen ja lataa sen.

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

Version lataaminen teki siitä myös oletusversion, joten suorita `default` kun haluat palauttaa aiemman version.

### Liitä agenttiin ja kysy

Liittäminen edellyttää aluetta ja projektia, jotka tukevat Microsoft Copilot -harnessia (esikatselu). Kiinnitä
versio, jotta agentti ei siirry toiseen versioon oletusversion muuttuessa:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

Vastaus noudatti taidon tarkistuslistaa, mukaan lukien version 2 tietoturvavaiheen. Harness-agentit ovat
käytettävissä vain oman agenttipäätepisteensä kautta, ja jokaisessa kutsussa tarvitaan keskustelu, jonka
`ask` käsittelee.

## 4. Siivoaminen

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Poista taitoagentti agents-rajapinnan avulla (`force`), poista sitten upotusten käyttöönotto:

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
| Alicen toinen istunto ei muista | Poiminta on asynkronista. Odota kauemmin kuin `MEMORY_UPDATE_DELAY`, tai suurenna arvoa `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` epäonnistuu todennusvirheeseen | azd käyttää omaa kirjautumistaan: suorita `azd auth login`. SDK-skripti käyttää `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Käytä `get_openai_client(agent_name=...)` asetuksena `manage_skill.py ask` tekee. |
| `conversation parameter is required` | Luo ensin keskustelu ja välitä sen tunnus. |
| Taidon lataus hylättiin | Lainausmerkitön `name` ja `description`, nimi vastaa taidon nimeä, enintään 512 tiedostoa. |

## Mitä on varmennettu

**Live-tarkistus (10. joulukuuta 2026, kertakäyttöinen projekti, North Central US):** upotusten käyttöönoton luonti,
muistivarasto ja agentti; muistaminen keskustelujen välillä yhdellä käyttäjällä ja eristäminen toiselta;
`search_memories`, `delete_scope`, varaston ja agentin poisto; SDK-taidon luonti, toinen versio, luettelo,
versiot, oletusversion vaihto, liittäminen Copilot-harness-agenttiin, yksi `ask`, ja poisto; upotusten
käyttöönoton poisto.

**Ei varmennettu suorittamalla:** azd:n `azd ai skill` komentoja (todennus epäonnistui testiympäristössä
, joten ne tarkistettiin offline-tilassa vain CLI-ohjeita vasten), `azd ai skill download`, eikä
taidon liittämistä työkalupakkiin.

**Offline-tarkistus:** `tests/test_memory_and_skills.py` tarkistaa taidon front matterin ja versiot, README-tiedoston
komennot ja esimerkkiohjelman apufunktiot ilman verkkoyhteyttä.

## Lähteet

- [Muisti Foundry Agent Servicessä](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Muistin luominen ja käyttäminen](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Taidot](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Työkalujen ja taitojen käyttäminen Copilot-harnessin kanssa](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Mallien käytöstäpoistoaikataulu](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skills -muoto](https://agentskills.io)

## Seuraavat vaiheet

Palaa kohtaan [Oppitunti 5](../lesson-5-hosted-agents-production/README.md) keskustelutallennusta varten tai siirry
kohtaan [Oppitunti 6](../lesson-6-toolbox/README.md) työkalujen hallintaa ja taitojen liittämistä työkalupakkiin varten.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
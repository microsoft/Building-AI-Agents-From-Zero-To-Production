# Suorita sama perehdytystehtävä kahdella Foundry-kehotteiden suoritusympäristöllä

Tallennettu [prompt-agentti](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) on nimetty ja versioitu Foundry-projektissasi. Foundry suorittaa sen ohjeet. Tämä eroaa Lesson 2:n DevUI-esimerkistä, jossa Python ohjaa mallikutsuja, sekä [Lesson 4:n isännöidystä agentista](../../lesson-4-agentdeployment/README.md), jossa Foundry suorittaa **koodisi**.

| Kokeile tätä | Mitä kannattaa huomioida |
| --- | --- |
| [Oletusarvoinen kehotteiden suoritusympäristö](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Versioitu agentti vastaa tarkistuslistaa koskevaan kysymykseen. Ei säilöä, mukautettua orkestrointia tai harness-työkaluja. |
| [Microsoft Copilot -harness (esiversio)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Se on edelleen prompt-agentti. Se voi kirjoittaa tarkistuslistan hallittuun työtilaansa ja lukea sen seuraavalla vuorolla. Suoritettavaa Docker-kuvaa tai paikallista harnessia ei tarvita. |

## 1. Luo oletusarvoinen prompt-agentti

Asenna [juurihakemiston riippuvuudet](../../../../requirements.txt)kirjaudu sisään komennolla `az login`, ja kopioi [`.env.example`](../../../../.env.example) tiedostoon `.env` juurihakemistossa. Määritä `FOUNDRY_PROJECT_ENDPOINT` ja `FOUNDRY_MODEL` arvoiksi projektisi **päätepiste** ja **käyttöönoton nimi**. Käyttäjätunnuksellasi on oltava **Foundry User** käyttöoikeus kyseiseen projektiin.

Suorita juurihakemistosta:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Etsi tulosteesta `Created onboarding-…, version …` ja sen jälkeen ei-tyhjä tarkistuslista. Skripti luo yksilöllisesti nimetyn agentin, aloittaa keskustelun, kutsuu agentin Responses-päätepistettä ja poistaa keskustelun sekä esimerkkiagentin lopuksi. SDK:n `allow_preview=True` mahdollistaa **agenttikohtaisen asiakasinstanssin**; mutta se ei ota Copilot-harnessia käyttöön. Tästä kutsusta aiheutuu mallin käyttöä. Jos keskeytät prosessin ennen siivousta, poista Foundrysta vain tulosteessa ilmoitettu esimerkkiagentti.

## 2. Kokeile hallittua Copilot-harnessia (julkinen esiversio)

Käytä **uutta agenttinimeä**: et voi lisätä harnessia olemassa olevaan agenttiversioon tai poistaa sitä muuttamalla versiota tämän esiversion aikana. Tarkista [tuetut alueet ja mallit](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) ensin. Käyttöönoton on tuettava päättelyä ja työkalujen kutsumista; omia malleja käyttöönoton kautta tuodut mallit eivät ole tuettuja. Tällä esiversiolla ei ole tuotantokäytön palvelutasosopimusta.

Käytä **olemassa olevaa oppimisprojektia** ja mallin käyttöönottoa. Asenna [azd ja Foundry-laajennukset](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions)kirjaudu sisään komennolla `azd auth login`ja avaa `managed-harness` pääte. Ota esiversio käyttöön kyseisessä komentotulkissa:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Käytä Bashissa komentoa `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Määritä azd-ympäristö erikseen: se on eri ympäristö kuin repositorion Python- `.env`ympäristö. Korvaa alla olevat paikkamerkit nykyisillä arvoillasi. Jos `onboarding-checklist` on jo käytössä, vaihda palvelun `name` arvo tiedostossa `azure.yaml` uuteen nimeen ennen käyttöönottoa.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Tarkista julkaistu versio: sen määrityksessä pitäisi olla `kind: prompt`, `harness.type: microsoft_copilot_preview`, ja harness-työkalupaketissa pitäisi olla käytössä vain tiedoston luku/ja kirjoitus. Esimerkki ei tarvitse komentotulkkia, verkkoyhteyttä, aliagentteja eikä työkaluyhteyttä.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Etsi tiedostotoiminnot vastausjäljityksestä, älä tyydy väitteeseen, että tiedosto kirjoitettiin. SDK-tulosteessa ne ovat `function_call` esimerkiksi `create` ja `view`, ja kummankin perässä on `function_call_output`. Toisella vuorolla on käytettävä **samaa keskustelua**. Uudella keskustelulla on erillinen työtila, eikä se näe tiedostoa; tämä ei ole pysyvää asiakirjojen tallennusta. Käytä SDK-koodissa **agentin** Responses-päätepistettä ja määritä jokaisessa pyynnössä erikseen keskustelu. Projektitason Responses-päätepiste ei sovellu tähän.

Tarkistuslistan lukeminen tekstinä on eri asia kuin ladattavan tiedoston palauttaminen. Luotujen tiedostojen palauttamiseen tai ToolBoxin käyttöön **agentin käyttäjätunnuksella** on myös oltava Foundry User -käyttöoikeus projektiin; pelkkä kehittäjän käyttöoikeus ei riitä. Tämä harjoitus ei tarvitse kumpaakaan näistä ominaisuuksista.

Kun olet valmis, suorita `azd ai agent delete` tämän esimerkin hakemistossa. Tarkista vahvistuskehotteessa näkyvä kohteen nimi; älä **missään tapauksessa** poista jaettua projektia tai resurssiryhmää. Skriptissä `--no-prompt` tarvitaan myös `--force` nimenomainen suostumus. Katso [Copilot-harnessin käyttö](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) ajantasaiset tiedot työkaluista, tiedostoista, identiteetistä ja esiversion rajoituksista.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
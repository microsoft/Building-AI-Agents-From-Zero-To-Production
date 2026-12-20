# Suorita sama perehdytystehtävä kahdella Foundryn kehotteiden suoritusympäristöllä

Tallennettu [kehotteeseen perustuva agentti](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) on nimetty ja versioitu Foundry-projektissasi. Foundry suorittaa sen ohjeet. Tämä eroaa Lesson 2:n DevUI-esimerkistä, jossa Python orkestroi mallikutsuja, sekä [Lesson 4:n isännöity agentti](../../lesson-4-agentdeployment/README.md), jossa Foundry suorittaa **koodiasi**.

| Kokeile tätä | Mitä kannattaa huomioida |
| --- | --- |
| [Oletuskehotteen suoritusympäristö](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Versioitu agentti vastaa tarkistuslistaa koskevaan kysymykseen. Ei säilöä, mukautettua orkestrointia tai harness-työkaluja. |
| [Microsoft Copilot -harness (esikatselu)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Kyseessä on edelleen kehotteeseen perustuva agentti. Se voi kirjoittaa tarkistuslistan hallittuun työtilaansa ja lukea sen seuraavalla vuorolla. Docker-kuvaa tai paikallista harnessia ei tarvitse suorittaa. |

## 1. Luo oletuskehotteeseen perustuva agentti

Asenna [juurihakemiston requirements-tiedosto](../../../../requirements.txt), kirjaudu sisään komennolla `az login`ja kopioi [`.env.example`](../../../../.env.example) tiedostoon `.env` Määritä `FOUNDRY_PROJECT_ENDPOINT` ja `FOUNDRY_MODEL` omasi **projekti** päätepiste ja **käyttöönoton nimi**. Käyttäjätunnuksellasi on oltava **Foundry User** -käyttöoikeus kyseiseen projektiin.

Suorita juurihakemistossa:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Etsi tulosteesta `Created onboarding-…, version …` ja sen jälkeen täytetty tarkistuslista. Komentosarja luo yksilöllisesti nimetyn agentin, aloittaa keskustelun, kutsuu agentin Responses-päätepistettä ja poistaa keskustelun sekä esimerkkiagentin lopuksi. SDK:n `allow_preview=True` ottaa käyttöön **agenttikohtaisen asiakkaan**; mutta ei Copilot-harnessia. Tämä kutsu aiheuttaa mallin käyttöä. Jos keskeytät prosessin ennen siivousta, poista Foundrysta vain tulostettu esimerkkiagentti.

## 2. Kokeile hallittua Copilot-harnessia (julkinen esikatselu)

Käytä **uutta agentin nimeä**: et voi lisätä harnessia olemassa olevaan agenttiversioon tai poistaa sitä siitä tämän esikatselun aikana. Tarkista ensin [tuetut alueet ja mallit](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) . Käyttöönoton on tuettava päättelyä ja työkalukutsuja; omien mallien käyttöönottoja ei tueta. Tällä esikatselulla ei ole tuotantokäytön palvelutasosopimusta.

Käytä **olemassa olevaa oppimisprojektia** ja mallin käyttöönottoa. Asenna [azd ja Foundry-laajennukset](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), kirjaudu sisään komennolla `azd auth login`ja avaa `managed-harness` pääte. Ota esikatselu käyttöön tässä komentotulkissa:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Käytä Bashissa komentoa `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Määritä azd-ympäristö erikseen: se on eri asia kuin repositorion Python- `.env`Korvaa alla olevat paikkamerkit olemassa olevilla arvoillasi. Jos `onboarding-checklist` on jo käytössä, muuta palvelun `name` kohdassa `azure.yaml` uudeksi nimeksi ennen käyttöönottoa.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Tarkista julkaistu versio: sen määrityksessä pitäisi olla `kind: prompt`, `harness.type: microsoft_copilot_preview`, ja harness-työkalusarjassa pitäisi olla käytössä vain tiedostojen luku/ja kirjoitus. Esimerkki ei tarvitse komentotulkkia, verkkokäyttöä, aliagentteja tai työkaluyhteyttä.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Etsi tiedostotoiminnot vastauksen jäljityksestä, älä tyydy väitteeseen, että tiedosto kirjoitettiin. SDK-tulosteessa ne ovat `function_call` esimerkiksi kohteita `create` ja `view`, joita kumpaakin seuraa `function_call_output`. Toisella vuorolla on käytettävä **samaa keskustelua**. Uusi keskustelu saa erillisen työtilan, eikä se näe tiedostoa; kyseessä ei ole pysyvä asiakirjojen tallennuspaikka. Käytä SDK-koodissa **agentin** Responses-päätepistettä ja määritä keskustelu erikseen jokaisessa pyynnössä. Projektitason Responses-päätepistettä ei voi käyttää tässä sen sijasta.

Tarkistuslistan lukeminen takaisin tekstinä on eri asia kuin ladattavan tiedoston palauttaminen. Luotujen tiedostojen palauttamiseen tai Toolboxin käyttöön **agentin identiteetti** tarvitsee myös Foundry User -käyttöoikeuden projektiin; sen myöntäminen vain kehittäjälle ei riitä. Tämä laboratorio ei tarvitse kumpaakaan näistä ominaisuuksista.

Kun olet valmis, suorita `azd ai agent delete` tämän esimerkin hakemistossa. Tarkista vahvistuskehotteessa kohteen nimi; älä **poista** jaettua projektia tai resurssiryhmää. Komentosarjassa `--no-prompt` tarvitsee lisäksi `--force` nimenomaisen suostumuksen. Katso [Copilot-harnessin käyttö](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) ajantasaiset tiedot työkaluista, tiedostoista, identiteetistä ja esikatselun rajoituksista.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
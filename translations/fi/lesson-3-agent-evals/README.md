# Oppitunti 3: Agenttien arviointi Microsoft Foundrylla

Tervetuloa kurssin **"Building AI Agents from Zero to Production"** kolmannelle oppitunnille!

Oppitunnilla [Oppitunti 2](../lesson-2-agent-development/README.md) rakensit agentteja. Tällä oppitunnilla
opit vastaamaan paljon vaikeampaan kysymykseen: **kuinka hyviä ne ovat?** Käynnissä olevan agentin
julkaiseminen on helppoa; mutta sen selvittäminen, reitittääkö se oikein, pysyykö se tietojesi pohjalta ja käyttääkö se
työkalujaan oikein, erottaa demon tuotantojärjestelmästä.

Tällä oppitunnilla käsittelemme seuraavia aiheita:

- Miksi agenttien arviointi on tärkeää ja miten se eroaa perinteisestä testauksesta
- Ero seuraavien välillä: **observointi**, **savutestit**, ja **arvioinnit**
- Moniagenttityönkulku, jota aiomme mitata
- Sisäänrakennetut **Microsoft Foundryn arvioijat** (relevanssi, tietopohjaisuus, työkalukutsujen tarkkuus ja työkalujen tulosten hyödyntäminen)
- Arviointiputken vaiheittainen läpikäynti kohteessa [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Sen suorittaminen ja tulosten lukeminen

---

## Miksi agentteja kannattaa arvioida?

Perinteinen yksikkötesti varmistaa, että `add(2, 2) == 4`. Agentit eivät toimi näin – sama
kehote voi tuottaa joka kerta erilaisen sanamuodon, työkaluja voidaan kutsua eri järjestyksessä, ja
"oikeellisuus" on usein asteittaista eikä joko–tai. Tarkkoja merkkijonoja ei voi tarkistaa.

Sen sijaan arvioit agentteja seuraavien **laatuulottuvuuksien** mukaan mallipohjaisten *arvioijien* (avulla (joita
kutsutaan myös nimellä ”LLM-as-a-judge”)) sekä työkalujen käyttöön kohdistuvilla deterministisillä tarkistuksilla. Näin saat selville esimerkiksi seuraavaa:

- Vastasiko vastaus todella kysymykseen? (**relevanssi**)
- Perustuuko vastaus haettuihin tietoihin vai hallusinoiko agentti? (**tietopohjaisuus**)
- Kutsuiko agentti oikeaa työkalua oikeilla argumenteilla? (**työkalukutsujen tarkkuus**)
- Hyödynsikö agentti todella työkalun palauttamia tuloksia? (**työkalujen tulosten hyödyntäminen**)

### Kolme toisiaan täydentävää laatutasoa

Nämä eivät ole kilpailevia tekniikoita – tuotantoagentti käyttää niitä kaikkia:

| Taso | Mihin kysymykseen se vastaa | Kustannus | Milloin sitä käytetään | Käsitellään oppitunnilla |
|-------|--------------------|------|--------------|------------|
| **Observointi / jäljitys** | *Mitä agentti teki vaihe vaiheelta?* | Telemetrian keräämisestä ja säilytyksestä voi aiheutua kuluja | Jatkuvasti tuotannossa määrityksen jälkeen | Tämä oppitunti |
| **Savutestit** | *Onko agentti tavoitettavissa ja noudattaako se peruskehotettaan?* | Yksi tai useampi reaaliaikainen mallikutsu | Tällä kurssilla manuaalisesti käyttöönoton jälkeen | [Oppitunti 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Arvioinnit** | *Kuinka **hyviä** vastaukset ovat?* | Hitaampi, mallin käytön mukaan laskutettava | Tarvittaessa / öisin / ennen julkaisua | Tämä oppitunti |

Savutestit vastaavat kysymykseen ”menikö jokin rikki?”; arvioinnit vastaavat kysymykseen ”onko se hyvä?”. Tarvitset molempia.

---

## Edellytykset

1. Suoritettu [Oppitunti 2](../lesson-2-agent-development/README.md) (agentit + vektorivarasto).
2. Microsoft Foundry **Microsoft Foundry** projekti, jossa on **Foundry User** -rooli ja tuomarin käyttämä keskustelumallin käyttöönotto. Tarkista [pilviarvioinnin edellytykset](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** kirjautuneena: `az login`.
4. **Python 3.12+** ja Oppitunnin 2 virtuaaliympäristö aktivoituna. Suorita nämä arkiston juurihakemistosta:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Käytä uudelleen arkiston juurihakemiston `.env`:

   | Muuttuja | Käyttötarkoitus |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Foundry-projektisi päätepiste (`https://<account>.services.ai.azure.com/api/projects/<project>`). Agentit lukevat sen muuttujasta `FoundryChatClient` **ja** arviointi-apuohjelma muuttujasta. |
   | `FOUNDRY_MODEL` | Mallin käyttöönotto, jota **agentit** käyttävät (esim. `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Koodauspyyntöjen käyttöönotto (on oletusarvoisesti `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | Oppitunnilla 2 luotu työntekijähakemiston vektorivarasto |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Arvioijien käyttämä mallin käyttöönotto **arvioijien** (oletusarvo on `FOUNDRY_MODEL`, sitten `gpt-5.1`) |

> Arvioijat käyttävät itsekin mallia, joten `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> määrittää, mitä käyttöönottoa arviointiin käytetään – sen ei tarvitse olla sama malli, jota
> agentit käyttävät.

---

## Arvioitava työnkulku

Jotta voit arvioida jotakin, sinun on ensin suoritettava se. Tällä oppitunnilla käytetään uudelleen **Developer Onboarding**
-moniagenttityönkulkua: **triage** koordinaattori siirtää tehtävän kolmelle erikoisagentille.

```mermaid
flowchart TD
    User([New developer]) --> Triage[Triage Agent<br/>coordinator]
    Triage -->|org / people questions| Employee[Employee Search Agent<br/>file-search tool]
    Triage -->|training / learning| Learning[Learning Agent<br/>Microsoft Learn MCP]
    Triage -->|coding help| Learning
    Learning -->|hands off with context| Coding[Coding Agent<br/>code generation]
    Employee -. captured responses .-> Evals[(Foundry<br/>Evaluations)]
    Learning -. captured responses .-> Evals
    Coding -. captured responses .-> Evals
    Triage -. captured responses .-> Evals
```

Työnkulku on toteutettu Microsoft Agent Frameworkin **handoff** -orkestroinnilla. Arvioinnin kannalta keskeistä
on, että **jokaisen agentin vuoro tallennetaan palvelinpuolelle** ja tunnistetaan
`response_id`-tunnisteella. Nämä tunnisteet välitetään arviointipalvelulle.

---

## Arviointiputki vaihe vaiheelta

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) toteuttaa kuusivaiheisen putken. Tässä kerrotaan, mitä kukin vaihe tekee
ja miksi.

### Vaihe 1 – Suorita työnkulku ja seuraa vastaustunnisteita

Esimerkki välittää `store=True` jokaisen agentin oletusasetuksissa ja suorittaa `workflow.run(query, stream=True)`. Kunkin agentin kohdalla se tallentaa jokaisen yksilöllisen `AgentResponseUpdate.response_id`-tunnisteen. Vastaustunniste yksilöi yhden tallennetun mallivastauksen, ei koko keskustelua. Tallennetut vastaukset ovat arvioinnin raaka
aineisto – arvioit *todellisia* tuotannon kaltaisia vastauksia, et uudelleen luotuja
vastauksia.

### Vaihe 2 – Tee yhteenveto kerätystä aineistosta

Pikayhteenveto näyttää kunkin agentin tuottamien vastausten määrän, jotta voit varmistaa, että työnkulku
todella käytti niitä agentteja, joita aiot arvioida.

### Vaihe 3 – Hae lopulliset vastaukset

Kunkin agentin viimeisin `response_id` haetaan projektin OpenAI-yhteensopivan
asiakasohjelman kautta, (`project_client.get_openai_client().responses.retrieve(...)`) jotta näet etukäteen
arvioitavan tekstin.

### Vaihe 4 – Luo arviointi

Arviointi luodaan neljällä **Foundryn sisäänrakennetulla arvioijalla**:

| Arvioija | `evaluator_name` | Mitä se mittaa |
|-----------|------------------|------------------|
| Relevanssi | `builtin.relevance` | Vastaako vastaus käyttäjän pyyntöön? |
| Tietopohjaisuus | `builtin.groundedness` | Perustuuko vastaus haettuihin tietoihin/tai työkalujen tuloksiin (eikä hallusinointiin?)? |
| Työkalukutsujen tarkkuus | `builtin.tool_call_accuracy` | Kutsuttiinko oikeita työkaluja oikeilla argumenteilla? |
| Työkalujen tulosten hyödyntäminen | `builtin.tool_output_utilization` | Hyödynsikö agentti todella työkalujen tuloksia vastauksessaan? |

Kunkin arvioijan alustus käyttää muuttujassa nimettyä käyttöönottoa `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Miksi juuri nämä neljä?** Relevanssi ja tietopohjaisuus mittaavat *vastausten laatua*; ja kaksi työkaluihin liittyvää
> arvioijaa mittaavat *agenttimaista toimintaa* – osa-aluetta, joka jää perinteisiltä NLP-mittareilta kokonaan huomaamatta. Työkaluja
> käyttävässä moniagenttijärjestelmässä työkalumittareista löytyvät usein todelliset regressiot.

### Vaihe 5 – Suorita arviointi

Kerätyt `response_id`-tunnisteet välitetään `evals.runs.create(...)` tietolähteeksi. Tämän jälkeen
palvelu toistaa jokaisen tallennetun vastauksen kaikkien arvioijien läpi.

### Vaihe 6 – Seuraa ja lue tulokset

Kun suoritus on valmis, esimerkki tulostaa tulosten määrät ja
**`report_url`** -linkin suoraan Foundry-portaaliin, jossa voit tarkastella mittarikohtaisia pisteitä,
hyväksyttyjen/ja hylättyjen tulosten määriä sekä yksittäisiä arvioituja vastauksia. Epäonnistunut tai peruutettu suoritus aiheuttaa virheen. Esimerkki lopettaa kyselyn 15 minuutin jälkeen; tämä **ei** peruuta pilvipalvelussa suoritettavaa arviointia. Tarkista se portaalista tulostetun tunnisteen avulla.

---

## Suorita se

```bash
python lesson-3-agent-evals/agent-evals.py
```

Oletusarvoisesti arvioidaan ensimmäinen esimerkkikysely
(`"I'm new here! Has anyone worked at Microsoft here?"`)Oppimista ja koodausta varten on mukana kaksi muuta esimerkkikyselyä
tiedostossa `run_evaluation_workflow()` – vaihda `query` muuttujaa kokeillaksesi reititysskenaarioita
joissa käytetään useampia agentteja yhdellä suorituskerralla.

Odotettu konsolin kulku:

```
Step 1: Running Developer Onboarding Workflow
Step 2: Response Data Summary
Step 3: Fetching Agent Responses
Step 4: Creating Evaluation
Step 5: Running Evaluation
Step 6: Monitoring Evaluation
  Status: running ...
  Evaluation completed successfully
  Report URL: https://...   <-- open this in the Foundry portal
```

---

## Observointi ja jäljitys

Arvioinnit kertovat, *kuinka hyviä* vastaukset olivat; **observointi** kertoo, *mitä tapahtui*
niiden tuottamiseksi. Arviointiskripti käyttää tallennettuja vastaustunnisteita eikä ota jäljitystä käyttöön tai tarvitse Application Insights -resurssia. Ota se käyttöön yhdistämällä Application Insights projektiin, asentamalla valinnainen viejä virtuaaliympäristöön ja ottamalla se käyttöön kerran `create_agents`, heti muodostamisen jälkeen `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Tutki jäljityksen avulla huonoa tulosta: kutsuiko esimerkiksi työntekijäagentti tiedostohakua lainkaan? Älä tallenna arkaluonteista sisältöä, kun käsittelet todellisia työntekijätietoja. Telemetrian keräämisestä ja säilytyksestä voi aiheutua kuluja.

---

## ”Toimii”-tasolta ”hyvä”-tasolle: näin hyödynnät tätä käytännössä

- **Julkaisua edeltävä portti.** Suorita arvioinnit kiinteällä, edustavalla kyselyjoukolla ennen kuin
  otat uuden kehotteen tai mallin käyttöön. Vertaa pisteitä edelliseen versioon – käsittele laskua
  regressiona.
- **Öinen laatumittari.** Ajoita arviointi havaitsemaan tiedoista tai riippuvuuksien
  muutoksista johtuva ajautuminen.
- **Yhdistä savitesteihin.** Suorita [Oppitunnin 4 savitesti](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  käyttöönotettua päätepistettä vasten. Käytä arviointeja ajastetusti tai ennen julkaisua syvällisempään laatutarkistukseen; tällä kurssilla kumpaakaan reaaliaikaista tarkistusta ei suoriteta automaattisesti jokaisen yhdistämisen yhteydessä.

---

## SDK-yhteensopivuutta koskeva huomautus

Esimerkissä käytetään projektiin rajattua OpenAI-asiakasohjelmaa ja [tallennettujen vastausten arviointisopimusta](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Noudata kurssilla lukittuja riippuvuuksia tätä opastusta seuratessasi. Jos työkalukohtaisella mittarilla ei ole pisteitä, tarkista, sisälsikö vastaus todella työkalukutsun tai sen tuloksen; pelkkä siirtoagentilta saatu vastaus ei ole täydellinen vastaus.

OpenAI-asiakasohjelmakirjasto saattaa antaa vanhentumisvaroituksen OpenAI:n Evals-rajapinnasta. Tämä esimerkki kutsuu **omaa Foundry-projektisi päätepistettä**, ei `api.openai.com`; käytä yllä olevaa Microsoft Foundry -opasta Azure-palvelun sopimusta varten.

---

## Mitä seuraavaksi?

Arviointi ei pääty julkaisuun. [Oppitunti 12](../lesson-12-production-monitoring/README.md) arvioi reaaliaikaista liikennettä jatkuvan arvioinnin avulla, [Oppitunti 9](../lesson-9-agent-optimizer/README.md) käyttää arviointiaineistoa agentin automaattiseen kehittämiseen (esiversiossa), ja [Oppitunti 13](../lesson-13-agent-cicd/README.md) muuttaa arvioinnit ja savitestit pull request -porteiksi.

---

## Resurssit

- [Generatiivisen tekoälyn mallien ja sovellusten arviointi (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Generatiivisen tekoälyn sisäänrakennetut arvioijat](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Observointi Microsoft Foundryssa](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Agenttien handoff-orkestrointi](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Foundry Agent Servicen yleiskatsaus](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Kehoteagentit Foundry Agent Servicessä](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copilot -harnessin käyttäminen kehoteagenttien kanssa (esiversio)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot -harnessin esittely ja isännöityjen agenttien vikasietoisuus](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft Copilot -harnessin käyttämät agentit Copilot Studiossa](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilotin deklaratiivisten ja mukautetun moottorin agenttien vertailu](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Frameworkin integrointi Foundry Agent Serviceen](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Agenttien jäljityksen yleiskatsaus ja kustannuksiin liittyviä huomioita](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
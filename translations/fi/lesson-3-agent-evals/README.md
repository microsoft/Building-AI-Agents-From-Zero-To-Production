# Oppitunti 3: agenttien arviointi Microsoft Foundrylla

Tervetuloa kurssin **"Building AI Agents from Zero to Production"** kolmannelle oppitunnille!

Oppitunnilla [Oppitunti 2](../lesson-2-agent-development/README.md) rakensit agentteja. Tällä oppitunnilla
opit vastaamaan paljon vaikeampaan kysymykseen: **ovatko ne oikeasti hyviä?** Toimivan agentin
julkaiseminen on helppoa. Sen sijaan tieto siitä, reitittääkö se pyynnöt oikein, pysyykö se tietojesi pohjalta ja käyttääkö se
työkalujaan asianmukaisesti, erottaa demon tuotantojärjestelmästä.

Tällä oppitunnilla käsittelemme seuraavia aiheita:

- Miksi agenttien arviointi on tärkeää ja miten se eroaa perinteisestä testauksesta
- Ero seuraavien välillä: **havainnoitavuus**, **sav testit**, ja **arvioinnit**
- Moniagenttityönkulku, jota mittaamme
- Sisäänrakennetut **Microsoft Foundryn arvioijat** (relevanssi, perusteltavuus, työkalukutsujen tarkkuus ja työkalujen tulosten hyödyntäminen)
- Arviointiputken vaiheittainen esittely oppaassa [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Sen suorittaminen ja tulosten lukeminen

---

## Miksi agentteja arvioidaan?

Perinteisessä yksikkötestissä tarkistetaan, että `add(2, 2) == 4`. Agentit eivät toimi näin: sama
kehote voi tuottaa joka suorituskerralla erilaista sanamuotoa, työkaluja voidaan kutsua eri järjestyksessä, ja
"oikeellisuus" on usein asteittainen eikä kyllä/ei-vastaus. Tarkkoja merkkijonoja ei voi käyttää tarkistusehtoina.

Sen sijaan agentteja arvioidaan eri **laatu-ulottuvuuksien** perusteella mallipohjaisilla *arvioijilla* ((joita
kutsutaan myös nimellä "LLM-as-a-judge")) sekä työkalujen käyttöön kohdistuvilla deterministisillä tarkistuksilla. Näin saat vastauksia esimerkiksi seuraaviin kysymyksiin:

- Vastasiko vastaus todella kysymykseen? (**relevanssi**)
- Perustuuko vastaus haettuihin tietoihin vai hallusinoiko agentti? (**perusteltavuus**)
- Kutsuiko agentti oikeaa työkalua oikeilla argumenteilla? (**työkalukutsujen tarkkuus**)
- Hyödynsikö agentti oikeasti työkalun palauttamaa tietoa? (**työkalujen tulosten hyödyntäminen**)

### Kolme toisiaan täydentävää laatutasoa

Nämä menetelmät eivät kilpaile keskenään – tuotantoagentti käyttää niitä kaikkia:

| Taso | Mihin kysymykseen se vastaa | Kustannus | Milloin suoritetaan | Käsitellään oppitunnilla |
|-------|--------------------|------|--------------|------------|
| **Havainnoitavuus / ja jäljitys** | *Mitä agentti teki vaihe vaiheelta??* | Telemetriatietojen keräämisestä ja säilytyksestä voi aiheutua maksuja | Jatkuvasti tuotannossa määrityksen jälkeen | Tämä oppitunti |
| **Sav testit** | *Onko agenttiin yhteys ja noudattaako se peruskehotettaan??* | Yksi tai useampi reaaliaikainen mallikutsu | Tällä kurssilla manuaalisesti käyttöönoton jälkeen | [Oppitunti 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Arvioinnit** | *Kuinka **hyviä** vastaukset ovat??* | Hitaampia, mallin käytön mukaan laskutettavia | Tarpeen mukaan / öisin / ennen julkaisua | Tämä oppitunti |

Sav testeillä vastataan kysymykseen "hajosiko se?"; arvioinneilla kysymykseen "onko se hyvä?". Tarvitset molempia.

---

## Edellytykset

1. Suoritettu [Oppitunti 2](../lesson-2-agent-development/README.md) (agentit ja vektoritietovarasto).
2. Microsoft Foundry **-projekti** ja käyttäjälle määritetty **Foundry User** -rooli sekä tuomaria varten chat-käyttöönotto. Tarkista [pilviarvioinnin edellytykset](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** on todennettu: `az login`.
4. **Python 3.12+** ja Oppitunnin 2 virtuaaliympäristö on aktivoitu. Suorita seuraavat komennot repositorion juurihakemistosta:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Käytä uudelleen repositorion juurihakemiston `.env`:

   | Muuttuja | Tarkoitus |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Foundry-projektisi päätepiste (`https://<account>.services.ai.azure.com/api/projects/<project>`). Agentit lukevat sen muuttujasta `FoundryChatClient` **ja** arvioinnin aputoiminto käyttää sitä. |
   | `FOUNDRY_MODEL` | Mallin käyttöönotto, jossa **agentit** suoritetaan (esim. `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Koodaustehtävissä käytettävän mallin käyttöönotto (oletusarvoisesti `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | Oppitunnilla 2 luotu työntekijähakemiston vektoritietovarasto |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Arvioijien käyttämän mallin käyttöönotto **arvioijien** (oletusarvoisesti `FOUNDRY_MODEL`, sitten `gpt-5.1`) |

> Arvioijatkin käyttävät mallia, joten `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> määrittää arvioinnissa käytettävän mallin käyttöönoton – sen ei tarvitse olla sama malli, jota
> agenttisi käyttävät.

---

## Arvioitava työnkulku

Jotta voit arvioida jotakin, sinun on ensin suoritettava se. Tällä oppitunnilla käytetään uudelleen **Developer Onboarding**
-moniagenttityönkulkua: **triage** -koordinaattori luovuttaa tehtävän kolmelle asiantuntijalle.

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

Työnkulku on toteutettu Microsoft Agent Frameworkin **handoff** -orkestroinnilla. Arvioinnin kannalta olennaista on, että
jokaisen agentin vuoro tallennetaan palvelinpuolella **ja tunnistetaan** tunnisteella
`response_id`. Nämä tunnisteet välitetään arviointipalvelulle.

---

## Arviointiputki vaihe vaiheelta

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) toteuttaa kuusivaiheisen putken. Tässä on kunkin vaiheen kuvaus
ja tarkoitus.

### Vaihe 1 – Suorita työnkulku ja seuraa vastaustunnisteita

Esimerkissä välitetään `store=True` jokaisen agentin oletusasetuksiin ja suoritetaan `workflow.run(query, stream=True)`. Kunkin agentin kohdalla tallennetaan jokainen yksilöllinen `AgentResponseUpdate.response_id`. Vastaustunniste yksilöi yhden tallennetun mallivastauksen, ei kokonaista keskustelua. Tallennetut vastaukset ovat arvioinnin
aineistoa – arvioit *todellisia* tuotantotilannetta vastaavia vastauksia, et uudelleen luotuja
vastauksia.

### Vaihe 2 – Tee yhteenveto kerätyistä tiedoista

Pikayhteenvedossa tulostetaan kunkin agentin tuottamien vastausten määrä, jotta voit varmistaa, että työnkulussa
käytettiin todella niitä agentteja, joita aiot arvioida.

### Vaihe 3 – Nouda lopulliset vastaukset

Viimeinen `response_id` haetaan kunkin agentin osalta projektin OpenAI-yhteensopivan
asiakasohjelman (`project_client.get_openai_client().responses.retrieve(...)`) kautta, jotta voit esikatsella
arvioitavaa tekstiä.

### Vaihe 4 – Luo arviointi

Arviointi luodaan käyttämällä neljää **Foundryn sisäänrakennettua arvioijaa**:

| Arvioija | `evaluator_name` | Mitä se mittaa |
|-----------|------------------|------------------|
| Relevanssi | `builtin.relevance` | Vastaako vastaus käyttäjän pyyntöön? |
| Perusteltavuus | `builtin.groundedness` | Perustuuko vastaus haettuihin tietoihin/tai työkalujen tietoihin (eikä ole hallusinoitu)? |
| Työkalukutsujen tarkkuus | `builtin.tool_call_accuracy` | Kutsuttiinko oikeita työkaluja oikeilla argumenteilla? |
| Työkalujen tulosten hyödyntäminen | `builtin.tool_output_utilization` | Hyödynsikö agentti vastauksessaan oikeasti työkalujen tuloksia? |

Kukin arvioija alustetaan muuttujassa nimetyn mallin käyttöönotolla `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Miksi juuri nämä neljä??** Relevanssi ja perusteltavuus mittaavat *vastauksen laatua*; ja kaksi työkaluihin liittyvää
> arvioijaa mittaavat *agenttimaista toimintaa* – osa-aluetta, jota perinteiset NLP-mittarit eivät huomioi lainkaan. Järjestelmässä, joka käyttää
> työkaluja ja useita agentteja, työkalumittareista löytyvät usein merkittävimmät taantumat.

### Vaihe 5 – Suorita arviointi

Kerätyt `response_id`vastaus `evals.runs.create(...)` t välitetään tietolähteeksi. Arviointi
palvelu toistaa jokaisen tallennetun vastauksen kaikkien arvioijien läpi.

### Vaihe 6 – Seuraa ja lue tuloksia

Kun suoritus on valmis, esimerkki tulostaa tulosten lukumäärät ja
**`report_url`** linkin Foundry-portaalin oikealle sivulle, jossa voit tarkastella mittarikohtaisia pisteitä,
hyväksyttyjen/ja hylättyjen suoritusten määriä sekä yksittäisiä arvioituja vastauksia. Epäonnistunut tai peruutettu suoritus aiheuttaa virheen. Esimerkki lopettaa kyselyn 15 minuutin kuluttua, mutta se ei **peruuta** pilvipalvelussa suoritettavaa ajoa. Tarkista se portaalista tulostetun tunnisteen avulla.

---

## Suorita se

```bash
python lesson-3-agent-evals/agent-evals.py
```

Oletusarvoisesti arvioidaan ensimmäinen esimerkkikysely
(`"I'm new here! Has anyone worked at Microsoft here?"`)Oppimista ja koodaamista varten on mukana kaksi muuta esimerkkikyselyä
tiedostossa `run_evaluation_workflow()` – vaihda `query` muuttujan arvoa kokeillaksesi reititystilanteita
joissa suoritetaan useampia agentteja yhdellä ajokerralla.

Odotettu tulostuskomentorivin kulku:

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

## Havainnoitavuus ja jäljitys

Arvioinnit kertovat, *kuinka hyviä* vastaukset olivat; **havainnoitavuus** kertoo, *mitä tapahtui*
niiden tuottamiseksi. Arviointiskripti käyttää tallennettujen vastausten tunnisteita, eikä se ota jäljitystä käyttöön tai vaadi Application Insights -resurssia. Jos haluat ottaa jäljityksen käyttöön, yhdistä Application Insights projektiin, asenna valinnainen viejä virtuaaliympäristöösi ja ota se käyttöön kerran `create_agents`:n luonnin jälkeen `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Tutki jäljityksen avulla heikkoa tulosta: kutsuiko esimerkiksi työntekijäagentti tiedostohakua lainkaan? Älä tallenna arkaluonteista sisältöä, jos kyseessä ovat oikeat työntekijätiedot. Telemetriatietojen keräämisestä ja säilytyksestä voi aiheutua maksuja.

---

## "Suorittamisesta" "hyvään": näin hyödynnät tätä käytännössä

- **Julkaisua edeltävä tarkistus.** Suorita arvioinnit edustavalla, kiinteällä kyselyjoukolla ennen kuin
  otat uuden kehotteen tai mallin käyttöön. Vertaa tuloksia edelliseen versioon – suhtaudu tulosten laskuun kuin
  taantumaan.
- **Öinen laadunseuranta.** Ajoita arviointi havaitsemaan tietojen tai riippuvuuksien muutoksista johtuva
  laadun heikkeneminen.
- **Yhdistä sav testeihin.** Suorita [Oppitunnin 4 sav testi](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  käyttöönotetussa päätepisteessä. Käytä arviointeja aikataulun mukaan tai ennen julkaisua perusteellisempaan laadun tarkistukseen. Tällä kurssilla kumpikaan reaaliaikainen tarkistus ei käynnisty automaattisesti jokaisen yhdistämisen yhteydessä.

---

## SDK-yhteensopivuutta koskeva huomautus

Esimerkissä käytetään projektiin rajattua OpenAI-asiakasohjelmaa ja [tallennettujen vastausten arviointisopimusta](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Käytä oppaan vaiheissa kurssin lukittuja riippuvuusversioita. Jos työkalukohtainen mittari ei anna tulosta, tarkista, sisälsikö vastaus todella työkalukutsun tai sen tulosteen. Pelkkä tehtävän luovutus ei ole täydellinen vastaus.

OpenAI-asiakasohjelmakirjasto saattaa antaa vanhentumisvaroituksen OpenAI:n Evals API:sta. Tässä esimerkissä kutsutaan **Foundry-projektisi päätepistettä**, eikä `api.openai.com`-palvelua. Käytä yllä olevaa Microsoft Foundry -opasta Azure-palvelusopimukseen.

---

## Mitä seuraavaksi?

Arviointi ei pääty käyttöönottoon. [Oppitunnilla 12](../lesson-12-production-monitoring/README.md) arvioidaan tuotantoliikennettä jatkuvasti, [Oppitunnilla 9](../lesson-9-agent-optimizer/README.md) parannetaan agenttia automaattisesti arviointiaineiston avulla (esikatselussa), ja [Oppitunnilla 13](../lesson-13-agent-cicd/README.md) arvioinnit ja sav testit otetaan käyttöön pull request -tarkistuksina.

---

## Resurssit

- [Generatiivisen tekoälyn mallien ja sovellusten arviointi (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Generatiivisen tekoälyn sisäänrakennetut arvioijat](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Havainnoitavuus Microsoft Foundryssa](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Agenttien handoff-orkestrointi](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Foundry Agent Service -palvelun yleiskatsaus](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Kehoteagentit Foundry Agent Servicessä](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copilot -harnessin käyttäminen kehoteagenttien kanssa (esikatselu)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot -harnessin esittely ja isännöityjen agenttien toimintavarmuus](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft Copilot -harnessin tehostamat agentit Copilot Studiossa](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilotin deklaratiivisten agenttien ja mukautetun moottorin agenttien vertailu](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Frameworkin integrointi Foundry Agent Serviceen](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Agenttien jäljityksen yleiskatsaus ja kustannuksiin liittyviä huomioita](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
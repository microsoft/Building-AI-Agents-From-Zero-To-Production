# Õppetund 3: agentide hindamine Microsoft Foundrys

Tere tulemast kursuse **"Tehisintellekti agentide loomine nullist tootmiskeskkonnani"** kolmanda õppetunni juurde!

Õppetunnis [2. õppetunnis](../lesson-2-agent-development/README.md) lõite agente. Selles õppetunnis
õpite vastama palju keerulisemale küsimusele: **kas need on üldse head?** Töötava agendi
käivitamine on lihtne; teadmine, kas see suunab päringuid õigesti, tugineb teie andmetele ja kasutab oma
tööriistu õigesti, eristab demot tootmissüsteemist.

Selles õppetunnis käsitleme järgmist:

- Miks on agentide hindamine oluline ja mille poolest see erineb tavapärasest testimisest
- Erinevus järgmiste mõistete vahel: **vaadeldavus**, **suitsutestid**, ja **hindamised**
- Mitme agendiga töövoog, mida hakkame mõõtma
- Sisseehitatud **Microsoft Foundry hindajad** (asjakohasus, põhjendatus, tööriistakutse täpsus ja tööriistaväljundi kasutamine)
- Samm-sammuline ülevaade hindamistorustikust ja selle käivitamisest [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Kuidas seda käivitada ja tulemusi lugeda

---

## Miks agente hinnata?

Traditsiooniline ühiktest kontrollib väidet, et `add(2, 2) == 4`. Agendid ei tööta nii — sama
viip võib igal käivitamisel anda erineva sõnastuse, tööriistu võidakse kutsuda erinevas järjekorras ning
„õige” on sageli astmeline hinnang, mitte tõeväärtus. Täpsete stringide põhjal ei saa kontrollida.

Selle asemel hindate agente mitme **kvaliteedimõõtme** alusel, kasutades mudelipõhiseid *hindajaid* (mida nimetatakse ka
„LLM-i kohtunikuks”) ning lisaks tööriistakasutuse deterministlikke kontrolle. Nii saate teada näiteks järgmist:

- Kas vastus käsitles tegelikult küsimust? (**asjakohasus**)
- Kas vastust toetavad hangitud andmed või hallutsineeris agent? (**põhjendatus**)
- Kas agent kutsus õige tööriista õigete argumentidega? (**tööriistakutse täpsus**)
- Kas agent kasutas tegelikult tööriista tagastatud teavet? (**tööriistaväljundi kasutamine**)

### Kolm üksteist täiendavat kvaliteedikihti

Need võtted ei konkureeri omavahel — tootmisagent kasutab kõiki kolme:

| Kiht | Küsimus, millele vastatakse | Kulu | Käivitamise aeg | Käsitletud |
|-------|--------------------|------|--------------|------------|
| **Vaadeldavus / ja jälgimine** | *Mida agent samm-sammult tegi??* | Telemeetria kogumise ja säilitamise eest võidakse tasu võtta | Pidevalt tootmiskeskkonnas pärast seadistamist | See õppetund |
| **Suitsutestid** | *Kas agendile pääseb ligi ja kas see järgib oma põhiprompti??* | Üks või mitu reaalset mudelikutsungit | Sellel kursusel käsitsi pärast juurutamist | [4. õppetund](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Hindamised** | *Kui **head** on vastused??* | Aeglasem, mudelikasutuse järgi arveldatav | Nõudmisel / igal ööl / väljalaske-eelselt | See õppetund |

Suitsutestid vastavad küsimusele „kas see läks katki?”, hindamised aga küsimusele „kas see on hea?”. Vajate mõlemat.

---

## Eeltingimused

1. Läbitud [2. õppetund](../lesson-2-agent-development/README.md) (agendid + vektorhoidla).
2. Microsoft Foundry **projekt, millel on** rolliga **Foundry kasutaja** ja kohtuniku jaoks vestlusmudeli juurutus. Kontrollige [pilvepõhise hindamise eeltingimusi](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** autendituna: `az login`.
4. **Python 3.12+** ning 2. õppetunni virtuaalkeskkond aktiveerituna. Käivitage hoidla juurkaustast:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Kasutage uuesti hoidla juurkausta `.env`:

   | Muutuja | Otstarve |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Teie Foundry projekti lõpp-punkt (`https://<account>.services.ai.azure.com/api/projects/<project>`). Seda loevad agentide `FoundryChatClient` **ja** hindamise abifunktsioon. |
   | `FOUNDRY_MODEL` | Mudelijuurutus, millel **agendid** töötavad (nt `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Koodipäringute juurutus (mille vaikeväärtus on `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | 2. õppetunnis loodud töötajate kataloogi vektorhoidla |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Hindajate kasutatav mudelijuurutus **hindajate** (vaikeväärtus on `FOUNDRY_MODEL`, seejärel `gpt-5.1`) |

> Hindajad kasutavad samuti mudelit, seega `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> määrab, milline juurutus hindamist teeb — see ei pea olema sama mudel, mida teie
> agendid kasutavad.

---

## Hinnatav töövoog

Millegi hindamiseks tuleb see kõigepealt käivitada. Selles õppetunnis kasutatakse uuesti **Developer Onboardingu**
mitme agendiga töövoogu: **triaaži** koordinaator annab töö edasi kolmele spetsialistile.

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

Töövoog on loodud Microsoft Agent Frameworki **üleandmise** orkestreerimisega. Hindamise seisukohalt on oluline
see, et **iga agendikäik salvestatakse serveris** ja sellele määratakse
`response_id`. Need ID-d edastame hindamisteenusele.

---

## Hindamistorustik samm-sammult

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) rakendab kuueastmelist torustikku. Siin on iga sammu kirjeldus
ja põhjus.

### 1. samm — käivitage töövoog ja jälgige vastuste ID-sid

Näidis lisab `store=True` iga agendi vaikevalikutesse ja käivitab `workflow.run(query, stream=True)`. Iga agendi puhul salvestab see kõik eri `AgentResponseUpdate.response_id`. Vastuse ID tähistab üht salvestatud mudelivastust, mitte tervet vestlust. Salvestatud vastused on hindamise algmaterjal — hindate
päris *tootmiskujulisi vastuseid, mitte uuesti loodud* vastuseid
.

### 2. samm — tehke jäädvustatud andmetest kokkuvõte

Kiire kokkuvõte kuvab iga agendi loodud vastuste arvu, et saaksite kinnitada, kas töövoog
käivitas tegelikult agendid, mida soovite hinnata.

### 3. samm — hankige lõplikud vastused

Iga agendi viimane `response_id` hangitakse projekti OpenAI-ühilduva
kliendi kaudu (`project_client.get_openai_client().responses.retrieve(...)`) et saaksite eelvaates näha
hinnatavat teksti.

### 4. samm — looge hindamine

Hindamine luuakse nelja **sisseehitatud Foundry hindajaga**:

| Hindaja | `evaluator_name` | Mida see mõõdab |
|-----------|------------------|------------------|
| Asjakohasus | `builtin.relevance` | Kas vastus käsitleb kasutaja soovi? |
| Põhjendatus | `builtin.groundedness` | Kas vastust toetavad hangitud/tööriistaandmed (ja kas see väldib hallutsineerimist)? |
| Tööriistakutse täpsus | `builtin.tool_call_accuracy` | Kas kutsuti õigeid tööriistu õigete argumentidega? |
| Tööriistaväljundi kasutamine | `builtin.tool_output_utilization` | Kas agent kasutas vastuses tegelikult tööriista tulemusi? |

Iga hindaja lähtestatakse juurutusega, mille nimi on `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Miks just need neli??** Asjakohasus ja põhjendatus mõõdavad *vastuse kvaliteeti*; kaks tööriistahindajat mõõdavad
> agendipõhist käitumist *— seda osa, mis jääb traditsiooniliste NLP-mõõdikute jaoks täiesti märkamata. Kui tegemist on* tööriistu kasutava mitme agendiga süsteemiga, peituvad tegelikud regressioonid sageli just tööriistamõõdikutes.
> tööriistapõhise mitme agendiga süsteemi puhul peituvad tegelikud regressioonid sageli just tööriistamõõdikutes.

### 5. samm — käivitage hindamine

Jäädvustatud `response_id`edastatakse andmeallikana `evals.runs.create(...)` .
Teenus kordab iga salvestatud vastuse läbimist kõigist hindajatest.

### 6. samm — jälgige ja lugege tulemusi

Pärast lõpetamist prindib näidis tulemuste arvu ja
**`report_url`** — otselingi Foundry portaali, kus saate vaadata mõõdikute kaupa hindeid,
läbimise/ja nurjumise arvu ning üksikuid hinnatud vastuseid. Nurjunud või tühistatud käivitamine tekitab vea. Näidis lõpetab küsitluse 15 minuti pärast; see **ei** tühista pilves toimuvat käivitamist. Portaali kontrollimiseks kasutage prinditud ID-d.

---

## Käivitage see

```bash
python lesson-3-agent-evals/agent-evals.py
```

Vaikimisi hindab see esimest näidispäringut
(`"I'm new here! Has anyone worked at Microsoft here?"`). Veel kaks õppimise ja kodeerimise näidispäringut
on lisatud faili `run_evaluation_workflow()` — vahetage `query` muutujat, et proovida suunamisstsenaariume,
mis käivitavad ühe jooksutuse jooksul rohkem agente.

Oodatav konsoolivoog:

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

## Vaadeldavus ja jälgimine

Hindamised näitavad, *kui head* vastused olid; **vaadeldavus** näitab, *mis nende saamiseks juhtus*
. Hindamisskript kasutab salvestatud vastuste ID-sid ega lülita jälgimist sisse ega vaja Application Insightsi ressurssi. Selle lubamiseks ühendage projektiga Application Insights, installige virtuaalkeskkonda valikuline eksportija ja lubage see üks kord failis `create_agents`, kohe pärast `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Jälgimise abil saate uurida kehva tulemust: näiteks kas töötajaagent kutsus üldse failiotsingu välja? Ärge salvestage tundlikku sisu tegelike töötajaandmete puhul. Telemeetria kogumise ja säilitamise eest võidakse tasu võtta.

---

## „käivitamisest” „heani”: kuidas seda praktikas kasutada

- **Väljalaske-eelne värav.** Käivitage hindamised tüüpiliste päringute kindla kogumi põhjal enne
  uue prompti või mudeli kasutuselevõttu. Võrrelge hindeid eelmise versiooniga — käsitlege langust kui
  regressiooni.
- **Öine kvaliteedisignaal.** Ajastage hindamine, et tuvastada andmete või sõltuvuste
  muutustest tingitud kõrvalekaldeid.
- **Kasutage koos suitsutestidega.** Käivitage [4. õppetunni suitsutest](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  juurutatud lõpp-punkti vastu. Kasutage põhjalikumaks kvaliteedikontrolliks hindamisi graafiku alusel või enne väljalaset; sellel kursusel ei käivitata kumbagi reaalaja kontrolli iga ühendamise korral automaatselt.

---

## SDK ühilduvuse märkus

Näidis kasutab projektipõhist OpenAI klienti ja [salvestatud vastuste hindamise lepingut](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Järgige juhendit kursuse lukustatud sõltuvustega. Kui tööriistapõhisel mõõdikul tulemust pole, kontrollige, kas vastus sisaldas tegelikult tööriistakutset või selle väljundit; ainult üleandmist sisaldav vastus ei ole täielik vastus.

OpenAI klienditeek võib väljastada aegumise hoiatuse OpenAI Evals API kohta. See näidis kutsub **teie Foundry projekti lõpp-punkti,**, mitte `api.openai.com`seda API-t; Azure'i teenuselepingut käsitleva teabe leiate ülaltoodud Microsoft Foundry juhendist.

---

## Kuhu edasi?

Hindamine ei lõpe käivitamisega. [12. õppetund](../lesson-12-production-monitoring/README.md) hindab pideva hindamise abil reaalajas liiklust, [9. õppetund](../lesson-9-agent-optimizer/README.md) kasutab hindamisandmestikku agendi automaatseks täiustamiseks (eelvaates)ning [13. õppetund](../lesson-13-agent-cicd/README.md) muudab hindamised ja suitsutestid tõmbetaotluste kontrollväravateks.

---

## Ressursid

- [Generatiivse tehisintellekti mudelite ja rakenduste hindamine (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Generatiivse tehisintellekti sisseehitatud hindajad](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Vaadeldavus Microsoft Foundrys](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Agentide üleandmise orkestreerimine](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Foundry Agent Service'i ülevaade](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-agendid Foundry Agent Service'is](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copiloti testkeskkonna kasutamine prompt-agentidega (eelvaade)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copiloti testkeskkonna teadaanne ja majutatud agentide vastupidavus](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft Copiloti testkeskkonna toel töötavad agendid Copilot Studios](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copiloti deklaratiivsete ja kohandatud mootoriga agentide võrdlus](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Frameworki integreerimine Foundry Agent Service'iga](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Agentide jälgimise ülevaade ja kulud](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
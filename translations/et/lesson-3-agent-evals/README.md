# 3. õppetund: agentide hindamine Microsoft Foundry abil

Tere tulemast kursuse **"Tehisintellekti agentide loomine nullist tootmiskeskkonnani"** kolmandasse õppetundi!

Õppetunnis [2](../lesson-2-agent-development/README.md) lõite agendid. Selles õppetunnis
õpite vastama palju raskemale küsimusele: **kas need on üldse head?** Töötava agendi
väljalaskmine on lihtne; demo eristab tootmissüsteemist teadmine, kas agent suunab päringuid õigesti, tugineb teie andmetele ja kasutab
oma tööriistu nõuetekohaselt.

Selles õppetunnis käsitleme järgmist:

- Miks on agentide hindamine oluline ja kuidas see erineb tavapärasest testimisest
- Erinevus järgmiste mõistete vahel: **jälgitavus**, **esmased toimivustestid**, ja **hindamised**
- Mitme agendiga töövoog, mida hakkame mõõtma
- Sisseehitatud **Microsoft Foundry hindajad** (asjakohasus, andmepõhisus, tööriistakutsete täpsus, tööriistaväljundi kasutamine)
- Samm-sammuline ülevaade hindamiskonveierist failis [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Kuidas seda käivitada ja tulemusi lugeda

---

## Miks agente hinnata?

Tavapärane ühiktest kontrollib, et `add(2, 2) == 4`. Agendid nii ei tööta: sama
viip võib anda igal käivitamisel erineva sõnastuse, tööriistu võidakse kutsuda erinevas järjekorras ning
„õigsus” on sageli pigem määraküsimus kui tõeväärtus. Täpsete sõnede vastavust kontrollida ei saa.

Selle asemel hinnatakse agente eri **kvaliteedimõõtmete** järgi, kasutades mudelipõhiseid *hindajaid* (mida
nimetatakse ka „LLM-as-a-judge”) ja deterministlikke tööriistakasutuse kontrolle. Nii saab vastata näiteks järgmistele küsimustele:

- Kas vastus käsitles tegelikult esitatud küsimust? (**asjakohasus**)
- Kas vastus põhineb hangitud andmetel või agent hallutsineeris? (**andmepõhisus**)
- Kas agent kutsus õige tööriista õigete argumentidega? (**tööriistakutsete täpsus**)
- Kas agent kasutas tegelikult tööriista tagastatud tulemust? (**tööriistaväljundi kasutamine**)

### Kolm üksteist täiendavat kvaliteedikihti

Need ei ole omavahel konkureerivad võtted: tootmiskeskkonnas kasutatakse agendi puhul kõiki kolme.

| Kiht | Küsimus, millele see vastab | Kulu | Käivitamise aeg | Käsitletakse |
|-------|--------------------|------|--------------|------------|
| **Jälgitavus / jälitamine** | *Mida agent samm-sammult tegi?* | Telemeetria vastuvõtmine ja säilitamine võib olla tasuline | Pärast seadistamist pidevalt tootmiskeskkonnas | Selles õppetunnis |
| **Esmased toimivustestid** | *Kas agent on kättesaadav ja järgib oma põhiviipa?* | Üks või mitu päringut töötavale mudelile | Selles kursuses käsitsi pärast juurutamist | [4. õppetund](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Hindamised** | *Kui **head** on vastused?* | Aeglasem, tasu arvestatakse mudelikasutuse järgi | Nõudmisel / igal ööl / enne väljalaset | Selles õppetunnis |

Esmased toimivustestid vastavad küsimusele „kas see läks katki?”, hindamised küsimusele „kas see on hea?”. Vaja on mõlemat.

---

## Eeldused

1. Läbitud on [2. õppetund](../lesson-2-agent-development/README.md) (agendid ja vektorandmehoidla).
2. Vajalik on **Microsoft Foundry** projekt koos rolliga **Foundry User** ja vestlusmudeli juurutusega hindaja jaoks. Vaadake [pilvepõhise hindamise eeltingimusi](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** on autenditud: `az login`.
4. **Python 3.12+** ja aktiveeritud on 2. õppetunni virtuaalkeskkond. Käivitage repositooriumi juurkataloogist:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Kasutage uuesti repositooriumi juurkataloogis olevat faili `.env`:

   | Muutuja | Otstarve |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Teie Foundry projekti lõpp-punkt (`https://<account>.services.ai.azure.com/api/projects/<project>`). Seda loevad agentide `FoundryChatClient` **ja** hindamise abifunktsioon. |
   | `FOUNDRY_MODEL` | Mudeli juurutus, millel **agendid** töötavad (nt `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Koodipäringute juurutus (vaikimisi `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | 2. õppetunnis loodud töötajate kataloogi vektorandmehoidla |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Mudeli juurutus, mida kasutavad **hindajad** (vaikimisi `FOUNDRY_MODEL`, seejärel `gpt-5.1`) |

> Hindajad töötavad ise mudeli abil, seega `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> määrab, milline juurutus hindab — see ei pea olema sama mudel, mida teie
> agendid kasutavad.

---

## Hinnatav töövoog

Millegi hindamiseks tuleb see kõigepealt käivitada. Selles õppetunnis kasutatakse taas **Developer Onboardingi**
mitme agendiga töövoogu: **esmase suunamise** koordinaator annab töö üle kolmele spetsialistile.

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

Töövoog on loodud Microsoft Agent Frameworki **üleandmise** orkestreerimisega. Hindamise
seisukohalt on oluline, et **iga agendi vastus salvestatakse serveris** ja sellel on
`response_id`. Just need ID-d antakse hindamisteenusele.

---

## Hindamiskonveier samm-sammult

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) rakendab kuueetapilist konveierit. Vaatame, mida iga etapp teeb
ja miks.

### 1. samm — käivitage töövoog ja jälgige vastuste ID-sid

Näide edastab `store=True` iga agendi vaikesuvandites ja käivitab `workflow.run(query, stream=True)`. Iga agendi puhul registreeritakse kõik eri väärtused väljal `AgentResponseUpdate.response_id`. Vastuse ID tähistab üht salvestatud mudelivastust, mitte tervet vestlust. Püsivalt salvestatud vastused on hindamise
toormaterjal: hindate *tegelikke* tootmiskeskkonna omadele vastavaid vastuseid, mitte uuesti genereeritud
vastuseid.

### 2. samm — tehke kogutud andmetest kokkuvõte

Lühikokkuvõte näitab, mitu vastust iga agent andis, et saaksite veenduda,
kas töövoog kasutas tegelikult agente, mida soovite hinnata.

### 3. samm — hankige viimased vastused

Iga agendi viimane `response_id` hangitakse projekti OpenAI-ga ühilduva
kliendi kaudu (`project_client.get_openai_client().responses.retrieve(...)`) , et saaksite eelvaadata
hinnatavat teksti.

### 4. samm — looge hindamine

Hindamine luuakse nelja **Foundry sisseehitatud hindajaga**:

| Hindaja | `evaluator_name` | Mida see mõõdab |
|-----------|------------------|------------------|
| Asjakohasus | `builtin.relevance` | Kas vastus käsitleb kasutaja päringut? |
| Andmepõhisus | `builtin.groundedness` | Kas vastus põhineb hangitud/tööriistaandmetel (ega ole hallutsineeritud)? |
| Tööriistakutsete täpsus | `builtin.tool_call_accuracy` | Kas kutsuti õigeid tööriistu õigete argumentidega? |
| Tööriistaväljundi kasutamine | `builtin.tool_output_utilization` | Kas agent kasutas oma vastuses tegelikult tööriista tulemusi? |

Iga hindaja lähtestatakse juurutusega, mille nimi on määratud muutujas `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Miks just need neli?** Asjakohasus ja andmepõhisus mõõdavad *vastuse kvaliteeti*; kaks tööriistade
> hindajat mõõdavad *agendile omast käitumist* — seda, mis jääb tavapärastel keeletöötluse mõõdikutel täiesti märkamata.
> Tööriistu kasutava mitme agendiga süsteemi puhul peituvad tegelikud taandarengud sageli just tööriistamõõdikutes.

### 5. samm — käivitage hindamine

Kogutud `response_id`väärtused edastatakse funktsioonile `evals.runs.create(...)` andmeallikana.
Teenus käitab iga salvestatud vastuse uuesti läbi kõigi hindajate.

### 6. samm — jälgige hindamist ja lugege tulemusi

Lõpetamisel väljastab näide tulemuste arvud ja
**`report_url`** — süvalingi Foundry portaali, kus saate vaadata iga mõõdiku hindeid,
läbitud/mitteläbitud kontrollide arvu ja üksikuid hinnatud vastuseid. Nurjunud või tühistatud käitus põhjustab vea. Näide lõpetab oleku pärimise 15 minuti järel; see **ei** tühista pilves toimuvat käitust. Kasutage väljastatud ID-d selle kontrollimiseks portaalis.

---

## Käivitamine

```bash
python lesson-3-agent-evals/agent-evals.py
```

Vaikimisi hinnatakse esimest näidispäringut
(`"I'm new here! Has anyone worked at Microsoft here?"`). Veel kaks õppimise ja koodi puudutavat näidispäringut
on failis `run_evaluation_workflow()` — muutke muutujat `query` , et proovida suunamisstsenaariume,
mis kasutavad ühe käituse jooksul rohkem agente.

Eeldatav konsooliväljundi käik:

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

## Jälgitavus ja jälitamine

Hindamised näitavad, *kui head* olid vastused; **jälgitavus** näitab, *mis juhtus*
nende saamiseks. Hindamisskript kasutab salvestatud vastuste ID-sid ega lülita jälitamist sisse ega vaja Application Insightsi ressurssi. Selle kasutamiseks ühendage Application Insights projektiga, installige oma virtuaalkeskkonda valikuline eksportija ja lubage see üks kord failis `create_agents`, vahetult pärast selle loomist: `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Kasutage jälitamist kehva hinde uurimiseks: näiteks kas töötajaagent kutsus failiotsingut üldse välja? Tegelike töötajaandmete puhul jätke tundliku sisu salvestamine välja lülitatuks. Telemeetria vastuvõtmine ja säilitamine võib olla tasuline.

---

## „Töötab” asemel „hea”: kuidas seda praktikas kasutada

- **Väljalaske-eelne kontroll.** Käivitage hindamised kindla esinduslike päringute kogumiga enne
  uue viiba või mudeli kasutuselevõttu. Võrrelge hindeid eelmise versiooniga ja käsitlege langust
  taandarenguna.
- **Igaöine kvaliteedisignaal.** Ajastage hindamine, et tuvastada andmete või sõltuvuste
  muutustest tingitud kõrvalekaldeid.
- **Ühendage esmaste toimivustestidega.** Käivitage [4. õppetunni esmane toimivustest](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  juurutatud lõpp-punkti vastu. Põhjalikumaks kvaliteedikontrolliks kasutage hindamisi ajakava alusel või enne väljalaset; selles kursuses ei käivitu kumbki töötava süsteemi kontroll iga ühendamise järel automaatselt.

---

## Märkus SDK ühilduvuse kohta

Näide kasutab projektipõhist OpenAI klienti ja [salvestatud vastuste hindamise lepingut](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Järgige juhendi läbimisel kursuses kindlaks määratud sõltuvuste versioone. Kui tööriistapõhisel mõõdikul pole hinnet, kontrollige, kas vastus sisaldas tegelikult tööriistakutset või selle väljundit; ainult üleandmist sisaldav vastus ei ole täielik vastus.

OpenAI klienditeek võib väljastada OpenAI Evals API aegumishoiatuse. See näide kutsub välja **teie Foundry projekti lõpp-punkti**, mitte `api.openai.com`; Azure'i teenuselepingu kohta kasutage ülaltoodud Microsoft Foundry juhendit.

---

## Kuhu edasi

Hindamine ei lõpe kasutuselevõtuga. [12. õppetunnis](../lesson-12-production-monitoring/README.md) hinnatakse pideva hindamise abil tegelikku päringuliiklust, [9. õppetunnis](../lesson-9-agent-optimizer/README.md) kasutatakse hindamisandmestikku agendi automaatseks täiustamiseks (eelversioon)ja [13. õppetunnis](../lesson-13-agent-cicd/README.md) muudetakse hindamised ja esmased toimivustestid muudatustaotluste kontrollpunktideks.

---

## Materjalid

- [Generatiivsete tehisintellektimudelite ja -rakenduste hindamine (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Generatiivse tehisintellekti sisseehitatud hindajad](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Jälgitavus Microsoft Foundrys](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Agentidevahelise üleandmise orkestreerimine](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Foundry Agent Service'i ülevaade](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Viibaagendid Foundry Agent Service'is](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copiloti käituskeskkonna kasutamine viibaagentidega (eelversioon)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copiloti käituskeskkonna väljakuulutamine ja majutatud agentide töökindlus](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft Copiloti käituskeskkonnal põhinevad agendid Copilot Studios](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copiloti deklaratiivsete ja kohandatud mootoriga agentide võrdlus](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Frameworki integratsioon Foundry Agent Service'iga](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Agentide jälitamise ülevaade ja kulukaalutlused](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
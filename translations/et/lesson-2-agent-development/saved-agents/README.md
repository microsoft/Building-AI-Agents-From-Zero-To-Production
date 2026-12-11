# Käivita sama sisseelamisülesanne kahe Foundry prompt-käituskeskkonnaga

Ühel [salvestatud prompt-agendil](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) on sinu Foundry projektis nimi ja versioon. Foundry käitab selle juhiseid. See erineb 2. õppetunni DevUI näidisest, kus Python korraldab mudelikutseid, ning [4. õppetunni majutatud agendist](../../lesson-4-agentdeployment/README.md), kus Foundry käitab **sinu koodi**.

| Proovi seda | Mida jälgida |
| --- | --- |
| [Vaikimisi prompt-käituskeskkond](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Versiooniga agent vastab kontroll-loendi küsimusele. Pole vaja konteinerit, kohandatud orkestreerimist ega harnessi tööriistu. |
| [Microsoft Copilot harness (eelvaade)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Ikka prompt-agent. See saab kirjutada kontroll-loendi oma hallatavasse tööruumi ja lugeda seda järgmisel käigul. Käivitamiseks pole vaja Dockeri tõmmist ega kohalikku harnessi. |

## 1. Loo vaikimisi prompt-agent

Installi [juurkausta sõltuvusnõuded](../../../../requirements.txt), logi sisse käsuga `az login`ja kopeeri [`.env.example`](../../../../.env.example) faili `.env` ning `FOUNDRY_PROJECT_ENDPOINT` ja `FOUNDRY_MODEL` oma **projekti** lõpp-punkt ja **juurutuse nimi**. Sinu identiteedil peab olema **Foundry Useri** juurdepääs sellele projektile.

Käivita hoidla juurkaustast:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Otsi `Created onboarding-…, version …` millele järgneb mittetühi kontroll-loend. Skript loob kordumatu nimega agendi, alustab vestlust, kutsub agendi Responses-lõpp-punkti ning kustutab väljumisel vestluse ja näidisagendi. SDK `allow_preview=True` võimaldab **agendipõhise kliendi**; ; see ei luba Copilot harnessi. Selle kõnega kaasneb mudeli kasutuskulu. Kui katkestad protsessi enne puhastamist, kustuta Foundryst ainult väljaprinditud näidisagent.

## 2. Proovi hallatavat Copilot harnessi (avalik eelvaade)

Kasuta **uut agendi nime**: selle eelvaate ajal ei saa harnessi olemasolevale agendi versioonile lisada ega sealt eemaldada. Vaata kõigepealt [toetatud piirkondi ja mudeleid](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) Juurutus peab toetama arutlemist ja tööriistade kasutamist; oma mudeli juurutusi ei toetata. Sellel eelvaatel puudub tootmiskeskkonna SLA.

Kasuta **olemasolevat õppeprojekti** ja mudeli juurutust. Installi [azd ja Foundry laiendused](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), logi sisse käsuga `azd auth login`ning ava `managed-harness` terminalis. Luba eelvaade selles shellis:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Bashis kasuta `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Määra azd keskkond selgesõnaliselt: see on hoidla Pythoni keskkonnast `.env`eraldi. Asenda allolevad kohatäited oma olemasolevate väärtustega. Kui `onboarding-checklist` on juba kasutusel, muuda teenuse `name` väärtust failis `azure.yaml` enne juurutamist uueks nimeks.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Kontrolli avaldatud versiooni: selle määratluses peaks olema `kind: prompt`, `harness.type: microsoft_copilot_preview`, ning harnessi tööriistakomplektis peaks olema lubatud ainult failide lugemine ja/kirjutamine. Näide ei vaja shelli, veebijuurdepääsu, alamagente ega tööriistaühendust.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Otsi vastuse jäljest failitoiminguid, mitte ainult väidet, et fail kirjutati. SDK väljundis on need `function_call` näiteks `create` ja `view`, millele järgneb `function_call_output`. Teises käigus peab kasutusel olema **sama vestlus**. Uus vestlus saab eraldi tööruumi ega näe faili; see ei ole püsiv dokumendisalvestus. SDK koodis kasuta agendi **enda** Responses-lõpp-punkti ja igas päringus selgesõnaliselt määratud vestlust. Projekti taseme Responses-lõpp-punkt ei ole siin samaväärne.

Kontroll-loendi teksti kujul tagasilugemine erineb allalaaditava faili tagastamisest. Genereeritud failide tagastamiseks või Toolboxi kasutamiseks peab **agendi identiteedil** olema projektis samuti Foundry Useri roll; selle määramisest ainult arendajale ei piisa. See labor ei vaja kumbagi neist võimalustest.

Kui oled lõpetanud, käivita `azd ai agent delete` selle näite kataloogis. Kontrolli kinnitusviibal sihtnime; jäta **kustutamata** jagatud projekt või ressursirühm. Skriptis `--no-prompt` vajab samuti `--force` selgesõnalist nõusolekut. Vaata [Copilot harnessi kasutamist](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) praeguste tööriista-, faili-, identiteedi- ja eelvaatepiirangute kohta.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
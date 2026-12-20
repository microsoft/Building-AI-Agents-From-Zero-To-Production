# Käivita sama sisseelamisülesanne kahe Foundry viipade käituskeskkonnaga

Üks [salvestatud viibaagent](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) on teie Foundry projektis nime ja versiooniga. Foundry käivitab selle juhiseid. See erineb 2. õppetunni DevUI näidisest, kus Python juhib mudelikutseid, ning [4. õppetunni hostitud agent](../../lesson-4-agentdeployment/README.md), kus Foundry käivitab **teie koodi**.

| Proovi seda | Mida jälgida |
| --- | --- |
| [Vaikimisi viipade käituskeskkond](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Versioonitud agent vastab kontrollnimekirja puudutavale küsimusele. Pole vaja konteinerit, kohandatud orkestreerimist ega raamistiku tööriistu. |
| [Microsoft Copiloti raamistik (eelvaade)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | See on endiselt viibaagent. See saab kirjutada kontrollnimekirja hallatavasse tööruumi ja lugeda seda järgmisel käigul. Käivitamiseks pole vaja Docker image’it ega kohalikku raamistikku. |

## 1. Loo vaikimisi viibaagent

Installige [juurkataloogi sõltuvused](../../../../requirements.txt), logige sisse käsuga `az login`ja kopeerige [`.env.example`](../../../../.env.example) faili `.env` Määrake `FOUNDRY_PROJECT_ENDPOINT` ja `FOUNDRY_MODEL` oma **projekti** lõpp-punktiks ning **juurutuse nimeks**. Teie identiteedil peab olema **Foundry User** juurdepääs sellele projektile.

Käivitage hoidla juurkataloogist:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Otsige `Created onboarding-…, version …` ja sellele järgnevat mittetühja kontrollnimekirja. Skript loob kordumatu nimega agendi, alustab vestlust, kutsub agendi Responses-lõpp-punkti ning kustutab väljumisel vestluse ja näidisagendi. SDK `allow_preview=True` lubab **agendi ulatusega kliendi**; kasutamist, kuid ei luba Copiloti raamistikku. See kutse kasutab mudelit. Kui katkestate protsessi enne puhastamist, kustutage Foundryst ainult prinditud näidisagent.

## 2. Proovi hallatavat Copiloti raamistikku (avalik eelvaade)

Kasutage **uut agendi nime**: selle eelvaate ajal ei saa olemasoleva agendi versiooni raamistiku lisamiseks ega eemaldamiseks muuta. Vaadake kõigepealt üle [toetatud regioonid ja mudelid](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) Juurutus peab toetama arutlusvõimet ja tööriistade kasutamist; enda mudeli juurutusi ei toetata. Sellel eelvaatel puudub tootmiskeskkonna SLA.

Kasutage **olemasolevat õppeprojekti** ja mudelijuurutust. Installige [azd ja Foundry laiendused](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), logige sisse käsuga `azd auth login`ja avage `managed-harness` terminalis. Lubage eelvaade selles shellis:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Bashis kasutage `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Määrake azd keskkond selgesõnaliselt: see on hoidla Pythoni omast eraldi `.env`. Asendage allolevad kohatäited olemasolevate väärtustega. Kui `onboarding-checklist` on juba kasutusel, muutke teenuse `name` sätte `azure.yaml` enne juurutamist uueks nimeks.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Kontrollige avaldatud versiooni: selle määratluses peaks olema `kind: prompt`, `harness.type: microsoft_copilot_preview`, ning lubatud peaks olema ainult failide lugemine/ja kirjutamine raamistiku tööriistakomplektis.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Otsige vastuse jäljest failitoiminguid, mitte ainult väidet, et fail kirjutati. SDK väljundis on need `function_call` näiteks `create` ja `view`, millele järgneb `function_call_output`. Teine käik peab kasutama **sama vestlust**. Uus vestlus saab eraldi tööruumi ega näe faili; see pole püsiv dokumendisalvestus. SDK koodis kasutage **agendi** Responses-lõpp-punkti ja määrake igas päringus selgesõnaliselt vestlus. Projekti taseme Responses-lõpp-punkti ei saa siin selle asemel kasutada.

Kontrollnimekirja tekstina tagasilugemine erineb allalaaditava faili tagastamisest. Genereeritud failide tagastamiseks või Toolboxi kasutamiseks vajab **agendi identiteet** samuti projektis Foundry User õigust; ainult arendajale selle andmisest ei piisa. See labor ei vaja kumbagi neist võimalustest.

Kui olete lõpetanud, käivitage `azd ai agent delete` selle näite kataloogis. Vaadake kinnitusküsimuses sihtnimi üle; ärge **mingil juhul** kustutage jagatud projekti ega ressursirühma. Skriptis vajab `--no-prompt` samuti `--force` selgesõnalist nõusolekut. Vt [Copiloti raamistiku kasutamine](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) praeguste tööriista-, faili-, identiteedi- ja eelvaatepiirangute kohta.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
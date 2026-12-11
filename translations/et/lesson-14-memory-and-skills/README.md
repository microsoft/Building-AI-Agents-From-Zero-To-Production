# Õppetund 14: Foundry agentide pikaajaline mälu ja taaskasutatavad oskused (eelvaade)

> **Olek: eelvaade. Teavet kontrolliti 10. detsembril 2026.** Mälupood, mäluotsingu tööriist, Foundry
> oskused ja Microsoft Copiloti käituskeskkond on kõik eelvaatefunktsioonid. Nimed, piirangud ja piirkonnad võivad
> muutuda. Vaadake [Microsoft Azure’i eelvaadete lisakasutustingimusi](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Mida õpite

- Kuidas **mälupood** hoiab kasutaja kohta käivat teavet vestluste vahel ja mille poolest see erineb
  vestluste salvestamisest [5. õppetunnis](../lesson-5-hosted-agents-production/README.md).
- Kuidas määrata mälu ulatus kasutajapõhiselt, lisada see agendile mäluotsingu tööriista abil ja kustutada
  kasutaja mälestused.
- Kuidas luua **oskus** (versioonitud `SKILL.md` pakett), avaldada versioon 2 ja lisada agendile kindla versiooniga
  versioon.
- Mille poolest erinevad oskused tööriistadest ja MCP-serveritest, mille haldamist käsitlesite [6. õppetunnis](../lesson-6-toolbox/README.md).

## Eeltingimused

| Vajalik | Üksikasjad |
|------|--------|
| Foundry projekt | Microsoft Foundry projekt mälu toetavas piirkonnas (ja Copiloti käituskeskkond oskuse lisamise etapi jaoks). Vaadake Learn’i lehti jaotises [Allikad](#sources). |
| Roll | Foundry User projektis |
| Vestlusmudel | Mudeli `gpt-5.1` juurutus (`FOUNDRY_MODEL`) |
| Manustamismudel | Manustamise juurutus samas projektis (`MEMORY_EMBEDDING_MODEL`). Learn’i näites kasutatakse `text-embedding-3-small`. Enne valiku tegemist kontrollige mudelite kasutuselt kõrvaldamise ajakava. |
| Tööriistad | Python 3.12+, sisselogitud Azure CLI (`az login`), `azd` 1.40.2 või uuem koos laiendusega `azure.ai.skills` 1.0.1 |
| Paketid | `pip install -r requirements.txt` (kasutab `azure-ai-projects` 2.11.0) |
| Maksumus | Manustamise juurutus, mudelikutsed ja mälu eraldamine on tasulised. Hoidke maht väike ja koristage lõpus ressursid. |

## 1. Põhimõisted

### Mälu ja vestluste ajalugu

| | Vestluste salvestus (5. õppetund) | Mälupood (see õppetund, eelvaade) | Enda salvestatud ajalugu |
|---|---|---|---|
| Sisaldab | ühe vestluse iga vooru | Kokkuvõtteks esitatud kasutajateavet, kokkuvõtteid ja õpitud juhiseid | Mida iganes ise kavandate |
| Kehtivusaeg | Üks vestlus | Vestluste vahel, võtmega `scope` | Kuni selle kustutamiseni |
| Eraldamine | Puudub (taasesitus) | Teie eest teeb seda vestlusmudel, seejärel manustatakse andmed otsingu jaoks | Kirjutate ise |
| Vajab | vestluse ID-d | Vestlusmudelit, manustamismudelit ja kasutajapõhist ulatust | Andmebaasi ja otsingukoodi |
| Kustutamine | Kustutage vestlus | `delete_scope` ühe kasutaja jaoks või kustutage pood | Teie kood |

Kasutage mälu selliste faktide jaoks, mida agent *õppis* inimese kohta. Kureeritud teabeks kasutage Foundry IQ-d või AI Searchi ning kasutaja enda dokumentide otsimiseks failidest otsingut.
ja failidest otsingut kasutaja enda dokumentide jaoks.

### Oskused, tööriistad ja MCP

| | Tööriist või MCP-server ([6. õppetund](../lesson-6-toolbox/README.md)) | Oskus (see õppetund, eelvaade) |
|---|---|---|
| Mis see on | Kutsutav lõpp-punkt, mis *teeb* midagi | Kaust, milles on `SKILL.md` mis ütleb mudelile, *kuidas* midagi teha |
| Versioonihaldus | Tööriistakasti versioonid | Muutumatud oskusversioonid ja muudetav vaikeversioon |
| Käivitab koodi | Jah, serveris | Ei, see sisaldab juhiseid (ja valikulisi viitefaile) |

Oskuse saab kinnitada Microsoft Copiloti käituskeskkonda kasutava prompt-agendi külge (eelvaade), lisada
tööriistakasti või laadida alla agendiprojekti.

## 2. Mälu

### Looge manustamise juurutus

Mälupood vajab manustamise juurutust. Looge see oma Foundry kontol (juurutused asuvad
kontol, mitte tellimuses). Selle õppetunni jaoks piisab mahust 1. Kui `Standard` pole saadaval
teie piirkonnas, kasutage `GlobalStandard`.

**PowerShelli**

```powershell
az cognitiveservices account deployment create `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding --model-name text-embedding-3-small `
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

**bashi**

```bash
az cognitiveservices account deployment create \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding --model-name text-embedding-3-small \
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

### Määrake keskkond

Kopeerige `.env.example`, täitke väärtused ja eksportige. Ühe seansi näide:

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

### Looge pood ja agent ning käivitage demo

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` loob mälupoe (`MemoryStoreDefaultDefinition` teie vestlus- ja manustamismudelitega,
kasutajaprofiil ja vestluse kokkuvõte lubatud) ning prompt-agendiga, millel on `MemorySearchPreviewTool`. Tööriista
ulatus on `{{$userId}}`, mille Foundry määrab teie saadetava `x-memory-user-id` päise põhjal igal kutsumisel.

`demo` käivitab kolm vestlust:

1. Alice ütleb, et on taimetoitlane, armastab tumeda röstiga kohvi ja töötab Pythoniga.
2. Skript ootab **üks kord** (vaikimisi 70 s) kuna eraldamine toimub asünkroonselt ja ajastatakse
   `update_delay`.
3. Uues Alice’i vestluses küsitakse, mida tellida. Agent meenutab tema kohta käivaid fakte.
4. Uues Bobi vestluses küsitakse sama küsimus. Agent ei tea temast midagi.

Vaadeldud väljund (lühendatud):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### Kontrollige ja kustutage kasutaja mälestused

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

Viie üksuse seas olid profiilifaktid, vestluse kokkuvõte ja kaks *protseduurilist* üksust (õpitud
juhist). Protseduuriline mälu on vaikimisi sisse lülitatud, seega võib eeldada, et lisaks sisestatud faktidele tekib ka muud teavet.

### Privaatsus ja ohutus

- Mälupood sisaldab isikuandmeid. Teavitage kasutajaid sellest, mida talletatakse, ja andke neile võimalus see kustutada
  (`delete_scope` kasutaja kaupa; poe kustutamist ei saa tagasi võtta).
- Kasutage `user_profile_details` tundlike andmete välistamiseks ning `default_ttl_seconds` (loomisel määratud)
  automaatse aegumise sätet.
- Mälu võib prompt-süstiga mürgitada. Kasutage sisuturvet ja katsetage vastaspoole rünnakutega.
- Piirangud: 100 ulatust poe kohta ja 10 000 mälestust ulatuse kohta. VNetiga ei toetata.

## 3. Oskused

Selles kaustas olevad kaks oskusversiooni on `skills/dev-onboarding/v1` ja `v2`. Versioon 2 lisab
koos `SKILL.md` ja `name` päise `description` andmed
mõlemad jutumärkideta; nimi koosneb väiketähtedest, numbritest ja sidekriipsudest ning võib olla kuni 64 märki pikk (mõlemad jutumärkideta; nimi koosneb väiketähtedest, numbritest ja sidekriipsudest ning võib olla kuni 64 märki pikk).

### azd-ga

Käsugrupp on `azd ai skill` (ainsuses). Päise `name` peab olema sama mis oskuse nimi,
seega kasutage loodava oskusega sobivat kaustakoopiat, mille `name` vastab loodava oskuse nimele.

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

`update` ei muuda kunagi olemasolevat versiooni, vaid loob järgmise versiooni. `--set-default-version` muudab
vaikeversiooni tagasipööramiseks.

### SDK-ga

`manage_skill.py` kasutab `project.beta.skills`. See pakib kausta ZIP-failiks (koos `SKILL.md` arhiivi
juurkaustas), kontrollib nime ja laadib faili üles.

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

Versiooni üleslaadimine muutis selle ka vaikeversiooniks, seega käivitage `default` kui soovite eelmisele versioonile tagasi pöörduda.

### Lisage agendile ja küsige

Lisamiseks on vaja piirkonda ja projekti, mis toetavad Microsoft Copiloti käituskeskkonda (eelvaade). Kinnitage
versioon, et agent ei vahetuks vaikeversiooni muutmisel:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

Vastus järgis oskuse kontroll-loendit, sealhulgas versiooni 2 turvaetappi. Käituskeskkonna agendid on
kättesaadavad ainult oma agendi lõpp-punkti kaudu ja vajavad igal kutsumisel vestlust, mida
`ask` haldab.

## 4. Koristamine

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Kustutage oskuse agent agents API abil (`force`), seejärel kustutage manustamise juurutus:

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

## Tõrkeotsing

| Sümptom | Lahendus |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | Kasutage `--sku-name GlobalStandard`. |
| Alice’i teine seanss ei meenuta | Eraldamine toimub asünkroonselt. Oodake kauem kui `MEMORY_UPDATE_DELAY`või suurendage `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` autentimistõrge | azd haldab eraldi sisselogimist: käivitage `azd auth login`. SDK skript kasutab `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Kasutage `get_openai_client(agent_name=...)` järgmiselt `manage_skill.py ask` toimib. |
| `conversation parameter is required` | Looge esmalt vestlus ja edastage selle ID. |
| Oskuse üleslaadimine lükati tagasi | Jutumärkideta `name` ja `description`, nimi võrdub oskuse nimega, faile võib olla kuni 512. |

## Mida kontrolliti

**Tegelikus keskkonnas (10. detsember 2026, ajutine projekt, USA põhja-keskosa):** manustamise juurutuse loomine,
mälupood ja agent; ühe kasutaja vestlustevaheline meenutamine ja teise kasutaja eraldatus;
`search_memories`, `delete_scope`, poe ja agendi kustutamine; SDK oskuse loomine, teise versiooni loomine, loetlemine,
versioonid, vaikeversiooni vahetamine, Copiloti käituskeskkonna agendile lisamine, üks `ask`, ning kustutamine; manustamise
juurutuse kustutamine.

**Tegelikus keskkonnas kontrollimata:** käsud `azd ai skill` käsud (azd autentimine testis nurjus
keskkonnas, seega kontrolliti neid võrguühenduseta ainult CLI spikri põhjal), `azd ai skill download`, ja
oskuse lisamine tööriistakasti.

**Võrguühenduseta:** `tests/test_memory_and_skills.py` kontrolliti oskuse päise ja versioonide
käske ning näite abilisi, ilma võrguühenduseta.

## Allikad

- [Mälu Foundry Agent Service’is](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Mälu loomine ja kasutamine](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Oskused](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Tööriistade ja oskuste kasutamine Copiloti käituskeskkonnaga](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Mudelite kasutuselt kõrvaldamise ajakava](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skillsi vorming](https://agentskills.io)

## Järgmised sammud

Minge tagasi [5. õppetunni juurde](../lesson-5-hosted-agents-production/README.md) vestluste salvestamise kohta või
edasi [6. õppetunni juurde](../lesson-6-toolbox/README.md) tööriistade haldamise ja oskuste tööriistakasti lisamise kohta.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
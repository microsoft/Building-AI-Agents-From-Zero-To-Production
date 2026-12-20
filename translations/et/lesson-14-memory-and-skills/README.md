# 14. õppetund: Foundry agentide pikaajaline mälu ja korduskasutatavad oskused (eelvaade)

> **Olek: eelvaade. Teavet kontrollitud 10. detsembril 2026.** Mälusalved, mäluotsingu tööriist, Foundry
> oskused ja Microsoft Copiloti käituskeskkond on kõik eelvaatefunktsioonid. Nimed, piirangud ja piirkonnad võivad
> muutuda. Vaadake [Microsoft Azure'i eelvaadete lisakasutustingimusi](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Mida õpite

- Kuidas **mälusalv** säilitab kasutaja kohta käivaid fakte eri vestlustes ning kuidas see erineb
  vestluste salvestusest [5. õppetunnis](../lesson-5-hosted-agents-production/README.md).
- Kuidas määrata mälu ulatus kasutaja kaupa, lisada see agendile mäluotsingu tööriista abil ja kustutada
  kasutaja mälestused.
- Kuidas luua **oskus** (versioonitud `SKILL.md` pakett), avaldada versioon 2 ja lisada agendile kindla versiooni
  .
- Mille poolest oskused erinevad tööriistadest ja MCP-serveritest, mida haldasite [6. õppetunnis](../lesson-6-toolbox/README.md).

## Eeltingimused

| Vajalik | Üksikasjad |
|------|--------|
| Foundry projekt | Microsoft Foundry projekt mälu toetavas piirkonnas (ja Copiloti käituskeskkond oskuse lisamise etapi jaoks). Vaadake Learn-i lehti jaotises [Allikad](#sources). |
| Roll | Foundry User projektis |
| Vestlusmudel | A `gpt-5.1` juurutus (`FOUNDRY_MODEL`) |
| Manustamismudel | Manustamisjuurutus samas projektis (`MEMORY_EMBEDDING_MODEL`). Learn-i näites kasutatakse `text-embedding-3-small`. Enne valimist kontrollige mudelite kasutuselt kõrvaldamise ajakava. |
| Tööriistad | Python 3.12+, sisselogitud Azure CLI (`az login`), `azd` 1.40.2 või uuem koos laiendusega `azure.ai.skills` 1.0.1 |
| Paketid | `pip install -r requirements.txt` (kasutab `azure-ai-projects` 2.11.0) |
| Maksumus | Manustamisjuurutus, mudelikutsed ja mälu eraldamine on tasulised. Hoidke võimsus väike ja koristage lõpus ressursid. |

## 1. Mõisted

### Mälu ja vestluste ajalugu

| | Vestluste salvestus (5. õppetund) | Mälusalv (see õppetund, eelvaade) | Enda salvestatud ajalugu |
|---|---|---|---|
| Sisaldab | Vestluse iga vooru | Kokkuvõtlikke kasutajafakte, kokkuvõtteid ja õpitud juhiseid | Kõike, mille ise kujundate |
| Kestus | Üks vestlus | Vestlusteüleselt, võtmega `scope` | Kuni selle kustutamiseni |
| Eraldamine | Puudub (taasesitus) | Vestlusmudel teeb selle teie eest ära ja seejärel manustatakse see otsingu jaoks | Kirjutate ise |
| Vajab | Vestluse ID-d | Vestlusmudelit, manustamismudelit ja kasutajapõhist ulatust | Andmebaasi ja otsingukoodi |
| Kustutamine | Kustutage vestlus | `delete_scope` ühe kasutaja jaoks või kustutage salv | Teie kood |

Kasutage mälu faktide jaoks, mida agent *on õppinud* inimese kohta. Kasutage kureeritud
ettevõtteteadmiste jaoks Foundry IQ-d või AI Searchi ning kasutaja enda dokumentide otsimiseks failide otsingut.

### Oskused, tööriistad ja MCP

| | Tööriist või MCP-server ([6. õppetund](../lesson-6-toolbox/README.md)) | Oskus (see õppetund, eelvaade) |
|---|---|---|
| Mis see on | Väljakutsutav lõpp-punkt, mis *teeb* midagi | Kaust koos failiga `SKILL.md` mis ütleb mudelile, *kuidas* midagi teha |
| Versioonimine | Tööriistakasti versioonid | Muutumatud oskuseversioonid koos muudetava vaikeversiooniga |
| Käivitab koodi | Jah, serveris | Ei, see on juhiste kogum (ja valikulised viitefailid) |

Oskuse saab kinnitada prompt-agendi külge, mis kasutab Microsoft Copiloti käituskeskkonda (eelvaade), lisada
tööriistakasti või laadida alla agendiprojekti.

## 2. Mälu

### Manustamisjuurutuse loomine

Mälusalv vajab manustamisjuurutust. Looge see oma Foundry kontol (juurutused asuvad
kontol, mitte tellimuses). Selle õppetunni jaoks piisab võimsusest 1. Kui `Standard` pole saadaval
teie piirkonnas, kasutage `GlobalStandard`.

**PowerShell**

```powershell
az cognitiveservices account deployment create `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding --model-name text-embedding-3-small `
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

**bash**

```bash
az cognitiveservices account deployment create \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding --model-name text-embedding-3-small \
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

### Keskkonna seadistamine

Kopeerige `.env.example`, täitke väärtused ja eksportige see. Näide ühe seansi jaoks:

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

### Salve ja agendi loomine ning demo käivitamine

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` loob mälusalve (`MemoryStoreDefaultDefinition` teie vestlus- ja manustamismudelitega,
lubatud kasutajaprofiili ja vestluse kokkuvõttega) ning prompt-agendiga, millel on `MemorySearchPreviewTool`. Tööriista
ulatus on `{{$userId}}`, mille Foundry täidab `x-memory-user-id` päise põhjal, mille igas kutses saadate.

`demo` käivitab kolm vestlust:

1. Alice ütleb, et ta on taimetoitlane, eelistab tumeda röstiga kohvi ja töötab Pythoniga.
2. Skript ootab **üks kord** (vaikimisi 70 s) sest eraldamine toimub asünkroonselt ja selle käivitamist piiratakse
   `update_delay`.
3. Täiesti uues Alice'i vestluses küsitakse, mida tellida. Agent tuletab tema faktid meelde.
4. Uues Bobile mõeldud vestluses küsitakse sama küsimus. Agent ei tea tema kohta midagi.

Vaadeldud väljund (lühendatud):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### Kasutaja mälestuste vaatamine ja kustutamine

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

Viie üksuse hulgas olid profiilifaktid, vestluse kokkuvõte ja kaks *protseduurilist* üksust (õpitud
juhist). Protseduuriline mälu on vaikimisi sisse lülitatud, seega võib oodata rohkemat kui sisestatud faktid.

### Privaatsus ja ohutus

- Mälusalved sisaldavad isikuandmeid. Teavitage kasutajaid salvestatavast ja andke neile võimalus need kustutada
  (`delete_scope` kasutaja kaupa; salve kustutamine on pöördumatu).
- Kasutage `user_profile_details` tundlike andmete välistamiseks ja `default_ttl_seconds` (loomisel määratud)
  automaatse aegumise jaoks.
- Mälu võib prompt-süstimise tõttu rikutud saada. Kasutage Content Safetyt ja tehke vastandlikke teste.
- Piirangud: 100 ulatust salve kohta ja 10 000 mälestust ulatuse kohta. VNetiga ei toetata.

## 3. Oskused

Selle kausta kaks oskuseversiooni on `skills/dev-onboarding/v1` ja `v2`. Versioon 2 lisab
kohustusliku turbekoolituse etapi. Igas kaustas on `SKILL.md` koos `name` ja `description` esiosa
metaandmetega (mõlemad jutumärkideta; nimi koosneb väiketähtedest, numbritest ja sidekriipsudest ning võib olla kuni 64 märki pikk).

### azd abil

Käsugrupp on `azd ai skill` (ainsuses). Esiosa metaandmete `name` väärtus peab vastama oskuse nimele,
seega kasutage loodava oskusega sobiva nimega kausta koopiat, mille `name` vastab loodava oskuse nimele.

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

`update` ei muuda kunagi olemasolevat versiooni, vaid loob järgmise versiooni. `--set-default-version` määrab
vaikeversiooni tagasipööramiseks.

### SDK abil

`manage_skill.py` kasutab `project.beta.skills`. See pakib kausta ZIP-arhiiviks (koos `SKILL.md` arhiivi
juurkaustas), kontrollib nime ja laadib selle üles.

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

Versiooni üleslaadimine muutis selle ka vaikeversiooniks, seega kasutage tagasipööramiseks käsku `default` .

### Agendile lisamine ja küsimuse esitamine

Lisamiseks on vaja piirkonda ja projekti, mis toetavad Microsoft Copiloti käituskeskkonda (eelvaade). Kinnitage
versioon, et agent ei muutuks vaikeversiooni muutmisel:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

Vastus järgis oskuse kontrollnimekirja, sealhulgas versiooni 2 turbeetappi. Käituskeskkonna agendid on
juurdepääsetavad ainult oma agendi lõpp-punkti kaudu ja vajavad iga kutse jaoks vestlust. Sellega tegeleb
`ask` .

## 4. Ressursside koristamine

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Kustutage oskuse agent agents API abil (`force`), seejärel kustutage manustamisjuurutus:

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
| Alice'i teine seanss ei tuleta midagi meelde | Eraldamine on asünkroonne. Oodake kauem kui `MEMORY_UPDATE_DELAY`või suurendage `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` autentimistõrkega | azd kasutab enda sisselogimist: käivitage `azd auth login`. SDK-skript kasutab `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Kasutage `get_openai_client(agent_name=...)` väärtusena `manage_skill.py ask` teeb seda. |
| `conversation parameter is required` | Looge esmalt vestlus ja edastage selle ID. |
| Oskuse üleslaadimine lükati tagasi | Jutumärkideta `name` ja `description`, nimi võrdub oskuse nimega, kuni 512 faili. |

## Mida kontrolliti

**Reaalajas (10. detsember 2026, ajutine projekt, North Central US):** manustamisjuurutuse loomine,
mälusalv ja agent; eri vestlustes ühe kasutaja meenutamine ja teise kasutaja andmete eraldatus;
`search_memories`, `delete_scope`, salve ja agendi kustutamine; SDK abil oskuse loomine, teise versiooni loomine, loendamine,
versioonid, vaikeversiooni vahetamine, Copiloti käituskeskkonna agendile lisamine, üks `ask`, ja kustutamine; manustamisjuurutuse
kustutamine.

**Reaalajas ei kontrollitud:** käske `azd ai skill` — (azd autentimine testis
keskkonnas ebaõnnestus, seega kontrolliti neid võrguühenduseta ainult CLI spikri põhjal), `azd ai skill download`, samuti
oskuse lisamist tööriistakasti.

**Võrguühenduseta:** `tests/test_memory_and_skills.py` kontrolliti oskuse esiosa metaandmeid ja versioone, README
käske ja näiteabifunktsioone, võrguühenduseta.

## Allikad

- [Mälu Foundry Agent Service'is](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Mälu loomine ja kasutamine](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Oskused](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Tööriistade ja oskuste kasutamine Copiloti käituskeskkonnaga](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Mudelite kasutuselt kõrvaldamise ajakava](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skillsi vorming](https://agentskills.io)

## Järgmised sammud

Minge tagasi lehele [5. õppetund](../lesson-5-hosted-agents-production/README.md) vestluste salvestuse kohta või
edasi [6. õppetundi](../lesson-6-toolbox/README.md) tööriistade haldamise ja oskuste tööriistakasti lisamise kohta.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
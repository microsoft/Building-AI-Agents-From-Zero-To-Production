# Rejesha toleo la agent mwenyeji

Toleo la agent mwenyeji haliwezi kubadilishwa, na nambari za matoleo hazitumiki tena. Kwa hiyo, urejeshaji ni **mabadiliko ya uelekezaji**: uelekeze sehemu ya mwisho ya agent kwenye toleo la mwisho lililofanya kazi vizuri. Hakuna kinachoundwa upya au kutumwa tena, na toleo lenye hitilafu hubaki linapatikana kwa ajili ya uchunguzi.

> **Hali:** ilikaguliwa tarehe 10 Desemba 2026 kwa kutumia azd 1.40.2 na `azure.ai.agents` kiendelezi 1.3.1. Sehemu za mwongozo wa Learn kuhusu CI/CD zimewekewa alama ya **(hakiki)**, kwa hiyo amri na matokeo yanaweza kubadilika. Mwongozo huu wa utaratibu ni sehemu ya [Somo la 13](README.md).

## Kabla ya kuanza

Unahitaji mambo matatu:

- Jina la **agent** (ya `name` huduma katika `azure.yaml`) na **jina la huduma** (ufunguo ulio chini ya `services:`). Katika somo, majina hayo ni `dev-onboarding` kwa zote mbili. Amri za `azd ai agent` hutumia jina la huduma. azd husimama na kuonyesha `no azure.ai.agent service named '<agent-name>' found in azure.yaml` ukiiwekea jina la agent ambalo ni tofauti na jina la huduma. URL za maombi zilizo hapa chini hutumia jina la agent.
- Nambari ya **toleo la mwisho lililofanya kazi vizuri**. Muhtasari wa kazi wa utekelezaji ulioshindwa huliorodhesha kama `Previous version`. Unaweza pia kulisoma kwenye tovuti ya Foundry.
- Mazingira ya azd ya hatua unayorekebisha, yaliyoundwa kwa kutumia `azd env new` au kuchaguliwa kwa kutumia `azd env select <environment>`, pamoja na vitambulisho vya kuingia vilivyothibitishwa vya mradi.

## 1. Elekeza sehemu ya mwisho kwenye toleo zuri

Sehemu ya mwisho huhudumia toleo jipya zaidi isipokuwa kichaguzi cha toleo kibainishe vinginevyo. Ongeza kichaguzi kwenye huduma katika `azure.yaml`. Tumia nambari halisi ya toleo, kanuni moja tu, na asilimia 100 ya trafiki. azd haipanui marejeleo ya `${VAR}` ndani ya kizuizi hiki.

```yaml
services:
  dev-onboarding:
    agentEndpoint:
      versionSelector:
        versionSelectionRules:
          - type: FixedRatio
            agentVersion: "3"
            trafficPercentage: 100
```

Tekeleza mabadiliko hayo. Hii haitaunda toleo jipya:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

Hatua ya pipeline ya **Kurejesha toleo lililotangulia** hufanya jambo lilelile kiotomatiki hatua inayofuata baada ya kupandisha toleo inaposhindwa, na hutoa onyo. Hatua hiyo hurejesha tu toleo lililotangulia. Haifuti kamwe toleo linalojaribiwa.

## 2. Angalia toleo linalohudumiwa na sehemu ya mwisho

Soma tena kichaguzi. Matokeo lazima yaonyeshe kanuni moja, ya toleo zuri, yenye asilimia 100:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Kisha thibitisha kwa ombi halisi. Tuma ombi moja **bila** kipindi, kwa sababu kipindi kilichofungwa kwenye toleo fulani hubaki kwenye toleo hilo huku kompyuta yake ikiendelea kufanya kazi. Jibu hutaja toleo lililojibu katika `agent_reference.version`:

**bash**

```bash
token="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv)"
curl --silent --show-error --fail-with-body --max-time 300 \
  --header @- --header 'Content-Type: application/json' \
  --data '{"input":"Reply with one short sentence."}' \
  "$FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1" \
  <<< "Authorization: Bearer $token" | jq -r '.agent_reference.version'
```

**PowerShell**

```powershell
$token = az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv
$uri = "$env:FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1"
$reply = Invoke-RestMethod -Method Post -Uri $uri -Headers @{ Authorization = "Bearer $token" } `
  -ContentType "application/json" -Body '{"input":"Reply with one short sentence."}' -TimeoutSec 300
$reply.agent_reference.version
```

Hatimaye, rudia majaribio ya msingi kwa njia ileile ambayo pipeline hutumia ([Hatua ya 2 ya somo](README.md#step-2-replay-the-smoke-cases)). Hayatumi toleo lolote, kwa hiyo yanajaribu njia inayotumiwa na wateja wako.

## 3. Elewa ni nani bado anatumia toleo lenye hitilafu

- **Maombi mapya** hufuata sehemu ya mwisho, kwa hiyo hufikia toleo zuri mara tu sasisho linapofanikiwa.
- **Vipindi vilivyofungwa kwenye toleo fulani** huendelea kulitumia. Baada ya muda wa kutotumika (dakika 15 kwa chaguomsingi) kipindi hicho huendelea tena kwa kutumia toleo la sehemu ya mwisho.

## 4. Rekebisha kabisa

Kufunga tena kwenye toleo ni suluhisho la muda tu. Ukishajua chanzo, tuma marekebisho kupitia pipeline:

1. Rejesha au rekebisha mabadiliko kwenye `main`. Kisha pipeline hutuma **jipya** la toleo, hufunga uzalishaji kwenye toleo lolote linalotumika wakati huo, hujaribu toleo linalojaribiwa kwa majaribio ya msingi, na kulipandisha baada ya kuidhinishwa.
2. Usiendeshe tena utekelezaji wa mtiririko wa kazi wa commit ya zamani. Hatua yake ya kwanza husimama kimakusudi wakati `main` ina commit mpya zaidi, ili utekelezaji wa zamani usiweze kamwe kubatilisha toleo jipya zaidi.
3. Andika nambari ya toleo na sababu katika rekodi ya toleo (ombi la kuvuta au suala). Kufunga upya kwenye toleo kwa mkono hakuhifadhiwi kwenye git, kwa sababu pipeline huhariri `azure.yaml` kwenye nakala ya runner pekee.

## Futa toleo lenye hitilafu kama hatua ya usafishaji tu

Kufuta toleo si urejeshaji, kwa sababu hakubadilishi toleo linalohudumiwa na sehemu ya mwisho. Baada ya sehemu ya mwisho kufungwa kwa usalama kwenye toleo na toleo hilo kutohitajika tena, futa toleo hilo pekee:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Bila `--version`, amri hiyo hufuta agent nzima na matoleo yake yote. `--force` hukomesha vipindi vinavyoendelea na ni lazima utoe idhini unapoiendesha kwa kutumia `--no-prompt`.

## Wakati njia haibadiliki

| Dalili | Sababu inayowezekana | Cha kufanya |
| --- | --- | --- |
| `endpoint update` inakuomba uthibitishe mabadiliko | azd huomba idhini ya mabadiliko yanayovunja uoanifu. `--force` huruka uthibitishaji. | Soma ujumbe, kisha tumia `--force` ikiwa mabadiliko hayo ndiyo unayokusudia. |
| `endpoint show` bado inaorodhesha toleo lenye hitilafu | Kanuni haikuhifadhiwa kwenye `azure.yaml` ambayo azd ilisoma. | Hakikisha uko kwenye folda ya agent na jina la huduma linalingana, kisha usasishe tena. |
| Maombi bado yanatoka kwenye toleo lenye hitilafu | Mpigaji anatumia kipindi kilichofungwa kwenye toleo hilo. | Anzisha kipindi kipya, au subiri muda wa kutotumika uishe. |
| `azd ai agent show` inashindwa | Husoma thamani ambazo `azd deploy` huandika kwenye mazingira ya azd, na mazingira haya bado hayana thamani zozote. | Tumia `azd ai agent endpoint show`. Hufanya kazi kwenye mazingira mapya. |
| Pipeline haikurejesha toleo | Hitilafu ilitokea kabla ya kupandisha toleo, kwa hiyo uzalishaji haukuhamishwa kamwe. | Hakuna cha kufanya. Angalia sehemu ya mwisho ili kuhakikisha. |

## Tazama pia

- [Somo la 13: Tuma mawakala kwa CI/CD](README.md)
- [Dhibiti mawakala wenyeji](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Pandisha mawakala wenyeji hadi uzalishaji kwa Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
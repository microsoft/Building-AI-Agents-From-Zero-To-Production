# Kurejesha nyuma wakala anayopangishwa

Toleo la wakala anayopangishwa haliwezi kubadilishwa, na nambari za matoleo hazitumiki tena. Kwa hiyo, kurejesha nyuma ni **mabadiliko ya uelekezaji**: kuelekeza endpoint ya wakala kwenye toleo la mwisho lililofanya kazi vizuri. Hakuna kinachojengwa upya au kusambazwa tena, na toleo lenye hitilafu hubaki linapatikana kwa uchunguzi.

> **Hali:** ilikaguliwa tarehe 10 Desemba 2026 kwa kutumia azd 1.40.2 na `azure.ai.agents` kiendelezi 1.3.1. Sehemu za mwongozo wa Learn kuhusu CI ya wakala anayopangishwa/na CD zimewekewa alama ya **(hakikisho)**, kwa hiyo amri na matokeo yanaweza kubadilika. Mwongozo huu wa hatua ni sehemu ya [Somo la 13](README.md).

## Kabla ya kuanza

Unahitaji vitu vitatu:

- Jina la **wakala** (jina `name` la huduma `azure.yaml`) na jina la **huduma** (ufunguo ulio chini ya `services:`). Katika somo, ni `dev-onboarding` kwa zote mbili. Amri za `azd ai agent` hutumia jina la huduma. azd husimama na `no azure.ai.agent service named '<agent-name>' found in azure.yaml` unapompa jina la wakala ambalo ni tofauti na jina la huduma. URL za maombi hapa chini hutumia jina la wakala.
- Nambari ya **toleo la mwisho lililofanya kazi vizuri**. Muhtasari wa kazi wa jaribio lililoshindwa unaorodhesha kama `Previous version`. Unaweza pia kuisoma kwenye tovuti ya Foundry.
- Mazingira ya azd ya hatua unayorekebisha, yaliyoundwa kwa kutumia `azd env new` au yaliyochaguliwa kwa kutumia `azd env select <environment>`, na kitambulisho cha kuingia kilichoidhinishwa kwa mradi.

## 1. Bandika endpoint kwenye toleo zuri

Endpoint huhudumia toleo jipya zaidi isipokuwa kiteuzi cha toleo kieleze vinginevyo. Ongeza kiteuzi kwenye huduma katika `azure.yaml`. Tumia nambari halisi ya toleo, kanuni moja, na asilimia 100 ya trafiki. azd haibadilishi `${VAR}` marejeleo yaliyo ndani ya kizuizi hiki.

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

Tekeleza mabadiliko hayo. Hii haiundi toleo jipya:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

Hatua ya **Kurejesha toleo la awali** ya bomba la CI hufanya jambo lilelile kiotomatiki ikiwa hatua baada ya uendelezaji itashindwa, na hutoa onyo. Hatua hiyo hurejesha tu toleo la awali. Haifuti kamwe toleo la majaribio.

## 2. Angalia toleo linalohudumiwa na endpoint

Soma tena kiteuzi. Matokeo lazima yaonyeshe kanuni moja, ya toleo zuri, kwa asilimia 100:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Kisha thibitisha kwa ombi halisi. Tuma ombi moja **bila** kipindi, kwa sababu kipindi kilichobandikwa kwenye toleo hubaki kwenye toleo hilo wakati kompyuta yake inaendelea kufanya kazi. Jibu hutaja toleo lililojibu katika `agent_reference.version`:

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

Hatimaye, rudia majaribio ya msingi kwa njia ileile inayotumiwa na bomba la CI ([Hatua ya 2 ya somo](README.md#step-2-replay-the-smoke-cases)). Hayatumi toleo, kwa hiyo yanajaribu njia wanayotumia wateja wako.

## 3. Elewa ni nani bado anatumia toleo lenye hitilafu

- **Maombi mapya** hufuata endpoint, kwa hiyo hufikia toleo zuri mara tu sasisho linapofanikiwa.
- **Vipindi vilivyobandikwa kwenye toleo** huendelea kulitumia. Baada ya muda wa kutotumika (dakika 15 kwa chaguomsingi) kipindi kama hicho huendelea tena kwenye toleo la endpoint.

## 4. Rekebisha kabisa

Kubandika tena ni suluhisho la muda. Ukishajua chanzo, peleka marekebisho kupitia bomba la CI:

1. Rejesha au rekebisha mabadiliko kwenye `main`. Kisha bomba la CI husambaza **jipya** toleo, hubandika uzalishaji kwenye chochote kinachotumika kwa sasa, hujaribu toleo la majaribio kwa majaribio ya msingi, na kulisambaza baada ya kuidhinishwa.
2. Usiendeshe tena mtiririko wa kazi wa uendeshaji wa zamani wa commit. Hatua yake ya kwanza husimama kimakusudi wakati `main` ina commit mpya zaidi, ili uendeshaji uliopitwa na wakati usiweze kamwe kubatilisha toleo jipya zaidi.
3. Andika nambari ya toleo na sababu kwenye rekodi ya toleo (ombi la kuunganisha au suala). Kubandika tena kwa mkono hakuhifadhiwi kwenye git, kwa sababu bomba la CI huhariri `azure.yaml` tu kwenye nakala iliyo kwa runner.

## Futa toleo lenye hitilafu kama hatua ya usafishaji tu

Kufuta toleo si kurejesha nyuma, kwa sababu hakubadilishi kile kinachohudumiwa na endpoint. Baada ya kubandika endpoint kwa usalama na toleo hilo kutohitajika tena, futa toleo hilo pekee:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Bila `--version`, amri hufuta wakala mzima na matoleo yake yote. `--force` hukomesha vipindi vinavyoendelea na inahitajika kama idhini unapoendesha kwa kutumia `--no-prompt`.

## Wakati njia haibadiliki

| Dalili | Sababu inayowezekana | Cha kufanya |
| --- | --- | --- |
| `endpoint update` inakuomba uthibitishe mabadiliko | azd inakuomba idhini ya mabadiliko yanayoweza kusababisha kuvunjika kwa utangamano. `--force` huruka uthibitishaji. | Soma ujumbe, kisha tumia `--force` ikiwa mabadiliko hayo ndiyo unayokusudia. |
| `endpoint show` bado inaorodhesha toleo lenye hitilafu | Kanuni hiyo haikuhifadhiwa kwenye `azure.yaml` ambayo azd ilisoma. | Hakikisha uko kwenye folda ya wakala na jina la huduma linalingana, kisha usasishe tena. |
| Maombi bado yanatoka kwenye toleo lenye hitilafu | Mpigaji anatumia kipindi kilichobandikwa kwenye toleo hilo. | Anzisha kipindi kipya, au subiri muda wa kutotumika uishe. |
| `azd ai agent show` inashindwa | Husoma thamani ambazo `azd deploy` huandika kwenye mazingira ya azd, na mazingira haya bado hayana thamani yoyote. | Tumia `azd ai agent endpoint show`. Hufanya kazi katika mazingira mapya. |
| Bomba la CI halikurejesha toleo | Hitilafu ilitokea kabla ya uendelezaji, kwa hiyo uzalishaji haukuhamishwa kamwe. | Hakuna cha kufanya. Angalia endpoint ili kuhakikisha. |

## Tazama pia

- [Somo la 13: Sambaza mawakala kwa kutumia CI/na CD](README.md)
- [Dhibiti mawakala wanaopangishwa](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Sambaza mawakala wanaopangishwa kwenye uzalishaji kwa kutumia Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
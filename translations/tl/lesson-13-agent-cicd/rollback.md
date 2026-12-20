# I-rollback ang isang hosted agent

Samakatuwid, ang pag-rollback ay isang **pagbabago sa pagruruta**: ituro ang endpoint ng agent sa huling bersyong gumagana nang maayos. Walang muling ginagawa o muling dine-deploy, at nananatiling available ang maling bersyon para sa pagsusuri.

> **Katayuan:** sinuri noong 10 Disyembre 2026 gamit ang azd 1.40.2 at ang `azure.ai.agents` extension 1.3.1. Minarkahang/preview ang ilang bahagi ng gabay ng Learn para sa CI/CD ng hosted-agent **(preview)**, kaya maaaring magbago ang mga command at output. Bahagi ng [Aralin 13](README.md).

## Bago ka magsimula

Kailangan mo ng tatlong bagay:

- Ang **pangalan ng agent** (ang `name` ng serbisyo sa `azure.yaml`) at ang **pangalan ng serbisyo** (ang key sa ilalim ng `services:`). Sa aralin, ito ang mga pangalan `dev-onboarding` para sa dalawa. Ang mga `azd ai agent` command ay gumagamit ng pangalan ng serbisyo. Humihinto ang azd nang may `no azure.ai.agent service named '<agent-name>' found in azure.yaml` kapag nagbigay ka rito ng pangalan ng agent na iba sa pangalan ng serbisyo. Ginagamit ng mga URL ng kahilingan sa ibaba ang pangalan ng agent.
- Ang **numero ng huling bersyong gumagana nang maayos**. Inililista ito ng buod ng trabaho ng nabigong run bilang `Previous version`. Mababasa mo rin ito sa Foundry portal.
- Ang azd environment para sa stage na inaayos mo, na ginawa gamit ang `azd env new` o pinili gamit ang `azd env select <environment>`, at mga kredensyal para sa proyekto na naka-sign in ka na.

## 1. I-pin ang endpoint sa maayos na bersyon

Inihahatid ng endpoint ang pinakabagong bersyon maliban kung may ibang itinatakda ang tagapili ng bersyon. Magdagdag ng tagapili sa serbisyo sa `azure.yaml`. Gumamit ng literal na numero ng bersyon, iisang panuntunan, at 100 porsiyento ng trapiko. Hindi ine-expand ng azd ang mga reference `${VAR}` sa loob ng block na ito.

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

Ilapat ito. Hindi ito gagawa ng bagong bersyon:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

Ang **Ibalik ang naunang bersyon** na hakbang ng pipeline ay awtomatikong gumagawa rin nito kapag pumalya ang isang hakbang pagkatapos ng pag-promote, at nag-uulat ito ng babala. Ibinabalik lang ng hakbang na iyon ang naunang bersyon. Hindi nito kailanman tinatanggal ang kandidato.

## 2. Tingnan kung ano ang inihahatid ng endpoint

Basahin muli ang tagapili. Dapat magpakita ang output ng iisang panuntunan para sa maayos na bersyon, na may 100 porsiyento:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Pagkatapos, tiyakin ito gamit ang aktuwal na kahilingan. Magpadala ng isa **nang walang** session, dahil nananatili sa bersyong naka-pin dito ang session habang tumatakbo ang compute nito. Nakasaad sa tugon ang bersyong sumagot sa `agent_reference.version`:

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

Panghuli, ulitin ang mga smoke test case sa paraang ginagawa ito ng pipeline sa ([Hakbang 2 ng aralin](README.md#step-2-replay-the-smoke-cases)). Hindi sila nagpapadala ng bersyon, kaya sinusubok nila ang rutang ginagamit ng mga client mo.

## 3. Unawain kung sino pa rin ang gumagamit ng maling bersyon

- **Mga bagong kahilingan** sumusunod sa endpoint, kaya nararating ng mga ito ang maayos na bersyon sa sandaling magtagumpay ang pag-update.
- **Patuloy na tumatakbo roon ang mga** session na naka-pin sa isang bersyon. Pagkalipas ng timeout kapag walang ginagawa (15 minuto bilang default) magpapatuloy ang naturang session gamit ang bersyon ng endpoint.

## 4. Ayusin ito nang tuluyan

Pansamantalang solusyon lang ang muling pag-pin. Kapag alam mo na ang sanhi, ipadala ang pag-aayos sa pamamagitan ng pipeline:

1. I-revert o ayusin ang pagbabago sa `main`. Pagkatapos, magde-deploy ang pipeline ng **bagong** bersyon, magpi-pin ng production sa kasalukuyang aktibong bersyon, susubok sa kandidato gamit ang mga smoke test, at ipo-promote ito kapag naaprubahan.
2. Huwag muling patakbuhin ang workflow run ng mas lumang commit. Sadyang humihinto ang unang hakbang nito kapag `main` may mas bagong commit, kaya hindi kailanman mapapatungan ng lumang run ang mas bagong release.
3. Isulat ang numero ng bersyon at ang dahilan sa talaan ng release (sa pull request o isang issue). Hindi nakaimbak sa git ang manu-manong muling pag-pin, dahil ine-edit ng pipeline ang `azure.yaml` lamang sa kopya ng runner.

## Magtanggal lang ng maling bersyon bilang paglilinis

Hindi rollback ang pagtanggal ng bersyon, dahil hindi nito binabago kung ano ang inihahatid ng endpoint. Kapag ligtas nang naka-pin ang endpoint at hindi na kailangan ang bersyon, iyon lang ang bersyong tanggalin:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Kung wala ang `--version`, tatanggalin ng command ang buong agent at lahat ng bersyon nito. `--force` tinatapos ang mga aktibong session at kailangan bilang pahintulot kapag pinatakbo mo ito gamit ang `--no-prompt`.

## Kapag hindi lumilipat ang ruta

| Sintomas | Malamang na sanhi | Gagawin |
| --- | --- | --- |
| `endpoint update` humihiling sa iyo na kumpirmahin ang pagbabago | Humihingi ang azd ng pahintulot para sa isang pagbabagong hindi tugma sa dati. `--force` nilalaktawan ang kumpirmasyon. | Basahin ang mensahe, pagkatapos ay ipasa ang `--force` kung iyon ang pagbabagong gusto mong gawin. |
| `endpoint show` nakalista pa rin ang maling bersyon | Hindi na-save ang panuntunan sa `azure.yaml` na binasa ng azd. | Tiyaking nasa folder ka ng agent at tugma ang pangalan ng serbisyo, pagkatapos ay mag-update ulit. |
| Mga kahilingan mula pa rin sa maling bersyon | Gumagamit ang tumatawag ng session na naka-pin sa bersyong iyon. | Magsimula ng bagong session o maghintay hanggang matapos ang timeout kapag walang ginagawa. |
| `azd ai agent show` nabibigo | Nagbabasa ito ng mga value na `azd deploy` isinusulat sa azd environment, at wala pang laman ang environment na ito. | Gamitin ang `azd ai agent endpoint show`. Gumagana ito sa bagong environment. |
| Hindi naibalik ng pipeline ang bersyon | Nangyari ang pagkabigo bago ang pag-promote, kaya hindi kailanman nailipat ang production. | Walang kailangang gawin. Tingnan ang endpoint para makatiyak. |

## Tingnan din

- [Aralin 13: Mag-deploy ng mga agent gamit ang CI/CD](README.md)
- [Pamahalaan ang mga hosted agent](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [I-promote ang mga hosted agent sa production gamit ang Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Pagtatanggi**:
Ang dokumentong ito ay isinalin gamit ang serbisyo ng AI translation na [Co-op Translator](https://github.com/Azure/co-op-translator). Bagama't nagsusumikap kami para sa katumpakan, pakatandaan na ang awtomatikong pagsasalin ay maaaring maglaman ng mga pagkakamali o hindi pagkakatugma. Ang orihinal na dokumento sa orihinal nitong wika ang dapat ituring na pangunahing sanggunian. Para sa mahahalagang impormasyon, inirerekomenda ang propesyonal na pagsasalin ng tao. Hindi kami mananagot sa anumang maling pagkakaintindi o maling interpretasyon na nagmula sa paggamit ng pagsasaling ito.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
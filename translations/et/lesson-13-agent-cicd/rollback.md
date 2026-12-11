# Taasta hostitud agendi eelmine versioon

Hostitud agendi versioon on muutumatu ja versiooninumbreid ei kasutata kunagi uuesti. Seega on tagasipööramine **marsruutimise muudatus**: suuna agendi lõpp-punkt viimasele toimivale versioonile. Midagi ei ehitata uuesti ega juurutata uuesti ning vigane versioon jääb diagnostika jaoks kättesaadavaks.

> **Olek:** kontrollitud 10. detsembril 2026 versiooniga azd 1.40.2 ja `azure.ai.agents` laiendusega 1.3.1. Osa hostitud agentide CI/CD juhendist on märgitud **(eelvaatena)**, seega võivad käsud ja väljund muutuda. See tööjuhend on osa [õppetunnist 13](README.md).

## Enne alustamist

Vaja läheb kolme asja:

- Agendi **nime** (teenuse `name` nime, mis on kirjas failis `azure.yaml`) ja **teenuse nime** (võti jaotises `services:`). Õppetunnis on need `dev-onboarding` mõlema puhul samad. Käsud `azd ai agent` kasutavad teenuse nime. Kui sisestad agendi nime, mis erineb teenuse nimest, peatub azd veaga `no azure.ai.agent service named '<agent-name>' found in azure.yaml` . Allolevates päringu URL-ides kasutatakse agendi nime.
- Viimase toimiva **versiooni number**. Ebaõnnestunud käivituse töö kokkuvõttes on see loetletud kui `Previous version`. Selle leiad ka Foundry portaalist.
- Selle etapi azd-keskkond, mida parandad ja mis on loodud käsuga `azd env new` või valitud käsuga `azd env select <environment>`, ning projekti sisselogitud mandaadid.

## 1. Suuna lõpp-punkt toimivale versioonile

Lõpp-punkt teenindab uusimat versiooni, kui versioonivalija ei määra teisiti. Lisa teenusele failis `azure.yaml`versioonivalija. Kasuta konkreetset versiooninumbrit, üht reeglit ja 100 protsenti liiklusest. azd ei asenda `${VAR}` selles plokis olevaid viiteid.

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

Rakenda see. Uut versiooni ei looda:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

konveieri **eelmise versiooni taastamise** samm teeb sama asja automaatselt, kui mõni reklaamimisele järgnev samm ebaõnnestub, ning kuvab hoiatuse. See samm taastab ainult eelmise versiooni. See ei kustuta kunagi kandidaati.

## 2. Kontrolli, millist versiooni lõpp-punkt teenindab

Vaata valija seadeid. Väljundis peab olema üks reegel toimiva versiooni jaoks ja liiklus peab olema 100 protsenti:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Seejärel kinnita seda päris päringuga. Saada üks päring **ilma** seansita, sest versioonile kinnitatud seanss jääb selle versiooni juurde, kuni selle arvutusressurss töötab. Vastuses on märgitud vastanud versioon väljal `agent_reference.version`:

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

Lõpuks korda suitsuteste samamoodi nagu konveier ([õppetunni 2. sammus](README.md#step-2-replay-the-smoke-cases))teeb. Need ei saada kaasa versiooni, seega testivad need marsruuti, mida sinu kliendid kasutavad.

## 3. Selgita välja, kes kasutavad endiselt vigast versiooni

- **Uued päringud** järgivad lõpp-punkti ja jõuavad seega kohe pärast värskenduse õnnestumist toimiva versioonini.
- **Versioonile kinnitatud seansid** jätkavad selle kasutamist. Pärast jõudeoleku ajalõppu (vaikimisi 15 minutit) jätkab selline seanss lõpp-punktis oleva versiooniga.

## 4. Paranda probleem jäädavalt

Versiooni uuesti määramine on ajutine lahendus. Kui oled põhjuse välja selgitanud, vii parandus konveieri kaudu välja:

1. Tühista muudatus või paranda see harus `main`. Seejärel juurutab konveier **uue** versiooni, määrab tootmiskeskkonna kasutama parajasti aktiivset versiooni, testib kandidaati suitsutestidega ning avaldab selle pärast heakskiitu.
2. Ära käivita uuesti vana sissekande töövoo käivitust. Selle esimene samm peatub meelega, kui harus `main` on uuem sissekanne, nii et aegunud käivitus ei saa kunagi uuemat väljalaset üle kirjutada.
3. Kirjuta versiooni number ja põhjus väljalaskekirjesse (tõmbetaotlusesse või probleemikirjeldusse). Käsitsi versiooni uuesti määramist git-i ei salvestata, sest konveier muudab faili `azure.yaml` ainult käituri koopias.

## Kustuta vigane versioon ainult koristamise käigus

Versiooni kustutamine ei ole tagasipööramine, sest see ei muuda lõpp-punkti teenindatavat versiooni. Kui lõpp-punkt on turvaliselt toimivale versioonile suunatud ja versiooni pole enam vaja, kustuta ainult see versioon:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Ilma `--version`käsuta kustutab käsk kogu agendi ja kõik selle versioonid. `--force` lõpetab aktiivsed seansid ning selle kasutamiseks on vaja nõusolekut, kui käivitad käsu koos võtmega `--no-prompt`.

## Kui marsruut ei muutu

| Sümptom | Tõenäoline põhjus | Mida teha |
| --- | --- | --- |
| `endpoint update` palub sul muudatuse kinnitada | azd küsib nõusolekut tagasiühilduvust rikkuva muudatuse tegemiseks. `--force` jätab kinnituse vahele. | Loe teadet ja lisa seejärel `--force` kui tegemist on soovitud muudatusega. |
| `endpoint show` loetleb endiselt vigase versiooni | Reegel ei salvestunud faili `azure.yaml` mida azd luges. | Veendu, et oled agendi kaustas ja teenuse nimi on õige, seejärel värskenda uuesti. |
| Päringud tulevad endiselt vigasest versioonist | Kutsuja kasutab selle versiooniga seotud seanssi. | Alusta uut seanssi või oota jõudeoleku ajalõpu möödumist. |
| `azd ai agent show` ebaõnnestub | See loeb väärtusi, mille `azd deploy` kirjutab azd-keskkonda, kuid selles keskkonnas pole neid veel. | Kasuta käsku `azd ai agent endpoint show`. See toimib ka uues keskkonnas. |
| Konveier ei taastanud versiooni | Tõrge tekkis enne versiooni avaldamist, seega tootmiskeskkonna versiooni ei muudetud. | Midagi pole vaja teha. Kontrolli igaks juhuks lõpp-punkti. |

## Vaata ka

- [Õppetund 13: agentide väljalaskmine CI/CD abil](README.md)
- [Halda hostitud agente](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Avalda hostitud agendid tootmiskeskkonda Azure Developer CLI abil](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
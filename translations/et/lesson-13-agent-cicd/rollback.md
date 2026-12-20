# Hostitud agendi tagasipööramine

Hostitud agendi versioon on muutumatu ja versiooninumbreid ei kasutata kunagi uuesti. Seetõttu on tagasipööramine **marsruutimise muudatus**: agendi lõpp-punkti suunamine viimasele toimivale versioonile. Midagi ei ehitata uuesti ega juurutata uuesti ning vigane versioon jääb diagnoosimiseks kättesaadavaks.

> **Olek:** kontrollitud 10. detsembril 2026 versioonidega azd 1.40.2 ja `azure.ai.agents` laiendusega 1.3.1. Osa hostitud agentide CI/CD juhendist on märgitud **(eelvaatena)**, seega võivad käsud ja väljund muutuda. See juhend kuulub [õppetundi 13](README.md).

## Enne alustamist

Vajate kolme asja:

- Agendi **nimi** (teenuse `name` jaotises `azure.yaml`) ja **teenuse nimi** (võti jaotises `services:`). Õppetunnis on need mõlema jaoks `dev-onboarding` . Käsud kasutavad teenuse nime. azd peatub veaga `azd ai agent` kui annate agendi nime, mis erineb teenuse nimest. Allolevad päringu URL-id kasutavad agendi nime. `no azure.ai.agent service named '<agent-name>' found in azure.yaml` Päringu URL-id allpool kasutavad agendi nime.
- Viimase hea versiooni **number**. Ebaõnnestunud käituse töö kokkuvõttes on see loetletud kui `Previous version`. Saate seda lugeda ka Foundry portaalist.
- azd-i keskkond parandatava etapi jaoks, mis on loodud käsuga `azd env new` või valitud käsuga `azd env select <environment>`ning sisselogitud projekti identimisteave.

## 1. Suuna lõpp-punkt kindlale heale versioonile

Lõpp-punkt teenindab uusimat versiooni, kui versioonivalija ei määra teisiti. Lisage teenusele jaotises `azure.yaml`valija. Kasutage sõnasõnalist versiooninumbrit, ühtainsat reeglit ja 100 protsenti liiklusest. azd ei asenda selles plokis olevaid `${VAR}` viiteid.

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

Rakendage muudatus. See ei loo uut versiooni:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

Töövoo **Eelmise versiooni taastamise** samm teeb sama automaatselt, kui mõni reklaamimisele järgnev samm ebaõnnestub, ja kuvab hoiatuse. See samm taastab ainult eelmise versiooni. See ei kustuta kunagi kandidaati.

## 2. Kontrolli, mida lõpp-punkt teenindab

Loe valija uuesti üle. Väljundis peab olema üks reegel, mis suunab 100 protsenti liiklusest heale versioonile:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Seejärel kontrolli seda päris päringuga. Saada üks päring **ilma** seansita, sest versioonile kinnitatud seanss püsib sellel versioonil, kuni selle arvutus töötab. Vastuses on teenindanud versiooni nimi kirjas `agent_reference.version`:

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

Lõpuks käivita suitsutestid uuesti samamoodi nagu töövoog ([õppetunni 2. sammus](README.md#step-2-replay-the-smoke-cases)). Need ei saada versiooni, seega testivad need marsruuti, mida sinu kliendid kasutavad.

## 3. Tee kindlaks, kes kasutab endiselt vigast versiooni

- **Uued päringud** järgivad lõpp-punkti, seega jõuavad need kohe pärast muudatuse õnnestumist hea versioonini.
- **Versioonile kinnitatud seansid** jätkavad sellel töötamist. Pärast jõudeoleku ajalõppu (vaikimisi 15 minutit) jätkub selline seanss lõpp-punkti versioonis.

## 4. Paranda probleem lõplikult

Versiooni uuesti kinnitamine on ajutine lahendus. Kui tead probleemi põhjust, vii parandus töövoo kaudu välja:

1. Tühista või paranda muudatus harus `main`. Seejärel juurutab töövoog **uue** versiooni, kinnitab tootmiskeskkonna parajasti aktiivsele versioonile, testib kandidaati suitsutestidega ja reklaamib selle pärast kinnitamist.
2. Ära käivita uuesti vana sissekande töövoo käitust. Selle esimene samm peatub tahtlikult, kui `main` on uuem sissekanne, nii et aegunud käitus ei saa kunagi uuemat väljalaset üle kirjutada.
3. Kirjuta versiooninumber ja põhjus väljalaske kirjesse (tõmbetaotlusse või probleemi kirjesse). Käsitsi versiooni uuesti kinnitamist Git-i ei salvestata, sest töövoog muudab `azure.yaml` ainult käituri koopias.

## Kustuta vigane versioon ainult koristamise käigus

Versiooni kustutamine ei ole tagasipööramine, sest see ei muuda lõpp-punkti teenindatavat versiooni. Kui lõpp-punkt on turvaliselt kinnitatud ja versiooni pole enam vaja, kustuta ainult see versioon:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Ilma `--version`kustutab käsk kogu agendi ja kõik selle versioonid. `--force` lõpetab aktiivsed seansid ja tuleb lisada nõusolekuna, kui käivitad käsu koos `--no-prompt`.

## Kui marsruut ei muutu

| Sümptom | Tõenäoline põhjus | Mida teha |
| --- | --- | --- |
| `endpoint update` palub sul muudatuse kinnitada | azd küsib luba tagasiühilduvust katkestavaks muudatuseks. `--force` jätab kinnituse küsimata. | Loe teadet ja seejärel lisa `--force` kui muudatus on see, mida kavatsed teha. |
| `endpoint show` kuvab endiselt vigase versiooni | Reeglit ei salvestatud sellesse `azure.yaml` mida azd luges. | Kontrolli, et asud agendi kaustas ja teenuse nimi klapib, seejärel värskenda uuesti. |
| Päringud tulevad endiselt vigasest versioonist | Helistaja kasutab selle versiooniga seotud seanssi. | Alusta uut seanssi või oota jõudeoleku ajalõppu. |
| `azd ai agent show` ebaõnnestub | See loeb väärtusi, mida `azd deploy` kirjutab azd-i keskkonda, kuid selles keskkonnas pole neid veel. | Kasuta käsku `azd ai agent endpoint show`. See töötab ka värskes keskkonnas. |
| Töövoog ei taastanud versiooni | Tõrge tekkis enne reklaamimist, seega tootmiskeskkonda ei muudetud. | Midagi pole vaja teha. Kontrolli igaks juhuks lõpp-punkti. |

## Vaata ka

- [Õppetund 13: agentide väljalaskmine CI/CD abil](README.md)
- [Hostitud agentide haldamine](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Hostitud agentide reklaamimine tootmiskeskkonda Azure Developer CLI abil](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
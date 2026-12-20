# Grąžinti priglobtą agentą į ankstesnę versiją

Priglobto agento versija yra nekintama, o versijų numeriai niekada nenaudojami pakartotinai. Todėl grąžinimas yra **maršruto pakeitimas**: nukreipti agento galinį punktą į paskutinę veikusią versiją. Niekas neatkuriama ir neįdiegiama iš naujo, o netinkama versija lieka pasiekiama diagnostikai.

> **Būsena:** patikrinta 2026 m. gruodžio 10 d. naudojant azd 1.40.2 ir `azure.ai.agents` plėtinį 1.3.1. Dalis Learn gairių apie priglobtų agentų CI/CD pažymėta kaip **(peržiūros)**, todėl komandos ir išvestis gali keistis. Ši instrukcija yra [13 pamoka](README.md).

## Prieš pradedant

Jums reikės trijų dalykų:

- Agento **pavadinimas** (paslaugos `name` laukas faile `azure.yaml`) ir **paslaugos** (raktas po `services:`). Pamokoje jie yra `dev-onboarding` abiem atvejais. `azd ai agent` komandos priima paslaugos pavadinimą. azd sustoja ir pateikia `no azure.ai.agent service named '<agent-name>' found in azure.yaml` klaidą, jei nurodote agento pavadinimą, kuris skiriasi nuo paslaugos pavadinimo. Toliau pateiktuose užklausų URL naudojamas agento pavadinimas.
- Paskutinis **veikusios versijos numeris**. Nesėkmingo paleidimo darbo suvestinėje jis nurodytas kaip `Previous version`. Jį taip pat galite rasti Foundry portale.
- azd aplinka etapui, kurį taisote, sukurta naudojant `azd env new` arba pasirinkta naudojant `azd env select <environment>`, ir prisijungimo duomenys projektui.

## 1. Prisekite galinį punktą prie veikiančios versijos

Galinis punktas pateikia naujausią versiją, nebent versijos parinkiklis nurodo kitaip. Pridėkite parinkiklį prie paslaugos faile `azure.yaml`. Naudokite konkretų versijos numerį, vieną taisyklę ir 100 procentų srauto. azd neišplečia `${VAR}` nuorodų šiame bloke.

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

Pritaikykite tai. Nauja versija nebus sukurta:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

Vykdymo srauto **Grąžinti ankstesnę versiją** veiksmas daro tą patį automatiškai, jei kuris nors veiksmas po pakėlimo nepavyksta, ir pateikia įspėjimą. Šis veiksmas tik atkuria ankstesnę versiją. Jis niekada neištrina kandidato.

## 2. Patikrinkite, ką pateikia galinis punktas

Perskaitykite parinkiklį. Išvestyje turi būti parodyta viena taisyklė, skirta veikiančiai versijai, su 100 procentų srauto:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Tada patvirtinkite tikra užklausa. Siųskite vieną **be** sesijos, nes sesija, prisegta prie versijos, lieka joje, kol veikia jos skaičiavimo ištekliai. Atsakyme nurodoma atsakiusi versija `agent_reference.version`:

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

Galiausiai pakartokite dūmų testų atvejus taip pat, kaip tai daro vykdymo srautas ([2 pamokos žingsnis](README.md#step-2-replay-the-smoke-cases)). Juose nenurodoma versija, todėl tikrinamas maršrutas, kurį naudoja jūsų klientai.

## 3. Supraskite, kas vis dar naudoja netinkamą versiją

- **Naujos užklausos** nukreipiamos pagal galinį punktą, todėl atnaujinimui pavykus pasiekia veikiančią versiją.
- **Sesijos, prisegtos prie versijos** toliau joje veikia. Pasibaigus neveiklumo skirtajam laikui (pagal numatytuosius nustatymus – 15 minučių) tokia sesija tęsiama naudojant galinio punkto versiją.

## 4. Ištaisykite visam laikui

Prisegimas prie kitos versijos yra laikinas sprendimas. Išsiaiškinę priežastį, pateikite pataisą per vykdymo srautą:

1. Atšaukite arba pataisykite pakeitimą šakoje `main`. Tada vykdymo srautas įdiegia **naują** versiją, prisega gamybinę aplinką prie tuo metu veikiančios versijos, atlieka kandidato dūmų testus ir, gavęs patvirtinimą, jį išleidžia.
2. Pakartotinai nepaleiskite senesnio įrašo darbo eigos. Pirmasis jos veiksmas tyčia sustoja, kai `main` yra naujesnis įrašas, todėl pasenęs paleidimas niekada negali perrašyti naujesnio leidimo.
3. Įrašykite versijos numerį ir priežastį leidimo įraše (prašyme įtraukti pakeitimus arba užduotyje). Rankinis prisegimas prie kitos versijos neįrašomas į git, nes vykdymo srautas redaguoja `azure.yaml` tik vykdytojo kopijoje.

## Netinkamą versiją ištrinkite tik kaip valymo veiksmą

Versijos ištrynimas nėra grąžinimas į ankstesnę, nes tai nekeičia, ką pateikia galinis punktas. Kai galinis punktas saugiai prisegtas prie reikiamos versijos ir versijos nebereikia, ištrinkite tik tą versiją:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Be `--version`, komanda ištrina visą agentą ir visas jo versijas. `--force` užbaigia aktyvias sesijas ir yra būtinas sutikimas, kai vykdote su `--no-prompt`.

## Kai maršrutas nesikeičia

| Požymis | Tikėtina priežastis | Ką daryti |
| --- | --- | --- |
| `endpoint update` prašo patvirtinti pakeitimą | azd prašo sutikimo su atgalinio suderinamumo neatitinkančiu pakeitimu. `--force` praleidžia patvirtinimą. | Perskaitykite pranešimą, tada nurodykite `--force` jei tai pakeitimas, kurį ketinate atlikti. |
| `endpoint show` vis dar pateikia netinkamą versiją | Taisyklė nebuvo įrašyta į `azure.yaml` kurį nuskaityti nurodė azd. | Patikrinkite, ar esate agento aplanke ir ar sutampa paslaugos pavadinimas, tada atnaujinkite dar kartą. |
| Užklausos vis dar gaunamos iš netinkamos versijos | Skambinantysis naudoja sesiją, prisegtą prie tos versijos. | Pradėkite naują sesiją arba palaukite, kol baigsis neveiklumo skirtasis laikas. |
| `azd ai agent show` nepavyksta | Jis nuskaito reikšmes, kurias `azd deploy` įrašo į azd aplinką, o šioje aplinkoje jų dar nėra. | Naudokite `azd ai agent endpoint show`. Tai veikia naujai sukurtoje aplinkoje. |
| Vykdymo srautas neatkūrė versijos | Nesėkmė įvyko prieš pakėlimą, todėl gamybinė aplinka nebuvo perjungta. | Nieko daryti nereikia. Kad įsitikintumėte, patikrinkite galinį punktą. |

## Taip pat žr.

- [13 pamoka: agentų išleidimas naudojant CI/CD](README.md)
- [Priglobtų agentų valdymas](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Priglobtų agentų perkėlimas į gamybinę aplinką naudojant Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
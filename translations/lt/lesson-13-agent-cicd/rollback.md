# Prieglobos agento versijos grąžinimas

Prieglobos agento versija yra nekintama, o versijų numeriai niekada nenaudojami pakartotinai. Todėl grąžinimas yra **maršruto pakeitimas**: nukreipiant agento galinį punktą į paskutinę veikiančią versiją. Niekas neatkuriama ir neįdiegiama iš naujo, o netinkama versija lieka pasiekiama diagnostikai.

> **Būsena:** patikrinta 2026 m. gruodžio 10 d. su azd 1.40.2 ir `azure.ai.agents` plėtiniu 1.3.1. Dalis Learn gairių apie prieglobos agentų CI/CD pažymėta kaip **(peržiūros versija)**, todėl komandos ir išvestis gali keistis. Ši instrukcija yra [13 pamokos dalis](README.md).

## Prieš pradedant

Jums reikia trijų dalykų:

- Agent **pavadinimo** (paslaugos `name` pavadinimas `azure.yaml`) ir **paslaugos pavadinimas** (raktas po `services:`). Pamokoje abiem atvejais naudojami `dev-onboarding` . Komandoms reikia paslaugos pavadinimo. Jei nurodysite agento pavadinimą, azd sustos su `azd ai agent` klaida `no azure.ai.agent service named '<agent-name>' found in azure.yaml` . Toliau pateiktuose užklausų URL naudojamas agento pavadinimas.
- Paskutinės veikiančios **versijos numeris**. Nepavykusio vykdymo darbų suvestinėje jis nurodytas kaip `Previous version`. Jį taip pat galite rasti Foundry portale.
- azd aplinka etape, kurį taisote, sukurta naudojant `azd env new` arba pasirinkta naudojant `azd env select <environment>`, ir prisijungimo prie projekto kredencialai.

## 1. Prisekite galinį punktą prie veikiančios versijos

Galinio punkto atsakas pateikiamas iš naujausios versijos, nebent nurodyta versijos parinktis. Pridėkite parinktį prie paslaugos faile `azure.yaml`. Naudokite konkretų versijos numerį, vieną taisyklę ir 100 procentų srauto. azd neišplečia `${VAR}` nuorodų šiame bloke.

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

Pritaikykite pakeitimą. Nauja versija nebus sukurta:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

Diegimo grandinės veiksmas **Grąžinti ankstesnę versiją** atlieka tą patį automatiškai, jei po iškėlimo nepavyksta vėlesnis veiksmas, ir pateikia įspėjimą. Šis veiksmas tik atkuria ankstesnę versiją. Kandidatinės versijos jis niekada neištrina.

## 2. Patikrinkite, kokią versiją pateikia galinis punktas

Dar kartą patikrinkite parinktį. Išvestyje turi būti rodoma viena taisyklė, skirta veikiančiai versijai, ir 100 procentų srauto:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Tada patvirtinkite tikra užklausa. Siųskite vieną užklausą **be** seanso, nes prie versijos pririštas seansas lieka toje versijoje, kol veikia jo skaičiavimo ištekliai. Atsakyme nurodoma atsakiusi versija `agent_reference.version`:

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

Galiausiai taip pat pakartokite dūmų testų atvejus, kaip tai daro diegimo grandinė ([2 pamokos veiksmas](README.md#step-2-replay-the-smoke-cases)). Juose nenurodoma versija, todėl jie tikrina maršrutą, kurį naudoja jūsų klientai.

## 3. Supraskite, kas vis dar naudoja netinkamą versiją

- **Naujos užklausos** nukreipiamos pagal galinį punktą, todėl sėkmingai pritaikius naujinimą jos pasiekia veikiančią versiją.
- **Prie versijos pririšti seansai** ir toliau veikia joje. Pasibaigus neveiklumo skirtajam laikui (pagal numatytuosius nustatymus – 15 minučių) toks seansas tęsiamas naudojant galinio punkto versiją.

## 4. Ištaisykite problemą visam laikui

Pakartotinis pririšimas – tik laikinas sprendimas. Nustatę priežastį, pateikite pataisą per diegimo grandinę:

1. Atšaukite arba ištaisykite pakeitimą šakoje `main`. Tada diegimo grandinė įdiegia **naują** versiją, pririša gamybinę aplinką prie tuo metu veikiančios versijos, atlieka kandidatinės versijos dūmų testus ir, gavusi patvirtinimą, ją iškelia.
2. Pakartotinai nevykdykite senesnio įrašo darbo eigos. Pirmasis jos veiksmas tyčia sustabdomas, kai `main` yra naujesnis įrašas, todėl pasenęs vykdymas niekada negali perrašyti naujesnio leidimo.
3. Įrašykite versijos numerį ir priežastį leidimo įraše (prašyme įtraukti pakeitimus arba užduotyje). Rankinis pririšimas iš naujo neišsaugomas git, nes diegimo grandinė redaguoja `azure.yaml` tik vykdyklės kopijoje.

## Netinkamą versiją ištrinkite tik kaip valymo veiksmą

Versijos ištrynimas nėra grąžinimas, nes jis nepakeičia galinio punkto pateikiamos versijos. Kai galinis punktas saugiai pririštas prie reikiamos versijos ir nebereikia kitos versijos, ištrinkite tik ją:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Be `--version`, komanda ištrina visą agentą ir visas jo versijas. `--force` užbaigia aktyvius seansus ir reikalingas kaip sutikimas, kai vykdote su `--no-prompt`.

## Kai maršrutas nepasikeičia

| Požymis | Tikėtina priežastis | Ką daryti |
| --- | --- | --- |
| `endpoint update` prašo patvirtinti pakeitimą | azd prašo sutikimo dėl nesuderinamo pakeitimo. `--force` praleidžia patvirtinimą. | Perskaitykite pranešimą, tada perduokite `--force` , jei pakeitimas yra tas, kurį ketinate atlikti. |
| `endpoint show` vis dar pateikia netinkamą versiją | Taisyklė nebuvo išsaugota faile `azure.yaml` , kurį perskaitė azd. | Patikrinkite, ar esate agento aplanke ir ar sutampa paslaugos pavadinimas, tada atnaujinkite dar kartą. |
| Užklausos vis dar pateikiamos iš netinkamos versijos | Skambinantysis naudoja seansą, pririštą prie tos versijos. | Pradėkite naują seansą arba palaukite, kol baigsis neveiklumo skirtasis laikas. |
| `azd ai agent show` nepavyksta | Jis nuskaito reikšmes, kurias `azd deploy` įrašo į azd aplinką, o šioje aplinkoje jų dar nėra. | Naudokite `azd ai agent endpoint show`. Tai veikia ir naujoje aplinkoje. |
| Diegimo grandinė neatkūrė versijos | Klaida įvyko prieš iškėlimą, todėl gamybinė aplinka nebuvo pakeista. | Nieko daryti nereikia. Kad įsitikintumėte, patikrinkite galinį punktą. |

## Taip pat žr.

- [13 pamoka: agentų pateikimas naudojant CI/CD](README.md)
- [Prieglobos agentų valdymas](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Prieglobos agentų iškėlimas į gamybinę aplinką naudojant Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
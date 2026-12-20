# Povrnitev gostovanega agenta na prejšnjo različico

Različica gostovanega agenta je nespremenljiva, številke različic pa se nikoli ne uporabijo znova. Zato je povrnitev **sprememba usmerjanja**: pri kateri končno točko agenta usmerite na zadnjo delujočo različico. Nič se ne zgradi znova ali znova uvede, napačna različica pa ostane na voljo za diagnosticiranje.

> **Stanje:** preverjeno 10. decembra 2026 z azd 1.40.2 in `azure.ai.agents` razširitvijo 1.3.1. Deli navodil Learn za CI/CD gostovanih agentov/so označeni kot **(predogled)**, zato se lahko ukazi in izhod spreminjajo. Ta operativni priročnik je del [lekcije 13](README.md).

## Preden začnete

Potrebujete tri stvari:

- Ime **agenta** (ime `name` storitve v `azure.yaml`) in **ime storitve** (ključ pod `services:`). V lekciji sta `dev-onboarding` za oba. Ukazi `azd ai agent` zahtevajo ime storitve. azd se ustavi z napako `no azure.ai.agent service named '<agent-name>' found in azure.yaml` če mu podate ime agenta, ki se razlikuje od imena storitve. Spodnji URL-ji zahtevkov uporabljajo ime agenta.
- Številko **zadnje delujoče različice**. Povzetek opravila neuspešnega izvajanja jo navaja kot `Previous version`. Preberete jo lahko tudi na portalu Foundry.
- Okolje azd za stopnjo, ki jo popravljate; ustvarite ga z `azd env new` ali izberite z `azd env select <environment>`ter se prijavite s poverilnicami za projekt.

## 1. Končno točko pripnite na delujočo različico

Končna točka privzeto streže najnovejšo različico, razen če izbirnik različice določa drugače. Storitvi v `azure.yaml`dodajte izbirnik. Uporabite dobesedno številko različice, eno samo pravilo in 100 odstotkov prometa. azd ne razširi `${VAR}` sklicev znotraj tega bloka.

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

Uveljavite spremembo. S tem ne ustvarite nove različice:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

Korak cevovoda **Ponastavi na prejšnjo različico** to stori samodejno, če korak po promociji spodleti, in prikaže opozorilo. Ta korak obnovi samo prejšnjo različico. Kandidata nikoli ne izbriše.

## 2. Preverite, kaj streže končna točka

Preverite izbirnik. Izhod mora prikazati eno pravilo za delujočo različico s 100 odstotki prometa:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Nato to potrdite z dejanskim zahtevkom. Pošljite zahtevek **brez** seje, saj seja, pripeta na različico, ostane na tej različici, dokler se njena računska instanca izvaja. Odgovor v `agent_reference.version`:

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

Nazadnje znova izvedite preizkusne primere enako kot cevovod ([2. korak lekcije](README.md#step-2-replay-the-smoke-cases)). Ne pošljejo številke različice, zato preizkusijo usmerjanje, ki ga uporabljajo vaše stranke.

## 3. Razumite, kdo še vedno uporablja napačno različico

- **Novi zahtevki** sledijo končni točki, zato po uspešni posodobitvi dosežejo delujočo različico.
- **Seje, pripete na različico,** se na njej še naprej izvajajo. Po časovni omejitvi nedejavnosti (privzeto 15 minut) se taka seja znova vzpostavi na različici končne točke.

## 4. Dokončno odpravite težavo

Ponovna pritrditev je začasna rešitev. Ko ugotovite vzrok, izdajte popravek prek cevovoda:

1. Razveljavite ali popravite spremembo v `main`. Cevovod nato uvede **novo** različico, produkcijo pripne na trenutno aktivno različico, preizkusi kandidata in ga po odobritvi promovira.
2. Ne zaženite znova izvajanja poteka dela za starejšo objavo. Njegov prvi korak se namenoma ustavi, če ima veja `main` novejšo objavo, zato zastarelo izvajanje nikoli ne more prepisati novejše izdaje.
3. Številko različice in razlog zapišite v evidenco izdaje (zahtevek za združitev ali težavo). Ročna ponovna pritrditev se ne shrani v git, ker cevovod ureja `azure.yaml` samo kopijo v izvajalniku.

## Napačno različico izbrišite samo kot čiščenje

Brisanje različice ni povrnitev, saj ne spremeni tega, kar streže končna točka. Ko je končna točka varno pripeta in različice ne potrebujete več, izbrišite samo to različico:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Brez `--version`ukaz izbriše celoten agent in vse njegove različice. `--force` konča aktivne seje in je obvezna potrditev, ko ukaz zaženete z `--no-prompt`.

## Ko se usmerjanje ne spremeni

| Simptom | Verjeten vzrok | Kaj storiti |
| --- | --- | --- |
| `endpoint update` zahteva, da potrdite spremembo | azd zahteva potrditev nezdružljive spremembe. `--force` preskoči potrditev. | Preberite sporočilo, nato podajte `--force` če gre za spremembo, ki jo nameravate izvesti. |
| `endpoint show` še vedno prikazuje napačno različico | Pravilo ni bilo shranjeno v `azure.yaml` ki ga je prebral azd. | Preverite, ali ste v mapi agenta in ali se ime storitve ujema, nato znova posodobite. |
| Zahtevki še vedno prihajajo iz napačne različice | Klicatelj uporablja sejo, pripeto na to različico. | Začnite novo sejo ali počakajte na časovno omejitev nedejavnosti. |
| `azd ai agent show` ne uspe | Prebere vrednosti, ki jih `azd deploy` zapiše v okolje azd, v tem okolju pa jih še ni. | Uporabite `azd ai agent endpoint show`. Deluje v novem okolju. |
| Cevovod ni obnovil različice | Do napake je prišlo pred promocijo, zato produkcija ni bila preusmerjena. | Ni treba storiti ničesar. Za vsak primer preverite končno točko. |

## Glejte tudi

- [Lekcija 13: Uvajanje agentov s CI/CD](README.md)
- [Upravljanje gostovanih agentov](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Promocija gostovanih agentov v produkcijo z orodjem Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
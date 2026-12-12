# Vrátenie hostovaného agenta na predchádzajúcu verziu

Verzia hostovaného agenta je nemenná a čísla verzií sa nikdy nepoužívajú znova. Vrátenie na predchádzajúcu verziu je preto **zmena smerovania**: nasmerujte koncový bod agenta na poslednú funkčnú verziu. Nič sa znova nezostavuje ani nenasadzuje a chybná verzia zostáva dostupná na diagnostiku.

> **Stav:** overené 10. decembra 2026 s azd 1.40.2 a rozšírením `azure.ai.agents` 1.3.1. Časti pokynov Learn pre CI/a CD sú označené ako **(ukážka)**, preto sa príkazy a výstup môžu zmeniť. Tento postup je súčasťou [Lekcie 13](README.md).

## Skôr než začnete

Potrebujete tri veci:

- Názov **agenta** (názov `name` služby v `azure.yaml`) a **názov služby** (kľúč pod `services:`). V lekcii sú pre obe použité `dev-onboarding` . Príkazy `azd ai agent` vyžadujú názov služby. azd skončí s chybou `no azure.ai.agent service named '<agent-name>' found in azure.yaml` ak zadáte názov agenta, ktorý sa líši od názvu služby. Nižšie uvedené adresy URL požiadaviek používajú názov agenta.
- Číslo **poslednej funkčnej verzie**. Súhrn úlohy neúspešného spustenia ho uvádza ako `Previous version`. Nájdete ho aj na portáli Foundry.
- Prostredie azd pre fázu, ktorú opravujete, vytvorené pomocou `azd env new` alebo vybraté pomocou `azd env select <environment>`, a prihlásené poverenia pre projekt.

## 1. Pripnite koncový bod k funkčnej verzii

Koncový bod obsluhuje najnovšiu verziu, pokiaľ selektor neurčuje inú. Pridajte selektor do služby v `azure.yaml`. Použite doslovné číslo verzie, jediné pravidlo a 100 percent prevádzky. azd nerozbalí `${VAR}` odkazy v tomto bloku.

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

Použite konfiguráciu. Tým sa nevytvorí nová verzia:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

Krok kanála **Obnoviť predchádzajúcu verziu** vykoná to isté automaticky, keď zlyhá niektorý krok po povýšení, a zobrazí upozornenie. Tento krok obnoví iba predchádzajúcu verziu. Kandidáta nikdy neodstráni.

## 2. Skontrolujte, čo obsluhuje koncový bod

Znova načítajte selektor. Výstup musí zobrazovať jedno pravidlo pre funkčnú verziu so 100 percentami prevádzky:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Potom to overte skutočnou požiadavkou. Odošlite jednu požiadavku **bez** relácie, pretože relácia pripnutá k verzii zostáva na tejto verzii, kým beží jej výpočtová kapacita. Odpoveď uvádza verziu, ktorá na požiadavku odpovedala, v `agent_reference.version`:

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

Nakoniec zopakujte testovacie prípady rovnakým spôsobom ako kanál ([v kroku 2 lekcie](README.md#step-2-replay-the-smoke-cases)). Neuvádzajú žiadnu verziu, takže testujú trasu, ktorú používajú vaši klienti.

## 3. Zistite, kto ešte používa chybnú verziu

- **Nové požiadavky** sa riadia koncovým bodom, takže hneď po úspešnej aktualizácii smerujú na funkčnú verziu.
- **Relácie pripnuté k verzii** na nej naďalej bežia. Po uplynutí časového limitu nečinnosti ((predvolene 15 minút)) sa takáto relácia obnoví na verzii koncového bodu.

## 4. Opravte problém natrvalo

Opätovné pripnutie je len dočasné riešenie. Keď zistíte príčinu, dodajte opravu prostredníctvom kanála:

1. Vráťte späť alebo opravte zmenu na `main`. Kanál potom nasadí **novú** verziu, pripne produkčné prostredie k aktuálne aktívnej verzii, otestuje kandidáta a po schválení ho povýši.
2. Znova nespúšťajte spustenie pracovného postupu pre starší commit. Jeho prvý krok sa zámerne zastaví, keď `main` má novší commit, takže zastarané spustenie nikdy nemôže prepísať novšie vydanie.
3. Zapíšte číslo verzie a dôvod do záznamu o vydaní (žiadosti o stiahnutie alebo problému). Ručné opätovné pripnutie sa neukladá do gitu, pretože kanál upravuje `azure.yaml` iba v kópii v spúšťacom prostredí.

## Chybnú verziu odstráňte iba ako záverečné upratovanie

Odstránenie verzie nie je návrat na predchádzajúcu verziu, pretože nemení verziu obsluhovanú koncovým bodom. Keď je koncový bod bezpečne pripnutý a verzia už nie je potrebná, odstráňte iba túto verziu:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Bez `--version`, príkaz odstráni celého agenta aj všetky jeho verzie. `--force` ukončí aktívne relácie a pri spustení s `--no-prompt`.

## Keď sa trasa nezmení

| Príznak | Pravdepodobná príčina | Postup |
| --- | --- | --- |
| `endpoint update` požaduje potvrdenie zmeny | azd požaduje súhlas s nekompatibilnou zmenou. `--force` preskočí potvrdenie. | Prečítajte si správu a potom zadajte `--force` ak ide o zmenu, ktorú chcete vykonať. |
| `endpoint show` stále zobrazuje chybnú verziu | Pravidlo sa neuložilo do `azure.yaml` ktoré načítal azd. | Skontrolujte, či sa nachádzate v priečinku agenta a či sa názov služby zhoduje, a potom znova aktualizujte. |
| Požiadavky stále prichádzajú z chybnej verzie | Volajúci používa reláciu pripnutú k tejto verzii. | Začnite novú reláciu alebo počkajte na uplynutie časového limitu nečinnosti. |
| `azd ai agent show` zlyhá | Načíta hodnoty, ktoré `azd deploy` zapisuje do prostredia azd, a toto prostredie zatiaľ žiadne nemá. | Použite `azd ai agent endpoint show`. Funguje aj v novom prostredí. |
| Kanál neobnovil verziu | K zlyhaniu došlo pred povýšením, takže produkčné prostredie sa nikdy nepreplo. | Netreba nič robiť. Pre istotu skontrolujte koncový bod. |

## Pozrite si aj

- [Lekcia 13: Dodávanie agentov pomocou CI/a CD](README.md)
- [Spravovanie hostovaných agentov](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Povýšenie hostovaných agentov do produkcie pomocou Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
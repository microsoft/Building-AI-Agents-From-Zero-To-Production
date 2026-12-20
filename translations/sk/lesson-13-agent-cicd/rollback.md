# Vrátenie hostovaného agenta späť

Verzia hostovaného agenta je nemenná a čísla verzií sa nikdy nepoužívajú znova. Vrátenie späť je preto **zmena smerovania**: nasmerovať koncový bod agenta na poslednú funkčnú verziu. Nič sa znova nezostavuje ani nenasadzuje a chybná verzia zostáva dostupná na diagnostiku.

> **Stav:** overené 10. decembra 2026 pomocou azd 1.40.2 a `azure.ai.agents` rozšírenia 1.3.1. Časti pokynov Learn pre CI/a **(ukážka)**, preto sa príkazy a výstup môžu meniť. Tento postup je súčasťou [Lekcie 13](README.md).

## Skôr než začnete

Potrebujete tri veci:

- Názov **agenta** (názov `name` služby v `azure.yaml`) a názov **služby** (kľúč pod `services:`). V lekcii sú to `dev-onboarding` v oboch prípadoch. Príkazy `azd ai agent` preberajú názov služby. azd skončí s chybou `no azure.ai.agent service named '<agent-name>' found in azure.yaml` ak zadáte názov agenta, ktorý sa líši od názvu služby. Nižšie uvedené adresy URL požiadaviek používajú názov agenta.
- Číslo **poslednej funkčnej verzie**. Súhrn úlohy neúspešného spustenia ho uvádza ako `Previous version`. Môžete si ho zobraziť aj na portáli Foundry.
- Prostredie azd pre fázu, ktorú opravujete, vytvorené pomocou `azd env new` alebo vybraté pomocou `azd env select <environment>`, a prihlásené poverenia pre projekt.

## 1. Pripnite koncový bod k funkčnej verzii

Koncový bod sprístupňuje najnovšiu verziu, pokiaľ výber neurčuje inak. Pridajte výber verzie do služby v `azure.yaml`. Použite doslovné číslo verzie, jedno pravidlo a 100 percent prevádzky. azd nerozbaľuje `${VAR}` odkazy v tomto bloku.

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

Použite zmenu. Tým sa nevytvorí nová verzia:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

Krok pipeline **Obnoviť predchádzajúcu verziu** urobí to isté automaticky, keď zlyhá krok po propagácii, a zobrazí upozornenie. Tento krok obnoví iba predchádzajúcu verziu. Nikdy neodstráni kandidáta.

## 2. Skontrolujte, ktorú verziu obsluhuje koncový bod

Znova načítajte výber. Výstup musí zobrazovať jedno pravidlo pre funkčnú verziu so 100 percentami prevádzky:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Potom to potvrďte skutočnou požiadavkou. Odošlite požiadavku **bez** relácie, pretože relácia pripnutá ku konkrétnej verzii zostáva na tejto verzii, kým je jej výpočtová kapacita spustená. Odpoveď uvádza verziu, ktorá na ňu odpovedala, v `agent_reference.version`:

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

Nakoniec zopakujte dymové testy rovnakým spôsobom ako pipeline v ([Kroku 2 lekcie](README.md#step-2-replay-the-smoke-cases)). Neuvádzajú verziu, takže testujú trasu, ktorú používajú vaši klienti.

## 3. Zistite, kto ešte používa chybnú verziu

- **Nové požiadavky** sa riadia koncovým bodom, takže po úspešnej aktualizácii smerujú na funkčnú verziu.
- **Relácie pripnuté ku konkrétnej verzii** na nej zostávajú spustené. Po uplynutí časového limitu nečinnosti (predvolene 15 minút) sa takáto relácia obnoví vo verzii určenou koncovým bodom.

## 4. Opravte to natrvalo

Opätovné pripnutie je iba dočasné riešenie. Keď zistíte príčinu, odošlite opravu cez pipeline:

1. Vráťte zmenu späť alebo ju opravte v `main`. Pipeline potom nasadí **novú** verziu, pripne produkciu k aktuálne nasadenej verzii, otestuje kandidáta dymovými testami a po schválení ho propaguje.
2. Nespúšťajte znova pracovný postup pre starší commit. Jeho prvý krok sa zámerne zastaví, keď `main` má novší commit, takže zastarané spustenie nikdy nemôže prepísať novšie vydanie.
3. Zaznamenajte číslo verzie a dôvod v zázname o vydaní (v žiadosti o zlúčenie alebo issue). Ručné opätovné pripnutie sa neukladá do gitu, pretože pipeline upravuje `azure.yaml` iba v kópii runnera.

## Chybnú verziu odstráňte iba ako čistiaci krok

Odstránenie verzie nie je vrátením späť, pretože nemení verziu, ktorú obsluhuje koncový bod. Keď je koncový bod bezpečne pripnutý a verzia už nie je potrebná, odstráňte iba túto verziu:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Bez `--version`príkaz odstráni celý agent a všetky jeho verzie. `--force` ukončí aktívne relácie a vyžaduje sa ako súhlas pri spustení s `--no-prompt`.

## Keď sa smerovanie nezmení

| Príznak | Pravdepodobná príčina | Postup |
| --- | --- | --- |
| `endpoint update` žiada o potvrdenie zmeny | azd žiada o súhlas so zásadnou zmenou. `--force` preskočí potvrdenie. | Prečítajte si správu a potom zadajte `--force` ak ide o zmenu, ktorú chcete vykonať. |
| `endpoint show` stále uvádza chybnú verziu | Pravidlo sa neuložilo do súboru `azure.yaml` , ktorý načítal azd. | Skontrolujte, či sa nachádzate v priečinku agenta a či sa názov služby zhoduje, a potom aktualizáciu zopakujte. |
| Požiadavky stále obsluhuje chybná verzia | Volajúci používa reláciu pripnutú k tejto verzii. | Spustite novú reláciu alebo počkajte na uplynutie časového limitu nečinnosti. |
| `azd ai agent show` zlyhá | Načítava hodnoty, ktoré `azd deploy` zapisuje do prostredia azd, a toto prostredie zatiaľ žiadne nemá. | Použite `azd ai agent endpoint show`. Funguje to aj v novom prostredí. |
| Pipeline neobnovila verziu | K zlyhaniu došlo pred propagáciou, takže produkcia sa nikdy nepresmerovala. | Netreba nič robiť. Pre istotu skontrolujte koncový bod. |

## Pozrite si aj

- [Lekcia 13: Nasadzovanie agentov pomocou CI/a CD](README.md)
- [Správa hostovaných agentov](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Propagácia hostovaných agentov do produkcie pomocou Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
# Vrátit hostovaného agenta zpět

Verze hostovaného agenta je neměnná a čísla verzí se nikdy znovu nepoužívají. Vrácení zpět je tedy **změnou směrování**: nastavení koncového bodu agenta na poslední funkční verzi. Nic se znovu nesestavuje ani nenasazuje a chybná verze zůstává dostupná pro diagnostiku.

> **Stav:** ověřeno 10. prosince 2026 pomocí azd 1.40.2 a `azure.ai.agents` rozšíření 1.3.1. Části dokumentace Learn pro CI hostovaných agentů/CD jsou označeny **(jako náhled)**, takže příkazy i výstup se mohou změnit. Tento postup je součástí [Lekce 13](README.md).

## Než začnete

Potřebujete tři věci:

- Název **agenta** (název `name` služby v `azure.yaml`) a **název služby** (klíč pod `services:`). V lekci jsou `dev-onboarding` pro obojí. Příkazy `azd ai agent` používají název služby. azd skončí s chybou `no azure.ai.agent service named '<agent-name>' found in azure.yaml` pokud zadáte název agenta, který se liší od názvu služby. Níže uvedené adresy URL požadavků používají název agenta.
- Číslo **poslední funkční verze**. Souhrn úlohy neúspěšného běhu ho uvádí jako `Previous version`. Můžete si ho také přečíst na portálu Foundry.
- Prostředí azd pro fázi, kterou opravujete, vytvořené pomocí `azd env new` nebo vybrané pomocí `azd env select <environment>`, a přihlášené přihlašovací údaje k projektu.

## 1. Připněte koncový bod k funkční verzi

Koncový bod obsluhuje nejnovější verzi, pokud výběr verze neurčuje jinak. Přidejte do služby v souboru `azure.yaml`. Použijte konkrétní číslo verze, jedno pravidlo a 100 procent provozu. azd nerozvíjí `${VAR}` odkazy uvnitř tohoto bloku.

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

Použijte změnu. Nevytvoří se tím nová verze:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

Krok pipeline **Obnovit předchozí verzi** provede totéž automaticky, pokud po povýšení selže některý další krok, a zobrazí upozornění. Tento krok pouze obnoví předchozí verzi. Kandidáta nikdy nesmaže.

## 2. Zkontrolujte, jakou verzi obsluhuje koncový bod

Znovu načtěte výběr verze. Výstup musí uvádět jedno pravidlo pro funkční verzi se 100 procenty provozu:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Pak to ověřte skutečným požadavkem. Odešlete jeden požadavek **bez** relace, protože relace připnutá k verzi na ní zůstane, dokud běží její výpočetní prostředky. Odpověď uvádí verzi, která na požadavek odpověděla, v `agent_reference.version`:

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

Nakonec stejným způsobem jako pipeline zopakujte testovací případy ([Krok 2 lekce](README.md#step-2-replay-the-smoke-cases)). Neuvádějí žádnou verzi, takže testují trasu, kterou používají vaši klienti.

## 3. Zjistěte, kdo stále používá chybnou verzi

- **Nové požadavky** se řídí koncovým bodem, takže se po úspěšném dokončení aktualizace dostanou k funkční verzi.
- **Relace připnuté k verzi** na ní zůstávají spuštěné. Po vypršení časového limitu nečinnosti (který je ve výchozím nastavení 15 minut) se taková relace znovu připojí k verzi koncového bodu.

## 4. Opravte problém natrvalo

Opětovné připnutí je jen dočasné řešení. Jakmile zjistíte příčinu, nasaďte opravu prostřednictvím pipeline:

1. Vraťte zpět nebo opravte změnu ve větvi `main`. Pipeline pak nasadí **novou** verzi, připne produkční prostředí k aktuálně aktivní verzi, otestuje kandidáta a po schválení ho povýší.
2. Nespouštějte znovu běh pracovního postupu pro starší revizi. Jeho první krok se záměrně zastaví, pokud má `main` novější revizi, takže zastaralý běh nikdy nemůže přepsat novější vydání.
3. Zapište číslo verze a důvod do záznamu o vydání (požadavku na začlenění nebo issue). Ruční opětovné připnutí se neukládá do gitu, protože pipeline upravuje `azure.yaml` pouze kopii v běhovém prostředí.

## Chybnou verzi smažte pouze jako úklid

Smazání verze není vrácení zpět, protože nemění verzi obsluhovanou koncovým bodem. Jakmile je koncový bod bezpečně připnutý a verze už není potřeba, smažte pouze tuto verzi:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Bez parametru `--version`příkaz smaže celého agenta i všechny jeho verze. `--force` ukončí aktivní relace a je vyžadováno jako potvrzení při spuštění s parametrem `--no-prompt`.

## Když se směrování nezmění

| Příznak | Pravděpodobná příčina | Co dělat |
| --- | --- | --- |
| `endpoint update` požádá o potvrzení změny | azd žádá o souhlas s nekompatibilní změnou. `--force` přeskočí potvrzení. | Přečtěte si zprávu a pak předejte parametr `--force` pokud jde o změnu, kterou chcete provést. |
| `endpoint show` stále uvádí chybnou verzi | Pravidlo nebylo uloženo do souboru `azure.yaml` který azd načetl. | Zkontrolujte, zda jste ve složce agenta a zda název služby odpovídá, a pak aktualizaci zopakujte. |
| Požadavky stále obsluhuje chybná verze | Volající používá relaci připnutou k této verzi. | Začněte novou relaci nebo počkejte na vypršení časového limitu nečinnosti. |
| `azd ai agent show` selže | Načítá hodnoty, které `azd deploy` zapisuje do prostředí azd, ale toto prostředí zatím žádné nemá. | Použijte parametr `azd ai agent endpoint show`. Funguje v novém prostředí. |
| Pipeline verzi neobnovila | K selhání došlo před povýšením, takže produkční prostředí se nikdy nepřepnulo. | Není třeba nic dělat. Pro jistotu zkontrolujte koncový bod. |

## Viz také

- [Lekce 13: Nasazování agentů pomocí CI/CD](README.md)
- [Správa hostovaných agentů](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Povýšení hostovaných agentů do produkce pomocí Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
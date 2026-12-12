# Vrácení hostovaného agenta k předchozí verzi

Verze hostovaného agenta je neměnná a čísla verzí se nikdy znovu nepoužívají. Vrácení zpět je tedy **změna směrování**: která nasměruje endpoint agenta na poslední funkční verzi. Nic se znovu nesestavuje ani nenasazuje a chybná verze zůstává dostupná pro diagnostiku.

> **Stav:** ověřeno 10. prosince 2026 s azd 1.40.2 a `azure.ai.agents` rozšířením 1.3.1. Část pokynů Learn pro CI/CD **(ve verzi Preview)**, proto se příkazy a výstup mohou změnit. Tento postup je součástí [Lekce 13](README.md).

## Než začnete

Potřebujete tři věci:

- Název **agenta** (název `name` služby v `azure.yaml`) a **název služby** (klíč pod `services:`). V lekci jsou `dev-onboarding` pro obojí. Příkazy `azd ai agent` skončí chybou `no azure.ai.agent service named '<agent-name>' found in azure.yaml` pokud zadáte název agenta, který se liší od názvu služby. Níže uvedené adresy URL požadavků používají název agenta.
- Číslo **poslední funkční verze**. jako `Previous version`. Najdete ho také na portálu Foundry.
- Prostředí azd pro fázi, kterou opravujete, vytvořené pomocí `azd env new` nebo vybrané pomocí `azd env select <environment>`, a přihlašovací údaje k projektu.

## 1. Připněte endpoint k funkční verzi

Endpoint poskytuje nejnovější verzi, pokud není určeno jinak voličem verze. Přidejte volič ke službě v `azure.yaml`. Použijte pevné číslo verze, jedno pravidlo a 100 procent provozu. azd nerozbalí `${VAR}` reference uvnitř tohoto bloku.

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

Proveďte změnu. Tím se nevytvoří nová verze:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

Krok pipeline **Vrátit předchozí verzi** udělá totéž automaticky, když po povýšení selže některý další krok, a zobrazí varování. Tento krok pouze obnoví předchozí verzi. Kandidáta nikdy neodstraní.

## 2. Zkontrolujte, jakou verzi endpoint poskytuje

Načtěte zpět volič. Výstup musí ukazovat jedno pravidlo pro funkční verzi se 100 procenty provozu:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Pak to ověřte skutečným požadavkem. Odešlete jeden **bez** relace, protože relace připnutá k verzi na ní zůstává, dokud běží její výpočetní prostředí. Odpověď uvádí verzi, která na požadavek odpověděla, v `agent_reference.version`:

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

Nakonec stejným způsobem jako pipeline znovu spusťte testovací případy ([Krok 2 lekce](README.md#step-2-replay-the-smoke-cases)). Neodesílají žádnou verzi, takže ověřují trasu, kterou používají vaši klienti.

## 3. Zjistěte, kdo stále používá chybnou verzi

- **Nové požadavky** se řídí endpointem, takže po úspěšném použití změny zamíří na funkční verzi.
- **Relace připnuté k verzi** na ní pokračují. Po uplynutí časového limitu nečinnosti (ve výchozím nastavení 15 minut) taková relace pokračuje s verzí endpointu.

## 4. Opravte problém natrvalo

Opětovné připnutí je pouze dočasné řešení. Jakmile zjistíte příčinu, dodejte opravu prostřednictvím pipeline:

1. Vraťte změnu nebo ji opravte ve větvi `main`. Pipeline pak nasadí **novou** verzi, připne produkci k právě aktivní verzi, otestuje kandidáta a po schválení ho povýší.
2. Nespouštějte znovu běh workflow pro starší commit. Jeho první krok se záměrně zastaví, pokud `main` má novější commit, takže zastaralý běh nikdy nemůže přepsat novější vydání.
3. Zapište číslo verze a důvod do záznamu o vydání (požadavku na stažení nebo issue). Ruční opětovné připnutí se do gitu neukládá, protože pipeline upravuje `azure.yaml` pouze ve své kopii na běhovém prostředí.

## Chybnou verzi odstraňte pouze jako úklid

Odstranění verze není vrácení změny, protože nemění verzi poskytovanou endpointem. Jakmile je endpoint bezpečně připnutý a verzi už nepotřebujete, odstraňte pouze tuto verzi:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Bez `--version`příkaz odstraní celého agenta včetně všech jeho verzí. `--force` ukončí aktivní relace a je nutný jako souhlas při spuštění s `--no-prompt`.

## Když se trasa nepřepne

| Příznak | Pravděpodobná příčina | Postup |
| --- | --- | --- |
| `endpoint update` požaduje potvrzení změny | azd žádá o souhlas s nekompatibilní změnou. `--force` přeskočí potvrzení. | Přečtěte si zprávu a pak zadejte `--force` pokud jde o změnu, kterou chcete provést. |
| `endpoint show` stále uvádí chybnou verzi | Pravidlo nebylo uloženo do `azure.yaml` , který azd načetl. | Zkontrolujte, že jste ve složce agenta a název služby odpovídá, a pak aktualizaci zopakujte. |
| Požadavky stále přicházejí z chybné verze | Volající používá relaci připnutou k této verzi. | Zahajte novou relaci nebo počkejte, až vyprší časový limit nečinnosti. |
| `azd ai agent show` selže | Načítá hodnoty, které `azd deploy` zapisuje do prostředí azd, ale toto prostředí zatím žádné nemá. | Použijte `azd ai agent endpoint show`. Funguje v novém prostředí. |
| Pipeline neobnovila předchozí verzi | K selhání došlo před povýšením, takže produkční prostředí se vůbec nepřepnulo. | Není třeba nic dělat. Pro jistotu zkontrolujte endpoint. |

## Viz také

- [Lekce 13: Nasazování agentů pomocí CI/CD](README.md)
- [Správa hostovaných agentů](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Povýšení hostovaných agentů do produkce pomocí Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
# Ugyanannak a betanítási feladatnak a futtatása két Foundry-promptfuttatókörnyezettel

Egy [mentett promptügynök](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) nevet és verziót kap a Foundry-projektben. A Foundry futtatja az utasításait. Ez eltér a 2. lecke DevUI-példájától, ahol a Python vezérli a modellhívásokat, valamint [a 4. lecke hosztolt ügynökétől](../../lesson-4-agentdeployment/README.md), ahol a Foundry futtatja **a kódodat**.

| Próbáld ki | Mire figyelj |
| --- | --- |
| [Alapértelmezett promptfuttatókörnyezet](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Egy verziózott ügynök válaszol egy ellenőrzőlistával kapcsolatos kérdésre. Nincs szükség konténerre, egyéni vezérlésre vagy harness-eszközökre. |
| [Microsoft Copilot harness (előzetes verzió)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Továbbra is promptügynök. Elmentheti az ellenőrzőlistát a felügyelt munkaterületére, és a következő fordulóban elolvashatja. Nincs szükség Docker-lemezképre vagy helyben futtatandó harnessre. |

## 1. Alapértelmezett promptügynök létrehozása

Telepítsd a [gyökérkönyvtár követelményeit](../../../../requirements.txt), jelentkezz be a `az login`használatával, és másold a [`.env.example`](../../../../.env.example) helyére `.env` helyére a tároló gyökérkönyvtárában. Állítsd be a `FOUNDRY_PROJECT_ENDPOINT` és a `FOUNDRY_MODEL` értékét a saját **projekted** végpontjára és **telepítésnevére**. Az identitásodnak **Foundry User** hozzáférésre van szüksége ehhez a projekthez.

A tároló gyökérkönyvtárából:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Keresd a `Created onboarding-…, version …` után egy nem üres ellenőrzőlistát. A szkript egyedi nevű ügynököt hoz létre, beszélgetést indít, meghívja az ügynök Responses-végpontját, majd kilépéskor törli a beszélgetést és a mintaügynököt. Az SDK `allow_preview=True` teszi lehetővé az **ügynökhöz kötött klienst**; de nem engedélyezi a Copilot harness használatát. Ez a hívás modellhasználattal jár. Ha a folyamatot a takarítás előtt megszakítod, csak a Foundryban kiírt mintaügynököt töröld.

## 2. A felügyelt Copilot harness kipróbálása (nyilvános előzetes verzió)

Használj egy **új ügynöknevet**: ebben az előzetes verzióban egy meglévő ügynökverzióhoz nem adhatsz hozzá harness-t, és nem is távolíthatod el belőle. Először ellenőrizd a [támogatott régiókat és modelleket](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) A telepítésnek támogatnia kell a következtetést és az eszközhívást; a saját modell használatával végzett telepítések nem támogatottak. Ehhez az előzetes verzióhoz nem tartozik éles környezetre vonatkozó SLA.

Használj egy **meglévő tanulási projektet** és modelltelepítést. Telepítsd az [azd-t és a Foundry-bővítményeket](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), jelentkezz be a `azd auth login`használatával, és nyiss meg egy terminált a következő helyen: `managed-harness` . Engedélyezd az előzetes verziót az adott rendszerhéjhoz:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Bashban használd a `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`parancsot. Állítsd be explicit módon az azd-környezetet: ez különáll a tároló Python-környezetétől `.env`. Cseréld le az alábbi helyőrzőket a meglévő értékeidre. Ha a `onboarding-checklist` már használatban van, módosítsd a szolgáltatás `name` értékét itt: `azure.yaml` új névre a telepítés előtt.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Ellenőrizd a közzétett verziót: a definíciójában szerepelnie kell a `kind: prompt`, `harness.type: microsoft_copilot_preview`beállításnak, és a harness eszközkészletében csak a fájlolvasás és/írás lehet engedélyezve. A példához nincs szükség rendszerhéjra, webhozzáférésre, alügynökökre vagy eszközkapcsolatra.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

A válasz nyomkövetésében keresd a fájlműveleteket, ne csak azt, hogy az ügynök azt állítja, hogy írt egy fájlt. Az SDK kimenetében ezek `function_call` olyan elemek, mint `create` és `view`, amelyeket egy-egy `function_call_output`követ. A második fordulónak ugyanazt a **beszélgetést**. kell használnia. Egy új beszélgetés külön munkaterületet kap, és nem látja a fájlt; ez nem tartós dokumentumtárolás. SDK-kódban használd az **ügynök** Responses-végpontját, és minden kérésnél adj meg explicit módon egy beszélgetést. A projektszintű Responses-végpont itt nem használható felváltva.

Az ellenőrzőlista szövegként való visszaolvasása nem ugyanaz, mint egy letölthető fájl visszaadása. Generált fájlok visszaadásához vagy Toolbox használatához az **ügynök identitásának** is rendelkeznie kell Foundry User szerepkörrel a projekten; ha csak a fejlesztő kapja meg, az nem elegendő. Ehhez a laborhoz egyik ilyen képességre sincs szükség.

Ha végeztél, futtasd a `azd ai agent delete` parancsot ennek a példának a könyvtárában. Ellenőrizd a cél nevét a megerősítési kérdésnél; **ne** töröld a megosztott projektet vagy erőforráscsoportot. Szkriptben a `--no-prompt` parancsnak is szüksége van `--force` explicit hozzájárulásként megadott értékre. Lásd: [A Copilot harness használata](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) az aktuális eszköz-, fájl-, identitás- és előzetes verziós korlátozásokért.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
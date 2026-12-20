# Futtasd le ugyanazt a bevezető feladatot két Foundry-promptfuttatókörnyezettel

Egy [elmentett promptügynök](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) névvel és verzióval rendelkezik a Foundry-projektedben. A Foundry futtatja az utasításait. Ez eltér a 2. leckében bemutatott DevUI-példától, ahol a Python vezérli a modellhívásokat, valamint a [4. lecke hosztolt ügynökétől](../../lesson-4-agentdeployment/README.md), ahol a Foundry futtatja **a kódodat**.

| Próbáld ki | Mire figyelj |
| --- | --- |
| [Alapértelmezett promptfuttatókörnyezet](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | A verziózott ügynök válaszol egy ellenőrzőlistával kapcsolatos kérdésre. Nincs szükség konténerre, egyedi vezérlésre vagy harness-eszközökre. |
| [Microsoft Copilot harness (előzetes verzió)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Továbbra is promptügynök. Elmentheti az ellenőrzőlistát a felügyelt munkaterületére, és a következő fordulóban beolvashatja. Nem kell Docker-rendszerképet vagy helyi harness-t futtatni. |

## 1. Alapértelmezett promptügynök létrehozása

Telepítsd a [gyökérkönyvtár követelményeit](../../../../requirements.txt), jelentkezz be a `az login`és másold a [`.env.example`](../../../../.env.example) ide: `.env` a tároló gyökérkönyvtárába. Állítsd be a `FOUNDRY_PROJECT_ENDPOINT` és a `FOUNDRY_MODEL` értékét a **projekted** végpontjára és a **telepítés nevére**. A felhasználói identitásodnak **Foundry User** jogosultsággal kell rendelkeznie ehhez a projekthez.

A tároló gyökérkönyvtárából futtasd:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Ezt keresd: `Created onboarding-…, version …` utána pedig egy nem üres ellenőrzőlistát. A szkript egyedi nevű ügynököt hoz létre, beszélgetést indít, meghívja az ügynök Responses-végpontját, majd kilépéskor törli a beszélgetést és a mintaügynököt. Az SDK `allow_preview=True` lehetővé teszi az **ügynökhöz kötött klienst**; de a Copilot harness használatát nem teszi lehetővé. Ez a hívás modellhasználattal jár. Ha a folyamatot a takarítás előtt megszakítod, csak a Foundryban kiírt mintaügynököt töröld.

## 2. Próbáld ki a felügyelt Copilot harness-t (nyilvános előzetes verzióját)

Használj egy **új ügynöknevet**: az előzetes verzió ideje alatt meglévő ügynökverzióhoz nem adhatsz hozzá harness-t, és abból el sem távolíthatod. Először ellenőrizd a [támogatott régiókat és modelleket](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) . A telepítésnek támogatnia kell a gondolkodási képességet és az eszközhívást; a saját modellt használó telepítések nem támogatottak. Ehhez az előzetes verzióhoz nem tartozik éles rendszerekre vonatkozó SLA.

Használj egy **meglévő tanulási projektet** és modelltelepítést. Telepítsd az [azd-t és a Foundry-bővítményeket](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), jelentkezz be a `azd auth login`és nyisd meg a `managed-harness` terminálban. Engedélyezd az előzetes verziót az adott shellben:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Bashben ezt használd: `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Állítsd be kifejezetten az azd-környezetet: ez különálló a tároló Python `.env`környezetétől. Cseréld le az alábbi helyőrzőket a meglévő értékeidre. Ha a `onboarding-checklist` már használatban van, módosítsd a szolgáltatás `name` értékét a `azure.yaml` részben egy új névre a telepítés előtt.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Ellenőrizd a közzétett verziót: a definíciójában szerepeljen a `kind: prompt`, `harness.type: microsoft_copilot_preview`, és csak a fájlolvasás/legyen engedélyezve a harness eszközkészletében. A példához nincs szükség shellre, webes hozzáférésre, alügynökökre vagy eszközkapcsolatra.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

A válasz nyomkövetésében keresd a fájlműveleteket, ne csak azt, hogy az ügynök azt állítja, hogy fájlt írt. Az SDK kimenetében ezek `function_call` ilyen elemek, mint `create` és `view`, amelyek mindegyikét egy `function_call_output`követi. A második fordulónak ugyanazt a **beszélgetést**. kell használnia. Egy új beszélgetés külön munkaterületet kap, ezért nem fér hozzá a fájlhoz; ez nem tartós dokumentumtárolás. SDK-kódban használd az ügynök **ügynökének** Responses-végpontját, és minden kérésnél adj meg kifejezetten egy beszélgetést. A projekt szintű Responses-végpont itt nem használható ugyanarra a célra.

Az ellenőrzőlista szövegként való visszaolvasása nem ugyanaz, mint letölthető fájlként visszaadni. Generált fájlok visszaadásához vagy Toolbox használatához az **ügynök identitásának** is rendelkeznie kell Foundry User jogosultsággal a projekthez; nem elég, ha csak a fejlesztő kapja meg. Ehhez a laborhoz egyik képességre sincs szükség.

Ha végeztél, futtasd a `azd ai agent delete` példa könyvtárában. Ellenőrizd a cél nevét a megerősítést kérő promptnál; **ne** töröld a megosztott projektet vagy erőforráscsoportot. Szkriptben a `--no-prompt` parancshoz is szükséges a `--force` kifejezett beleegyezésként. Lásd: [A Copilot harness használata](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) az aktuális eszközökre, fájlokra, identitásra és az előzetes verzió korlátaira vonatkozó információkért.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
# Zaženite isto uvajalno opravilo z dvema izvajalnikoma pozivov Foundry

En [shranjeni agent s pozivom](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) ima ime in različico v vašem projektu Foundry. Foundry izvaja njegova navodila. To se razlikuje od vzorca DevUI iz 2. lekcije, kjer Python orkestrira klice modela, in od [gostovanega agenta iz 4. lekcije](../../lesson-4-agentdeployment/README.md), kjer Foundry izvaja **vašo kodo**.

| Preizkusite to | Na kaj bodite pozorni |
| --- | --- |
| [Privzeti izvajalnik pozivov](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Agent z določeno različico odgovori na vprašanje s kontrolnega seznama. Brez vsebnika, lastne orkestracije ali orodij ogrodja. |
| [ogrodje Microsoft Copilot (predogledna različica)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Še vedno gre za agenta s pozivom. Kontrolni seznam lahko zapiše v svoje upravljano delovno okolje in ga prebere v naslednjem koraku. Za zagon ne potrebujete slike Docker ali lokalnega ogrodja. |

## 1. Ustvarite privzetega agenta s pozivom

Namestite [korenske odvisnosti](../../../../requirements.txt), prijavite se z `az login`, nato pa kopirajte [`.env.example`](../../../../.env.example) v `.env` v korenskem imeniku repozitorija. Nastavite `FOUNDRY_PROJECT_ENDPOINT` in `FOUNDRY_MODEL` na svoj **projekt** končno točko in **ime uvedbe**. Vaša identiteta potrebuje dostop **Foundry User** do tega projekta.

V korenskem imeniku repozitorija:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Poiščite `Created onboarding-…, version …` čemur sledi kontrolni seznam, ki ni prazen. Skript ustvari agenta z enoličnim imenom, začne pogovor, pokliče končno točko Responses agenta ter ob izhodu izbriše pogovor in vzorčnega agenta. SDK-jev `allow_preview=True` omogoča **odjemalec, omejen na agenta**; vendar ne omogoča ogrodja Copilot. Ta klic porablja modelne vire. Če postopek prekinete pred čiščenjem, v Foundry izbrišite samo izpisanega vzorčnega agenta.

## 2. Preizkusite upravljano ogrodje Copilot (javni predogled)

Uporabite **novo ime agenta**: med tem predogledom ogrodja ne morete dodati ali odstraniti tako, da spremenite obstoječo različico agenta. Najprej preverite [podprte regije in modele](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) Končna točka uvedbe mora podpirati sklepanje in klice orodij; uvedbe z lastnim modelom niso podprte. Ta predogled nima produkcijske pogodbe o ravni storitve.

Uporabite **obstoječi učni projekt** in uvedbo modela. Namestite [azd in razširitve Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), prijavite se z `azd auth login`, nato pa v terminalu odprite `managed-harness` . Za to lupino omogočite predogled:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

V Bashu uporabite `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Izrecno nastavite okolje azd: ločeno je od Pythonovega okolja v repozitoriju `.env`. Spodnje nadomestne vrednosti zamenjajte z obstoječimi. Če je `onboarding-checklist` že v uporabi, spremenite `name` storitve v `azure.yaml` na novo ime pred uvedbo.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Preverite objavljeno različico: njena definicija mora imeti omogočeno `kind: prompt`, `harness.type: microsoft_copilot_preview`, samo branje datotek/pa mora biti edino omogočeno v naboru orodij ogrodja. Primer ne potrebuje lupine, dostopa do spleta, podagentov ali povezave z orodjem.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

V sledi odziva poiščite operacije z datotekami, ne le trditve, da je bila datoteka zapisana. V izhodu SDK so to `function_call` elementi, kot sta `create` in `view`, vsakemu pa sledi `function_call_output`. Drugi korak mora uporabiti **isti pogovor**. Nov pogovor dobi ločeno delovno okolje in ne more videti datoteke; to ni trajna shramba dokumentov. V kodi SDK uporabite **končno točko Responses agenta** in pri vsaki zahtevi izrecno navedite pogovor. Končna točka Responses na ravni projekta tukaj ni zamenljiva z njo.

Prebrati kontrolni seznam nazaj kot besedilo ni isto kot vrniti datoteko za prenos. Za vračanje ustvarjenih datotek ali uporabo orodja Toolbox **identiteta agenta** potrebuje tudi vlogo Foundry User v projektu; če jo dodelite samo razvijalcu, to ne zadostuje. Ta laboratorijska vaja ne potrebuje nobene od teh zmožnosti.

Ko končate, zaženite `azd ai agent delete` v imeniku tega primera. V pozivu za potrditev preverite ciljno ime; tega **ne** izbrišite projekta ali skupine virov v skupni rabi. V skriptu `--no-prompt` potrebuje tudi `--force` kot izrecno soglasje. Oglejte si [Uporaba ogrodja Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) za aktualne omejitve orodij, datotek, identitet in predogleda.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
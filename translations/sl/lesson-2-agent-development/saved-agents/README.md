# Zaženite isto uvajalno opravilo z dvema izvajalnikoma pozivov Foundry

En [shranjeni agent s pozivom](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) ima ime in različico v vašem projektu Foundry. Foundry izvaja njegova navodila. To se razlikuje od vzorca DevUI iz lekcije 2, kjer Python orkestrira klice modela, in od [gostovanega agenta iz lekcije 4](../../lesson-4-agentdeployment/README.md), kjer Foundry izvaja **vašo kodo**.

| Preizkusite to | Na kaj bodite pozorni |
| --- | --- |
| [Privzeti izvajalnik pozivov](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Agent z različico odgovori na vprašanje s kontrolnega seznama. Brez vsebnika, lastne orkestracije ali orodij ogrodja. |
| [ogrodje Microsoft Copilot (predogled)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Še vedno gre za agenta s pozivom. Kontrolni seznam lahko zapiše v svoj upravljani delovni prostor in ga prebere v naslednjem koraku. Za izvajanje ne potrebujete slike Docker ali lokalnega ogrodja. |

## 1. Ustvarite privzetega agenta s pozivom

Namestite [zahteve v korenskem imeniku](../../../../requirements.txt), prijavite se z `az login`, in kopirajte [`.env.example`](../../../../.env.example) v `.env` v korenskem imeniku repozitorija. Nastavite `FOUNDRY_PROJECT_ENDPOINT` in `FOUNDRY_MODEL` na svoj **projektni** končno točko in **ime uvedbe**. Vaša identiteta potrebuje **vlogo Foundry User** dostop do tega projekta.

V korenskem imeniku repozitorija zaženite:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Poiščite `Created onboarding-…, version …` čemur sledi neprazen kontrolni seznam. Skript ustvari agenta z enoličnim imenom, začne pogovor, pokliče končno točko Responses agenta ter ob izhodu izbriše pogovor in vzorčnega agenta. SDK-jev `allow_preview=True` omogoča **odjemalca z obsegom agenta**; ne omogoča pa ogrodja Copilot. Ta klic povzroči porabo modela. Če postopek prekinete pred čiščenjem, v Foundry izbrišite samo izpisanega vzorčnega agenta.

## 2. Preizkusite upravljano ogrodje Copilot (javni predogled)

Uporabite **novo ime agenta**: v tem predogledu ogrodja ne morete dodati ali odstraniti s spreminjanjem obstoječe različice agenta. Najprej preverite [podprte regije in modele](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) Uvedba mora podpirati sklepanje in klice orodij; uvedbe z lastnim modelom niso podprte. Ta predogled nima produkcijske pogodbe SLA.

Uporabite **obstoječi učni projekt** in uvedbo modela. Namestite [azd in razširitve Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), prijavite se z `azd auth login`in odprite `managed-harness` v terminalu. Za to lupino omogočite predogled:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

V Bashu uporabite `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Izrecno nastavite okolje azd: ločeno je od repozitorijevega Python `.env`. Spodnje nadomestne oznake zamenjajte z obstoječimi vrednostmi. Če `onboarding-checklist` je že v uporabi, spremenite `name` v `azure.yaml` na novo ime pred uvedbo.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Preverite objavljeno različico: njena definicija mora vsebovati `kind: prompt`, `harness.type: microsoft_copilot_preview`, v naboru orodij ogrodja pa omogočite samo branje datotek/in pisanje. Primer ne potrebuje lupine, spletnega dostopa, podagentov ali povezave z orodjem.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

V sledi odziva poiščite operacije z datotekami, ne le trditve, da je bila datoteka zapisana. V izhodu SDK so to `function_call` elementi, kot sta `create` in `view`, vsakemu pa sledi `function_call_output`. Drugi korak mora uporabljati **isti pogovor**. Nov pogovor dobi ločen delovni prostor in ne vidi datoteke; to ni trajna shramba dokumentov. V kodi SDK uporabite **agenta** končno točko Responses in pri vsaki zahtevi izrecno navedite pogovor. Končna točka Responses na ravni projekta tu ni ustrezna zamenjava.

Branje kontrolnega seznama nazaj kot besedila se razlikuje od vračanja datoteke za prenos. Za vračanje ustvarjenih datotek ali uporabo orodja Toolbox **identiteta** agenta potrebuje tudi vlogo Foundry User v projektu; dodelitev te vloge samo razvijalcu ne zadostuje. Ta laboratorijska vaja ne potrebuje nobene od teh zmogljivosti.

Ko končate, zaženite `azd ai agent delete` v imeniku tega primera. V pozivu za potrditev preverite ciljno ime; nikakor **ne** izbrišite projekta ali skupine virov v skupni rabi. V skriptu `--no-prompt` mora biti tudi `--force` izrecno soglasje. Glejte [Uporaba ogrodja Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) za trenutne omejitve orodij, datotek, identitete in predogleda.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
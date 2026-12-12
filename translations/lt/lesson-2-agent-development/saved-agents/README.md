# Paleiskite tą pačią įvadinę užduotį naudodami dvi Foundry raginimų vykdymo aplinkas

Išsaugotas [raginimų agentas](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) turi pavadinimą ir versiją jūsų Foundry projekte. Foundry vykdo jo instrukcijas. Tai skiriasi nuo 2 pamokos DevUI pavyzdžio, kuriame Python koordinuoja modelio iškvietimus, ir nuo [4 pamokos priglobto agento](../../lesson-4-agentdeployment/README.md), kuriame Foundry vykdo **jūsų kodą**.

| Išbandykite | Ko tikėtis |
| --- | --- |
| [Numatytoji raginimų vykdymo aplinka](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Versijuotas agentas atsako į klausimą pagal kontrolinį sąrašą. Nereikia konteinerio, tinkintos orkestracijos ar karkaso įrankių. |
| [Microsoft Copilot karkasas (peržiūra)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Tai vis dar raginimų agentas. Jis gali įrašyti kontrolinį sąrašą į savo valdomą darbo sritį ir perskaityti jį kito ėjimo metu. Nereikia Docker atvaizdo ar vietinio karkaso. |

## 1. Sukurkite numatytąjį raginimų agentą

Įdiekite [pagrindines priklausomybes](../../../../requirements.txt), prisijunkite naudodami `az login`ir nukopijuokite [`.env.example`](../../../../.env.example) į `.env` repozitorijos šakniniame kataloge. Nustatykite `FOUNDRY_PROJECT_ENDPOINT` ir `FOUNDRY_MODEL` į savo **projektą** galinį punktą ir **diegimo pavadinimą**. Jūsų tapatybei reikia **Foundry User** prieigos prie to projekto.

Iš repozitorijos šakninio katalogo:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Ieškokite `Created onboarding-…, version …` po kurio būtų pateiktas netuščias kontrolinis sąrašas. Scenarijus sukuria unikaliai pavadintą agentą, pradeda pokalbį, iškviečia agento Responses galinį punktą ir išeidamas panaikina pokalbį bei pavyzdinį agentą. SDK `allow_preview=True` įgalina **agentui skirtą klientą**; tačiau neįgalina Copilot karkaso. Šis iškvietimas naudoja modelio išteklius. Jei nutrauksite procesą prieš valymą, panaikinkite tik išspausdintą pavyzdinį agentą Foundry aplinkoje.

## 2. Išbandykite valdomą Copilot karkasą (viešoji peržiūra)

Naudokite **naują agento pavadinimą**: šios peržiūros metu negalite pridėti ar pašalinti karkaso pakeisdami esamą agento versiją. Pirmiausia patikrinkite [palaikomus regionus ir modelius](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) Diegimas turi palaikyti samprotavimą ir įrankių iškvietimą; jūsų pačių valdomi modelių diegimai nepalaikomi. Šiai peržiūrai netaikomas gamybinės aplinkos SLA.

Naudokite **esamą mokymosi projektą** ir modelio diegimą. Įdiekite [azd ir Foundry plėtinius](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), prisijunkite naudodami `azd auth login`ir terminale atidarykite `managed-harness` . Įjunkite peržiūrą šiame terminalo seanse:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Bash aplinkoje naudokite `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Aiškiai nustatykite azd aplinką: ji atskira nuo repozitorijos Python `.env`. Toliau pateiktus vietaženklius pakeiskite esamomis reikšmėmis. Jei `onboarding-checklist` jau naudojamas, pakeiskite tarnybos `name` pavadinimą `azure.yaml` į naują prieš diegdami.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Patikrinkite publikuotą versiją: jos apibrėžtyje turi būti `kind: prompt`, `harness.type: microsoft_copilot_preview`, o karkaso įrankių rinkinyje turi būti įgalintas tik failų skaitymas/rašymas

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Ieškokite failų operacijų atsakymo pėdsake, o ne vien teiginio, kad failas įrašytas. SDK išvestyje jos pateikiamos kaip `function_call` tokie elementai kaip `create` ir `view`, po kiekvieno pateikiamas `function_call_output`. Antrajam ėjimui būtina naudoti **tą patį pokalbį**. Naujas pokalbis turi atskirą darbo sritį ir negali matyti failo; tai nėra patvari dokumentų saugykla. SDK kode naudokite **agento** Responses galinį punktą ir kiekvienoje užklausoje aiškiai nurodykite pokalbį. Projekto lygio Responses galinis punktas čia nėra lygiavertis.

Kontrolinio sąrašo perskaitymas atgal kaip teksto skiriasi nuo atsisiunčiamo failo pateikimo. Norint pateikti sugeneruotus failus arba naudoti Toolbox, **agento tapatybei** taip pat reikia Foundry User vaidmens projekte; suteikti jį tik kūrėjui nepakanka. Šiai praktinei užduočiai nė vienos iš šių galimybių nereikia.

Baigę paleiskite `azd ai agent delete` šio pavyzdžio kataloge. Peržiūrėkite tikslinį pavadinimą patvirtinimo raginime; darykite **ne** ištrinkite bendrinamo projekto ar išteklių grupės. Scenarijuje `--no-prompt` taip pat reikia `--force` kaip aiškaus sutikimo. Žr. [Copilot karkaso naudojimas](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) dabartinius įrankių, failų, tapatybės ir peržiūros apribojimus.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
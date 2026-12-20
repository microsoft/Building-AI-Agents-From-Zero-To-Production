# Paleiskite tą pačią įvadinę užduotį naudodami dvi Foundry raginimų vykdymo aplinkas

Vienas [išsaugotas raginimų agentas](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) turi pavadinimą ir versiją jūsų Foundry projekte. Foundry vykdo jo instrukcijas. Tai skiriasi nuo 2 pamokos DevUI pavyzdžio, kuriame Python koordinuoja modelio iškvietimus, ir nuo [4 pamokos priglobto agento](../../lesson-4-agentdeployment/README.md), kur Foundry vykdo **jūsų kodą**.

| Išbandykite | Į ką atkreipti dėmesį |
| --- | --- |
| [Numatytoji raginimų vykdymo aplinka](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Versijuotas agentas atsako į kontrolinio sąrašo klausimą. Nereikia nei konteinerio, nei tinkintos orkestracijos, nei testavimo aplinkos įrankių. |
| [Microsoft Copilot orkestravimo aplinka (peržiūros versija)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Tai vis dar raginimų agentas. Jis gali įrašyti kontrolinį sąrašą į valdomą darbo sritį ir perskaityti jį kito ėjimo metu. Nereikia nei Docker atvaizdo, nei vietinės testavimo aplinkos. |

## 1. Sukurkite numatytąjį raginimų agentą

Įdiekite [šakniniame kataloge nurodytas priklausomybes](../../../../requirements.txt), prisijunkite naudodami `az login`ir nukopijuokite [`.env.example`](../../../../.env.example) į `.env` saugyklos šakninį katalogą. Nustatykite `FOUNDRY_PROJECT_ENDPOINT` ir `FOUNDRY_MODEL` pagal savo **projekto** galinį punktą ir **diegimo vardą**. Jūsų tapatybei reikia **Foundry User** prieigos prie to projekto.

Saugyklos šakniniame kataloge vykdykite:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Ieškokite `Created onboarding-…, version …` ir po jo pateikto netuščio kontrolinio sąrašo. Scenarijus sukuria unikaliai pavadintą agentą, pradeda pokalbį, iškviečia agento Responses galinį punktą ir baigdamas panaikina pokalbį bei pavyzdinį agentą. SDK `allow_preview=True` įgalina **su agentu susietą klientą**; ; tai neįgalina Copilot orkestravimo aplinkos. Už šį iškvietimą skaičiuojamas modelio naudojimas. Jei nutrauksite procesą dar prieš valymą, Foundry panaikinkite tik išspausdintą pavyzdinį agentą.

## 2. Išbandykite valdomą Copilot orkestravimo aplinką (viešoji peržiūros versija)

Naudokite **naują agento vardą**: šios peržiūros metu negalite įjungti ar išjungti orkestravimo aplinkos pakeisdami esamą agento versiją. Pirmiausia patikrinkite [palaikomus regionus ir modelius](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) . Diegimas turi palaikyti samprotavimą ir įrankių iškvietimą; jūsų paties pateikti modelių diegimai nepalaikomi. Šiai peržiūros versijai neteikiama gamybinės aplinkos SLA garantija.

Naudokite **esamą mokymosi projektą** ir modelio diegimą. Įdiekite [azd ir Foundry plėtinius](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), prisijunkite naudodami `azd auth login`ir terminale atidarykite `managed-harness` . Įjunkite peržiūros versiją šiame apvalkale:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Bash aplinkoje naudokite `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Aiškiai nustatykite azd aplinką: ji atskirta nuo saugyklos Python `.env`. Toliau pateiktus vietaženklius pakeiskite esamomis reikšmėmis. Jei `onboarding-checklist` jau naudojamas, prieš diegimą pakeiskite paslaugos `name` reikšmę `azure.yaml` į naują.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Patikrinkite paskelbtą versiją: jos apibrėžtyje turi būti `kind: prompt`, `harness.type: microsoft_copilot_preview`, o orkestravimo aplinkos įrankių rinkinyje turi būti įjungtas tik failų skaitymas ir/rašymas. Šiam pavyzdžiui nereikia apvalkalo, interneto prieigos, antrinių agentų ar įrankio ryšio.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Atsakyme ieškokite failų operacijų, o ne vien teiginio, kad failas buvo įrašytas. SDK išvestyje jos pateikiamos kaip `function_call` elementai, pavyzdžiui, `create` ir `view`, po kurių kiekvieno pateikiamas `function_call_output`. Antrajame ėjime turi būti naudojamas **tas pats pokalbis**. Naujam pokalbiui sukuriama atskira darbo sritis, todėl jis negali pasiekti failo; tai nėra ilgalaikė dokumentų saugykla. SDK kode naudokite **agento** Responses galinį punktą ir kiekvienoje užklausoje aiškiai nurodykite pokalbį. Šiuo atveju projekto lygmens Responses galinis punktas nėra lygiavertis.

Kontrolinio sąrašo perskaitymas ir pateikimas kaip tekstas skiriasi nuo atsisiunčiamo failo pateikimo. Norint pateikti sugeneruotus failus arba naudoti Toolbox, **agento tapatybei** taip pat reikia Foundry User vaidmens projekte; nepakanka suteikti jį tik kūrėjui. Šiai praktinei užduočiai nereikia nė vienos iš šių galimybių.

Baigę vykdykite `azd ai agent delete` šio pavyzdžio kataloge. Patvirtinimo raginime patikrinkite tikslinį pavadinimą; **ne** naikinkite bendrinamo projekto ar išteklių grupės. Scenarijuje `--no-prompt` taip pat būtinas `--force` aiškus sutikimas. Žr. [Copilot orkestravimo aplinkos naudojimas](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) ir sužinokite naujausius įrankių, failų, tapatybės ir peržiūros versijos apribojimus.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
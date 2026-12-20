# Pokrenite isti zadatak uvođenja uz dva okruženja izvođenja upita Foundry

Spremljeni [agent za upite](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) ima naziv i verziju u vašem projektu Foundry. Foundry izvršava njegove upute. To se razlikuje od primjera DevUI-ja iz lekcije 2, gdje Python orkestrira pozive modela, kao i od [hostiranog agenta iz lekcije 4](../../lesson-4-agentdeployment/README.md), gdje Foundry izvršava **vaš kod**.

| Isprobajte ovo | Na što obratiti pozornost |
| --- | --- |
| [Zadano okruženje izvođenja upita](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Agent s verzijom odgovara na pitanje s popisa za provjeru. Nema spremnika, prilagođene orkestracije ni alata okruženja za izvršavanje. |
| [Okruženje Microsoft Copilota (pretpregled)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | I dalje je riječ o agentu za upite. Može zapisati popis za provjeru u svoj upravljani radni prostor i pročitati ga u sljedećem potezu. Nema Docker slike ni lokalnog okruženja za izvršavanje. |

## 1. Stvorite zadani agent za upite

Instalirajte [zahtjeve iz korijenskog direktorija](../../../../requirements.txt), prijavite se pomoću `az login`, a zatim kopirajte [`.env.example`](../../../../.env.example) u `.env` u korijenski direktorij repozitorija. Postavite `FOUNDRY_PROJECT_ENDPOINT` i `FOUNDRY_MODEL` na svoj **projektni** krajnju točku i **naziv implementacije**. Vaš identitet treba imati **Foundry User** pristup tom projektu.

Iz korijenskog direktorija repozitorija:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Potražite `Created onboarding-…, version …` nakon čega slijedi neprazan popis za provjeru. Skripta stvara agenta s jedinstvenim nazivom, započinje razgovor, poziva krajnju točku Responses agenta te pri izlasku briše razgovor i oglednog agenta. SDK-ov `allow_preview=True` omogućuje **klijent ograničen na agenta**; ; ne omogućuje okruženje Copilot harness. Ovaj poziv troši resurse modela. Ako prekinete proces prije čišćenja, izbrišite samo ispisanog oglednog agenta u Foundryju.

## 2. Isprobajte upravljani Copilot harness (javni pretpregled)

Upotrijebite **novi naziv agenta**: tijekom ovog pretpregleda ne možete dodati ni ukloniti harness promjenom postojeće verzije agenta. Najprije provjerite [podržane regije i modele](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) . Implementacija mora podržavati zaključivanje i pozivanje alata; implementacije modela koje sami hostirate nisu podržane. Ovaj pretpregled nema SLA za produkciju.

Upotrijebite **postojeći projekt za učenje** i implementaciju modela. Instalirajte [azd i proširenja Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), prijavite se pomoću `azd auth login`, a zatim otvorite `managed-harness` u terminalu. Omogućite pretpregled za tu ljusku:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

U Bashu upotrijebite `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Izričito postavite okruženje azd: ono je odvojeno od Python okruženja u repozitoriju `.env`. Zamijenite rezervirana mjesta u nastavku postojećim vrijednostima. Ako `onboarding-checklist` je već u upotrebi, promijenite `name` usluge u `azure.yaml` u novi naziv prije implementacije.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Provjerite objavljenu verziju: njezina definicija trebala bi imati `kind: prompt`, `harness.type: microsoft_copilot_preview`, a u skupu alata okruženja omogućeno bi trebalo biti samo čitanje datoteka i/pisanje. Primjeru nisu potrebni shell, web-pristup, podagenti ni veza s alatom.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Potražite operacije s datotekama u tragu odgovora, a ne samo tvrdnju da je datoteka zapisana. U izlazu SDK-a to su `function_call` stavke kao što su `create` i `view`, iza kojih slijedi `function_call_output`. Drugi potez mora upotrijebiti **isti razgovor**. Novi razgovor dobiva zaseban radni prostor i ne može vidjeti datoteku; to nije trajna pohrana dokumenata. U kodu SDK-a upotrijebite **agentovu** krajnju točku Responses i izričit razgovor u svakom zahtjevu. Ovdje se ne može upotrijebiti krajnja točka Responses na razini projekta.

Čitanje popisa za provjeru kao teksta razlikuje se od vraćanja datoteke za preuzimanje. Za vraćanje generiranih datoteka ili upotrebu Toolboxa, **identitet agenta** također treba imati ulogu Foundry User u projektu; dodijeliti je samo razvojnom inženjeru nije dovoljno. Ovaj laboratorij ne treba nijednu od tih mogućnosti.

Kad završite, pokrenite `azd ai agent delete` u direktoriju ovog primjera. Pregledajte naziv cilja u upitu za potvrdu; pritom **nemojte** izbrisati zajednički projekt ili grupu resursa. U skripti `--no-prompt` također je potreban `--force` kao izričit pristanak. Pogledajte [Upotreba Copilot harnessa](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) za aktualna ograničenja alata, datoteka, identiteta i pretpregleda.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
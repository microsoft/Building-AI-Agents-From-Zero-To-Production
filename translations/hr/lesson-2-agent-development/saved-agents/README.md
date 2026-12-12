# Pokrenite isti zadatak uvođenja u rad pomoću dvaju Foundry okruženja za izvođenje promptova

Jedan [spremljeni agent za promptove](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) ima naziv i verziju u vašem projektu Foundry. Foundry izvršava njegove upute. To se razlikuje od primjera DevUI-ja iz Lekcije 2, u kojem Python upravlja pozivima modela, kao i od [hostirani agent iz Lekcije 4](../../lesson-4-agentdeployment/README.md), u kojem Foundry izvršava **vaš kod**.

| Isprobajte ovo | Na što obratiti pozornost |
| --- | --- |
| [Zadano okruženje za izvođenje promptova](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Agent s verzijom odgovara na pitanje s kontrolnog popisa. Nema spremnika, prilagođene orkestracije ni alata harness okruženja. |
| [Harness okruženje Microsoft Copilota (pretpregled)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | I dalje je riječ o agentu za promptove. Može zapisati kontrolni popis u svoj upravljani radni prostor i pročitati ga u sljedećem krugu. Nije potrebna Dockerova slika ni lokalni harness za pokretanje. |

## 1. Stvorite zadanog agenta za promptove

Instalirajte [ovisnosti iz korijenskog direktorija](../../../../requirements.txt), prijavite se pomoću `az login`, a zatim kopirajte [`.env.example`](../../../../.env.example) u `.env` u korijenskom direktoriju repozitorija. Postavite `FOUNDRY_PROJECT_ENDPOINT` i `FOUNDRY_MODEL` na svoj **projekt** krajnja točka i **naziv implementacije**. Vašem identitetu potreban je pristup **Foundry User** tom projektu.

Iz korijenskog direktorija repozitorija:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Potražite `Created onboarding-…, version …` iza kojeg slijedi neprazan kontrolni popis. Skripta stvara agenta s jedinstvenim nazivom, pokreće razgovor, poziva krajnju točku Responses agenta te pri izlasku briše razgovor i oglednog agenta. SDK-ov `allow_preview=True` omogućuje **klijenta ograničenog na agenta**; ali ne omogućuje harness okruženje Copilota. Taj poziv troši resurse modela. Ako prekinete postupak prije čišćenja, u Foundryju izbrišite samo ispisanog oglednog agenta.

## 2. Isprobajte upravljano harness okruženje Copilota (javni pretpregled)

Upotrijebite **novi naziv agenta**: tijekom ovog pretpregleda ne možete dodati ni ukloniti harness promjenom postojeće verzije agenta. Najprije provjerite [podržane regije i modele](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) . Implementacija mora podržavati zaključivanje i pozivanje alata; implementacije s vlastitim modelom nisu podržane. Ovaj pretpregled nema SLA za produkcijsku upotrebu.

Upotrijebite **postojeći projekt za učenje** i implementaciju modela. Instalirajte [azd i proširenja za Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), prijavite se pomoću `azd auth login`, a zatim otvorite `managed-harness` u terminalu. Omogućite pretpregled za tu ljusku:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

U Bashu upotrijebite `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Izričito postavite okruženje azd: ono je odvojeno od Python `.env`u repozitoriju. Zamijenite rezervirana mjesta u nastavku svojim postojećim vrijednostima. Ako se `onboarding-checklist` već upotrebljava, promijenite `name` usluge u `azure.yaml` u novi naziv prije implementacije.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Provjerite objavljenu verziju: njezina definicija treba sadržavati `kind: prompt`, `harness.type: microsoft_copilot_preview`, a za alate harness okruženja omogućiti samo čitanje datoteka/i pisanje.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Potražite operacije s datotekama u tragu odgovora, a ne samo tvrdnju da je datoteka zapisana. U izlazu SDK-a one su `function_call` stavke kao što su `create` i `view`, a nakon svake slijedi `function_call_output`. Drugi krug mora upotrijebiti **isti razgovor**. Novi razgovor dobiva zaseban radni prostor i ne može pristupiti datoteci; to nije trajna pohrana dokumenata. U kodu SDK-a upotrijebite **krajnju točku Responses** agenta i izričito navedite razgovor u svakom zahtjevu. Ovdje se ne može upotrijebiti krajnja točka Responses na razini projekta.

Čitanje kontrolnog popisa kao teksta razlikuje se od vraćanja datoteke za preuzimanje. Za vraćanje generiranih datoteka ili upotrebu alata Toolbox, **identitet agenta** također mora imati ulogu Foundry User u projektu; dodijeliti je samo razvojnom inženjeru nije dovoljno. Ovaj laboratorij ne treba nijednu od tih mogućnosti.

Kad završite, pokrenite `azd ai agent delete` u direktoriju ovog primjera. Provjerite naziv cilja u upitu za potvrdu; pazite da **ne** izbrišete zajednički projekt ili grupu resursa. Skripta `--no-prompt` također zahtijeva `--force` kao izričitu potvrdu. Pogledajte [Upotreba harness okruženja Copilota](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) za trenutačna ograničenja alata, datoteka, identiteta i pretpregleda.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
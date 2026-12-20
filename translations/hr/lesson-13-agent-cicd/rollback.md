# Vraćanje hostiranog agenta na prethodnu verziju

Verzija hostiranog agenta nepromjenjiva je i brojevi verzija nikad se ne koriste ponovno. Stoga je vraćanje prethodne verzije **promjena usmjeravanja**: kojom se krajnja točka agenta usmjerava na posljednju ispravnu verziju. Ništa se ponovno ne izgrađuje ni ne implementira, a neispravna verzija ostaje dostupna za dijagnostiku.

> **Status:** provjereno 10. prosinca 2026. s azd 1.40.2 i `azure.ai.agents` proširenjem 1.3.1. Dijelovi uputa Learn za CI/CD označeni su kao **(pretpregled)**, pa se naredbe i izlaz mogu mijenjati. Ovaj je vodič dio [Lekcija 13](README.md).

## Prije početka

Potrebne su vam tri stvari:

- Naziv **agenta** (polje `name` usluge u `azure.yaml`) i **naziv usluge** (ključ pod `services:`). U lekciji su `dev-onboarding` za oboje. `azd ai agent` Naredbe `no azure.ai.agent service named '<agent-name>' found in azure.yaml` pogreškom kad im zadate naziv agenta koji se razlikuje od naziva usluge. U URL-ovima zahtjeva u nastavku koristi se naziv agenta.
- Broj **posljednje ispravne verzije**. Sažetak posla neuspjelog pokretanja navodi ga kao `Previous version`. Možete ga pročitati i na portalu Foundry.
- azd okruženje za fazu koju popravljate, izrađeno pomoću `azd env new` ili odabrano pomoću `azd env select <environment>`, te vjerodajnice za projekt nakon prijave.

## 1. Usmjerite krajnju točku na ispravnu verziju

Krajnja točka poslužuje najnoviju verziju, osim ako selektor verzije ne odredi drukčije. Dodajte selektor usluzi u `azure.yaml`. Upotrijebite doslovni broj verzije, jedno pravilo i 100 posto prometa. azd ne razrješava `${VAR}` reference unutar ovog bloka.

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

Primijenite promjenu. Time se ne stvara nova verzija:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

Korak cjevovoda **Vraćanje prethodne verzije** automatski radi isto ako korak nakon promocije ne uspije i prikazuje upozorenje. Taj korak vraća samo prethodnu verziju. Nikad ne briše kandidata.

## 2. Provjerite što poslužuje krajnja točka

Ponovno očitajte selektor. Izlaz mora prikazivati jedno pravilo za ispravnu verziju, s 100 posto prometa:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Zatim provjerite stvarnim zahtjevom. Pošaljite jedan **bez** sesije jer sesija prikvačena na verziju ostaje na toj verziji dok je njezin računalni resurs pokrenut. Odgovor navodi verziju koja je odgovorila u `agent_reference.version`:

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

Na kraju ponovno pokrenite ispitne slučajeve na isti način kao što to radi cjevovod ([2. korak lekcije](README.md#step-2-replay-the-smoke-cases)). Ne šalju verziju, pa provjeravaju rutu koju koriste vaši klijenti.

## 3. Shvatite tko još koristi neispravnu verziju

- **Novi zahtjevi** prate krajnju točku pa dolaze do ispravne verzije čim ažuriranje uspije.
- **Sesije prikvačene na verziju** nastavljaju se izvoditi na njoj. Nakon isteka vremena neaktivnosti (zadano 15 minuta) takva se sesija nastavlja na verziji krajnje točke.

## 4. Trajno riješite problem

Ponovno prikvačivanje privremeno je rješenje. Kad otkrijete uzrok, isporučite popravak putem cjevovoda:

1. Vratite promjenu ili je ispravite na `main`. Cjevovod zatim implementira **novu** verziju, prikvači produkciju na trenutačnu verziju, provodi ispitivanje kandidata i promovira ga nakon odobrenja.
2. Nemojte ponovno pokretati tijek rada pokretanja za stariji commit. Njegov prvi korak namjerno se zaustavlja kada `main` postoji noviji commit, pa zastarjelo pokretanje nikad ne može prebrisati novije izdanje.
3. Zapišite broj verzije i razlog u zapis izdanja (zahtjevu za povlačenje ili problemu). Ručno ponovno prikvačivanje ne pohranjuje se u git jer cjevovod uređuje `azure.yaml` samo kopiju na izvršitelju.

## Neispravnu verziju izbrišite samo radi čišćenja

Brisanje verzije nije vraćanje na prethodnu jer ne mijenja ono što krajnja točka poslužuje. Kad je krajnja točka sigurno prikvačena i verzija više nije potrebna, izbrišite samo tu verziju:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Bez `--version`, naredba briše cijelog agenta i sve njegove verzije. `--force` prekida aktivne sesije, a za nju je potreban pristanak kad je pokrenete s `--no-prompt`.

## Kad se ruta ne promijeni

| Simptom | Vjerojatan uzrok | Što učiniti |
| --- | --- | --- |
| `endpoint update` traži da potvrdite promjenu | azd traži pristanak za nekompatibilnu promjenu. `--force` preskače potvrdu. | Pročitajte poruku, a zatim proslijedite `--force` ako je to promjena koju namjeravate napraviti. |
| `endpoint show` i dalje prikazuje neispravnu verziju | Pravilo nije spremljeno u `azure.yaml` koji je azd pročitao. | Provjerite jeste li u mapi agenta i odgovara li naziv usluge, a zatim ponovno ažurirajte. |
| Zahtjevi i dalje dolaze s neispravne verzije | Pozivatelj koristi sesiju prikvačenu na tu verziju. | Pokrenite novu sesiju ili pričekajte da istekne vrijeme neaktivnosti. |
| `azd ai agent show` ne uspijeva | Čita vrijednosti koje `azd deploy` upisuje u azd okruženje, a u tom okruženju još nema nijedne vrijednosti. | Upotrijebite `azd ai agent endpoint show`. Radi u novom okruženju. |
| Cjevovod nije vratio verziju | Do pogreške je došlo prije promocije pa produkcija nikad nije prebačena. | Ne morate ništa učiniti. Za svaki slučaj provjerite krajnju točku. |

## Pogledajte i

- [Lekcija 13: Isporučivanje agenata uz CI/CD](README.md)
- [Upravljanje hostiranim agentima](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Promoviranje hostiranih agenata u produkciju pomoću Azure Developer CLI-ja](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
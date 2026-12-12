# Vraćanje hostanog agenta na prethodnu verziju

Verzija hostanog agenta nepromjenjiva je, a brojevi verzija nikad se ponovno ne upotrebljavaju. Vraćanje na prethodnu verziju stoga je **promjena usmjeravanja**: usmjeravanje krajnje točke agenta na posljednju ispravnu verziju. Ništa se ponovno ne izgrađuje niti ponovno implementira, a neispravna verzija ostaje dostupna za dijagnostiku.

> **Status:** provjereno 10. prosinca 2026. uz azd 1.40.2 i `azure.ai.agents` proširenje 1.3.1. Dijelovi uputa Learn za CI/CD za hostane agente označeni su kao **(pretpregled)**, stoga se naredbe i izlaz mogu promijeniti. Ovaj priručnik dio je [Lekcije 13](README.md).

## Prije početka

Potrebne su vam tri stvari:

- Naziv **agenta** (polje `name` usluge u `azure.yaml`) i **naziv** (ključ pod `services:`). U lekciji su to `dev-onboarding` za oboje. Naredbe `azd ai agent` zahtijevaju naziv usluge. azd javlja pogrešku `no azure.ai.agent service named '<agent-name>' found in azure.yaml` ako mu zadate naziv agenta koji se razlikuje od naziva usluge. URL-ovi zahtjeva u nastavku koriste naziv agenta.
- Broj **posljednje ispravne verzije**. Sažetak neuspjelog izvršavanja navodi ga kao `Previous version`. Možete ga pronaći i na portalu Foundry.
- Okruženje azd za fazu koju popravljate, stvoreno pomoću `azd env new` ili odabrano pomoću `azd env select <environment>`, te vjerodajnice za projekt uz koje ste prijavljeni.

## 1. Usmjerite krajnju točku na ispravnu verziju

Krajnja točka poslužuje najnoviju verziju, osim ako nije naveden selektor verzije. Dodajte selektor usluzi u `azure.yaml`. Upotrijebite doslovni broj verzije, jedno pravilo i 100 posto prometa. azd ne razrješava `${VAR}` reference unutar ovog bloka.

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

Primijenite ga. Time se ne stvara nova verzija:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

Korak **Vraćanje prethodne verzije** u cjevovodu automatski radi isto ako korak nakon promicanja ne uspije te prikazuje upozorenje. Taj korak samo vraća prethodnu verziju. Nikad ne briše kandidata.

## 2. Provjerite što poslužuje krajnja točka

Ponovno očitajte selektor. Izlaz mora prikazivati jedno pravilo za ispravnu verziju sa 100 posto prometa:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Zatim to potvrdite stvarnim zahtjevom. Pošaljite jedan **bez** sesije jer sesija vezana uz verziju ostaje na toj verziji dok se njezin računalni resurs izvodi. Odgovor navodi verziju koja je odgovorila u `agent_reference.version`:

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

Na kraju ponovno izvedite testne slučajeve dima na isti način kao i cjevovod ([2. korak lekcije](README.md#step-2-replay-the-smoke-cases)). Ne šalju verziju pa testiraju rutu koju koriste vaši klijenti.

## 3. Saznajte tko je još na neispravnoj verziji

- **Novi zahtjevi** prate krajnju točku pa nakon uspješnog ažuriranja dolaze do ispravne verzije.
- **Sesije vezane uz verziju** nastavljaju se izvoditi na njoj. Nakon isteka neaktivnosti (zadano 15 minuta) takva se sesija nastavlja na verziji krajnje točke.

## 4. Trajno riješite problem

Ponovno usmjeravanje na određenu verziju samo je privremeno rješenje. Kad utvrdite uzrok, isporučite ispravak putem cjevovoda:

1. Poništite ili ispravite promjenu na `main`. Cjevovod zatim implementira **novu** verziju, usmjerava produkciju na trenutačno aktivnu verziju, testira kandidata dimnim testovima i promiče ga nakon odobrenja.
2. Nemojte ponovno pokretati tijek rada za stariji commit. Njegov prvi korak namjerno se zaustavlja kad `main` ima noviji commit pa zastarjelo pokretanje nikad ne može prebrisati novije izdanje.
3. Zapišite broj verzije i razlog u zapis o izdanju (zahtjev za povlačenje ili problem). Ručno ponovno usmjeravanje na određenu verziju ne pohranjuje se u git jer cjevovod uređuje `azure.yaml` samo u kopiji na izvršitelju.

## Neispravnu verziju brišite samo radi čišćenja

Brisanje verzije nije vraćanje na prethodnu verziju jer ne mijenja ono što krajnja točka poslužuje. Kad je krajnja točka sigurno usmjerena na željenu verziju, a verzija vam više nije potrebna, izbrišite samo tu verziju:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Bez `--version`, naredba briše cijelog agenta i sve njegove verzije. `--force` prekida aktivne sesije i potreban je kao potvrda pristanka pri pokretanju s `--no-prompt`.

## Kad se ruta ne promijeni

| Simptom | Vjerojatan uzrok | Što učiniti |
| --- | --- | --- |
| `endpoint update` traži da potvrdite promjenu | azd traži pristanak za nekompatibilnu promjenu. `--force` preskače potvrdu. | Pročitajte poruku, a zatim dodajte `--force` ako je riječ o promjeni koju namjeravate napraviti. |
| `endpoint show` i dalje prikazuje neispravnu verziju | Pravilo nije spremljeno u `azure.yaml` koje je azd pročitao. | Provjerite nalazite li se u mapi agenta i podudara li se naziv usluge, a zatim ponovno ažurirajte. |
| Zahtjevi i dalje dolaze s neispravne verzije | Pozivatelj upotrebljava sesiju vezanu uz tu verziju. | Započnite novu sesiju ili pričekajte da istekne vrijeme neaktivnosti. |
| `azd ai agent show` ne uspijeva | Čita vrijednosti koje `azd deploy` zapisuje u okruženje azd, a to okruženje još nema nijednu vrijednost. | Upotrijebite `azd ai agent endpoint show`. Radi u novom okruženju. |
| Cjevovod nije vratio verziju | Do pogreške je došlo prije promicanja pa produkcija nikad nije premještena. | Ne morate ništa učiniti. Za svaki slučaj provjerite krajnju točku. |

## Pogledajte i

- [Lekcija 13: Isporučivanje agenata uz CI/CD](README.md)
- [Upravljanje hostanim agentima](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Promicanje hostanih agenata u produkciju pomoću Azure Developer CLI-ja](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
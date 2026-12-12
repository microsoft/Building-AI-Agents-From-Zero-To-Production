# Lekcija 5: Gostovani agenti v produkciji — shranjevanje, pomnilnik in upravljanje

V [lekciji 4](../lesson-4-agentdeployment/README.md) ste uvedli agenta za uvajanje razvijalcev
kot **gostovanega agenta Microsoft Foundry** in pred njega postavili zaledno aplikacijo ChatKit. Ta
lekcija je odgovorila na vprašanje *"kako uvedem agenta v produkcijo?"*. Ta lekcija odgovarja na naslednja vprašanja
v podjetju: **Kje so shranjeni podatki mojega agenta? Kdo jih nadzoruje? Kako izpolnim zahteve glede skladnosti,
omrežij in upravljanja??**

Najpomembnejša zamisel v tej lekciji je razlika med **gostovanim agentom** in
**gostiteljem zmogljivosti** — dvema pojmoma, ki ju zlahka zamenjamo, vendar rešujeta povsem različni
težavi.

## Učni cilji

Ob koncu te lekcije boste znali:

- Pojasniti, kaj vam omogoča **gostovani agent** — (izvajanje, ki ga upravlja Microsoft) — in česa **ne**.
- Izbrati, kdo upravlja orkestracijo: agent s pozivom, ogrodje Microsoft Copilot **(— predogledna različica —)** v
  Foundry ali vaša koda gostovanega agenta.
- Pojasniti, kaj je **gostitelj zmogljivosti** in kdaj ga natančno potrebujete.
- Izbrati med **osnovno nastavitvijo agenta** (shranjevanjem, ki ga upravlja Microsoft) in **standardno nastavitvijo agenta**
  (lastnimi viri Azure).
- Razumeti, kako se shranjujejo **zgodovina pogovorov, prenosi datotek in vektorske shrambe** ter kako jih
  preusmeriti v lastne storitve Azure Cosmos DB, Azure Storage in Azure AI Search.
- Uporabiti nadzorne mehanizme upravljanja: suverenost podatkov, zasebno omrežje in **odobritev orodij Hosted MCP**.

---

## Pogoji

1. Opravljena [lekcija 4](../lesson-4-agentdeployment/README.md) — uvedli ste gostovanega agenta.
2. Projekt **Microsoft Foundry** in račun Azure z dovoljenjem za ustvarjanje virov
   (Cosmos DB, Storage in Azure AI Search) ter dodeljevanje vlog v naročnini/in skupini virov.
3. **Azure CLI** prijavljen: `az login` (in `az account set --subscription <id>` če imate
   več kot eno naročnino).
4. Če upoštevate izbirni postopek zagotavljanja virov, **Azure CLI z Bicep** in kvoto za
   izbrani model, SKU in regijo. Za to lekcijo ni treba namestiti paketov Python.

> Ta lekcija je večinoma konceptualna in osredotočena na nadzorno ravnino. Lahko jo preberete v celoti, ne da bi
> zagotovili kakršne koli vire, nato pa, ko boste pripravljeni na konfiguracijo
> standardne nastavitve, uporabite praktične vaje.

---

## 1. Gostovani agenti: kaj namesto vas upravlja Foundry

A **gostovani agent** je agent, katerega *izvajalno okolje* v celoti upravlja Microsoft
Agent Service v Foundryju. Ko uvedete gostovanega agenta, (kot ste storili v lekciji 4), Foundry zagotovi:

- **Računske vire** — izvajalno okolje, ki izvaja kodo in orodja vašega agenta.
- **Velikost računskih virov** — Foundry upravlja dodeljevanje peskovnika; zahteva iz lekcije 4 za `azure.yaml` zahteva
  procesor in pomnilnik za vsak peskovnik.
- **Identiteto** — upravljano identiteto za agenta, s katero se ta v Azure overi brez skrivnosti.
- **Opazljivost** — sledenje in telemetrijo (glejte razdelek o opazljivosti v lekciji 3).
- **Upravljanje sej** — platforma upravlja gostovane seje. Klicatelji morajo še vedno določiti
  pogovor, povezati odgovore ali poslati zgodovino, potrebno za naslednji obrat.

> **Ključna točka:** Za zagon **ne** potrebujete konfigurirati gostitelja zmogljivosti zgolj zato, da bi *zagnali* gostovanega
> agenta. Gostovani agent deluje takoj, brez dodatne konfiguracije, v infrastrukturi, ki jo upravlja Microsoft.

> **Možnost gostovanja (predogledna različica).** Foundry privzeto upravlja tudi računske vire. Če mora vaša
> organizacija izvajati delovne obremenitve agentov znotraj lastnega okolja Kubernetes, lahko Foundry gosti
> isti agent v vsebniku v **gruči AKS, ki je v vaši lasti**. S tem upravljanje gruče preide na vas
> in nekatere funkcije se razlikujejo. Glejte [lekcijo 8](../lesson-8-hosted-agents-on-aks/README.md).

### Upravljanje uvedenega gostovanega agenta

V **inicializiranem imeniku za uvedbo** iz lekcije 4 preglejte različico in njen klicni
končni naslov. `show` poda podatek, ali je različica aktivna; `endpoint show` poda podatek, kako lahko odjemalci
dostopajo do nje. Noben ukaz ne pošlje zahteve modelu.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Za spodaj `agent_session_id` vrnjeni rezultat uporabite `create` z `SESSION_ID` spodnjim (Bash). Ta seja je
peskovnik, izoliran z navideznim računalnikom, **ne** prepis. Običajno se ustvari ob prvem klicu;
ustvarite jo izrecno, kadar morate pred prvo zahtevo pripraviti datoteko.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` sprosti delujoče računske vire in ohrani datoteke običajne seje; `delete` trajno
odstrani sejo in njene datoteke. Noben ukaz ne nadomesti brisanja pogovora Responses.
Foundry prilagaja velikost **za vsako sejo**, in ne za vsako repliko: računska sredstva in pomnilnik iz lekcije 4 se obračunavajo
za vsak aktiven peskovnik, tudi v času nedejavnosti do začasne zaustavitve. Pred izbiro preverite [regionalno razpoložljivost
in cene gostovanih agentov](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
za uvedbo. Za to vajo niso potrebna predogledna stikala.
Za samodejni priklic agenta po časovniku ali dogodku glejte [lekcijo 10: rutine](../lesson-10-routines/README.md) (predogledna različica).
Za preverjanje zahtevkov za združitev, preizkuse delovanja, postopno uvajanje in promocijo glejte
[lekcijo 13: CI/in CD za agente](../lesson-13-agent-cicd/README.md).

---

## 2. Gostovani agent, agent s pozivom ali ogrodje Copilot?

V [lekciji 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)ste izbrali vrsto agenta
pred izbiro podrobnosti uvajanja. Gostovani **agent** se nanaša na to, *kje se vaš agent izvaja*, vendar
izbira vrste in izvajalnega okolja določa tudi, **kdo upravlja orkestracijo**. Gostovanje v Foundryju
ne pomeni, da Foundry določa potek nadzora vaše kode.

| Izbira v Foundryju | Kdo upravlja orkestracijo? | Kaj vzdržujete | Izberite, kadar |
|---|---|---|---|
| **Agent s pozivom** | Foundry usklajuje konfigurirani model in podprta orodja | Definicijo z različicami: model, navodila in orodja | Konfiguracija zadošča za opravilo |
| **Agent s pozivom z ogrodjem Microsoft Copilot (predogledna različica)** | Microsoft upravlja upravljano zanko, orodja, veščine, delovni prostor peskovnika in vgrajeno delegiranje podagentom | Definicijo agenta s pozivom ter pregledana orodja in veščine | Potrebujete večstopenjsko delo z orodji, veščinami, datotekami ali ukazi, ne da bi upravljali izvajalno okolje |
| **Gostovani agent** | Vi upravljate ogrodje in potek nadzora aplikacije; Foundry upravlja gostovanje | Kodo, vsebnik, odvisnosti, vmesno programsko opremo in vedenje pri obnovitvi | Potrebujete stanje po meri, razvejanje, odobritve ljudi, predaje ali orkestracijo več agentov |

Ogrodje je **izbira izvajalnega okolja za agenta s pozivom**, in ne druga vrsta agenta. Agenti s pozivom
z ogrodjem ali brez njega se prikličejo prek API-ja Responses. Gostovanega agenta izberite, če
morate spremeniti ogrodje, odvisnosti ali procesni model, namesto da konfigurirate
upravljano zanko. Odpornost na dolgotrajno izvajanje za gostovane agente je postala splošno dostopna
**28. oktobra 2026**; vaša aplikacija še vedno potrebuje kontrolne točke in zaščito pred podvajanjem dejanj.
To ni omogočeno zgolj zato, ker ohranite pogovor.

> **Ključna točka:** Ogrodje Microsoft Copilot v Foundryju je **(predogledna različica)**. Izberite ga samo ob
> ustvarjanju agenta; preklop obstoječega agenta ni podprt. Uporaba lastnega modela ni
> podprta, Microsoft pa tega izvajalnega okolja v predogledni različici ne priporoča za produkcijske obremenitve.

Odločitev o podatkih obravnavajte ločeno. **Gostitelji zmogljivosti** še vedno določajo, kje so shranjeni podprti podatki storitve Agent Service,
ne glede na izbrano vrsto agenta; ne izbirajo pa mehanizma orkestracije.
Delovni prostor pogovora ogrodja ne nadomešča trajnega shranjevanja rezultatov, gostitelj
zmogljivosti pa ni stikalo za preusmerjanje podatkov vseh datotek v peskovniku ali zunanjih orodij.
Preglejte shranjevanje in meje odobritev za vsako povezano storitev.

Copilot Studio poleg standardnega ogrodja ponuja tudi ogrodje Microsoft Copilot.
Njegovo ustvarjanje z naravnim jezikom **(v predogledni različici)**, veščine, kljuke, izvirni Code Interpreter in pomnilnik
**(v predogledni različici)** imajo lastno podporo in obračunavanje Copilot Credits glede na uporabo.
Nadgradnja v Studiu **(v predogledni različici)** ustvari novega agenta z ogrodjem iz standardnega agenta, namesto da bi
obstoječega agenta neposredno preklopila.
Omejitev ali predpostavk glede obračunavanja za predogledno različico Foundryja ne prenašajte na drugo platformo.

---

## 3. Gostovani agenti in gostitelji zmogljivosti

**Gostovani agenti in gostitelji zmogljivosti rešujejo različne težave.**

**Gostovani agenti** zagotavljajo izvajalno okolje, ki ga upravlja Microsoft, vključno z računskimi viri, prilagajanjem obsega,
identiteto, opazljivostjo in upravljanjem sej. Za zagon gostovanega agenta **ne** potrebujete gostitelja zmogljivosti.
Gostovani agenti.

**Gostitelji zmogljivosti** so potrebni samo, kadar želite, da Agent Service uporablja **vire, ki so v lasti stranke,
namesto** shrambe, ki jo upravlja Microsoft. Če vam ustrezajo privzete nastavitve za shranjevanje,
vektorsko iskanje in shranjevanje pogovorov, **konfiguracija gostitelja zmogljivosti
ni potrebna.**

Če vaša organizacija zahteva **suverenost podatkov, nadzor skladnosti ali shranjevanje v lastnih virih
Azure Cosmos DB, računu Azure Storage in Azure AI Search**, pa
konfigurirajte gostitelje zmogljivosti za povezavo storitve Agent Service s temi viri.
Omrežje izberite ločeno: zasebno omrežje je podprto z osnovno ali standardno nastavitvijo,
ob upoštevanju [omrežnih zahtev](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Z eno povedjo:

> Gostovani **agent** se nanaša na to, *kje se vaš agent izvaja*. Gostitelj **zmogljivosti** se nanaša na to, *kje so shranjeni podatki
> vašega agenta*.

| Vidik | Gostovani agent | Gostitelj zmogljivosti |
|---------|--------------|-----------------|
| Računski viri / prilagajanje obsega / identiteta | ✅ Zagotovljeno | — |
| Opazljivost / sledenje | ✅ Zagotovljeno | — |
| Upravljanje sej pogovorov in niti | ✅ Zagotovljeno | Preusmeri *mesto shranjevanja* |
| Kje je shranjena zgodovina pogovorov | Privzeto jo upravlja Microsoft | Vaš Azure Cosmos DB |
| Kje so shranjene prenesene datoteke | Privzeto jih upravlja Microsoft | Vaš račun Azure Storage |
| Kje so shranjene vektorske vdelave | Privzeto jih upravlja Microsoft | Vaš Azure AI Search |
| Potrebno za zagon agenta? | Samo če izberete vrsto gostovanega agenta | ❌ Ne — izbirno |
| Potrebno za suverenost podatkov / Lastna shramba? | ❌ Samo po sebi ne zadostuje | ✅ Da |

---

## 4. Osnovna ali standardna nastavitev agenta

Foundry konfiguraciji podatkov opisuje kot **osnovno** in **standardno** nastavitev agenta.

```mermaid
flowchart TD
    Q{"Do you need supported agent data<br/>stored in your own Azure resources?"}
    Q -->|No| BASIC
    Q -->|Yes| STD

    subgraph BASIC["Basic agent setup (default)"]
        A1["Hosted Agent"]
        A1 --> M1["Microsoft-managed<br/>conversation storage"]
        A1 --> M2["Microsoft-managed<br/>file storage"]
        A1 --> M3["Microsoft-managed<br/>vector search"]
    end

    subgraph STD["Standard agent setup (Capability Hosts)"]
        B1["Hosted Agent"]
        B1 --> C1["Your Azure Cosmos DB<br/>(threadStorageConnections)"]
        B1 --> C2["Your Azure Storage Account<br/>(storageConnections)"]
        B1 --> C3["Your Azure AI Search<br/>(vectorStoreConnections)"]
    end
```

### Kdaj ostati pri osnovni nastavitvi (brez gostitelja zmogljivosti)

- Razvoj, izdelava prototipov in preizkušanje.
- Notranja orodja, pri katerih shramba, ki jo upravlja Microsoft, ustreza pravilom vaše organizacije za ravnanje s podatki.
- Želite najhitreje vzpostaviti delujočega agenta z najmanj infrastrukture.

### Kdaj potrebujete standardno nastavitev (gostitelji zmogljivosti)

- **Suverenost podatkov** — podprti podatki storitve Agent Service morajo ostati v vaši naročnini Azure in njeni/regiji.
- **Varnostni nadzor** — uporabljati morate lastne račune za shranjevanje, zbirke podatkov in iskalne storitve.
- **Skladnost** — veljajo za vas regulativne ali organizacijske zahteve glede mesta shranjevanja podatkov.

Samo zasebno omrežje ne zahteva standardne nastavitve. Osnovna in standardna nastavitev podpirata
lastna navidezna omrežja; standardna nastavitev poleg tega shranjuje podprte podatke agenta v vaših virih.

> **Microsoftovo priporočilo:** uporabite *ločene* račune Foundry/in projekte za standardno in
> osnovno nastavitev. Obstoječe definicije agentov, datoteke, pogovori in vektorske shrambe **se ne
> preselijo** ob preklopu shrambe. Ne eksperimentirajte v delujočem projektu iz lekcije 4.

---

## 5. Delovanje gostiteljev zmogljivosti

Gostitelj **zmogljivosti** je podvir, ki ga konfigurirate na **dveh ravneh:**: računu **Foundry**
in projektu **Foundry**. Storitev Agent Service z njim določi, kje shranjuje in obdeluje podatke agenta:
zgodovino pogovorov, prenose datotek in vektorske shrambe.

Najpomembnejši sta dve pravili:

1. **Najprej račun, nato projekt.** Gostitelja zmogljivosti za projekt lahko ustvarite samo, če že obstaja gostitelj zmogljivosti na
   ravni računa.
2. **Konfiguracija se ne deduje.** Gostitelj zmogljivosti za **projekt** je tisti, ki ga Agent Service
   dejansko prebere, da določi, katere vire za shranjevanje/pogovorov in/vektorjev bo uporabil. Povezave na ravni računa
   se *ne* uporabijo samodejno v projektu — gostitelj zmogljivosti projekta se mora nanje
   izrecno sklicevati.

### Povezave, ki jih potrebuje standardna nastavitev

Gostitelji zmogljivosti se sklicujejo na **povezave** (ustvarjene v vašem projektu/računa Foundry) ki kažejo na
vaše vire Azure:

| Lastnost gostitelja zmogljivosti | Shranjuje | Vaš vir Azure |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Definicije agentov in zgodovino pogovorov | Azure Cosmos DB |
| `storageConnections` | Prenose datotek / shramba blobov | Račun Azure Storage |
| `vectorStoreConnections` | Vektorske vdelave za iskanje/iskanje | Azure AI Search |
| `aiServicesConnections` *(izbirno)* | Lastne uvedbe modelov | Azure OpenAI |

Za vsako povezavo morata biti izpolnjena `authType`, `category`, `target` (končna točka storitve **URL**, in ne
ID vira), ter `metadata.ResourceId` (celoten ID vira Azure) izpolnjen, sicer storitev Agent Service
vira med izvajanjem ne more razrešiti.

### Konfiguracija gostiteljev zmogljivosti (nadzorna ravnina)

Za novo preskusno okolje uporabite Microsoftovo [standardno predlogo Bicep za nastavitev](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
Ta zagotovi ali poveže storitve za shranjevanje, konfigurira povezave in dodelitve vlog
ter ustvari gostitelje zmogljivosti v zahtevanem vrstnem redu. Pred uvedbo preberite parametre predloge **in**
izberite podprto `gpt-5.1` različico modela in zmogljivost za svojo regijo, namesto da
sprejmete privzeti model, ter preglejte izbirne vire telemetrije. To lahko povzroči stroške,
tudi če nihče ne prikliče agenta. Uporabite [nastavitev zasebnega omrežja](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
namesto predloge za javno omrežje, kadar je to potrebno.

Naslednje **Azure Resource Manager** zahteve ponazarjajo samo dva gostitelja zmogljivosti
virov; ne **ustvarijo** zalednih storitev, dovoljenj ali povezav. Najprej
ustvarite **računa** gostitelja zmogljivosti in počakajte na uspešno zagotavljanje:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Nato ustvarite **projekta** gostitelja zmogljivosti, ki se sklicuje na vaše povezave:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/projects/{project}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": {
    "capabilityHostKind": "Agents",
    "threadStorageConnections": ["my-cosmosdb-connection"],
    "vectorStoreConnections":  ["my-ai-search-connection"],
    "storageConnections":      ["my-storage-connection"]
  }
}
```

> **Ne pozabite na omejitve:**
> - **En gostitelj zmogljivosti na obseg.** Drugi gostitelj na istem obsegu vrne napako `409 Conflict`.
> - **Posodobitve niso mogoče.** Če želite spremeniti konfiguracijo, morate **izbrisati in znova ustvariti** gostitelja zmogljivosti.
> - **Brisanje je nepovratno.** Če izbrišete gostitelja zmogljivosti, agenti izgubijo dostop do datotek,
>   pogovorov in vektorskih shramb, na katere je kazal.

### Preverite delovanje

Po konfiguraciji izvedite testni pogovor in preverite, ali:

- se pogovori prikažejo v **vaši zbirki Azure Cosmos DB**.
- se naložene datoteke prikažejo v **vašem računu Azure Storage**.
- se vektorski podatki prikažejo v **vašem indeksu Azure AI Search**.

---

## 6. Upravljanje pomnilnika in konteksta

»Upravljanje sej« (funkcija gostovanega agenta) in »kje so shranjene niti« (gostitelja zmogljivosti
skupaj zagotavljata) vašemu agentu **pomnilnik**:

- Foundryjeva **konverzacija** vsebuje urejene elemente klepeta. Namesto tega lahko API Responses
  verige klice prek `previous_response_id`, kot v preskusih delovanja iz lekcije 4. To ni
  enako kot shranjevanje poljubnega stanja procesa ali pomnjenje vseh preteklih klepetov.
- Pri **osnovni nastavitvi**, stanje niti/konverzacije je shranjeno v shrambi, ki jo upravlja Microsoft.
- Pri **standardni nastavitvi**, se isto stanje ohranja v **vaši zbirki Azure Cosmos DB** prek
  `threadStorageConnections` — kar zagotavlja trajno, poizvedljivo in suvereno zgodovino pogovorov.

Nit klepeta **ChatKit iz lekcije 4** je ločen zapis v zaledni zbirki podatkov SQLite. Njeni
nedavni elementi se pri naslednji zahtevi znova predvajajo. Gostitelj zmogljivosti **ne** premakne te
zbirke podatkov, sledi, prometa MCP ali podatkov zunanjih orodij v Cosmos DB. Pri načrtovanju pravilnikov hranjenja, dostopa in brisanja te kopije
obravnavajte ločeno.

**Dolgoročni pomnilnik (v predogledu).** Pogovor si zapomni en klepet. Če želite pomniti uporabnikova dejstva
v različnih pogovorih, uporabite pomnilniško shrambo Foundry, predstavljeno v
[lekciji 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Kontrolni seznam za upravljanje in varnost

Ta kontrolni seznam uporabite pri prehodu gostovanega agenta iz prototipa v produkcijo:

- [ ] **Zabeležite vrsto agenta in izbiro izvajalnega okolja;** v produkciji ne uporabljajte izvajalnih okolij v predogledu, kot je
      ogrodje Microsoft Copilot **(v predogledu)** v Foundryju.
- [ ] **Odločite se za osnovno ali standardno nastavitev** z uporabo vprašanj iz razdelka 4 — odločitev dokumentirajte.
- [ ] **Suverenost podatkov:** če je potrebna, konfigurirajte gostitelje zmogljivosti tako, da se zgodovina pogovorov
      (v Cosmos DB), datoteke (v Storage)in vektorji (v AI Search) hranijo v vaši naročnini/in regiji.
- [ ] **Zasebno omrežje:** za osnovno ali standardno nastavitev izberite podprto konfiguracijo navideznega omrežja BYO
      in preverite odvisnosti za izhodni promet, namesto da predpostavljate, da ves promet orodij ostane
      znotraj vašega omrežja.
- [ ] **RBAC:** uporabite načelo najmanjših pravic. Za ustvarjanje gostiteljev zmogljivosti je potrebna vloga **Contributor** v
      računu Foundry; za dodeljevanje dostopa do vaših virov Azure pa je potrebna vloga **User Access Administrator**
      ali **Owner**.
- [ ] **Upravljanje gostovanih orodij MCP:** preglejte vsak strežnik MCP, ki ga lahko pokliče vaš agent, in nastavite
      **način odobritve** (glejte razdelek 8). Produkcijskemu agentu nikoli ne izpostavite nepregledanega zunanjega orodja.
- [ ] **Opazljivost:** preverite, ali je sledenje/telemetrije omogočeno (v lekciji 3) za nadzor klicev orodij.
- [ ] **Stroški:** viri BYO (Cosmos DB, AI Search in Storage) se zaračunavajo v okviru *vaše* naročnine —
      ustrezno jih dimenzionirajte in spremljajte. Pri osnovni nastavitvi je shramba vključena v upravljano storitev.

---

## 8. Gostovana orodja MCP in poteki odobritev

Agent za uvajanje razvijalcev iz lekcije 4 že uporablja **gostovano orodje MCP** —
[strežnik MCP Microsoft Learn](https://learn.microsoft.com/en-us/training/support/mcp) — dodano z ukazom:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Protokol **Model Context Protocol (MCP)** je odprt standard, ki agentu omogoča odkrivanje in klicanje
zunanjih orodij prek enotnega vmesnika. **Gostovana orodja MCP** omogočajo, da Foundry pokliče strežnik MCP v imenu
agenta. V produkciji sta pomembna dva vzvoda za upravljanje:

- **`approval_mode`** — določa, ali mora človek/ki kliče orodje, odobriti vsak njegov priklic.
  - `never_require` je priročna možnost za zaupanja vreden strežnik samo za branje, kot je Microsoft Learn.
  - Pri strežnikih, ki lahko **zapisujejo** ali dostopajo do občutljivih sistemov, zahtevajte odobritev, da bo klic
    pregledan pred izvedbo. To je vaš **potek odobritve**.
- **Seznam dovoljenih strežnikov** — povezujte se samo s strežniki MCP, ki ste jih pregledali in jim zaupate. URL MCP
  obravnavajte kot katero koli drugo produkcijsko odvisnost.

> **Oblikovalska vaja:** na papirju spremenite pravilnik v `always_require`. Kje bi prikazali
> ime orodja in argumente, overili pregledovalca ter agentu poslali njegovo odobritev ali zavrnitev
> Besedilni vmesnik ChatKit iz lekcije 4 ne **izvaja** tega povratnega kroga;
> sama sprememba zastavice ne bo ustvarila uporabniškega vmesnika za potrditev.

---

## Kaj je bilo preverjeno

Preverjeno 10. decembra 2026 z različicama `azd` 1.40.2 in `azure.ai.agents` 1.3.1 v začasnem
projektu Microsoft Foundry z agentom iz lekcije 4.

- **Izvedeno v živo:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` in `delete --force`.
- **Izvedeno v živo prek SDK-ja, ne prek vmesnika ukazne vrstice:** z ustvarjanjem, izpisovanjem in prikazom seje. Zaradi zakasnitve prijave na
  preskusnem računalniku so enakovredni klici `azd ai agent sessions create`, `list` in `show` občasno spodleteli, zato
  natančni ukazi iz razdelka [Upravljanje uvedenega gostovanega agenta](#operate-a-deployed-hosted-agent) niso
  preverjeni v živo za te tri podukaze (vendar so na voljo v pomoči za CLI).
- **Ni izvedeno:** standardna nastavitev z gostitelji zmogljivosti (v razdelkih od 3 do 5), lastna shramba in
  kontrolni seznam za upravljanje. Te razdelke obravnavajte kot smernice za načrtovanje, vsak ukaz pa pred uporabo v svojem okolju preverite na povezani strani
  Learn.

---

## Praktične vaje

1. **Razvrstite scenarij.** Za vsakega od naslednjih primerov se odločite za *osnovno* ali *standardno* nastavitev in svojo odločitev utemeljite:
   (a) predstavitev na hackathonu, (b) pomočnik za uvajanje v zdravstvu, ki obdeluje osebne podatke, (c) interni
   bot za pogosta vprašanja, (d) bančni agent, ki mora vse podatke hraniti znotraj regije.
2. **Prikažite, kje se shranjujejo podatki.** Za agenta iz lekcije 4 navedite, katera lastnost gostitelja zmogljivosti bi shranila
   njegovo (a) zgodovino klepetov, (b) naložene datoteke zaposlenih, (c) vektorske vdelave.
3. **Načrtujte potek odobritve.** Agentu dodajte hipotetično orodje MCP »ustvari prijavo Jira«.
   Kaj `approval_mode` bi uporabili in zakaj?
4. **Kompromis pri stroških.** V dveh ali treh stavkih opišite stroškovne posledice prehoda z osnovne
   na standardno nastavitev pri agentu z velikim prometom.
5. **Razvrstite scenarij: pozivni agent, pozivni agent + ogrodje Copilot ali gostovani agent.**
   Izberite za (a) pogosta vprašanja z uporabo podprtih orodij za iskanje, (b) preizkus, ki je na voljo samo v predogledu in raziskuje
   datoteke z uporabo veščin in ukazov lupine ter (c) produkcijski potek uvajanja po meri z lastno
   vmesno programsko opremo, odobritvami in predajo strokovnjakom. Pojasnite, kdo upravlja orkestracijo in zakaj
   ogrodje Microsoft Copilot **(v predogledu)** v Foundryju ni primerno za produkcijsko uporabo.

---

## Viri

- [Predloga Bicep za standardno nastavitev in predpogoji](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Gostitelji zmogljivosti — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Standardna nastavitev agenta (vključuje pripravljenost za uporabo v podjetju)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Uporaba lastnih virov](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Nastavitev okolja agenta (osnovna ali standardna nastavitev)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Nastavitev zasebnega omrežja za Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Dodajanje povezave v projekt](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Strežnik MCP Microsoft Learn](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Pregled storitve Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Pozivni agenti v Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Uporaba ogrodja Microsoft Copilot s pozivnimi agenti (v predogledu)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Obvestilo o ogrodju Microsoft Copilot in odpornosti gostovanih agentov](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti, ki jih poganja ogrodje Microsoft Copilot v Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Primerjava deklarativnih agentov in agentov po meri za Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integracija Microsoft Agent Framework s Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Odpornost gostovanih agentov z dolgotrajnim izvajanjem](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Možnosti omrežja za Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Gostovani agent v lastni gruči AKS (v predogledu)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — glejte [lekcijo 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Ogrodja v Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Nadgradnja na ogrodje Microsoft Copilot v Copilot Studio (v predogledu)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Čiščenje:** Če ste za laboratorij zagotovili namenske vire, jih preglejte in po koncu izbrišite
skupino virov laboratorija. Če izbrišete samo agenta, se zaračunavanje njegovih lastnih virov BYO za
iskanje, zbirko podatkov, shrambo ali spremljanje ne ustavi. Ne brišite virov v skupni rabi.

**Prejšnja lekcija:** [Lekcija 4 — Uvajanje agenta](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Naslednja lekcija:** [Lekcija 6 — Microsoftova zbirka orodij](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
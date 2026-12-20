# Lekcija 5: Gostovani agenti v produkciji — shranjevanje, pomnilnik in upravljanje

V [Lekciji 4](../lesson-4-agentdeployment/README.md) ste uvedli Developer Onboarding
Agent kot **Microsoft Foundry Hosted Agent** in pred njega postavili čelni del ChatKit. Ta
lekcija je odgovorila na vprašanje *"kako uvedem agenta?"*. Ta lekcija odgovarja na vprašanja, ki sledijo
v podjetju: **Kje so shranjeni podatki mojega agenta? Kdo jih nadzira? Kako izpolnim zahteve glede skladnosti,
omrežij in upravljanja?**

Najpomembnejša zamisel v tej lekciji je razlika med **Hosted Agent** in
**Capability Host** — dvema pojmoma, ki ju je lahko zamenjati, vendar rešujeta povsem različne
težave.

## Učni cilji

Ob koncu te lekcije boste znali:

- Pojasniti, kaj vam zagotavlja **Hosted Agent** — (izvajanje pod upravljanjem Microsofta) — in česa **ne**.
- Izbrati, kdo upravlja orkestracijo: agent pozivov, predogledni **(predogled)** v
  Foundryju ali vaša koda gostovanega agenta.
- Pojasniti, kaj je **Capability Host** in kdaj ga natančno potrebujete.
- Izbrati med **osnovno nastavitvijo agenta** (shranjevanjem, ki ga upravlja Microsoft) in **standardno nastavitvijo agenta**
  (lastnimi viri Azure).
- Razumeti, kako se **zgodovina pogovorov, nalaganja datotek in vektorske shrambe** ohranijo ter kako
  jih preusmeriti v lastne storitve Azure Cosmos DB, Azure Storage in Azure AI Search.
- Uporabiti kontrolnike upravljanja: suverenost podatkov, zasebno omrežje in **odobritev orodij Hosted MCP**.

---

## Predpogoji

1. Opravljena [Lekcija 4](../lesson-4-agentdeployment/README.md) — uvedli ste gostovanega agenta.
2. Projekt **Microsoft Foundry** in račun Azure z dovoljenjem za ustvarjanje virov
   (Cosmos DB, Storage, Azure AI Search) ter dodeljevanje vlog v naročnini/in skupini virov.
3. **Azure CLI** je overjen: `az login` (in `az account set --subscription <id>` če imate
   več kot eno naročnino).
4. Če boste uporabili izbirni postopek zagotavljanja virov, **Azure CLI z Bicepom** ter kvoto za
   izbrani model, SKU in regijo. Za to lekcijo ni treba namestiti nobenega paketa Python.

> Ta lekcija je večinoma konceptualna in osredotočena na nadzorno ravnino. Lahko jo preberete v celoti, ne da bi
> kar koli uvedli, nato pa uporabite praktične vaje, ko boste pripravljeni konfigurirati
> standardno nastavitev.

---

## 1. Gostovani agenti: kaj za vas upravlja Foundry

A **Hosted Agent** je agent, katerega *izvajalno okolje* v celoti upravlja Microsoft
Agent Service v Foundryju. Ko uvedete gostovanega agenta (kot v Lekciji 4), Foundry zagotavlja:

- **Računalniške vire** — izvajalno okolje, ki poganja kodo agenta in njegova orodja.
- **Velikost računalniških virov** — Foundry upravlja dodeljevanje peskovnika; nastavitve iz Lekcije 4 `azure.yaml` določajo
  procesor in pomnilnik za vsak peskovnik.
- **Identiteto** — upravljano identiteto agenta, da se lahko avtenticira v Azure brez skrivnosti.
- **Opazljivost** — sledenje in telemetrijo (glejte razdelek o opazljivosti v Lekciji 3).
- **Upravljanje sej** — platforma upravlja gostovane seje. Klicatelji morajo še vedno določiti
  pogovor ter povezati odgovore ali poslati zgodovino, potrebno za naslednji obrat.

> **Pomembno:** Za zagon **ne** potrebujete konfigurirati Capability Host samo zato, da bi *zagnali* Hosted
> Agent. Gostovani agent deluje takoj po namestitvi na infrastrukturi, ki jo upravlja Microsoft.

> **Možnost gostovanja (predogled).** Foundry privzeto upravlja tudi računalniške vire. Če mora vaša
> organizacija izvajati obremenitve agentov znotraj lastnega okolja Kubernetes, lahko Foundry gosti
> isti agentski vsebnik v gruči **AKS, ki je v vaši lasti**. S tem upravljanje gruče preide na vas
> in nekatere funkcije se razlikujejo. Glejte [Lekcijo 8](../lesson-8-hosted-agents-on-aks/README.md).

### Upravljanje uvedenega gostovanega agenta

V **imeniku uvedbe, ki ste ga inicializirali** v Lekciji 4, preverite različico in njen klicni
končni naslov. `show` sporoči, ali je različica aktivna; `endpoint show` pove, kako jo lahko odjemalci
dosežejo. Noben ukaz ne pošlje zahteve modelu.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Za spodnje `agent_session_id` uporabite rezultat ukaza `create` za `SESSION_ID` spodaj (Bash). Ta seja je
peskovnik, ločen z navideznim računalnikom, **ne** prepis. Običajno se ustvari ob prvem klicu;
ustvarite jo izrecno, kadar morate pripraviti datoteko pred prvo zahtevo.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` sprosti delujoče računalniške vire in ohrani datoteke običajne seje; `delete` trajno
odstrani sejo in njene datoteke. Nobena možnost ne nadomesti brisanja pogovora Responses.
Foundry prilagaja obseg **za vsako sejo**, in ne za vsako repliko: dodelitev procesorja in pomnilnika iz Lekcije 4 se obračuna
za vsak aktiven peskovnik, tudi med nedejavnostjo do zaustavitve. Pred izbiro preverite [regionalno
razpoložljivost in cene gostovanih agentov](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
. Za to vajo niso potrebna nobena preklopna stikala za predogled.
Za samodejni klic agenta po urniku ali dogodku glejte [Lekcijo 10: rutine](../lesson-10-routines/README.md) (predogled).
Za preverjanja zahtev za združitev, hitre teste, uprizorjeno uvedbo in promocijo glejte
[Lekcijo 13: CI/in CD za agente](../lesson-13-agent-cicd/README.md).

---

## 2. Gostovani agent, agent pozivov ali ogrodje Copilot?

V [Lekciji 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)ste izbrali vrsto agenta
pred izbiro podrobnosti uvedbe. Pri **Hosted Agent** gre za to, *kje se izvaja vaš agent*, vendar
izbira vrste in izvajalnega okolja določa tudi, **kdo upravlja orkestracijo**. Gostovanje v Foundryju
ne pomeni, da Foundry določa potek nadzora vaše kode.

| Izbira v Foundryju | Kdo upravlja orkestracijo? | Kaj vzdržujete | Izberite, kadar |
|---|---|---|---|
| **Agent pozivov** | Foundry usklajuje konfigurirani model in podprta orodja | Definicijo z različicami: model, navodila in orodja | Za nalogo zadostuje konfiguracija |
| **Agent pozivov z ogrodjem Microsoft Copilot (predogled)** | Microsoft upravlja nadzorovano zanko, orodja, veščine, delovni prostor peskovnika in vgrajeno delegiranje podagentom | Definicijo agenta pozivov ter pregledana orodja in veščine | Potrebujete večstopenjsko delo z orodji, veščinami, datotekami ali ukazi, ne da bi upravljali izvajalno okolje |
| **Gostovani agent** | Vi upravljate ogrodje in potek nadzora aplikacije; Foundry upravlja gostovanje | Kodo, vsebnik, odvisnosti, vmesno programsko opremo in obnašanje pri obnovitvi | Potrebujete stanje po meri, razvejanje, človeške odobritve, predaje ali orkestracijo več agentov |

Ogrodje je **izbira izvajalnega okolja za agenta pozivov**, in ne druga vrsta agenta. Agenti pozivov
z ogrodjem ali brez njega se kličejo prek API-ja Responses. Gostovani agent je prava izbira, če
morate spremeniti ogrodje, odvisnosti ali procesni model, namesto da konfigurirate
upravljano zanko. Odpornost gostovanih agentov pri dolgotrajnem delovanju je postala splošno dostopna
**28. oktobra 2026**; vaša aplikacija še vedno potrebuje kontrolne točke in zaščito pred podvojenimi dejanji.
Ne omogoči se zgolj z ohranitvijo pogovora.

> **Pomembno:** Ogrodje Microsoft Copilot v Foundryju je v **(predogledu)**. Izberite ga samo ob
> ustvarjanju agenta; preklop obstoječega agenta ni podprt. Uporaba lastnega modela ni
> podprta, Microsoft pa tega predoglednega izvajalnega okolja ne priporoča za produkcijske obremenitve.

Odločitev o podatkih obravnavajte ločeno. **Capability Hosts** še vedno določajo, kje so shranjeni podprti podatki Agent Service,
ne glede na izbrano vrsto agenta; ne izbirajo mehanizma orkestracije.
Delovni prostor pogovorov ogrodja ni nadomestilo za trajno shranjevanje izhodnih podatkov,
Capability Host pa ni stikalo za preusmerjanje vseh datotek peskovnika ali podatkov zunanjih orodij.
Preglejte shranjevanje in meje odobritev za vsako povezano storitev.

Copilot Studio poleg svojega standardnega ogrodja ponuja tudi ogrodje Microsoft Copilot.
Njegovo ustvarjanje z naravnim jezikom je v **(predogledu)**, veščine, kavlji, vgrajeni Code Interpreter in pomnilnik pa so v
**(predogledu)** in imajo lastno podporo ter obračunavanje po uporabi s Copilot Credits.
Nadgradnja v Studiu v **(predogledu)** iz standardnega agenta ustvari novega agenta ogrodja, namesto da bi
obstoječega agenta preklopila na mestu.
Omejitev predogleda ali predpostavk glede obračunavanja iz Foundryja ne prenašajte na drugo platformo.

---

## 3. Hosted Agents in Capability Hosts

**Hosted Agents in Capability Hosts rešujejo različne težave.**

**Hosted Agents** zagotavljajo izvajalno okolje, ki ga upravlja Microsoft, vključno z računalniškimi viri, prilagajanjem obsega,
identiteto, opazljivostjo in upravljanjem sej. Za zagon **ne** potrebujete Capability Hosts
samo zato, da bi zagnali Hosted Agent.

**Capability Hosts** so potrebni samo, kadar želite, da Agent Service uporablja **uporabnikove
vire** namesto shrambe, ki jo upravlja Microsoft. Če vam ustrezajo privzeta shramba,
vektorsko iskanje in obstojnost pogovorov, **konfiguracija Capability Host
ni potrebna.**

Če vaša organizacija zahteva **suverenost podatkov, kontrolnike skladnosti ali shranjevanje v lastnih virih
Azure Cosmos DB, Azure Storage Account in Azure AI Search**, potem
konfigurirajte Capability Hosts za povezavo Agent Service s temi viri.
Omrežje izberite ločeno: zasebno omrežje je podprto pri osnovni ali standardni nastavitvi,
ob upoštevanju [omrežnih zahtev](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Z eno povedjo:

> A **Hosted Agent** določa, *kje se izvaja vaš agent*. A **Capability Host** določa, *kje so shranjeni
> podatki vašega agenta*.

| Področje | Hosted Agent | Capability Host |
|---------|--------------|-----------------|
| Računalniški viri / prilagajanje obsega / identiteta | ✅ Zagotovljeno | — |
| Opazljivost / sledenje | ✅ Zagotovljeno | — |
| Upravljanje sej pogovorov in niti | ✅ Zagotovljeno | Preusmeritev *mesta shranjevanja* |
| Kje je shranjena zgodovina pogovorov | Privzeto upravlja Microsoft | Vaš Azure Cosmos DB |
| Kje so shranjene naložene datoteke | Privzeto upravlja Microsoft | Vaš Azure Storage Account |
| Kje so shranjene vektorske vdelave | Privzeto upravlja Microsoft | Vaš Azure AI Search |
| Potrebno za zagon agenta? | Samo če izberete vrsto gostovanega agenta | ❌ Ne — izbirno |
| Potrebno za suverenost podatkov / Lastna shramba? | ❌ Samo po sebi ne zadostuje | ✅ Da |

---

## 4. Osnovna in standardna nastavitev agenta

Foundry ti dve konfiguraciji podatkov imenuje **osnovna** in **standardna** nastavitev agenta.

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

### Kdaj ostati pri osnovni nastavitvi (brez Capability Host)

- Razvoj, izdelava prototipov in testiranje.
- Notranja orodja, pri katerih shramba, ki jo upravlja Microsoft, ustreza pravilom za ravnanje s podatki.
- Želite najhitrejšo pot do delujočega agenta z najmanj infrastrukture.

### Kdaj potrebujete standardno nastavitev (Capability Hosts)

- **Suverenost podatkov** — podprti podatki Agent Service morajo ostati v vaši naročnini Azure in/regiji.
- **Varnostni nadzor** — uporabljati morate lastne račune za shranjevanje, zbirke podatkov in iskalne storitve.
- **Skladnost** — veljajo regulativne ali organizacijske zahteve glede mesta shranjevanja podatkov.

Samo zasebno omrežje ne zahteva standardne nastavitve. Tako osnovna kot standardna nastavitev podpirata
lastna navidezna omrežja; standardna nastavitev poleg tega shranjuje podprte podatke agenta v vaših virih.

> **Microsoftovo priporočilo:** uporabite *ločene* račune Foundry/in projekte za standardno ter
> osnovno nastavitev. Obstoječe definicije agentov, datoteke, pogovori in vektorske shrambe **se ne
> preselijo** ob zamenjavi shrambe. Ne eksperimentirajte v delujočem projektu iz Lekcije 4.

---

## 5. Delovanje Capability Hosts

A **Capability Host** je podvir, ki ga konfigurirate na **dveh ravneh**: računa Foundry **in**
projekta Foundry **Foundry**. Agent Service pove, kje shranjevati in obdelovati podatke agenta:
zgodovino pogovorov, naložene datoteke in vektorske shrambe.

Najpomembnejši sta dve pravili:

1. **Najprej račun, nato projekt.** Projektnega capability hosta ne morete ustvariti, če že ne obstaja
   capability host na ravni računa.
2. **Konfiguracija se ne podeduje.** Agent Service dejansko bere **projektni** capability host, da ugotovi, katere vire za shranjevanje
   pogovorov in/vektorje uporablja. Povezave na ravni računa/so
   ne *uporabijo samodejno v projektu — projektni capability host se mora nanje* izrecno sklicevati.
   Povezave, ki jih potrebuje standardna nastavitev

### Capability hosts se sklicujejo na

povezave, **ustvarjene v vašem računu Foundry** (in projektu/ki kažejo na) vaše vire Azure:
Lastnost capability hosta

| Shrani | Vaš vir Azure | Definicije agentov in zgodovina pogovorov |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Azure Cosmos DB | Naložene datoteke |
| `storageConnections` | shramba blobov / Azure Storage Account | Vektorske vdelave za pridobivanje |
| `vectorStoreConnections` | iskanje/Azure AI Search | izbirno |
| `aiServicesConnections` *(Vaše uvedbe lastnih modelov)* | Azure OpenAI | Vsaka povezava mora imeti izpolnjen |

končni naslov URL storitve `authType`, `category`, `target` (ne pa **ID vira**, ter
celoten ID vira Azure), sicer `metadata.ResourceId` (Agent Service) vira med izvajanjem ne more razrešiti.
Konfiguriranje capability hosts

### nadzorna ravnina (Za novo preskusno okolje uporabite Microsoftovo predlogo Bicep za)

standardno nastavitev [. Zagotovi ali poveže storitve shranjevanja, konfigurira povezave in dodelitve vlog](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
ter ustvari capability hosts v zahtevanem vrstnem redu. Pred uvedbo preberite parametre predloge
in **uvedbo: izberite podprto**
različico modela in zmogljivost za svojo regijo, namesto da `gpt-5.1` sprejmete privzeti model, ter preglejte izbirne vire telemetrije. To lahko povzroči stroške,
tudi če nihče ne pokliče agenta. Po potrebi uporabite
nastavitev zasebnega omrežja [namesto predloge za javno omrežje](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
.

Naslednje **Azure Resource Manager** zahteve ponazarjajo le gostitelja zmogljivosti
viri; ne **ustvarijo** podpornih storitev, dovoljenj ali povezav. Najprej
ustvarite **račun** gostitelja zmogljivosti in počakajte, da je uspešno zagotovljen:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Nato ustvarite **projektni** gostitelj zmogljivosti, ki se sklicuje na vaše povezave:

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

> **Upoštevajte omejitve:**
> - **En gostitelj zmogljivosti na obseg.** Drugi na istem obsegu vrne `409 Conflict`.
> - **Brez posodobitev.** Če želite spremeniti konfiguracijo, morate **izbrisati in znova ustvariti** gostitelja zmogljivosti.
> - **Brisanje je destruktivno.** Z brisanjem gostitelja zmogljivosti agentom onemogočite dostop do datotek,
>   pogovorov in vektorskih shramb, na katere se je skliceval.

### Preverite delovanje

Po konfiguraciji izvedite preskusni pogovor in potrdite, da:

- se pogovori prikažejo v **vaši zbirki Azure Cosmos DB**.
- se naložene datoteke prikažejo v **vašem računu Azure Storage**.
- se vektorski podatki prikažejo v **vašem indeksu Azure AI Search**.

---

## 6. Upravljanje pomnilnika in konteksta

»Upravljanje sej« (funkcija gostovanega agenta) in skrb za to, »kje so shranjene niti« (zadeva
se združita in agentu zagotovita) pomnilnik **sejne**:

- Pogovor Foundry **vsebuje** urejene klepetalne elemente. API Responses pa lahko
  poveže klice prek `previous_response_id`, kot pri preskusih delovanja v lekciji 4. To ni
  enako kot shranjevanje poljubnega stanja procesa ali pomnjenje vseh preteklih klepetov.
- Pri **osnovni nastavitvi**, stanja/pogovora so shranjena v shrambi, ki jo upravlja Microsoft.
- Pri **standardni nastavitvi**, se isto stanje trajno shrani v **vašo zbirko Azure Cosmos DB** prek
  `threadStorageConnections` — tako dobite trajno, poizvedljivo in suvereno zgodovino pogovorov.

Klepetalna nit **ChatKit iz lekcije 4** je ločen zapis v zaledni zbirki podatkov SQLite. Njeni
nedavni elementi se ob naslednji zahtevi predvajajo znova. Gostitelj zmogljivosti **ne** prenese te
zbirke podatkov, sledi, prometa MCP ali podatkov zunanjih orodij v Cosmos DB. Pri načrtovanju pravilnikov hranjenja, dostopa in brisanja te kopije
obravnavajte ločeno.

**Dolgoročni pomnilnik (v predogledu).** Pogovor si zapomni en klepet. Če želite pomniti uporabnikova dejstva
med ločenimi pogovori, uporabite shrambo pomnilnika Foundry, ki je obravnavana v
[lekciji 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Kontrolni seznam za upravljanje in varnost

Ta kontrolni seznam uporabite, ko gostovanega agenta iz prototipa uvajate v produkcijo:

- [ ] **Dokumentirajte vrsto agenta in izbiro izvajalnega okolja;** v produkciji ne uporabljajte izvajalnih okolij v predogledu, kot je
      ogrodje Microsoft Copilot **(v predogledu)** v Foundry.
- [ ] **Odločite se za osnovno ali standardno nastavitev** z uporabo vprašanj iz razdelka 4 — odločitev dokumentirajte.
- [ ] **Suverenost podatkov:** če je zahtevana, konfigurirajte gostitelje zmogljivosti tako, da se zgodovina pogovorov
      (v Cosmos DB), datoteke (v shrambi Storage)in vektorji (v AI Search) hranijo v vaši naročnini/in regiji.
- [ ] **Zasebno omrežje:** za osnovno ali standardno nastavitev izberite podprto konfiguracijo navideznega omrežja BYO
      in preglejte odvisnosti odhodnega prometa, namesto da predpostavljate, da ves promet orodij ostane
      znotraj vašega omrežja.
- [ ] **RBAC:** dodelite najmanjši potrebni obseg dovoljenj. Za ustvarjanje gostiteljev zmogljivosti je potrebna vloga **Contributor** v računu
      Foundry; za dodeljevanje dostopa do virov Azure pa je potrebna vloga **User Access Administrator**
      ali **Owner**.
- [ ] **Upravljanje orodij MCP gostovanega agenta:** preglejte vsak strežnik MCP, ki ga lahko pokliče vaš agent, in nastavite
      **način odobritve** (glejte razdelek 8). Nepregledanega zunanjega orodja nikoli ne izpostavite produkcijskemu agentu.
- [ ] **Opazljivost:** potrdite, da je sledenje/telemetrije vklopljeno (v lekciji 3) da lahko revidirate klice orodij.
- [ ] **Stroški:** viri BYO (Cosmos DB, AI Search, Storage) se zaračunavajo vaši *naročnini —* ustrezno jih dimenzionirajte in spremljajte. Osnovna nastavitev vključi shrambo v upravljano storitev.
      osnovna nastavitev pa vključi shrambo v upravljano storitev.

---

## 8. Orodja MCP gostovanega agenta in delovni postopki odobritve

Agent za uvajanje razvijalcev v lekciji 4 že uporablja **orodje MCP gostovanega agenta** —
[strežnik MCP Microsoft Learn](https://learn.microsoft.com/en-us/training/support/mcp) — dodano z ukazom:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Protokol **Model Context Protocol (MCP)** je odprt standard, ki agentu omogoča odkrivanje in klicanje
zunanjih orodij prek enotnega vmesnika. **Orodja MCP gostovanega agenta** omogočajo, da Foundry pokliče strežnik MCP v imenu
agenta. V produkciji sta pomembna dva vzvoda upravljanja:

- **`approval_mode`** — določa, ali mora človeški/klicatelj odobriti vsak priklic orodja.
  - `never_require` je priročna možnost za zaupanja vreden strežnik samo za branje, kot je Microsoft Learn.
  - Za strežnike, ki lahko **zapisujejo** ali dostopajo do občutljivih sistemov, zahtevajte odobritev, da je klic
    pregledan pred izvedbo. To je vaš **delovni postopek odobritve**.
- **Seznam dovoljenih strežnikov** — povezujte se samo s strežniki MCP, ki ste jih pregledali in jim zaupate. URL MCP obravnavajte
  kot katero koli drugo odvisnost produkcijskega okolja.

> **Vaja načrtovanja:** na papirju spremenite pravilnik v `always_require`. Kje bi prikazali
> ime orodja in argumente, preverili pristnost pregledovalca ter agentu poslali njegovo odobritev ali zavrnitev
> nazaj? Besedilni adapter ChatKit iz lekcije 4 ne **izvaja** te izmenjave v obe smeri;
> sama sprememba zastavice ne ustvari uporabniškega vmesnika za potrditev.

---

## Kaj je bilo preverjeno

Preverjeno 10. decembra 2026 z različicama `azd` 1.40.2 in `azure.ai.agents` 1.3.1 v začasnem projektu
Microsoft Foundry z agentom iz lekcije 4.

- **Izvedeno v živo:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` in `delete --force`.
- **Izvedeno v živo prek SDK-ja, ne CLI-ja:** z ustvarjanjem, izpisom in prikazom seje. Zaradi zakasnitve prijave na
  preskusnem računalniku so enakovredni klici `azd ai agent sessions create`, `list` in `show` občasno spodleteli, zato
  natančni ukazi v razdelku [Upravljanje uvedenega gostovanega agenta](#operate-a-deployed-hosted-agent) niso bili
  preverjeni v živo za te tri podukaze (čeprav obstajajo v pomoči CLI-ja).
- **Ni izvedeno:** standardna nastavitev z gostitelji zmogljivosti ((razdelki od 3 do 5)), lastna shramba in
  kontrolni seznam za upravljanje. Te razdelke obravnavajte kot smernice za načrtovanje, vsak ukaz pa pred zagonom preverite na povezani strani
  Learn v svojem okolju.

---

## Praktične vaje

1. **Razvrstite scenarij.** Za vsakega od teh primerov se odločite za *osnovno* ali *standardno* nastavitev in utemeljite izbiro:
   (a) predstavitev na hackathonu, (b) pomočnik za uvajanje v zdravstvo, ki obravnava osebne podatke, (c) notranji
   bot za pogosta vprašanja, (d) bančni agent, ki mora vse podatke hraniti znotraj regije.
2. **Preslikajte shrambo.** Za agenta iz lekcije 4 navedite, katera lastnost gostitelja zmogljivosti bi shranila
   njegovo (a) zgodovino klepetov, (b) naložene datoteke zaposlenih, (c) vektorske vdelave.
3. **Načrtujte delovni postopek odobritve.** Agentu dodajte hipotetično orodje MCP »ustvari zahtevek Jira«.
   Kaj `approval_mode` bi uporabili in zakaj?
4. **Kompromis glede stroškov.** V dveh ali treh stavkih opišite stroškovne posledice prehoda z osnovne
   na standardno nastavitev za agenta z velikim prometom.
5. **Razvrstite scenarij: agent s pozivom, agent s pozivom in ogrodjem Copilot ali gostovani agent.**
   Izberite možnost za (a) pogosta vprašanja s podprtimi orodji za iskanje, (b) poskus v predogledu, ki raziskuje
   datoteke z znanji in ukazi lupine, ter (c) produkcijski potek uvajanja z lastno
   vmesno programsko opremo, odobritvami in predajami specialistom. Pojasnite, kdo upravlja orkestracijo in zakaj
   ogrodje Microsoft Copilot **(v predogledu)** v Foundry ni primerno za produkcijo.

---

## Viri

- [Predloga Bicep za standardno nastavitev in predpogoji](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Gostitelji zmogljivosti — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Standardna nastavitev agenta (z vgrajeno pripravljenostjo za velika podjetja)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Uporaba lastnih virov](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Nastavitev okolja agenta (osnovna ali standardna nastavitev)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Nastavitev zasebnega omrežja za Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Dodajanje povezave v projekt](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Strežnik MCP Microsoft Learn](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Pregled storitve Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti s pozivi v Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Uporaba ogrodja Microsoft Copilot z agenti s pozivi (v predogledu)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Obvestilo o ogrodju Microsoft Copilot in odpornosti gostovanih agentov](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti, ki jih poganja ogrodje Microsoft Copilot v Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Primerjava deklarativnih agentov in agentov z mehanizmom po meri za Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integracija ogrodja Microsoft Agent Framework s storitvijo Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Odpornost dolgotrajno delujočih gostovanih agentov](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Možnosti omrežnega povezovanja za Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Gostovani agent v lastni gruči AKS (v predogledu)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — glejte [lekcijo 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Ogrodja v Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Nadgradnja na ogrodje Microsoft Copilot v Copilot Studio (v predogledu)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Čiščenje:** Če ste zagotovili namensko laboratorijsko okolje, preglejte njegove vire in po končanem delu odstranite laboratorijsko
skupino virov. Če izbrišete samo agenta, se obračunavanje za njegove lastne vire BYO
za iskanje, zbirko podatkov, shrambo ali spremljanje ne ustavi. Ne brišite virov v skupni rabi.

**Prejšnja lekcija:** [Lekcija 4 — Uvajanje agenta](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Naslednja lekcija:** [Lekcija 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
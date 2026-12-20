# Lekcija 6: Microsoft Toolbox — upravljani alati za agente

Autor [Lekcija 5](../lesson-5-hosted-agents-production/README.md) vaš hostani agent radi u
produkciji uz pohranu i upravljački okvir koji vaša organizacija treba. No osvrnite se na
agenta iz Lekcije 4: svaki je alat bio **hardkodiran** u `main.py` — URL MCP-a za Microsoft Learn, vektorsko spremište za pretraživanje datoteka i tako dalje. To funkcionira za jednog agenta. Ali
ne **ne** može se skalirati na
organizaciju s desecima agenata i timova.

Ova lekcija predstavlja **Microsoft Toolbox**: način na koji vam Foundry omogućuje definiranje odabranog skupa
alata **jednom**, upravljanje njima **centralno**, i izlaganje bilo kojem agentu putem **jedne,
upravljane krajnje točke**. Usluga [Toolbox općenito je dostupna](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
pojedinačni alati i klijentske integracije mogu imati drukčiji status izdanja.

## Ciljevi učenja

Na kraju ove lekcije moći ćete:

- Objasniti problem nekontroliranog širenja alata koji Toolbox rješava.
- Opisati kako izraditi, otkriti, koristiti i upravljati alatima toolboxa.
- **Izraditi** verziju toolboxa pomoću Foundry SDK-a.
- **Koristiti** toolbox putem lokalnog agenta Microsoft Agent Frameworka preko jedne MCP krajnje točke.
- Koristiti **upravljanje verzijama** za objavljivanje promjena alata bez promjena koda agenta ili ponovne implementacije.
- Primijeniti **upravljanje**: RBAC, umetanje vjerodajnica i pravila zaštitnih ograda (RAI) pravila.

---

## Preduvjeti

1. Dovršena [Lekcija 4](../lesson-4-agentdeployment/README.md) i po mogućnosti
   [Lekcija 5](../lesson-5-hosted-agents-production/README.md).
2. Projekt **Microsoft Foundry** s dopuštenjem za stvaranje resursa toolboxa i upravljanje njima.
3. **Azure CLI** autentificiran: `az login`. Primjer zahtijeva tokene za
   `https://ai.azure.com/.default` pomoću vašeg identiteta razvojnog inženjera.
4. **Python 3.12+** s instaliranim ovisnostima kolegija (`python -m pip install -r requirements.txt`
   iz korijenske mape repozitorija).
5. Implementacija modela (na primjer `gpt-5.1`). U korijenskoj mapi `.env`, postavite `FOUNDRY_PROJECT_ENDPOINT`
   na krajnju točku projekta, a `FOUNDRY_MODEL` na **naziv implementacije**.

---

## 1. Problem: nekontrolirano širenje alata

Jedan agent može ovisiti o mnogim alatima — REST API-jima, MCP poslužiteljima, povezivačima i tijekovima rada — svaki
s vlastitim modelom provjere autentičnosti i timom koji njime upravlja. Kako se širite na razini organizacije:

- Timovi **ponovno implementiraju iste alate** neovisno.
- **Vjerodajnice se dupliciraju** među agentima i repozitorijima.
- **Upravljanje postaje nedosljedno** — svaki agent zasebno provodi (ili zanemaruje) pravila.
- Postoji **mala vidljivost** u to koji alati postoje ili tko ih upotrebljava.

Razvojni inženjeri nailaze na prepreke — ne zato što modeli nisu sposobni, već zato što **integracija alata postaje
usko grlo**.

```mermaid
flowchart LR
    subgraph BEFORE["❌ Without Toolbox"]
        A1[Agent A] --> W1[Web API + creds]
        A1 --> M1[MCP server + creds]
        A2[Agent B] --> W2[Web API + creds again]
        A2 --> S1[AI Search + creds]
        A3[Agent C] --> M2[MCP server + creds again]
    end

    subgraph AFTER["✅ With Toolbox"]
        B1[Agent A] --> TB
        B2[Agent B] --> TB
        B3[Agent C] --> TB
        TB["Toolbox<br/>(single MCP endpoint)"] --> T1[Web Search]
        TB --> T2[MCP server]
        TB --> T3[Azure AI Search]
        TB -.governed by default.-> G[(Credentials · Policy · Observability)]
    end
```

Poduzeća već imaju infrastrukturu — pristupnike, trezore vjerodajnica, pravila i opažljivost.
Nedostajalo je razvojno okruženje koje sve to objedinjuje u nešto **što se može ponovno upotrijebiti,
otkriti i što je prema zadanim postavkama pod upravljanjem**. To je Toolbox.

---

## 2. Što je Toolbox

Toolbox **Toolbox** jest **upravljani resurs u Foundryju**. Jednom definirate odabrani skup alata, njima upravljate
centralno u Foundryju i izlažete ih putem **jedne krajnje točke kompatibilne s MCP-om** koju može koristiti bilo koji
agent. U vrijeme izvođenja platforma upravlja **umetanjem vjerodajnica, osvježavanjem tokena i
provedbom pravila za poduzeća**.

Budući da je toolbox upravljani resurs, možete dodavati, uklanjati ili ponovno konfigurirati alate **bez
promjene koda u agentu** — agent se uvijek povezuje na istu krajnju točku.

Pregled [Toolboxa](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
opisuje četiri načina rada s alatima:

| Stup | Što omogućuje |
|--------|-----------------|
| **Izrada** | Odabir alata, konfiguriranje njihovih veza i objavljivanje verzije. |
| **Otkrivanje** | Pretraživanje alata radi pronalaženja relevantnih alata bez navođenja svake definicije u svakom zahtjevu modelu. |
| **Korištenje** | Povezivanje agenta s jednom krajnjom točkom kompatibilnom s MCP-om radi otkrivanja i pozivanja alata. |
| **Upravljanje** | Centralno upravljanje pristupom, pravilima i promicanjem verzija. |

Površina za korištenje je **otvorena**: bilo koje okruženje izvođenja ili klijent kompatibilan s MCP-om može upotrebljavati toolbox —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio ili
prilagođeni kod.

Toolboxovi se dijele među vrstama agenata; nisu namijenjeni samo hostanim agentima.
Agent s upitima koji upotrebljava Microsoft Copilot harness **(pretpregled)** može pozivati toolbox, no njegov vlastiti
identitet instance treba imati ulogu **Foundry User** u projektu, neovisno o vašoj korisničkoj ulozi.
Dodijelite tu ulogu tek nakon stvaranja agenta; pogledajte
[preduvjete za identitet harnessa](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Vrste alata koje toolbox može sadržavati

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-to-Agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · reference na vještine (pretpregled), kao i
**zaštitno ograničenje (RAI) pravilo** primijenjeno na razini toolboxa.

> **Savjet:** Upotrijebite različita imena i jasne opise kako bi model mogao razlikovati slične alate.
> Provjerite [vodič za toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> za informacije o podržanim alatima, regijama, modelima i klijentima.

---

## 3. Izrada toolboxa

Uz kolegijski `azure-ai-projects` paket upotrijebite `project.toolboxes.create_version` i klasu alata specifičnu za toolbox. Sljedeći primjer objavljuje verziju koja sadrži pretraživanje dokumentacije
Microsoft Learn samo za čitanje.
Microsoft Learn **Pokretanjem se zapisuje u vaš projekt Foundry**. Ako već
imate toolbox, preskočite ovaj korak i upotrijebite njegovu krajnju točku za potrošače.

```python
import os

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPToolboxTool
from azure.identity import AzureCliCredential
from dotenv import load_dotenv

load_dotenv()
with AzureCliCredential() as credential, AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential
) as project:
    version = project.toolboxes.create_version(
        name="agent-tools",
        tools=[
            MCPToolboxTool(
                server_label="learn",
                server_url="https://learn.microsoft.com/api/mcp",
                allowed_tools=["microsoft_docs_search"],
                require_approval="always",
            )
        ],
    )
    print(version.name, version.version)
```

Javni MCP poslužitelj za Learn ne treba vjerodajnicu za nizvodnu uslugu. Za zaštićeni poslužitelj
konfigurirajte vezu u Foundryju **vezu** i navedite njezin `project_connection_id`; nemojte API
ključ stavljati u agenta. Toolboxovima možete upravljati i pomoću REST API-ja, `azd`ili Foundry Toolkita.

---

## 4. Korištenje toolboxa u agentu

Toolbox izlaže **MCP krajnju točku**. Postoje dva obrasca:

| Uloga | Krajnja točka | Kada se upotrebljava |
|------|----------|-------------|
| **Potrošač toolboxa** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Povežite agente. Uvijek poslužuje **zadanu verziju**. |
| **Razvojni inženjer toolboxa** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Testirajte određenu verziju prije njezina promicanja. |

> **Povežite agente s *potrošačkom* krajnjom točkom.** Budući da uvijek poslužuje zadanu verziju, možete
> promicati nove verzije **bez promjene koda agenta ili njegove ponovne implementacije**.

### Povezivanje lokalnog agenta

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) upotrebljava `FoundryToolbox`, koji osigurava pretpregledno izdanje
pretpregledno izdanje `agent-framework-foundry-hosting` paketa. Za razliku od hostanog MCP alata koji poziva usluga modela,
ovaj se prilagodnik izvodi u procesu vašeg agenta. Autentificira **i** otkrivanje alata i pozive alata
te mapira postavke odobravanja za pojedinačne alate u toolboxu na zahtjeve za odobrenje u Agent Frameworku.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Postavite ove varijable u korijenskoj mapi `.env`. Upotrijebite pouzdanu HTTPS krajnju točku vlastitog toolboxa:
prilagodnik šalje Foundry bearer token na taj URL.

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Najprije provjerite.** Upotrijebite autentificirani MCP klijent s **krajnjom točkom specifičnom za verziju** i
> `tools/list` kako biste pregledali nazive alata. Izlistavanje potvrđuje otkrivanje, a ne pristup nizvodnoj usluzi: prije promicanja verzije testirajte poziv alata
> samo za čitanje.

### Pokrenite primjer korištenja

U korijenskoj mapi repozitorija:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Otvorite lokalni URL DevUI-ja ispisan za priključak **8096**. Ako se to zatraži, upotrijebite DevUI token ispisan u
terminalu; namijenjen je samo ovoj lokalnoj sesiji. U prethodnom primjeru zatražite „Pretraži Microsoft
Learn i pronađi preduvjete za toolbox u Foundryju.” Pregledajte naziv alata i argumente prije
odobravanja pretraživanja. Ako otkrivanje ili poziv vrati `401` ili `403`, provjerite koji identitet pristupa toolboxu i, zasebno, koja veza pristupa njegovoj nizvodnoj usluzi.
nizvodnoj usluzi.

Da biste provjerili povezivanje u primjeru **bez Azurea**, pokrenite `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Upotrebljava MCP poslužitelj s povratnom petljom i sintetički token, a ne projekt Foundry.

---

## 5. Upravljanje verzijama: sigurno objavljivanje promjena alata

Upravljanje verzijama toolboxa omogućuje vam izričitu kontrolu nad time kada promjene stupaju na snagu:

1. **Stvorite** novu verziju toolboxa s ažuriranim skupom alata.
2. **Testirajte** je putem krajnje točke specifične za verziju za (razvojne inženjere) .
3. **Promovirajte** je u `default_version` kad budete spremni.

Svaki agent povezan s **potrošačkom** krajnjom točkom automatski preuzima promičenu verziju — **bez
promjena koda i bez ponovne implementacije**. (Prva verzija koju stvorite automatski se promiče u zadanu.)

Ovo je ekvivalent upravljanja alatima postupku implementacije/blue-green: promjenu provjerite izdvojeno,
a zatim odjednom promijenite zadanu verziju za sve potrošače.

---

## 6. Upravljanje: kako Toolbox poboljšava kontrolu

Toolbox je **prema zadanim postavkama pod upravljanjem**. Mehanizmi upravljanja koje trebate poznavati:

- **RBAC.** Dodijelite ulogu **Foundry User** u projektu toolboxa **razvojnom inženjeru** koji
  upravlja verzijama i, za OAuth tokove, svakom **krajnjem korisniku** čiji se identitet prosljeđuje.
  Agentima s upitima potrebna je i dodjela na njihovu vlastitom identitetu instance. Za hostane agente
  provjerite zahtjeve za autentifikaciju pozivajućeg identiteta i veze, umjesto da pretpostavite kako se
  vaša razvojna dopuštenja prenose na okruženje izvođenja.
- **Centralizirane vjerodajnice.** Vjerodajnice alata pohranjuju se u **vezama**, u Foundryju, a ne u kodu agenta
  ili `.env` datotekama. Platforma ih umeće i osvježava tokene tijekom izvođenja.
- **Zaštitne ograde (Pravilo RAI).** Pridružite imenovano pravilo odgovornog AI-ja verziji toolboxa putem
  `policies.rai_config.rai_policy_name`. Ono se izvršava na **razini toolboxa**, neovisno o bilo kojem
  filtru sadržaja na razini modela te provjerava ulaze i izlaze alata.
- **Odobrenje MCP-a.** `tools/list` prikazuje pravilo za svaki alat. Krajnja točka toolboxa **ne**
  blokira `tools/call` pozive za `require_approval="always"`: **okruženje izvođenja agenta** mora pauzirati i čekati
  odluku korisnika prije svakog poziva. Nemojte prebrisati pravilnik metapodataka prilagodnika postavkom „nikad ne zahtijevaj”. Pogledajte
  temu [Provedba odobrenja alata](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Privatno umrežavanje.** Toolbox podržava konfiguracije virtualne mreže za poduzeća koja žele
  zadržati promet unutar svoje mreže.
- **Vidljivost.** Budući da su alati centralno katalogizirani, napokon imate pregled svega što
  postoji i tko to upotrebljava.

---

## Praktične vježbe

1. **Preradite Lekciju 4.** Agent iz Lekcije 4 hardkodira MCP alat za Microsoft Learn. Opišite kako biste
   premjestili taj alat u `agent-tools` toolbox i preusmjerili `main.py` na potrošačku krajnju točku toolboxa
   . Što se mijenja u `main.py`? Što se više ne nalazi ondje?
2. **Osmislite nadogradnju verzije.** Morate dodati alat Web Search u aktivni toolbox koji upotrebljava pet
   agenata. Opišite slijed stvaranja → testiranja → promicanja i objasnite zašto nijedan od pet agenata
   ne treba ponovno implementirati.
3. **Odaberite identitete za provjeru autentičnosti.** Za hostanog agenta koji poziva MCP alat temeljen na OAuth-u putem
   toolboxa navedite koji identiteti trebaju ulogu **Foundry User** i zašto.
4. **Smještaj zaštitne ograde.** Objasnite razliku između filtra sadržaja na razini modela i zaštitne ograde
   toolboxa te navedite jedan primjer u kojem je zaštitna ograda toolboxa posebno potrebna.

---

## Povezano: vještine

Toolbox dijeli **alate** (stvari koje agent može pozivati). A **vještina** dijeli **upute** (verzionirani paket znanja kojeg se agent pridržava). [Lekcija 14](../lesson-14-memory-and-skills/README.md) (pretpregled) uspoređuje ih i pokazuje kako stvoriti vještinu i upravljati njezinim verzijama.

---

## Resursi

- [Stvaranje, testiranje i implementacija toolboxa u Foundryju](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Katalog alata — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — pružatelj usluge Microsoft Foundry (alati)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Pregled zaštitnih ograda](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Početak rada s Foundryjem u VS Codeu (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Pregled usluge Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti s upitima u usluzi Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Upotreba Microsoft Copilot harnessa s agentima s upitima (pretpregled)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Najava Microsoft Copilot harnessa i otpornost hostanih agenata](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti koje pokreće Microsoft Copilot harness u Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Usporedite deklarativne agente i agente prilagođenog mehanizma za Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integracija okvira Microsoft Agent Framework s uslugom Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Prethodno:** [Lekcija 5 — Produkcijski hostirani agenti](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Sljedeće:** [Lekcija 7 — Više agenata i A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
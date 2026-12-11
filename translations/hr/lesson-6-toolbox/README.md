# Lekcija 6: Microsoft Toolbox — upravljani alati za agente

Autor: [Lekcija 5](../lesson-5-hosted-agents-production/README.md) vaš hostani agent radi u
produkciji sa spremištem i upravljanjem kakvi su potrebni vašoj organizaciji. No, prisjetite se
agenta iz Lekcije 4: svaki je alat bio **tvrdo kodiran** u `main.py` — URL poslužitelja Microsoft Learn MCP, vektorsko spremište za pretraživanje datoteka i tako dalje. To funkcionira za jednog agenta. Ali
vektorsko spremište za pretraživanje datoteka i tako dalje. To funkcionira za jednog agenta. Ali **ne** skalira na
organizaciju s desecima agenata i timova.

Ova lekcija predstavlja **Microsoft Toolbox**: način na koji vam Foundry omogućuje definiranje odabranog skupa
alata **jednom**, upravljanje njima **centralno**, i njihovo izlaganje bilo kojem agentu putem **jedinstvene
upravljane krajnje točke**. Usluga [Toolbox općenito je dostupna](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
pojedinačni alati i integracije za klijente mogu imati drukčiji status izdanja.

## Ciljevi učenja

Do kraja ove lekcije moći ćete:

- Objasniti problem širenja alata koji Toolbox rješava.
- Opisati kako izraditi, pronaći, koristiti i upravljati alatima u Toolboxu.
- **Izraditi** verziju alatnog okvira pomoću Foundry SDK-a.
- **Koristiti** alatni okvir iz lokalnog agenta Microsoft Agent Framework putem jedne MCP krajnje točke.
- Koristiti **upravljanje verzijama** za isporuku izmjena alata bez izmjena koda agenta ili ponovne implementacije.
- Primijeniti **upravljanje**: RBAC-om, umetanjem vjerodajnica i pravilima zaštitnih ograda (RAI) zaštitnih ograda.

---

## Preduvjeti

1. Dovršili ste [Lekciju 4](../lesson-4-agentdeployment/README.md) i po mogućnosti
   [Lekciju 5](../lesson-5-hosted-agents-production/README.md).
2. Projekt **Microsoft Foundry** s dozvolom za stvaranje resursa alatnog okvira i upravljanje njima.
3. **Azure CLI** s autentifikacijom: `az login`. Primjer traži tokene za
   `https://ai.azure.com/.default` pomoću vašeg identiteta razvojnog inženjera.
4. **Python 3.12+** s instaliranim ovisnostima kolegija (`python -m pip install -r requirements.txt`
   iz korijenske mape repozitorija).
5. Implementacija modela (na primjer `gpt-5.1`). U korijenskoj mapi `.env`, postavite `FOUNDRY_PROJECT_ENDPOINT`
   na krajnju točku svojeg projekta, a `FOUNDRY_MODEL` na **naziv implementacije**.

---

## 1. Problem: širenje alata

Pojedinačni agent može ovisiti o mnogim alatima — REST API-jima, MCP poslužiteljima, konektorima i tijekovima rada — od kojih svaki
ima vlastiti model provjere autentičnosti i tim koji je za njega odgovoran. Kako se širite unutar organizacije:

- Timovi **ponovno implementiraju iste alate** neovisno jedni o drugima.
- **Vjerodajnice se dupliciraju** među agentima i repozitorijima.
- **Upravljanje postaje nedosljedno** — svaki agent sam provodi (ili zanemaruje) pravila.
- Nedostaje **vidljivost** alata koji postoje i onih koji ih upotrebljavaju.

Razvojni inženjeri zastaju — ne zato što modeli nisu sposobni, nego zato što **integracija alata postaje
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

Poduzeća već imaju infrastrukturu — pristupnike, trezore vjerodajnica, pravila i vidljivost.
Nedostajalo je razvojno iskustvo koje to objedinjuje u nešto **što se može ponovno upotrijebiti,
pronaći i kojim se upravlja prema zadanim postavkama**. To je Toolbox.

---

## 2. Što je alatni okvir

Alatni okvir **Toolbox** jest **upravljani resurs Foundryja**. Jednom definirate odabrani skup alata, centralno upravljate
njima u Foundryju i izlažete ih putem **jedne krajnje točke kompatibilne s MCP-om** koju može koristiti svaki
agent. Tijekom izvođenja platforma obrađuje **umetanje vjerodajnica, osvježavanje tokena i
provedbu pravila za poduzeća**.

Budući da je alatni okvir upravljani resurs, možete dodavati, uklanjati ili ponovno konfigurirati alate **bez
izmjene koda agenta** — agent se uvijek povezuje s istom krajnjom točkom.

Pregled [alata Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
opisuje četiri načina rada s alatima:

| Stup | Što omogućuje |
|--------|-----------------|
| **Izrada** | Odabir alata, konfiguriranje njihovih veza i objava verzije. |
| **Otkrivanje** | Pretraživanje alata radi pronalaženja relevantnih alata bez navođenja svake definicije u svakom zahtjevu modelu. |
| **Korištenje** | Povezivanje agenta s jednom krajnjom točkom kompatibilnom s MCP-om radi otkrivanja i pozivanja alata. |
| **Upravljanje** | Centralno upravljanje pristupom, pravilima i promicanjem verzija. |

Sučelje za korištenje je **otvoreno**: bilo koje okruženje izvođenja ili klijent kompatibilan s MCP-om može koristiti alatni okvir —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio ili
prilagođeni kod.

Alatni okviri dijele se među različitim vrstama agenata; nisu rezervirani za hostane agente.
Prompt agent koji upotrebljava okruženje Microsoft Copilot **(pretpregleda)** može pozivati alatni okvir, no njegov vlastiti
identitet instance mora imati ulogu **Foundry User** u projektu, neovisno o ulozi vašeg korisnika.
Dodijelite tu ulogu tek nakon stvaranja agenta; pogledajte
[preduvjete za identitet okruženja](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Vrste alata koje alatni okvir može sadržavati

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-to-Agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · reference na vještine (pretpregleda), kao i
**pravilo (RAI) zaštitne ograde** primijenjeno na razini alatnog okvira.

> **Savjet:** Upotrijebite različite nazive i jasne opise kako bi model mogao razlikovati slične alate.
> U vodiču za [Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> provjerite koji su alati podržani po regiji, modelu i klijentu.

---

## 3. Izrada alatnog okvira

Uz paket `azure-ai-projects` kolegija upotrijebite `project.toolboxes.create_version` i klasu alata namijenjenu alatnom okviru. Sljedeći primjer objavljuje verziju koja sadrži pretraživanje dokumentacije
Microsoft Learn samo za čitanje.
Microsoft Learn samo za čitanje. **Pokretanjem se zapisuje u vaš projekt Foundry**. Ako već
imate alatni okvir, preskočite ovaj korak i upotrijebite njegovu krajnju točku za korištenje.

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

Javni MCP poslužitelj Learn ne treba vjerodajnicu za daljnju vezu. Za zaštićeni poslužitelj
konfigurirajte vezu u Foundryju **vezu** i pozovite je putem `project_connection_id`; nemojte stavljati API
ključ u svojeg agenta. Alatnim okvirima možete upravljati i putem REST API-ja `azd`, ili Foundry Toolkita.

---

## 4. Korištenje alatnog okvira iz agenta

Alatni okvir izlaže **MCP krajnju točku**. Postoje dva načina:

| Uloga | Krajnja točka | Kada se koristi |
|------|----------|-------------|
| **Korisnik alatnog okvira** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Povezivanje agenata. Uvijek poslužuje **zadanu verziju**. |
| **Razvojni inženjer alatnog okvira** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Testiranje određene verzije prije njezina promicanja. |

> **Povežite agente s *korisničkom* krajnjom točkom.** Budući da uvijek poslužuje zadanu verziju, možete
> promicati nove verzije **bez izmjene koda agenta ili ponovne implementacije**.

### Povežite lokalnog agenta

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) upotrebljava `FoundryToolbox`, koji pruža pretpregledno
izdanje `agent-framework-foundry-hosting` paketa. Za razliku od hostanog MCP alata koji poziva usluga modela,
ovaj se adapter izvodi u procesu agenta. Provjeru autentičnosti provodi za **otkrivanje alata i** pozive alata
te preslikava postavke odobrenja za pojedine alate u alatnom okviru u zahtjeve za odobrenje u Agent Frameworku.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Postavite ove varijable u korijenskoj mapi `.env`. Upotrijebite pouzdanu HTTPS krajnju točku vlastitog alatnog okvira:
adapter toj URL adresi šalje Foundry bearer token.

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Najprije provjerite.** Upotrijebite MCP klijent s autentifikacijom i **krajnju točku određene** verzije da biste pregledali nazive alata. Popis potvrđuje otkrivanje, ali ne i pristup nizvodnom servisu: isprobajte
> `tools/list` poziv alata samo za čitanje prije promicanja verzije.
> poziv alata samo za čitanje prije promicanja verzije.

### Pokrenite primjer korištenja

Iz korijenske mape repozitorija:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Otvorite lokalni DevUI URL koji se ispisuje za priključak **8096**. Ako se to od vas zatraži, upotrijebite DevUI token ispisan u
terminalu; namijenjen je samo ovoj lokalnoj sesiji. U gornjem primjeru zatražite „Pretraži Microsoft
Learn i pronađi preduvjete za alatni okvir Foundry.” Pregledajte naziv i argumente alata prije
odobravanja pretraživanja. Ako otkrivanje ili poziv vrati `401` ili `403`, provjerite koji identitet pristupa alatnom okviru i, zasebno, koja veza pristupa njegovoj nizvodnoj usluzi.
koja veza pristupa njegovoj nizvodnoj usluzi.

Da biste provjerili povezivanje u primjeru **bez Azurea**, pokrenite `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Upotrebljava MCP poslužitelj na povratnoj adresi i sintetički token, a ne projekt Foundry.

---

## 5. Upravljanje verzijama: sigurna isporuka izmjena alata

Upravljanje verzijama alatnog okvira daje vam izričitu kontrolu nad time kada izmjene stupaju na snagu:

1. **Izradite** novu verziju alatnog okvira s ažuriranim skupom alata.
2. **Testirajte** je putem krajnje točke određene verzije za (razvojne inženjere) .
3. **Promovirajte** je u `default_version` kada budete spremni.

Svaki agent povezan s **korisničkom** krajnjom točkom automatski preuzima promoviranu verziju — **bez
izmjena koda i ponovne implementacije**. (Prva verzija koju izradite automatski se promiče u zadanu.)

Ovo je ekvivalent upravljanja alatima pristupu implementacije/blue-green: izmjenu provjerite u izolaciji,
a zatim odjednom promijenite zadanu verziju za sve korisnike.

---

## 6. Upravljanje: kako Toolbox poboljšava kontrolu

Toolboxom se **upravlja prema zadanim postavkama**. Poluge upravljanja koje trebate poznavati:

- **RBAC.** Dodijelite ulogu **Foundry User** na projektu alatnog okvira **razvojnom inženjeru** koji
  upravlja verzijama te, za OAuth tijekove, svakom **krajnjem korisniku** čiji se identitet posreduje.
  Prompt agentima također je potrebno dodijeliti tu ulogu identitetu vlastite instance. Za hostane agente
  provjerite zahtjeve za autentifikaciju identiteta pozivatelja i veze; nemojte pretpostavljati
  da se vaše razvojne dozvole prenose na okruženje izvođenja.
- **Centralizirane vjerodajnice.** Vjerodajnice alata pohranjuju se u **vezama**, Foundryja, a ne u kodu agenta
  ili `.env` datotekama. Platforma ih umeće i osvježava tokene tijekom izvođenja.
- **Zaštitne ograde (pravilo RAI).** Priložite imenovano pravilo odgovorne umjetne inteligencije verziji alatnog okvira putem
  `policies.rai_config.rai_policy_name`. Ono se izvršava na **razini alatnog okvira**, neovisno o bilo kojem
  filtru sadržaja na razini modela, provjeravajući ulaze i izlaze alata.
- **Odobravanje MCP-a.** `tools/list` prikazuje pravilo za pojedini alat. Krajnja točka alatnog okvira **ne**
  blokira `tools/call` za `require_approval="always"`: **okruženje izvođenja agenta** mora zaustaviti izvođenje i pričekati
  odluku korisnika prije svakog poziva. Nemojte nadjačavati pravila metapodataka adaptera postavkom „nikad ne zahtijevaj”. Pogledajte
  odluku korisnika prije svakog poziva. Nemojte nadjačavati pravila metapodataka adaptera postavkom „nikad ne zahtijevaj”. Pogledajte [Provođenje odobravanja alata](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Privatno umrežavanje.** Toolbox podržava konfiguracije virtualne mreže za poduzeća koja žele
  zadržati promet unutar svoje mreže.
- **Vidljivost.** Budući da se alati katalogiziraju centralno, napokon dobivate pregled alata koji
  postoje i onih koji ih koriste.

---

## Praktične vježbe

1. **Refaktorirajte Lekciju 4.** Agent iz Lekcije 4 ima tvrdo kodiran MCP alat Microsoft Learn. Skicirajte kako biste
   premjestili taj alat u `agent-tools` alatni okvir i preusmjerili `main.py` na korisničku krajnju točku
   alatnog okvira. Što se mijenja u `main.py`? Što se više ne pohranjuje ondje?
2. **Osmislite promjenu verzije.** Trebate dodati alat Web Search u aktivni alatni okvir koji koristi pet
   agenata. Opišite slijed izrada → testiranje → promicanje i objasnite zašto nijednog od pet agenata
   ne treba ponovno implementirati.
3. **Odaberite identitete za autentifikaciju.** Za hostani agent koji poziva MCP alat temeljen na OAuthu putem
   alatnog okvira navedite koji identiteti trebaju ulogu **Foundry User** i zašto.
4. **Mjesto primjene zaštitne ograde.** Objasnite razliku između filtra sadržaja na razini modela i
   zaštitne ograde alatnog okvira te navedite jedan scenarij u kojemu je posebno potrebna zaštitna ograda alatnog okvira.

---

## Povezano: vještine

Alatni okvir dijeli **alate** (stvari koje agent može pozivati). **Vještina** dijeli **upute** (paket znanja s verzijama koji agent slijedi). [Lekcija 14](../lesson-14-memory-and-skills/README.md) (pretpregleda) uspoređuje ih i pokazuje kako izraditi vještinu i upravljati njezinim verzijama.

---

## Resursi

- [Stvaranje, testiranje i implementacija alatnog okvira u Foundryju](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Katalog alata — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — davatelj usluge Microsoft Foundry (alati)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Pregled zaštitnih ograda](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Početak rada s Foundryjem u VS Codeu (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Pregled usluge Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt agenti u usluzi Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Korištenje okruženja Microsoft Copilot s prompt agentima (pretpregleda)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Najava okruženja Microsoft Copilot i otpornost hostanih agenata](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti koje pokreće okruženje Microsoft Copilot u Copilot Studiju](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Usporedite deklarativne agente i agente prilagođenog mehanizma za Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integracija Microsoft Agent Frameworka s Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Prethodno:** [Lekcija 5 — Agenti s hostingom za produkciju](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Sljedeće:** [Lekcija 7 — Više agenata i A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
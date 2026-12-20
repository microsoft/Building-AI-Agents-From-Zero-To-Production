# Lekcia 1: Návrh AI agentov

V tejto lekcii navrhnete asistenta pre vývojára počas jeho prvého týždňa v práci. Vyberiete typ agenta, rozhodnete, kto bude riadiť smerovanie medzi špecialistami, a priradíte každú úlohu pri zaškoľovaní k potrebným nástrojom a údajom.

> **Skôr než začnete kurz.** Táto prvá lekcia je koncepčná — nemusíte spúšťať žiadny kód.
> Od [Lekcie 2](../lesson-2-agent-development/README.md) budete potrebovať: predplatné **Azure
> s prístupom k** službe **Microsoft Foundry**, nasadený **`gpt-5.1` model**
> (`gpt-5-codex` na programovacie úlohy), **Python 3.12+**, a **Azure CLI**
> (`az login`). Úplný [zoznam potrebných vecí](../README.md#what-you-need) a odkazy nájdete v súbore README kurzu, kde je uvedený
> zoznam a odkazy.

## Čo sú AI agenti?

![Čo sú AI agenti?](../../../translated_images/sk/what-are-ai-agents.47a544a1d03481ab.webp)

Agent používa model a pokyny na rozhodovanie o tom, ako vykonať úlohu. Napríklad keď sa nový zamestnanec opýta „Kto vedie môj tím?“, zamestnanecký agent by mal vyhľadať odpoveď, nie hádať.

- **Model a pokyny:** Model interpretuje požiadavku; jeho pokyny vysvetľujú, akú má úlohu a kedy má nahliadnuť do adresára.
- **Nástroje:** Nástroj umožňuje agentovi vykonať niečo mimo modelu, napríklad prehľadať súbor alebo sa prostredníctvom rozhrania API opýtať na otvorené problémy.
- **Stav konverzácie:** Stav uchováva kontext medzi jednotlivými ťahmi konverzácie. Zapamätanie informácií medzi samostatnými konverzáciami si vyžaduje explicitný návrh ukladania a načítavania; nedeje sa automaticky.

## Výber typu agenta

Pred výberom nástrojov sa rozhodnite, akú časť agenta potrebujete spravovať. Microsoft opisuje typy agentov
v rámci jednotlivých platforiem, takže prompt agent v Foundry a deklaratívny agent Microsoft 365
nie sú zameniteľné názvy. Začnite touto otázkou z pohľadu produkčného nasadenia: **kto vlastní orchestráciu
a runtime — Microsoft alebo vy?** Orchestrácia je logika, ktorá vyberá ďalšie volanie modelu,
nástroj, špecialistu alebo krok schválenia. Spravované hosťovanie neznamená nevyhnutne, že túto
logiku vlastní Microsoft: hosťovaný agent spúšťa váš kód v infraštruktúre spravovanej službou Foundry.

### Začnite platformou a hranicou vlastníctva

Pomocou tohto prehľadu priraďte mieru kontroly svojmu scenáru zaškoľovania namiesto toho, aby ste
si automaticky vybrali najflexibilnejšiu možnosť.

| Platforma a možnosť | Čo poskytujete | Kto vlastní orchestráciu a vykonávanie? | Vyberte, keď |
|---|---|---|---|
| **Foundry Agent Service: prompt agent** | Model, pokyny a podporované nástroje uložené ako verzovaná konfigurácia | Foundry spúšťa agenta a koordinuje jeho model a nástroje; vy ho voláte prostredníctvom Responses API | Na úlohu stačia pokyny a podporované nástroje, bez vlastného kódu runtime |
| **Foundry Agent Service: hlasový prompt agent** | Konfiguráciu hlasového agenta | Orchestráciu spravuje Foundry; klienti sa pripájajú prostredníctvom Voice Live | Potrebujete hlasovú interakciu v reálnom čase bez hosťovania orchestrácie hlasu |
| **Foundry Agent Service: hosťovaný agent** | Váš kód a framework zabalené do kontajnera | Vlastníte logiku aplikácie; Foundry poskytuje koncový bod, identitu, škálovanie, relácie a pozorovateľnosť | Potrebujete vlastnú orchestráciu, middleware, stav, vetvenie, schvaľovanie človekom alebo toky viacerých agentov |
| **Microsoft 365 Copilot: deklaratívny agent** | Pokyny, znalosti a akcie | Copilot poskytuje svoj orchestrátor a modely bez potreby hosťovať ďalší engine | Chcete rozšíriť Copilot v rámci jeho existujúcej orchestrácie a ovládacích prvkov Microsoft 365 |
| **Microsoft 365 Copilot: agent s vlastným enginom** | Vaše modely a orchestrácia | Vlastníte engine a zabezpečujete jeho hosťovanie mimo Microsoft 365 | Potrebujete zložité alebo autonómne pracovné postupy či spoluprácu medzi agentmi |

Tento kurz používa **Microsoft Foundry**. Hosťovaný agent môže používať Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK alebo iný framework; kontajner predstavuje hranicu nasadenia,
nie požiadavku používať konkrétnu knižnicu na orchestráciu. Odolnosť hosťovaných agentov pri dlhom
behu sa stala všeobecne dostupnou **28. októbra 2026**. Táto dostupnosť automaticky nezabezpečí odolnosť každej
aplikácie: pri návrhu počítajte s obnovou a ošetrením duplicitných akcií.

Priame volanie **Responses API** je ďalšou možnosťou, keď vaša aplikácia vlastní definíciu a nepotrebuje uložený prostriedok agenta.
Nezamieňajte si tento postup s nasadením verzovaného prompt agenta alebo hosťovanej aplikácie.
Deklaratívne pracovné postupy Foundry vo verzii (preview) boli vyradené
k **1. decembru 2026**; pre nové vlastné pracovné postupy používajte orchestráciu založenú na kóde s Microsoft
Agent Framework v hosťovanom agentovi.

### Považujte Microsoft Copilot harness za voľbu runtime

Microsoft Copilot harness **Microsoft Copilot harness** poskytuje agentovú slučku spravovanú spoločnosťou Microsoft. Počas
priebehu práce vyberá jednotlivé kroky, volá nástroje, používa opakovane využiteľné zručnosti, pracuje so súbormi v izolovanom prostredí a
deleguje ohraničenú prácu na vstavaných podagentov. Nejde o štvrtý typ agenta Foundry.

Vo Foundry prešiel harness do **verejnej ukážkovej verzie 28. októbra 2026**. Vyberte ho pre
**prompt agenta** ktorý potrebuje viacstupňovú prácu s nástrojmi, zručnosťami, súbormi alebo príkazmi bez toho, aby váš
tím musel spravovať slučku. Prostriedok zostáva prompt agentom, ktorý sa volá cez koncový bod
Responses API špecifický pre agenta. Medzi jeho funkcie patria nástroje na prácu so súborovým systémom, shellom, načítavanie z webu a podagentmi,
zručnosti zabalené do priečinkov `SKILL.md` a kompatibilné nástroje MCP. Každá konverzácia má samostatný
izolovaný pracovný priestor.

> **Dôležitý bod:** Vo Foundry vyberte Microsoft Copilot harness **(vo verzii preview)** iba pri
> vytváraní agenta; prepnutie existujúceho agenta nie je podporované. Použitie vlastného modelu nie je
> s týmto runtime podporované. Microsoft neodporúča používať túto ukážkovú verziu v produkcii.

Porovnajte tieto dva runtime v [laboratórnom cvičení s uloženým agentom](../lesson-2-agent-development/saved-agents/README.md):
Najprv požiadajte predvoleného prompt agenta o vytvorenie kontrolného zoznamu, potom požiadajte harness, aby ho uložil a prečítal v nasledujúcom ťahu.

Copilot Studio ponúka Microsoft Copilot harness popri svojom štandardnom harness.
Tvorba pomocou prirodzeného jazyka **(vo verzii preview)** nahrádza explicitnú tvorbu tém; zručnosti nahrádzajú
nástroje promptu a hooks nahrádzajú témy pre správanie počas životného cyklu. Súčasťou sú natívny Code
Interpreter a pamäť **(vo verzii preview)**, s účtovaním podľa používania v rámci **Copilot Credits**.
Ukážková verzia inovácie v **(preview)** službe Studio dokáže vytvoriť nového agenta harness zo štandardného agenta; nepredpokladajte, že
obmedzenia výberu vo Foundry platia rovnako na všetkých platformách.

### Rozhodnutia pre produkciu posudzujte samostatne

Keď postačuje podporované správanie, vyberte slučku spravovanú spoločnosťou Microsoft. Keď potrebujete vlastniť framework, orchestráciu, middleware, závislosti alebo model procesu, vyberte hosťovaného agenta.
Keď potrebujete vlastniť framework, orchestráciu, middleware, závislosti alebo model procesu, vyberte hosťovaného agenta.
V oboch prípadoch pred nasadením skontrolujte identity, povolenia nástrojov, hranice schvaľovania, trasovanie a náklady. Spravovaný runtime vás nezbavuje zodpovednosti za činnosť vašich nástrojov.
Spravovaný runtime vás nezbavuje zodpovednosti za činnosť vašich nástrojov.

Deklaratívne agenty pre používateľov Microsoft 365 preberajú zabezpečenie, súlad s predpismi a
kontrolné mechanizmy zodpovednej AI služby Microsoft 365. Agenty s vlastným enginom vám poskytujú kontrolu, no zodpovednosť za zabezpečenie a súlad vášho enginu zostáva na vás. Agenty Foundry možno tiež publikovať do
služieb Microsoft Teams a Microsoft 365 Copilot: miesto, kde sa používatelia stretávajú s agentom, neurčuje, kto vlastní jeho engine.
miesto, kde sa používatelia stretávajú s agentom, neurčuje, kto vlastní jeho engine.

> **Dôležitý bod:** Chcete, aby rozhodovaciu slučku spravoval Microsoft? Vyberte deklaratívneho agenta alebo prompt
> agenta Foundry; zvážte Copilot harness **(vo verzii preview)** vo Foundry až po prijatí podmienok
> ukážkovej verzie. Potrebujete vlastniť túto slučku? Vyberte agenta s vlastným enginom alebo hosťovaného agenta Foundry.

### Prečo tento kurz používa hosťovaného agenta

Váš agent na zaškoľovanie vývojárov zahŕňa zodpovednosti **vyhľadávania zamestnancov**, **odporúčania úloh** a
**programovacieho asistenta** . Microsoft Agent Framework vám umožňuje vlastniť ich smerovanie,
odovzdávanie úloh a orchestráciu viacerých agentov namiesto závislosti od pevne stanovenej spravovanej slučky. **Preto
Lekcia 4 nasadzuje hosťovaného agenta.** Toto nasadenie zámerne začína jedným agentom, ktorý používa nástroje a pokrýva vyhľadávanie zamestnancov, vzdelávanie a programovanie, nie celý pracovný postup špecialistov; Lekcie 2–3
učia odovzdávanie úloh a Lekcia 7 pridáva agentov prepojených v sieti. Hosťovaný agent zachováva možnosť prejsť k vlastnej orchestrácii bez toho,
aby ste museli sami spravovať infraštruktúru hosťovania.
aby ste museli sami spravovať infraštruktúru hosťovania.

## Náš prípad použitia AI agenta

![Čo vytvárame?](../../../translated_images/sk/what-are-we-building.1ff3b9a752eb8570.webp)

V tomto kurze vytvoríme aplikáciu s AI agentom, ktorá pomáha novým vývojárom začleniť sa do nášho tímu pre vývoj AI agentov!

Pred samotným vývojom je prvým krokom k vytvoreniu úspešnej aplikácie s AI agentom definovať jasné scenáre, ktoré opisujú, ako očakávame, že budú používatelia s našimi AI agentmi pracovať.

V tejto aplikácii sa budeme venovať týmto scenárom:

**Scenár 1**:  Do našej organizácie nastúpi nový zamestnanec a chce sa dozvedieť viac o tíme, do ktorého nastúpil, a o tom, ako sa s jeho členmi spojiť.

**Scenár 2:** Nový zamestnanec chce vedieť, akú prvú úlohu by bolo najlepšie začať riešiť.

**Scenár 3:** Nový zamestnanec chce nájsť vzdelávacie zdroje a ukážky kódu, ktoré mu pomôžu začať pracovať na tejto úlohe.

## Identifikácia nástrojov a služieb

Keď už máme vytvorené tieto scenáre, ďalším krokom je priradiť k nim nástroje a služby, ktoré budú naši AI agenti potrebovať na splnenie úloh.

Tento proces patrí do oblasti inžinierstva kontextu, pretože sa zameriame na to, aby naši AI agenti mali v správnom čase k dispozícii správny kontext na dokončenie úloh.

Prejdime jednotlivé scenáre a navrhnime agentov správnym spôsobom tak, že uvedieme úlohu, nástroje a požadované výsledky každého agenta.

![Návrh agentov](../../../translated_images/sk/agent-design.07edb7ae37f47803.webp)

### Scenár 1 – Agent na vyhľadávanie zamestnancov

**Úloha** -   Odpovedať na otázky o zamestnancoch organizácie, napríklad o dátume nástupu, súčasnom tíme, pracovisku a poslednej pozícii.

**Nástroje** - Úložisko s aktuálnym zoznamom zamestnancov a organizačnou schémou

**Výsledky** - Schopnosť načítať informácie z úložiska a odpovedať na všeobecné otázky o organizácii a konkrétne otázky o zamestnancoch.

### Scenár 2 – Agent na odporúčanie úloh

**Úloha** - Na základe skúseností nového zamestnanca s vývojom navrhnúť 1 až 3 problémy, na ktorých môže pracovať.

**Nástroje** - Server GitHub MCP na získanie otvorených problémov a vytvorenie profilu vývojára

**Výsledky** - Priradiť nedávne verejne viditeľné commity vývojára k otvoreným problémom v úložisku, ktoré určí. Ak dostupná história nestačí na vytvorenie odporúčania, vysvetliť, čo chýba.

### Scenár 3 – Agent programovacieho asistenta

**Úloha** - Na základe otvorených problémov odporúčaných agentom „Odporúčanie úloh“ vyhľadať a poskytnúť zdroje a vytvoriť úryvky kódu, ktoré zamestnancovi pomôžu.

**Nástroje** - Microsoft Learn MCP na vyhľadávanie zdrojov; programovací model na vytváranie vlastných úryvkov kódu.

**Výsledky** - Ak požiadate o ďalšiu pomoc s programovaním, pracovný postup použije Microsoft Learn MCP na
vyhľadanie zdrojov a potom odovzdá úlohu programovaciemu agentovi, ktorý vytvorí úryvky s vysvetleniami.
Dodaná programovacia ukážka generuje kód pomocou modelu; tento kód nespúšťa v Code
Interpreter.

## Návrh architektúry našej aplikácie agenta

Keď už sme definovali jednotlivých agentov, vytvorme diagram architektúry, ktorý nám pomôže pochopiť, ako budú jednotliví agenti spolupracovať alebo pracovať samostatne podľa úlohy:

![Architektúra agenta](../../../translated_images/sk/agent-architecture.4fd5efa371e77a3c.webp)

V Lekcii 2 funguje odporúčací nástroj úloh GitHub samostatne. Ak chcete pomoc s prieskumom alebo programovaním, skopírujte odporúčaný problém do pracovného postupu zaškoľovania. Samotný pracovný postup smeruje úlohy medzi špecialistami na zamestnancov, vzdelávanie a programovanie.

## Ďalšie kroky

Teraz, keď sme navrhli jednotlivých agentov aj náš agentový systém, prejdime k ďalšej lekcii, v ktorej budeme vyvíjať jednotlivých agentov!

## Zdroje

- [Prehľad Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt agenty v Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Používanie Microsoft Copilot harness s prompt agentmi (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Oznámenie Microsoft Copilot harness a odolnosť hosťovaných agentov](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenty využívajúce Microsoft Copilot harness v Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Porovnanie deklaratívnych agentov a agentov s vlastným enginom pre Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrácia Microsoft Agent Framework so službou Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Vyradenie deklaratívnych pracovných postupov Foundry a migrácia](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Odolnosť hosťovaných agentov s dlhým behom](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Ďalej:** [Lekcia 2 — Vývoj agentov](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
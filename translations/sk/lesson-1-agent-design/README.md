# Lekcia 1: Návrh AI agentov

V tejto lekcii navrhnete asistenta pre vývojára počas jeho prvého týždňa v práci. Vyberiete typ agenta, rozhodnete, kto bude zodpovedať za smerovanie medzi špecialistami, a ku každej úlohe pri zaškoľovaní priradíte potrebné nástroje a údaje.

> **Pred začiatkom kurzu.** Táto prvá lekcia je koncepčná — nebudete v nej spúšťať žiadny kód.
> Od [Lekcie 2](../lesson-2-agent-development/README.md) ďalej budete potrebovať: **Azure
> predplatné** s prístupom k **Microsoft Foundry**, nasadený **`gpt-5.1` model**
> (`gpt-5-codex` na úlohy programovania), **Python 3.12+**, a **Azure CLI**
> (`az login`). Úplný zoznam a odkazy nájdete v časti [Čo potrebujete](../README.md#what-you-need) v súbore README kurzu.
> Pozrite si zoznam a odkazy.

## Čo sú AI agenti?

![Čo sú AI agenti?](../../../translated_images/sk/what-are-ai-agents.47a544a1d03481ab.webp)

Agent používa model a pokyny na rozhodovanie o tom, ako vykonať úlohu. Keď sa napríklad nový zamestnanec opýta „Kto vedie môj tím?“, agent pre zamestnancov by mal odpoveď vyhľadať, nie hádať.

- **Model a pokyny:** Model interpretuje požiadavku; pokyny vysvetľujú jeho úlohu a kedy má nahliadnuť do adresára.
- **Nástroje:** Nástroj umožňuje agentovi vykonávať činnosti mimo modelu, napríklad vyhľadávať v súbore alebo požiadať rozhranie API o zoznam otvorených problémov.
- **Stav konverzácie:** Stav uchováva kontext medzi jednotlivými ťahmi konverzácie. Zapamätanie informácií medzi samostatnými konverzáciami si vyžaduje výslovný návrh ukladania a načítavania; neprebieha automaticky.

## Výber typu agenta

Pred výberom nástrojov sa rozhodnite, akú časť agenta potrebujete spravovať sami. Microsoft opisuje typy agentov
v rámci jednotlivých platforiem, takže agent promptov vo Foundry a deklaratívny agent Microsoft 365
nie sú zameniteľné názvy. Najprv si položte otázku z hľadiska produkčného nasadenia: **kto zodpovedá za orchestráciu
a behové prostredie — Microsoft alebo vy?** Orchestrácia je logika, ktorá vyberá ďalšie volanie modelu,
nástroj, špecialistu alebo krok schválenia. Spravované hosťovanie neznamená nevyhnutne, že Microsoft vlastní túto
logiku: hosťovaný agent spúšťa váš kód v infraštruktúre spravovanej službou Foundry.

### Začnite platformou a hranicou zodpovednosti

Pomocou tohto prehľadu priraďte mieru kontroly svojmu scenáru zaškoľovania namiesto toho, aby ste
automaticky vybrali najflexibilnejšiu možnosť.

| Platforma a možnosť | Čo poskytujete | Kto zodpovedá za orchestráciu a vykonávanie? | Vyberte, keď |
|---|---|---|---|
| **Foundry Agent Service: agent promptov** | Model, pokyny a podporované nástroje uložené ako verzovaná konfigurácia | Foundry spúšťa agenta a koordinuje jeho model a nástroje; voláte ho prostredníctvom rozhrania Responses API | Na úlohu stačia pokyny a podporované nástroje bez vlastného kódu behového prostredia |
| **Foundry Agent Service: agent promptov s hlasovým ovládaním** | Konfiguráciu hlasového agenta | Foundry spravuje orchestráciu; klienti sa pripájajú prostredníctvom Voice Live | Potrebujete hlasovú interakciu v reálnom čase bez hosťovania hlasovej orchestrácie |
| **Foundry Agent Service: hosťovaný agent** | Váš kód a framework zabalené ako kontajner | Zodpovedáte za logiku aplikácie; Foundry poskytuje koncový bod, identitu, škálovanie, relácie a pozorovateľnosť | Potrebujete vlastnú orchestráciu, middleware, stav, vetvenie, schvaľovanie človekom alebo pracovné postupy s viacerými agentmi |
| **Microsoft 365 Copilot: deklaratívny agent** | Pokyny, znalosti a akcie | Copilot poskytuje svoj orchestrátor a modely bez potreby hosťovať ďalší mechanizmus | Chcete rozšíriť Copilot v rámci jeho existujúcej orchestrácie a ovládacích prvkov Microsoft 365 |
| **Microsoft 365 Copilot: agent s vlastným mechanizmom** | Vaše modely a orchestrácia | Zodpovedáte za mechanizmus a zabezpečujete hosťovanie mimo Microsoft 365 | Potrebujete zložité alebo autonómne pracovné postupy či spoluprácu agentov medzi sebou |

Tento kurz používa **Microsoft Foundry**. Hosťovaný agent môže používať Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK alebo iný framework; hranicou nasadenia je kontajner,
nie požiadavka používať konkrétnu knižnicu na orchestráciu. Odolnosť hosťovaných agentov pri dlhodobom
behu je všeobecne dostupná od **28. októbra 2026**. Táto dostupnosť automaticky nezaručuje odolnosť každej
aplikácie: do návrhu zahrňte obnovu a spracovanie duplicitných akcií.

Priame volanie rozhrania **Responses API** je ďalšou možnosťou, keď vaša aplikácia spravuje
definíciu a nepotrebuje uložený prostriedok agenta. Nezamieňajte si tento vzor s nasadením
verziovaného agenta promptov alebo hosťovanej aplikácie. Deklaratívne pracovné postupy Foundry vo verzii (preview) boli ukončené
k **1. decembru 2026**; pri vytváraní nových vlastných pracovných postupov používajte orchestráciu založenú na kóde s frameworkom Microsoft
Agent Framework v hosťovanom agentovi.

### Vnímajte prostredie Microsoft Copilot harness ako voľbu behového prostredia

Prostredie **Microsoft Copilot harness** poskytuje cyklus agenta spravovaný Microsoftom. Podľa priebehu
práce vyberá ďalšie kroky, volá nástroje, používa opakovane využiteľné zručnosti, pracuje so súbormi v izolovanom prostredí a
deleguje ohraničené úlohy vstavaným podagentom. Nejde o štvrtý typ agenta Foundry.

Vo Foundry vstúpilo prostredie **28. októbra 2026 do verejnej verzie Preview**. Vyberte ho pre
**agenta promptov** ktorý potrebuje vykonávať viacstupňové úlohy s nástrojmi, zručnosťami, súbormi alebo príkazmi bez toho, aby váš
tím musel spravovať cyklus. Prostriedok zostáva agentom promptov, ktorý sa volá prostredníctvom koncového bodu Responses API špecifického pre daného agenta. Medzi jeho možnosti patria nástroje na prácu so súborovým systémom, shellom, načítavanie z webu a podagentmi,
zručnosti zabalené do
priečinkov a kompatibilné nástroje MCP. Každá konverzácia má `SKILL.md` samostatný pracovný priestor v izolovanom prostredí.
Každá konverzácia má samostatný pracovný priestor v izolovanom prostredí.

> **Kľúčový bod:** Vo Foundry vyberte prostredie Microsoft Copilot harness **(Preview)** iba vtedy, keď
> vytvárate agenta; prepnutie existujúceho agenta nie je podporované. Použitie vlastného modelu nie je
> v tomto behovom prostredí podporované. Microsoft neodporúča používať verziu Preview v produkcii.

Porovnajte obe behové prostredia v [laboratórnom cvičení s uloženým agentom](../lesson-2-agent-development/saved-agents/README.md):
Najprv požiadajte predvoleného agenta promptov o kontrolný zoznam, potom požiadajte prostredie harness, aby ho uložilo a prečítalo pri ďalšom ťahu.

Copilot Studio ponúka prostredie Microsoft Copilot harness popri svojom štandardnom prostredí harness.
Tvorba v prirodzenom jazyku **(Preview)** nahrádza explicitnú tvorbu tém; zručnosti nahrádzajú
nástroje promptov a hooky nahrádzajú témy na správanie v jednotlivých fázach životného cyklu. Súčasťou je natívny Code
Interpreter a pamäť **(Preview)**, s účtovaním podľa využitia v rámci **Copilot Credits**.
Preview funkcie inovácie **(Preview)** môže vytvoriť nového agenta harness zo štandardného agenta; nepredpokladajte, že
obmedzenia výberu vo Foundry platia rovnako na všetkých platformách.

### Rozhodnutia o produkcii posudzujte samostatne

Vyberte cyklus spravovaný Microsoftom, keď vám postačujú podporované funkcie. Vyberte hosťovaného agenta,
keď potrebujete spravovať framework, orchestráciu, middleware, závislosti alebo procesný model.
V oboch prípadoch pred nasadením skontrolujte identity, povolenia nástrojov, hranice schvaľovania, sledovanie a náklady.
Spravované behové prostredie vás nezbavuje zodpovednosti za činnosti vašich nástrojov.

Deklaratívne agenty pre používateľov Microsoft 365 dedia bezpečnostné, súladové a
zodpovedné postupy umelej inteligencie Microsoft 365. Agenti s vlastným mechanizmom vám dávajú kontrolu, no zodpovednosť za bezpečnosť
a súlad vášho mechanizmu zostáva na vás. Agenti Foundry sa dajú publikovať aj do aplikácií Microsoft
Teams a Microsoft 365 Copilot: to, kde sa používatelia stretnú s agentom, neurčuje, kto zodpovedá za jeho mechanizmus.

> **Kľúčový bod:** Chcete, aby rozhodovací cyklus spravoval Microsoft? Vyberte deklaratívneho agenta alebo agenta promptov
> vo Foundry; prostredie Copilot harness **(Preview)** vo Foundry zvážte až po prijatí podmienok verzie
> Preview. Potrebujete spravovať tento cyklus sami? Vyberte agenta s vlastným mechanizmom alebo hosťovaného agenta Foundry.

### Prečo tento kurz používa hosťovaného agenta

Váš agent na zaškoľovanie vývojárov zastrešuje zodpovednosti za **vyhľadávanie zamestnancov**, **odporúčanie úloh** a
**programovacieho asistenta. Pomocou Microsoft Agent Framework môžete sami spravovať smerovanie,** odovzdávanie úloh a orchestráciu viacerých agentov namiesto spoliehania sa na pevne daný spravovaný cyklus.
Toto je **dôvod, prečo sa v lekcii 4 nasadzuje hosťovaný agent
Toto nasadenie zámerne začína jedným agentom, ktorý používa nástroje.** na vyhľadávanie zamestnancov, vzdelávanie a programovanie, nie úplným pracovným postupom so špecialistami; lekcie 2–3
učia odovzdávanie úloh a lekcia 7 pridáva prepojených partnerov. Hosťovaný agent umožňuje pokračovať k vlastnej
orchestrácii bez toho, aby ste museli sami spravovať hostingovú infraštruktúru.
Hosťovaný agent vám umožňuje pokračovať k vlastnej orchestrácii bez toho, aby ste sami spravovali hostingovú infraštruktúru.

## Náš prípad použitia AI agenta

![Čo vytvárame?](../../../translated_images/sk/what-are-we-building.1ff3b9a752eb8570.webp)

V tomto kurze vytvoríme aplikáciu AI agenta, ktorá pomôže novým vývojárom začleniť sa do nášho tímu vývoja AI agentov!

Pred samotným vývojom je prvým krokom k vytvoreniu úspešnej aplikácie AI agenta jasné vymedzenie scenárov, podľa ktorých očakávame, že používatelia budú s našimi AI agentmi pracovať.

V tejto aplikácii sa budeme venovať týmto scenárom:

**Scenár 1**:  Do našej organizácie nastúpi nový zamestnanec a chce sa dozvedieť viac o tíme, do ktorého nastúpil, a o tom, ako sa s jeho členmi spojiť.

**Scenár 2:** Nový zamestnanec chce vedieť, na ktorej úlohe by mal začať pracovať ako prvej.

**Scenár 3:** Nový zamestnanec chce zhromaždiť vzdelávacie zdroje a ukážky kódu, ktoré mu pomôžu začať s plnením tejto úlohy.

## Identifikácia nástrojov a služieb

Teraz, keď sme vytvorili tieto scenáre, je ďalším krokom priradiť k nim nástroje a služby, ktoré budú naši AI agenti potrebovať na splnenie týchto úloh.

Tento proces patrí do oblasti kontextového inžinierstva, pretože sa zameriame na to, aby naši AI agenti mali v správnom čase k dispozícii správny kontext na splnenie úloh.

Prejdime si scenáre jednotlivo a navrhnime agentov tak, že pri každom uvedieme jeho úlohu, nástroje a požadované výsledky.

![Návrh agentov](../../../translated_images/sk/agent-design.07edb7ae37f47803.webp)

### Scenár 1 – Agent na vyhľadávanie zamestnancov

**Úloha** -   Odpovedať na otázky o zamestnancoch organizácie, napríklad o dátume nástupu, aktuálnom tíme, lokalite a poslednej pracovnej pozícii.

**Nástroje** - Úložisko aktuálneho zoznamu zamestnancov a organizačnej schémy

**Výsledky** - Schopnosť načítať informácie z úložiska a odpovedať na všeobecné otázky o organizácii aj konkrétne otázky o zamestnancoch.

### Scenár 2 – Agent na odporúčanie úloh

**Úloha** - Na základe skúseností nového zamestnanca s vývojom navrhnúť 1 až 3 problémy, na ktorých by mohol pracovať.

**Nástroje** - Server GitHub MCP na získanie otvorených problémov a vytvorenie profilu vývojára

**Výsledky** - Priradiť nedávne verejne dostupné commity vývojára k otvoreným problémom v zadanom úložisku. Ak je dostupná história príliš krátka na vytvorenie odporúčania, vysvetliť, aké informácie chýbajú.

### Scenár 3 – Agent programovacieho asistenta

**Úloha** - Na základe otvorených problémov odporučených agentom „Odporúčanie úloh“ vyhľadať a poskytnúť zdroje a vytvoriť úryvky kódu, ktoré zamestnancovi pomôžu.

**Nástroje** - Microsoft Learn MCP na vyhľadanie zdrojov; programovací model na vytváranie vlastných úryvkov kódu.

**Výsledky** - Ak požiadate o ďalšiu pomoc s programovaním, pracovný postup použije Microsoft Learn MCP na
vyhľadanie zdrojov a potom odovzdá úlohu agentovi programovania, ktorý vytvorí úryvky s vysvetleniami.
Dodaná ukážka programovania vytvára kód pomocou modelu; nespúšťa ho v Code
Interpreter.

## Návrh architektúry našej aplikácie agentov

Teraz, keď sme definovali jednotlivých agentov, vytvorme diagram architektúry, ktorý nám pomôže pochopiť, ako budú jednotliví agenti spolupracovať aj fungovať samostatne v závislosti od úlohy:

![Architektúra agentov](../../../translated_images/sk/agent-architecture.4fd5efa371e77a3c.webp)

V lekcii 2 funguje odporúčateľ úloh GitHub samostatne. Ak chcete pomôcť s preskúmaním alebo implementáciou odporúčaného problému, skopírujte ho do pracovného postupu zaškoľovania. Samotný pracovný postup smeruje úlohy medzi špecialistami na zamestnancov, vzdelávanie a programovanie.

## Ďalšie kroky

Teraz, keď sme navrhli jednotlivých agentov aj náš agentový systém, prejdime na ďalšiu lekciu, kde budeme jednotlivých agentov vyvíjať.!

## Zdroje

- [Prehľad služby Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti promptov v službe Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Používanie prostredia Microsoft Copilot harness s agentmi promptov (Preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Oznámenie o Microsoft Copilot harness a odolnosti hosťovaných agentov](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti v Copilot Studio využívajúci Microsoft Copilot harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Porovnanie deklaratívnych agentov a agentov s vlastným mechanizmom pre Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrácia Microsoft Agent Framework so službou Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Ukončenie podpory deklaratívnych pracovných postupov Foundry a migrácia](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Odolnosť dlhodobo bežiacich hosťovaných agentov](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Ďalej:** [Lekcia 2 — Vývoj agentov](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
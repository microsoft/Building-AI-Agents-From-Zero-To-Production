# Lekce 1: Návrh AI agenta

V této lekci navrhnete asistenta pro první týden vývojáře v práci. Vyberete typ agenta, rozhodnete, kdo řídí předávání úkolů mezi specialisty, a každému úkolu souvisejícímu se zapracováním přiřadíte potřebné nástroje a data.

> **Než začnete s kurzem.** Tato první lekce je koncepční – neobsahuje žádný kód ke spuštění.
> Od [lekce 2](../lesson-2-agent-development/README.md) budete potřebovat: **Azure
> předplatné** s přístupem k **Microsoft Foundry**, nasazený **`gpt-5.1` model**
> (`gpt-5-codex` pro úkoly související s kódem), **Python 3.12+**, a **Azure CLI**
> (`az login`). Úplný [seznam požadavků](../README.md#what-you-need) a odkazy najdete v souboru README
> kurzu.

## Co jsou AI agenti?

![Co jsou AI agenti?](../../../translated_images/cs/what-are-ai-agents.47a544a1d03481ab.webp)

Agent používá model a instrukce k rozhodování, jak provést úkol. Když se například nový zaměstnanec zeptá „Kdo vede můj tým?“, zaměstnanecký agent by měl odpověď vyhledat, nikoli hádat.

- **Model a instrukce:** Model interpretuje požadavek; instrukce vysvětlují jeho úlohu a určují, kdy má nahlédnout do adresáře.
- **Nástroje:** Nástroj umožňuje agentovi provádět činnosti mimo model, například prohledat soubor nebo požádat API o otevřené úkoly.
- **Stav konverzace:** Stav přenáší kontext mezi jednotlivými tahy. Zapamatování informací napříč samostatnými konverzacemi vyžaduje výslovně navržené ukládání a načítání; neděje se automaticky.

## Výběr typu agenta

Než vyberete nástroje, rozhodněte, za jakou část agenta chcete odpovídat. Microsoft popisuje typy
agentů v rámci jednotlivých platforem, takže prompt agent ve Foundry a deklarativní agent v Microsoft 365
nejsou zaměnitelné pojmy. Začněte touto otázkou pro produkční nasazení: **kdo odpovídá za orchestraci
a běhové prostředí – Microsoft, nebo vy?** Orchestrace je logika, která vybírá další volání modelu,
nástroj, specialistu nebo schvalovací krok. Spravovaný hosting nutně neznamená, že za tuto
logiku odpovídá Microsoft: hostovaný agent spouští váš kód na infrastruktuře spravované Foundry.

### Začněte platformou a rozdělením odpovědnosti

Pomocí tohoto přehledu vyberte míru kontroly odpovídající vašemu scénáři zapracování,
místo abyste automaticky zvolili nejflexibilnější možnost.

| Platforma a možnost | Co poskytujete vy | Kdo odpovídá za orchestraci a provádění? | Kdy ji zvolit |
|---|---|---|---|
| **Foundry Agent Service: prompt agent** | Model, instrukce a podporované nástroje uložené jako verzovaná konfigurace | Foundry spouští agenta a koordinuje jeho model a nástroje; vy jej voláte prostřednictvím Responses API | Instrukce a podporované nástroje stačí k provedení úkolu bez vlastního kódu běhového prostředí |
| **Foundry Agent Service: hlasový prompt agent** | Konfiguraci hlasového agenta | Foundry spravuje orchestraci; klienti se připojují přes Voice Live | Potřebujete hlasovou interakci v reálném čase bez hostování hlasové orchestrace |
| **Foundry Agent Service: hostovaný agent** | Váš kód a framework zabalené do kontejneru | Odpovídáte za logiku aplikace; Foundry poskytuje koncový bod, identitu, škálování, relace a observabilitu | Potřebujete vlastní orchestraci, middleware, stav, větvení, schvalování člověkem nebo postupy s více agenty |
| **Microsoft 365 Copilot: deklarativní agent** | Instrukce, znalosti a akce | Copilot poskytuje vlastní orchestrátor a modely bez dalšího hostování enginu | Chcete rozšířit Copilot v rámci jeho stávající orchestrace a kontrolních mechanismů Microsoft 365 |
| **Microsoft 365 Copilot: agent s vlastním enginem** | Vaše modely a orchestraci | Odpovídáte za engine a zajišťujete hosting mimo Microsoft 365 | Potřebujete složité nebo autonomní pracovní postupy či spolupráci mezi agenty |

Tento kurz používá **Microsoft Foundry**. Hostovaný agent může používat Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK nebo jiný framework; kontejner vymezuje hranici nasazení,
nikoli požadavek na použití konkrétní knihovny pro orchestraci. Odolnost dlouho běžících
hostovaných agentů je obecně dostupná od **28. října 2026**. Tato dostupnost však automaticky nezajišťuje
odolnost každé aplikace: při návrhu počítejte s obnovou a řešením duplicitních akcí.

Další možností je **přímé volání Responses API** když vaše aplikace spravuje
definici a nepotřebuje uložený prostředek agenta. Nezaměňujte tento způsob s nasazením
verzovaného prompt agenta nebo hostované aplikace. Deklarativní pracovní postupy Foundry (předběžná verze) byly vyřazeny
dne **1. prosince 2026**; pro nové vlastní pracovní postupy používejte orchestraci založenou na kódu s Microsoft
Agent Framework v hostovaném agentovi.

### Microsoft Copilot harness jako volba běhového prostředí

Systém **Microsoft Copilot harness** poskytuje smyčku agenta spravovanou Microsoftem. Podle průběhu
práce vybírá kroky, volá nástroje, používá opakovaně použitelné dovednosti, pracuje se soubory v sandboxu a
předává vymezené úkoly vestavěným podřízeným agentům. Nejde o čtvrtý typ agenta Foundry.

Ve Foundry vstoupil tento systém do **veřejné předběžné verze 28. října 2026**. Vyberte jej pro
**prompt agenta** který potřebuje více kroků s nástroji, dovednostmi, soubory nebo příkazy, aniž by váš
tým musel provozovat samotnou smyčku. Prostředek zůstává prompt agentem, který se volá přes jeho vlastní
koncový bod Responses API. Mezi jeho možnosti patří práce se souborovým systémem, shellem, načítáním z webu a podřízenými agenty
prostřednictvím nástrojů, dovednosti zabalené ve složkách `SKILL.md` a kompatibilní nástroje MCP. Každá konverzace má
samostatný pracovní prostor v sandboxu.

> **Důležité:** Ve Foundry vyberte Microsoft Copilot harness **(předběžná verze)** pouze při
> vytváření agenta; přepnutí existujícího agenta není podporováno. Použití vlastního modelu není
> v tomto běhovém prostředí podporováno. Microsoft nedoporučuje předběžnou verzi pro produkční úlohy.

Porovnejte obě běhová prostředí v [praktickém cvičení s uloženým agentem](../lesson-2-agent-development/saved-agents/README.md):
nejprve požádejte výchozího prompt agenta o kontrolní seznam, poté požádejte harness, aby seznam uložil a v dalším tahu jej přečetl.

Copilot Studio nabízí Microsoft Copilot harness vedle svého standardního systému.
Tvorba v přirozeném jazyce **(předběžná verze)** nahrazuje explicitní vytváření témat; dovednosti nahrazují
promptové nástroje a hooky nahrazují témata pro chování v průběhu životního cyklu. Součástí je nativní Code
Interpreter a paměť **(předběžná verze)**, s účtováním podle spotřeby v **Copilot Credits**.
Upgrade ve Studiu **(předběžná verze)** dokáže vytvořit nového agenta využívajícího harness ze standardního agenta;
nepředpokládejte, že omezení výběru ve Foundry platí na všech platformách stejně.

### Rozhodnutí pro produkční nasazení posuzujte zvlášť

Zvolte smyčku spravovanou Microsoftem, pokud podporované chování postačuje. Hostovaného agenta zvolte,
pokud potřebujete odpovídat za framework, orchestraci, middleware, závislosti nebo procesní model.
V obou případech před nasazením prověřte identity, oprávnění nástrojů, hranice schvalování, trasování
a náklady. Spravované běhové prostředí vás nezbavuje odpovědnosti za činnost vašich nástrojů.

Uživatelům Microsoft 365 deklarativní agenti přebírají bezpečnostní, regulatorní a
Responsible AI kontrolní mechanismy Microsoft 365. Agenti s vlastním enginem vám dávají kontrolu, ale
odpovědnost za zabezpečení a soulad vašeho enginu zůstává na vás. Agenty Foundry lze také publikovat do
Microsoft Teams a Microsoft 365 Copilot: místo, kde uživatelé s agentem pracují, neurčuje, kdo odpovídá za jeho engine.

> **Důležité:** Chcete, aby rozhodovací smyčku provozoval Microsoft? Zvolte deklarativního agenta nebo
> prompt agenta Foundry; Copilot harness **(předběžná verze)** ve Foundry zvažte až po přijetí jeho
> podmínek pro předběžnou verzi. Potřebujete za smyčku odpovídat sami? Zvolte agenta s vlastním enginem nebo hostovaného agenta Foundry.

### Proč tento kurz používá hostovaného agenta

Váš Developer Onboarding Agent zahrnuje oblasti **Employee Search**, **Task Recommendation** a
**Code Assistant** Microsoft Agent Framework vám umožňuje řídit směrování,
předávání úkolů a orchestraci více agentů, místo abyste spoléhali na pevně danou spravovanou smyčku. **Proto se
v lekci 4 nasazuje hostovaný agent.** Toto nasazení záměrně začíná jedním agentem používajícím nástroje,
který pokrývá vyhledávání zaměstnanců, vzdělávání a práci s kódem, nikoli úplným postupem se specialisty; lekce 2–3
vysvětlují předávání úkolů a lekce 7 přidává síťově propojené agenty. Hostovaný agent zachovává možnost vlastní
orchestrace, aniž byste museli sami spravovat hostingovou infrastrukturu.

## Náš případ použití AI agentů

![Co budujeme?](../../../translated_images/cs/what-are-we-building.1ff3b9a752eb8570.webp)

V tomto kurzu vytvoříme aplikaci s AI agenty, která pomáhá novým vývojářům se zapracováním v našem týmu pro vývoj AI agentů!

Než začneme s vývojem, je prvním krokem k vytvoření úspěšné aplikace s AI agenty definovat jasné scénáře, jak očekáváme, že uživatelé budou s našimi AI agenty pracovat.

Pro tuto aplikaci budeme pracovat s následujícími scénáři:

**Scénář 1**:  Nový zaměstnanec nastoupí do naší organizace a chce se dozvědět více o týmu, do kterého nastoupil, a o tom, jak se s ním spojit.

**Scénář 2:** Nový zaměstnanec chce vědět, který první úkol by pro něj byl nejvhodnější.

**Scénář 3:** Nový zaměstnanec chce získat vzdělávací materiály a ukázky kódu, které mu pomohou začít s plněním tohoto úkolu.

## Určení nástrojů a služeb

Nyní, když máme scénáře vytvořené, je dalším krokem přiřadit jim nástroje a služby, které naši AI agenti budou k plnění těchto úkolů potřebovat.

Tento proces spadá do oblasti kontextového inženýrství, protože se zaměříme na to, aby naši AI agenti měli ve správný čas správný kontext pro plnění úkolů.

Projděme jednotlivé scénáře a navrhněme agenty tak, že uvedeme úkol, nástroje a požadované výsledky každého z nich.

![Návrh agentů](../../../translated_images/cs/agent-design.07edb7ae37f47803.webp)

### Scénář 1 – Agent pro vyhledávání zaměstnanců

**Úkol** – Odpovídat na otázky o zaměstnancích organizace, například o datu nástupu, současném týmu, lokalitě a poslední pozici.

**Nástroje** – Datové úložiště s aktuálním seznamem zaměstnanců a organizační strukturou

**Výsledky** – Schopnost získávat informace z datového úložiště a odpovídat na obecné otázky o organizaci i konkrétní otázky o zaměstnancích.

### Scénář 2 – Agent pro doporučování úkolů

**Úkol** – Na základě vývojářských zkušeností nového zaměstnance navrhnout 1–3 úkoly, na kterých může pracovat.

**Nástroje** – GitHub MCP Server pro získání otevřených úkolů a sestavení profilu vývojáře

**Výsledky** – Přiřadit nedávné viditelné commity vývojáře k otevřeným úkolům v jím určeném repozitáři. Pokud je dostupná historie příliš krátká pro vytvoření doporučení, vysvětlit, co chybí.

### Scénář 3 – Agent pro asistenci s kódem

**Úkol** – Na základě otevřených úkolů doporučených agentem „Task Recommendation“ vyhledat a poskytnout zdroje a vygenerovat ukázky kódu, které zaměstnanci pomohou.

**Nástroje** – Microsoft Learn MCP pro vyhledávání zdrojů; model pro programování k vytváření vlastních ukázek kódu.

**Výsledky** – Pokud požádáte o další pomoc s kódem, pracovní postup použije Microsoft Learn MCP k
vyhledání zdrojů a poté předá úkol agentovi Coding Agent, který vygeneruje ukázky s vysvětlením.
Dodávaná ukázka pro programování generuje kód pomocí modelu; tento kód nespouští v Code
Interpreter.

## Návrh architektury naší aplikace s agenty

Nyní, když jsme definovali jednotlivé agenty, vytvořme diagram architektury, který nám pomůže pochopit, jak budou agenti podle úkolu spolupracovat a pracovat samostatně:

![Architektura agentů](../../../translated_images/cs/agent-architecture.4fd5efa371e77a3c.webp)

V lekci 2 běží agent doporučující úkoly z GitHubu samostatně. Pokud chcete pomoci s průzkumem nebo programováním doporučeného úkolu, zkopírujte jej do pracovního postupu pro zapracování. Samotný postup směruje úkoly mezi specialisty na zaměstnance, vzdělávání a programování.

## Další kroky

Nyní, když jsme navrhli jednotlivé agenty a náš systém agentů, přejděme k další lekci, ve které tyto agenty vyvineme!

## Zdroje

- [Přehled Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt agenti ve Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Použití Microsoft Copilot harness s prompt agenty (předběžná verze)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Oznámení Microsoft Copilot harness a odolnost hostovaných agentů](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti využívající Microsoft Copilot harness v Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Porovnání deklarativních agentů a agentů s vlastním enginem pro Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrace Microsoft Agent Framework s Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Vyřazení deklarativních pracovních postupů Foundry a migrace](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Odolnost dlouho běžících hostovaných agentů](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Další:** [Lekce 2 – Vývoj agentů](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
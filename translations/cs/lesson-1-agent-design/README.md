# Lekce 1: Návrh agentů AI

V této lekci navrhnete asistenta pro první týden vývojáře v práci. Vyberete typ agenta, rozhodnete, kdo bude řídit směrování mezi specialisty, a přiřadíte každý úkol při zapracování nástrojům a datům, které potřebuje.

> **Než začnete kurz.** Tato první lekce je koncepční — není třeba spouštět žádný kód.
> Od [Lekce 2](../lesson-2-agent-development/README.md) budete potřebovat: **předplatné Azure
> předplatné** s přístupem k **Microsoft Foundry**, nasazený **`gpt-5.1` model**
> (`gpt-5-codex` pro programátorské úkoly), **Python 3.12+**, a **Azure CLI**
> (`az login`). Úplný [seznam potřebných věcí](../README.md#what-you-need) a odkazy najdete v souboru README kurzu.
> seznam a odkazy.

## Co jsou agenti AI?

![Co jsou agenti AI?](../../../translated_images/cs/what-are-ai-agents.47a544a1d03481ab.webp)

Agent pomocí modelu a pokynů rozhoduje, jak úkol provést. Když se například nový zaměstnanec zeptá „Kdo vede můj tým?“, agent pro zaměstnance by měl odpověď vyhledat, nikoli hádat.

- **Model a pokyny:** Model interpretuje požadavek; jeho pokyny vysvětlují, jaká je jeho práce a kdy má nahlédnout do adresáře.
- **Nástroje:** Nástroj umožňuje agentovi provádět činnosti mimo model, například vyhledávat v souboru nebo se prostřednictvím rozhraní API dotázat na otevřené problémy.
- **Stav konverzace:** Stav uchovává kontext mezi jednotlivými replikami. Zapamatování informací napříč samostatnými konverzacemi vyžaduje explicitní návrh ukládání a načítání; neprobíhá automaticky.

## Výběr typu agenta

Než vyberete nástroje, rozhodněte, jakou část agenta potřebujete vlastnit. Microsoft popisuje
typy agentů v rámci jednotlivých platforem, takže prompt agent ve Foundry a deklarativní agent Microsoft 365
nejsou zaměnitelné názvy. Začněte touto otázkou z pohledu produkčního nasazení: **kdo vlastní orchestraci
a běhové prostředí — Microsoft, nebo vy?** Orchestrace je logika, která vybírá další volání modelu,
nástroj, specialistu nebo krok schválení. Spravované hostování nutně neznamená, že Microsoft vlastní tuto
logiku: hostovaný agent spouští váš kód v infrastruktuře spravované službou Foundry.

### Začněte platformou a hranicí odpovědnosti

Pomocí tohoto přehledu přiřaďte míru kontroly svému scénáři zapracování, místo abyste
ve výchozím nastavení volili nejflexibilnější možnost.

| Platforma a možnost | Co poskytujete | Kdo vlastní orchestraci a provádění? | Vyberte, pokud |
|---|---|---|---|
| **Foundry Agent Service: prompt agent** | Model, pokyny a podporované nástroje uložené jako verzovaná konfigurace | Foundry spouští agenta a koordinuje jeho model a nástroje; voláte ho prostřednictvím Responses API | Pokyny a podporované nástroje stačí k provedení úkolu; není potřeba vlastní kód běhového prostředí |
| **Foundry Agent Service: hlasový prompt agent** | Konfiguraci hlasového agenta | Orchestraci spravuje Foundry; klienti se připojují prostřednictvím Voice Live | Potřebujete hlasovou interakci v reálném čase, aniž byste sami hostovali její orchestraci |
| **Foundry Agent Service: hostovaný agent** | Váš kód a framework zabalené jako kontejner | Vlastníte logiku aplikace; Foundry poskytuje koncový bod, identitu, škálování, relace a pozorovatelnost | Potřebujete vlastní orchestraci, middleware, stav, větvení, schvalování člověkem nebo postupy s více agenty |
| **Microsoft 365 Copilot: deklarativní agent** | Pokyny, znalosti a akce | Copilot poskytuje orchestrátor a modely bez nutnosti hostovat další spouštěcí prostředí | Chcete rozšířit Copilot v rámci jeho stávající orchestrace a ovládacích prvků Microsoft 365 |
| **Microsoft 365 Copilot: agent s vlastním modulem** | Vaše modely a orchestrace | Vlastníte modul a zajišťujete jeho hostování mimo Microsoft 365 | Potřebujete složité nebo autonomní pracovní postupy či spolupráci agentů mezi sebou |

Tento kurz využívá **Microsoft Foundry**. Hostovaný agent může používat Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK nebo jiný framework; kontejner je hranicí nasazení,
nikoli požadavkem na použití konkrétní knihovny pro orchestraci. Odolnost hostovaných agentů při dlouhodobém
běhu se stala obecně dostupnou dne **28. října 2026**. Tato dostupnost však neznamená, že každá
aplikace bude automaticky odolná: zahrňte do návrhu obnovu a zpracování duplicitních akcí.

Přímé volání **Responses API** je další možnost, pokud vaše aplikace sama vlastní
definici a nepotřebuje uložený prostředek agenta. Nezaměňujte tento vzor s nasazením
verzovaného prompt agenta nebo hostované aplikace. Deklarativní pracovní postupy Foundry ve verzi (Preview) byly vyřazeny
k **1. prosinci 2026**; ; pro nové vlastní pracovní postupy používejte orchestraci založenou na kódu s frameworkem Microsoft
Agent Framework v hostovaném agentovi.

### Považujte prostředí Microsoft Copilot harness za volbu běhového prostředí

Prostředí **Microsoft Copilot harness** poskytuje smyčku agenta spravovanou Microsoftem. Vybírá další kroky podle
průběhu práce, volá nástroje, používá opakovaně využitelné dovednosti, pracuje se soubory v izolovaném prostředí a
deleguje omezené úkoly na předdefinované dílčí agenty. Nejde o čtvrtý typ agenta Foundry.

Ve Foundry vstoupil harness do **veřejné verze Preview 28. října 2026**. Vyberte ho pro
**prompt agenta** který potřebuje provádět vícekrokovou práci s nástroji, dovednostmi, soubory nebo příkazy, aniž by váš
tým musel provozovat smyčku. Prostředek zůstává prompt agentem, který se volá prostřednictvím svého koncového bodu
Responses API specifického pro daného agenta. Mezi jeho možnosti patří nástroje pro práci se souborovým systémem, shellem, načítání z webu a dílčími agenty,
dovednosti zabalené do složek `SKILL.md` a kompatibilní nástroje MCP. Každá konverzace má
samostatný izolovaný pracovní prostor.

> **Klíčový bod:** Ve Foundry vyberte Microsoft Copilot harness **(ve verzi Preview)** pouze při
> vytváření agenta; přepnutí stávajícího agenta není podporováno. Použití vlastního modelu není
> v tomto běhovém prostředí podporováno. Microsoft nedoporučuje tuto verzi Preview pro produkční úlohy.

Porovnejte obě běhová prostředí v [laboratorním cvičení s uloženým agentem](../lesson-2-agent-development/saved-agents/README.md):
nejprve požádejte výchozí prompt agent o kontrolní seznam, potom harness, aby ho uložil a při dalším tahu přečetl.

Copilot Studio nabízí Microsoft Copilot harness také vedle svého standardního harnessu.
Tvorba pomocí přirozeného jazyka **(ve verzi Preview)** nahrazuje explicitní tvorbu témat; dovednosti nahrazují
nástroje promptů a háčky nahrazují témata pro chování v průběhu životního cyklu. Obsahuje nativní Code
Interpreter a paměť **(ve verzi Preview)**, s účtováním podle využití v rámci **Copilot Credits**.
Aktualizace ve Studiu **(ve verzi Preview)** může vytvořit nového agenta s harness z běžného agenta; nepředpokládejte, že
omezení výběru ve Foundry platí stejně i na jiných platformách.

### Oddělujte produkční rozhodnutí

Zvolte smyčku spravovanou Microsoftem, pokud vám její podporované chování stačí. Zvolte hostovaného agenta,
pokud potřebujete vlastnit framework, orchestraci, middleware, závislosti nebo model procesu.
V obou případech před nasazením zkontrolujte identity, oprávnění nástrojů, hranice schvalování, trasování a náklady.
Spravované běhové prostředí vás nezbavuje odpovědnosti za činnost vašich nástrojů.

Deklarativní agenti pro uživatele Microsoft 365 přebírají bezpečnostní a compliance ovládací prvky Microsoft 365 a ovládací prvky odpovědné AI.
Agenti s vlastním modulem vám poskytují kontrolu, ale odpovědnost za zabezpečení
a dodržování předpisů vašeho modulu zůstává na vás. Agenty Foundry lze také publikovat do Microsoft
Teams a Microsoft 365 Copilot: místo, kde uživatelé pracují s agentem, neurčuje, kdo vlastní jeho modul.

> **Klíčový bod:** Chcete, aby rozhodovací smyčku provozoval Microsoft? Zvolte deklarativního agenta nebo prompt
> agenta Foundry; zvažte Copilot harness **(ve verzi Preview)** ve Foundry až poté, co přijmete podmínky
> verze Preview. Potřebujete vlastnit tuto smyčku? Zvolte agenta s vlastním modulem nebo hostovaného agenta Foundry.

### Proč tento kurz používá hostovaného agenta

Váš agent pro zapracování vývojářů zahrnuje odpovědnosti za **vyhledávání zaměstnanců**, **doporučování úkolů** a
**kódového asistenta** Microsoft Agent Framework vám umožňuje vlastnit jejich směrování,
předávání a orchestraci více agentů namísto závislosti na pevně dané spravované smyčce. **Proto
Lekce 4 nasazuje hostovaného agenta.** Toto nasazení záměrně začíná jedním agentem využívajícím nástroje, který zajišťuje vyhledávání zaměstnanců, učení a programování, nikoli úplným pracovním postupem se specialisty; lekce 2–3
učí předávání úkolů a lekce 7 přidává síťové protějšky. Hostovaný agent zachovává cestu k vlastní
orchestrace, aniž byste museli sami spravovat hostovací infrastrukturu.
bez nutnosti, abyste sami spravovali hostovací infrastrukturu.

## Náš případ použití agenta AI

![Co vytváříme?](../../../translated_images/cs/what-are-we-building.1ff3b9a752eb8570.webp)

V tomto kurzu vytvoříme aplikaci agenta AI, která pomáhá novým vývojářům zapracovat do našeho týmu vývoje agentů AI!

Než začneme s vývojem, prvním krokem k vytvoření úspěšné aplikace agenta AI je jasně definovat scénáře, v nichž budou uživatelé s našimi agenty AI pracovat.

Pro tuto aplikaci budeme pracovat s těmito scénáři:

**Scénář 1**:  Do naší organizace nastoupí nový zaměstnanec a chce se dozvědět více o týmu, do kterého nastoupil, a o tom, jak se s jeho členy spojit.

**Scénář 2:** Nový zaměstnanec chce vědět, jaký první úkol by pro něj byl nejvhodnější.

**Scénář 3:** Nový zaměstnanec chce získat studijní zdroje a ukázky kódu, které mu pomohou začít s plněním tohoto úkolu.

## Určení nástrojů a služeb

Teď, když jsme vytvořili tyto scénáře, je dalším krokem jejich přiřazení k nástrojům a službám, které budou naši agenti AI potřebovat k dokončení těchto úkolů.

Tento proces spadá do oblasti inženýrství kontextu, protože se zaměříme na to, aby naši agenti AI měli ve správný čas správný kontext pro dokončení úkolů.

Projděme scénáře jeden po druhém a navrhněme agenty tak, že uvedeme úkol, nástroje a požadované výsledky každého agenta.

![Návrh agentů](../../../translated_images/cs/agent-design.07edb7ae37f47803.webp)

### Scénář 1 – Agent pro vyhledávání zaměstnanců

**Úkol** - Odpovídat na otázky o zaměstnancích organizace, například na datum nástupu, aktuální tým, místo působení a poslední pozici.

**Nástroje** - Datové úložiště aktuálního seznamu zaměstnanců a organizačního diagramu

**Výsledky** - Načítat informace z datového úložiště a odpovídat na obecné otázky o organizaci i konkrétní otázky o zaměstnancích.

### Scénář 2 – Agent pro doporučování úkolů

**Úkol** - Na základě zkušeností nového zaměstnance s vývojem navrhnout 1–3 problémy, na kterých by mohl pracovat.

**Nástroje** - Server GitHub MCP pro získávání otevřených problémů a sestavení profilu vývojáře

**Výsledky** - Porovnat nedávné veřejně dostupné commity vývojáře s otevřenými problémy v jím určeném úložišti. Pokud je dostupná historie příliš krátká na vytvoření doporučení, vysvětlit, co chybí.

### Scénář 3 – Agent pro asistenci s kódem

**Úkol** - Na základě otevřených problémů doporučených agentem „Doporučování úkolů“ vyhledat a poskytnout zdroje a vytvořit úryvky kódu, které zaměstnanci pomohou.

**Nástroje** - Microsoft Learn MCP pro vyhledávání zdrojů; model pro programování k vytváření vlastních úryvků kódu.

**Výsledky** - Pokud požádáte o další pomoc s programováním, pracovní postup použije Microsoft Learn MCP k
vyhledání zdrojů a poté předá úkol agentovi pro programování, který vytvoří úryvky s vysvětlením.
Dodávaná ukázka programování vytváří kód pomocí modelu; nespouští ho v Code
Interpreter.

## Návrh architektury naší aplikace agentů

Teď, když jsme definovali jednotlivé agenty, vytvořme diagram architektury, který nám pomůže pochopit, jak budou jednotliví agenti spolupracovat i fungovat samostatně podle daného úkolu:

![Architektura agentů](../../../translated_images/cs/agent-architecture.4fd5efa371e77a3c.webp)

V lekci 2 běží doporučovací agent pro úkoly na GitHubu samostatně. Pokud chcete pomoc s průzkumem nebo programováním, zkopírujte doporučený problém do pracovního postupu zapracování. Samotný pracovní postup směruje úkoly mezi specialisty na zaměstnance, učení a programování.

## Další kroky

Teď, když jsme navrhli každého agenta i náš systém agentů, přejděme k další lekci, ve které tyto agenty vyvineme!

## Zdroje

- [Přehled Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt agenti ve Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Použití Microsoft Copilot harness s prompt agenty (verze Preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Oznámení Microsoft Copilot harness a odolnost hostovaných agentů](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti využívající Microsoft Copilot harness v Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Porovnání deklarativních agentů a agentů s vlastním modulem pro Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrace Microsoft Agent Framework se službou Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Vyřazení deklarativních pracovních postupů Foundry a migrace](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Odolnost hostovaných agentů při dlouhodobém běhu](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Další:** [Lekce 2 — Vývoj agentů](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
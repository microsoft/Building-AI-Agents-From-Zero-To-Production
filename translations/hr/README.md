# Izrada AI agenata od nule do produkcije

![Izrada AI agenata od nule do produkcije](../../translated_images/hr/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Podrška za više jezika

#### Prijevode održava [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Arapski](../ar/README.md) | [Bengalski](../bn/README.md) | [Bugarski](../bg/README.md) | [Burmanski (Mjanmar)](../my/README.md) | [Kineski (Pojednostavljeni)](../zh-CN/README.md) | [Kineski (Tradicionalni, Hong Kong)](../zh-HK/README.md) | [Kineski (Tradicionalni, Makao)](../zh-MO/README.md) | [Kineski (Tradicionalni, Tajvan)](../zh-TW/README.md) | [Hrvatski](./README.md) | [Češki](../cs/README.md) | [Danski](../da/README.md) | [Nizozemski](../nl/README.md) | [Estonski](../et/README.md) | [Finski](../fi/README.md) | [Francuski](../fr/README.md) | [Njemački](../de/README.md) | [Grčki](../el/README.md) | [Hebrejski](../he/README.md) | [Hindski](../hi/README.md) | [Mađarski](../hu/README.md) | [Indonezijski](../id/README.md) | [Talijanski](../it/README.md) | [Japanski](../ja/README.md) | [Kannada](../kn/README.md) | [Kmerski](../km/README.md) | [Korejski](../ko/README.md) | [Litavski](../lt/README.md) | [Malajski](../ms/README.md) | [Malajalamski](../ml/README.md) | [Maratski](../mr/README.md) | [Nepalski](../ne/README.md) | [Nigerijski pidžin](../pcm/README.md) | [Norveški](../no/README.md) | [Perzijski (Farsi)](../fa/README.md) | [Poljski](../pl/README.md) | [Portugalski (Brazil)](../pt-BR/README.md) | [Portugalski (Portugal)](../pt-PT/README.md) | [Pandžapski (Gurmukhi)](../pa/README.md) | [Rumunjski](../ro/README.md) | [Ruski](../ru/README.md) | [Srpski (Ćirilica)](../sr/README.md) | [Slovački](../sk/README.md) | [Slovenski](../sl/README.md) | [Španjolski](../es/README.md) | [Svahili](../sw/README.md) | [Švedski](../sv/README.md) | [Tagalog (Filipinski)](../tl/README.md) | [Tamilski](../ta/README.md) | [Telugu](../te/README.md) | [Tajlandski](../th/README.md) | [Turski](../tr/README.md) | [Ukrajinski](../uk/README.md) | [Urdu](../ur/README.md) | [Vijetnamski](../vi/README.md)

> **Želite klonirati lokalno??**
>
> Ovo spremište sadrži prijevode na više od 50 jezika, što znatno povećava veličinu preuzimanja. Da biste klonirali spremište bez prijevoda, upotrijebite djelomično preuzimanje:
>
> **Bash / macOS / Linux:**
> ```bash
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone '/*' '!translations' '!translated_images'
> ```
>
> **CMD (Windows):**
> ```cmd
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone "/*" "!translations" "!translated_images"
> ```
>
> Tako ćete dobiti sve što vam je potrebno za dovršetak tečaja, a preuzimanje će biti znatno brže.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Tečaj koji podučava osnove životnog ciklusa razvoja AI agenata

[![GitHub licenca](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/blob/master/LICENSE?WT.mc_id=academic-105485-koreyst)
[![GitHub suradnici](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub problemi](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub zahtjevi za povlačenje](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![Dobrodošli su zahtjevi za povlačenje](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[![Microsoft Foundry Discord](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

## 🌱 Početak rada

Ovaj tečaj obuhvaća lekcije o osnovama izrade i implementacije AI agenata.

Svaka se lekcija nadovezuje na prethodnu, stoga preporučujemo da počnete od početka i prođete tečaj do kraja.

Ako želite istražiti više tema povezanih s AI agentima, pogledajte [tečaj AI Agents For Beginners](https://aka.ms/ai-agents-beginners).

### Upoznajte druge polaznike i dobijte odgovore na pitanja

Ako zapnete ili imate pitanja o izradi AI agenata, pridružite se našem posebnom kanalu na Discordu na poslužitelju [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### Što vam je potrebno

Svaka lekcija sadrži primjer koda koji možete pokrenuti lokalno. Možete [izraditi vlastitu kopiju ovog spremišta](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) kako biste dobili vlastitu kopiju.

Ovaj tečaj trenutačno upotrebljava sljedeće:

- [Microsoft Agent Framework (MAF)](https://aka.ms/ai-agents-beginners/agent-framework)
- [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry) — projekt s implementiranim modelom **serije GPT-5** model (na primjer `gpt-5.1`). Nemojte **upotrebljavati** ukinute modele GPT-4o / i GPT-4.1.
- [Azure OpenAI Service](https://azure.microsoft.com/products/ai-foundry/models/openai)
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — prijavite se pomoću naredbe `az login` prije pokretanja bilo kojeg primjera
- **Python 3.12 ili noviji**

Prije početka provjerite imate li pristup tim uslugama.

> **💰 Troškovi i čišćenje.** Praktične lekcije stvaraju stvarne resurse u Azureu — projekt Microsoft Foundry,
> implementaciju modela, vektorsko spremište te (u lekcijama 4–6) agente i alate koji se izvode na poslužitelju.
> Njihovo postojanje može uzrokovati troškove. Kad završite lekciju ili tečaj, izbrišite
> resurse koji vam više nisu potrebni. Najjednostavnije je sve smjestiti u namjensku grupu resursa
> i izbrisati cijelu grupu kad završite:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Pojedinačne agente, vektorska spremišta i alate možete izbrisati i na portalu Foundry.

> **Napomena o modelima.** Ovaj tečaj koristi modele putem **Microsoft Foundryja**. Ne **upotrebljava**
> GitHub Models *GitHub Models*, koji se ukida **30. srpnja 2026.** — Microsoft Foundry službeni je
> put za migraciju. Ako imate stariji kod koji poziva GitHub Models, usmjerite ga na implementaciju
> modela u Foundryju.

Uskoro stiže više mogućnosti za posluživanje modela i usluge. 

## 🗃️ Lekcije

| **Lekcija**         | **Opis**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Dizajn agenata](./lesson-1-agent-design/README.md)       | Uvod u naš slučaj upotrebe agenta za uvođenje razvojnih inženjera i način dizajniranja učinkovitih agenata  |
| [Razvoj agenata](./lesson-2-agent-development/README.md)  | Uz Microsoft Agent Framework (MAF)izradite skup specijaliziranih agenata koji će pomoći novim razvojnim inženjerima da se uključe u rad.       |
| [Vrednovanje agenata](./lesson-3-agent-evals/README.md)  | Pomoću Microsoft Foundryja saznajte koliko su uspješni naši AI agenti i kako ih poboljšati. |
| [Implementacija agenata](./lesson-4-agentdeployment/README.md)   | Uz agente koji se izvode na Microsoft Foundryju i OpenAI ChatKit saznajte kako implementirati AI agenta u produkciju.       |
| [Agenti u produkciji na poslužitelju](./lesson-5-hosted-agents-production/README.md)   | Pripremite agenta koji se izvodi na poslužitelju za poslovnu produkciju: Hosted Agents ili Capability Hosts, vlastita pohrana, memorija i upravljanje.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | Definirajte alate jednom i upravljajte njima centralno: izradite skup alata, koristite ga iz agenta putem jedne krajnje točke MCP-a i sigurno upravljajte verzijama alata.       |
| [Više agenata i A2A](./lesson-7-multi-agent-a2a/README.md)   | Sastavite agente kao umrežene usluge: izložite agenta putem otvorenog protokola Agent-to-Agent (A2A) i koristite udaljenog agenta kao ravnopravnog sudionika.       |


## 🎒 Ostali tečajevi

Naš tim izrađuje i druge tečajeve! Pogledajte:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j za početnike](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js za početnike](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain za početnike](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / Agenti
[![AZD za početnike](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Edge AI za početnike](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP za početnike](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![AI agenti za početnike](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Serija o generativnoj umjetnoj inteligenciji
[![Generativna umjetna inteligencija za početnike](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Generativna umjetna inteligencija (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![Generativna umjetna inteligencija (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![Generativna umjetna inteligencija (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### Temeljno učenje
[![Strojno učenje za početnike](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![Znanost o podacima za početnike](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![Umjetna inteligencija za početnike](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![Kibersigurnost za početnike](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![Web-razvoj za početnike](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![Internet stvari za početnike](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![Razvoj XR-a za početnike](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Serija o Copilotu
[![Copilot za programiranje u paru uz AI](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot za C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot avantura](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Doprinosi

Ovaj projekt prihvaća doprinose i prijedloge. Za većinu doprinosa morate pristati na
Ugovor o licenci za suradnike (CLA) kojim izjavljujete da imate pravo dodijeliti nam prava na upotrebu svojeg doprinosa i da nam ih doista dodjeljujete.
Pojedinosti potražite na <https://cla.opensource.microsoft.com>.

Kad pošaljete zahtjev za povlačenje, bot za CLA automatski će utvrditi trebate li dostaviti
CLA i u skladu s tim označiti zahtjev za povlačenje (npr. provjera statusa, komentar). Jednostavno slijedite upute
koje bot pruži. To ćete morati učiniti samo jednom za sva spremišta koja upotrebljavaju naš CLA.

Ovaj projekt prihvatio je [Microsoftov kodeks ponašanja za otvoreni kod](https://opensource.microsoft.com/codeofconduct/).
Dodatne informacije potražite u [čestim pitanjima o kodeksu ponašanja](https://opensource.microsoft.com/codeofconduct/faq/) ili se
obratite na [opencode@microsoft.com](mailto:opencode@microsoft.com) ako imate dodatnih pitanja ili komentara.

## Zaštitni znakovi

Ovaj projekt može sadržavati zaštitne znakove ili logotipe projekata, proizvoda ili usluga. Ovlaštena upotreba Microsoftovih
zaštitnih znakova ili logotipa podliježe pravilima i mora biti u skladu s
[Microsoftovim smjernicama za zaštitne znakove i brend](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
Upotreba zaštitnih znakova ili logotipa tvrtke Microsoft u izmijenjenim verzijama ovog projekta ne smije izazvati zabunu niti sugerirati da Microsoft sponzorira projekt.
Svaka upotreba zaštitnih znakova ili logotipa trećih strana podliježe pravilima tih trećih strana.

## Zatražite pomoć

Ako zapnete ili imate pitanja o izradi AI aplikacija, pridružite se:

[![Microsoft Foundry na Discordu](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

Ako imate povratne informacije o proizvodu ili naiđete na pogreške tijekom izrade, posjetite:

[![Forum za razvojne inženjere Microsoft Foundry](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
# Lecția 14: Memorie pe termen lung și skill-uri reutilizabile pentru agenții Foundry (previzualizare)

> **Stare: previzualizare. Verificat în Learn la 10 decembrie 2026.** Magazinele de memorie, instrumentul de căutare în memorie, skill-urile Foundry
> și Microsoft Copilot harness sunt toate funcții în previzualizare. Denumirile, limitele și regiunile se pot
> schimba. Consultați [Termenii de utilizare suplimentari pentru previzualizările Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Ce veți învăța

- Cum un **magazin de memorie** păstrează informații despre un utilizator între conversații și prin ce diferă acest lucru de
  stocarea conversațiilor din [Lecția 5](../lesson-5-hosted-agents-production/README.md).
- Cum să definiți domeniul de aplicare al memoriei per utilizator, să o atașați la un agent cu instrumentul de căutare în memorie și să ștergeți
  memoriile unui utilizator.
- Cum să creați un **skill** (un pachet `SKILL.md` cu versiuni), să publicați versiunea 2 și să atașați o versiune
  fixată la un agent.
- Prin ce se deosebesc skill-urile de instrumentele și serverele MCP pe care le-ați guvernat în [Lecția 6](../lesson-6-toolbox/README.md).

## Cerințe preliminare

| Cerință | Detalii |
|------|--------|
| Proiect Foundry | Proiect Microsoft Foundry într-o regiune care acceptă memoria (și Copilot harness pentru pasul de atașare a skill-ului). Verificați paginile Learn din [Surse](#sources). |
| Rol | Foundry User în proiect |
| Model de chat | O `gpt-5.1` implementare (`FOUNDRY_MODEL`) |
| Model de încorporare | O implementare a modelului de încorporare în același proiect (`MEMORY_EMBEDDING_MODEL`). Exemplul Learn folosește `text-embedding-3-small`. Verificați calendarul de retragere a modelelor înainte de a alege. |
| Instrumente | Python 3.12+, Azure CLI cu autentificare activă (`az login`), `azd` 1.40.2 sau o versiune ulterioară, cu extensia `azure.ai.skills` 1.0.1 |
| Pachete | `pip install -r requirements.txt` (folosește `azure-ai-projects` 2.11.0) |
| Cost | Implementarea modelului de încorporare, apelurile la model și extragerea memoriei sunt facturate. Păstrați capacitatea redusă și efectuați curățarea la final. |

## 1. Concepte

### Memoria și istoricul conversațiilor

| | Stocarea conversațiilor (Lecția 5) | Magazin de memorie (această lecție, previzualizare) | Istoricul pe care îl stocați singur |
|---|---|---|---|
| Conține | Fiecare tur al unei conversații | Fapte despre utilizator distilate, rezumate și instrucțiuni învățate | Orice proiectați |
| Durată de viață | O conversație | Între conversații, cu cheie `scope` | Până când o ștergeți |
| Extragere | Niciuna (reluare) | Efectuată automat de un model de chat, apoi încorporată pentru căutare | O scrieți dumneavoastră |
| Necesită | Un ID de conversație | Un model de chat, un model de încorporare și un domeniu de aplicare per utilizator | O bază de date și cod de recuperare |
| Ștergere | Ștergeți conversația | `delete_scope` pentru un utilizator sau ștergeți magazinul | Codul dumneavoastră |

Folosiți memoria pentru faptele pe care agentul le-a *învățat* despre o persoană. Folosiți Foundry IQ sau AI Search pentru informații organizate despre
companie și căutarea fișierelor pentru documentele proprii ale utilizatorului.

### Skill-uri, instrumente și MCP

| | Instrument sau server MCP ([Lecția 6](../lesson-6-toolbox/README.md)) | Skill (această lecție, previzualizare) |
|---|---|---|
| Ce este | Un punct final apelabil care *face* ceva | Un dosar cu un fișier `SKILL.md` care îi spune modelului *cum* să facă ceva |
| Gestionarea versiunilor | Versiuni ale setului de instrumente | Versiuni imuabile ale skill-urilor plus o versiune implicită modificabilă |
| Execută cod | Da, pe server | Nu, conține instrucțiuni (plus fișiere de referință opționale) |

Un skill poate fi fixat pe un agent prompt care folosește Microsoft Copilot harness (în previzualizare), atașat la
un set de instrumente sau descărcat într-un proiect de agent.

## 2. Memorie

### Creați implementarea modelului de încorporare

Un magazin de memorie necesită o implementare a modelului de încorporare. Creați una în contul Foundry (implementările se află în
cont, nu în abonament). Capacitatea 1 este suficientă pentru această lecție. Dacă `Standard` nu este oferită
în regiunea dumneavoastră, folosiți `GlobalStandard`.

**PowerShell**

```powershell
az cognitiveservices account deployment create `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding --model-name text-embedding-3-small `
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

**bash**

```bash
az cognitiveservices account deployment create \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding --model-name text-embedding-3-small \
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

### Configurați mediul

Copiați `.env.example`, completați valorile și exportați-l. Exemplu pentru o singură sesiune:

**PowerShell**

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:MEMORY_EMBEDDING_MODEL = "lesson14-embedding"
$env:MEMORY_STORE_NAME = "lesson14-memory"
$env:MEMORY_AGENT_NAME = "lesson14-memory-agent"
```

**bash**

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export FOUNDRY_MODEL="gpt-5.1"
export MEMORY_EMBEDDING_MODEL="lesson14-embedding"
export MEMORY_STORE_NAME="lesson14-memory"
export MEMORY_AGENT_NAME="lesson14-memory-agent"
```

### Creați magazinul și agentul, apoi rulați demonstrația

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` creează magazinul de memorie (`MemoryStoreDefaultDefinition` cu modelele de chat și de încorporare,
cu profilul utilizatorului și rezumatul conversației activate) și un agent prompt cu `MemorySearchPreviewTool`. Domeniul de aplicare al instrumentului
este `{{$userId}}`, valoare pe care Foundry o completează din antetul `x-memory-user-id` pe care îl trimiteți la fiecare apel.

`demo` rulează trei conversații:

1. Alice spune că este vegetariană, îi place cafeaua prăjită intens și lucrează în Python.
2. Scriptul așteaptă **o dată** (implicit 70 s) deoarece extragerea este asincronă și se declanșează cu întârziere prin
   `update_delay`.
3. O conversație complet nouă pentru Alice întreabă ce să comande. Agentul își amintește faptele despre ea.
4. O conversație nouă pentru Bob pune aceeași întrebare. Agentul nu știe nimic despre el.

Rezultatul observat (abreviat):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### Inspectați și ștergeți memoriile unui utilizator

```text
python memory_agent.py show alice
python memory_agent.py forget alice
python memory_agent.py show alice
```

```text
5 memories for alice
Deleted all memories for alice
0 memories for alice
```

Cele cinci elemente includeau informații din profil, un rezumat al conversației și două *procedurale* elemente (instrucțiuni
învățate). Memoria procedurală este activată implicit, așa că vă puteți aștepta la mai mult decât faptele pe care le-ați introdus.

### Confidențialitate și siguranță

- Magazinele de memorie stochează date cu caracter personal. Informați utilizatorii despre ce se păstrează și oferiți-le o modalitate de a șterge datele
  (`delete_scope` per utilizator; ștergerea magazinului este ireversibilă).
- Folosiți `user_profile_details` pentru a exclude datele sensibile și `default_ttl_seconds` (configurat la creare)
  pentru expirarea automată.
- Memoria poate fi compromisă prin injectarea de prompturi. Folosiți Content Safety și testați cu intrări adverse.
- Limite: 100 de domenii de aplicare per magazin și 10.000 de memorii per domeniu. Nu este acceptată cu o VNet.

## 3. Skill-uri

Cele două versiuni de skill din acest dosar sunt `skills/dev-onboarding/v1` și `v2`. Versiunea 2 adaugă un pas
obligatoriu de instruire în securitate. Fiecare dosar are un fișier `SKILL.md` cu `name` și `description` front
matter (ambele fără ghilimele; numele folosește litere mici, cifre și cratime, maximum 64 de caractere).

### Cu azd

Grupul de comenzi este `azd ai skill` (la singular). Valoarea front matter `name` trebuie să fie identică cu numele skill-ului,
așadar folosiți o copie a dosarului al cărei `name` corespunde skill-ului pe care îl creați.

**PowerShell**

```powershell
azd ai skill create dev-onboarding --file .\skills\dev-onboarding\v1 --no-prompt
azd ai skill update dev-onboarding --file .\skills\dev-onboarding\v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir .\downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

**bash**

```bash
azd ai skill create dev-onboarding --file ./skills/dev-onboarding/v1 --no-prompt
azd ai skill update dev-onboarding --file ./skills/dev-onboarding/v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir ./downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

`update` nu modifică niciodată o versiune existentă; creează următoarea versiune. `--set-default-version` schimbă versiunea
implicită pentru revenire la versiunea anterioară.

### Cu SDK-ul

`manage_skill.py` folosește `project.beta.skills`. Arhivează dosarul (cu `SKILL.md` la rădăcina arhivei
ei), verifică numele și îl încarcă.

```text
python manage_skill.py create dev-onboarding skills/dev-onboarding/v1
python manage_skill.py version dev-onboarding skills/dev-onboarding/v2
python manage_skill.py versions dev-onboarding
python manage_skill.py default dev-onboarding 1
python manage_skill.py list
```

```text
uploaded version 1, default version 1
uploaded version 2, default version 2
default version is now 1
dev-onboarding  default=1  latest=2
```

Încărcarea unei versiuni a setat-o și ca implicită, așa că rulați `default` când doriți să reveniți la versiunea anterioară.

### Atașați la un agent și adresați o întrebare

Atașarea necesită o regiune și un proiect care acceptă Microsoft Copilot harness (în previzualizare). Fixați o versiune
pentru ca agentul să nu se schimbe odată cu versiunea implicită:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

Răspunsul a urmat lista de verificare a skill-ului, inclusiv pasul de securitate din versiunea 2. Agenții Harness sunt
accesibili doar prin propriul punct final de agent și au nevoie de o conversație la fiecare apel, de care se ocupă
`ask` .

## 4. Curățare

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Ștergeți agentul skill cu API-ul agenților (`force`), apoi ștergeți implementarea modelului de încorporare:

**PowerShell**

```powershell
az cognitiveservices account deployment delete `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding
```

**bash**

```bash
az cognitiveservices account deployment delete \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding
```

## Depanare

| Simptom | Remediere |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | Folosiți `--sku-name GlobalStandard`. |
| A doua sesiune a lui Alice nu-și amintește | Extragerea este asincronă. Așteptați mai mult decât `MEMORY_UPDATE_DELAY`, sau măriți `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` eșuează cu o eroare de autentificare | azd își gestionează separat autentificarea: rulați `azd auth login`. Scriptul SDK folosește `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Folosiți `get_openai_client(agent_name=...)` ca `manage_skill.py ask` face. |
| `conversation parameter is required` | Creați mai întâi o conversație și transmiteți ID-ul acesteia. |
| Încărcarea skill-ului a fost respinsă | Fără ghilimele `name` și `description`, numele este identic cu numele skill-ului, maximum 512 fișiere. |

## Ce a fost validat

**Verificare live (10 decembrie 2026, proiect temporar, North Central US):** crearea implementării modelului de încorporare,
a magazinului de memorie și a agentului; reamintirea informațiilor între conversații pentru un utilizator și izolarea față de altul;
`search_memories`, `delete_scope`, ștergerea magazinului și a agentului; crearea unui skill cu SDK-ul, a unei a doua versiuni, listarea
versiunilor, schimbarea versiunii implicite, atașarea la un agent Copilot harness, o `ask`, precum și ștergerea implementării modelului de încorporare
.

**Neverificat live:** comenzile `azd ai skill` azd (autentificarea a eșuat în mediul de testare
și, prin urmare, au fost verificate offline doar pe baza ajutorului CLI), `azd ai skill download`, precum și
atașarea unui skill la un set de instrumente.

**Verificări offline:** `tests/test_memory_and_skills.py` verifică front matter și versiunile skill-ului, comenzile din README
și funcțiile auxiliare din exemplu, fără acces la rețea.

## Surse

- [Memorie în Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Crearea și utilizarea memoriei](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Skill-uri](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Utilizarea instrumentelor și a skill-urilor cu Copilot harness](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Calendarul de retragere a modelelor](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Formatul Agent Skills](https://agentskills.io)

## Pașii următori

Reveniți la [Lecția 5](../lesson-5-hosted-agents-production/README.md) pentru stocarea conversațiilor sau
la [Lecția 6](../lesson-6-toolbox/README.md) pentru a guverna instrumentele și a atașa skill-uri la un set de instrumente.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
# AGENTS.md

Mwongozo kwa mawakala wa usimbaji wa AI (na wachangiaji binadamu) wanaofanya kazi katika hazina hii. Ikiwa wewe ni
wakala wa kiotomatiki unayefanya mabadiliko hapa, soma faili hii kwanza na uifuate.

## Hifadhi hii ni nini

**Kujenga Mawakala wa AI kutoka Mwanzo hadi Uzalishaji** ni kozi ya mafunzo ya Microsoft. Inawafundisha wasanidi programu
kubuni, kujenga, kutathmini, kusambaza na kuendesha mawakala wa AI kwenye **Microsoft Foundry** kwa kutumia
**Microsoft Agent Framework (MAF)**. Maudhui yamepangwa kama mfululizo wa masomo, kila moja likiwa na
`README.md` na sampuli za Python zinazoweza kuendeshwa.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
```

Nyaraka za msingi: `README.md` (anza hapa), `MIGRATION-GUIDE.md` (maelezo ya uhamishaji wa SDK), `CHANGELOG.md`.

## Kanuni muhimu

1. **Usiweke siri kwenye commit.** Faili za `*.env.example` pekee ndizo zinazofuatiliwa; faili halisi za `.env` hazifuatiliwi na Git.
   Hazijawekwa kwenye Git. Usiweke endpoints, keys, tokens au connection strings moja kwa moja kwenye sampuli au nyaraka.
2. **Usiguse `translations/` au `translated_images/`.** Hizi huzalishwa kiotomatiki na
   Hatua ya GitHub ya tafsiri. Usizihariri kwa mkono; fanya mabadiliko ya chanzo kwenye faili za masomo za kiwango cha juu
   pekee.
3. **Hakuna modeli zilizopitwa na wakati.** Tumia **`gpt-5.1`** kwa mazungumzo/kwa tathmini na **`gpt-5-codex`** kwa uandishi wa msimbo.
   Usi **anzishe** modeli `gpt-4o`, `gpt-4.1`, au modeli nyingine yoyote iliyostaafishwa, na usitumie *GitHub Models*
   (inastaafu tarehe 30 Julai 2026) — modeli zote zinatolewa kupitia Microsoft Foundry.
4. **Tumia kiolesura cha sasa cha SDK.** Sampuli zinalenga `agent-framework` (iliyowekwa katika `requirements.txt`)
   pamoja na `FoundryChatClient` na **API ya Responses**. Usirudishe mifumo ya zamani ya
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` matumizi.
5. **Dumisha istilahi za sasa**: *Microsoft Foundry* (si "Azure AI Foundry"), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*.

## Usanidi

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Mahitaji: **Python 3.12+**, na **Azure CLI**, na ufikiaji wa **Microsoft Foundry** mradi
wenye modeli iliyosambazwa ya mfululizo wa GPT-5. README ya kila somo inaorodhesha mahitaji yake ya awali na vigezo vya mazingira
inavyohitaji (tazama `.env.example` pale vinapopatikana).

## Kuendesha sampuli

Sampuli nyingi za somo la 2 huzindua **DevUI** kwenye port maalum (kwa mfano 8090–8096); A2A
seva katika somo la 7 husikiliza kwenye port 9000. Angalia docstring ya kila sampuli/README kwa amri halisi
na port. Kwa kuwa sampuli huita endpoints hai za Foundry, zinahitaji `.env` na `az login`.

## Kuthibitisha mabadiliko

Hakuna seti ya majaribio ya unit; uthibitishaji ni tuli na wa moja kwa moja:

- **Kizuizi cha ukaguzi tuli (lazima kipite kabla ya commit):** kusanya kila sampuli kwa byte-compile.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Katika Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Viungo vya Markdown:** kazi ya CI `static` huendesha `markdown-link-check`
  (usanidi: `.github/workflows/markdown-link-check-config.json`). Hakikisha viungo vipya vya nje
  vinafanya kazi (HTTP 200).
- **Jaribio la haraka:** `.github/workflows/smoke-test-hosted-agent.yml` huendesha kitendo cha AI Smoke Test
  dhidi ya wakala mwenyeji aliyesambazwa (`workflow_dispatch`, OIDC). Uendeshaji wa wakala wa moja kwa moja unahitaji ufikiaji wa Azure.

CI (`static` kazi) hugundua kiotomatiki `.py` faili, kwa hivyo sampuli mpya hujumuishwa bila kuhariri
mtiririko wa kazi. Usihifadhi kwenye commit msimbo unaoshindwa `py_compile`.

## Kanuni za commit

- Andika commits zenye upeo maalum na ujumbe wazi wa kutekeleza.
- Jumuisha tamko la mwandishi mwenza kwenye commits zilizosaidiwa na wakala:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Usihifadhi akiba zilizozalishwa, mazingira pepe, au `.env` faili (zote zinazopuuzwa na Git).

## Mahali pa kufanya mabadiliko mahususi

| Mabadiliko | Mahali |
|--------|----------|
| Maelezo ya kozi / maandishi ya somo | `lesson-*/README.md` (chanzo pekee — kamwe usihariri `translations/`) |
| Msimbo unaoweza kuendeshwa | `lesson-*/**.py`, `setup_vector_store.py` |
| Vitegemezi | `requirements.txt` (weka matoleo yakiwa yamebanwa) |
| Nyaraka za vigezo vya mazingira | `.env.example`, za kiwango cha somo `.env.example` |
| CI / kizuizi cha ukaguzi tuli | `.github/workflows/` |
| Ujuzi wa kozi kwa wasaidizi wa AI | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
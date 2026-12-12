# Pelajaran 6&#58; Kotak Alat Microsoft — Alat Terkawal untuk Ejen

Oleh [Pelajaran 5](../lesson-5-hosted-agents-production/README.md) ejen terhos anda berjalan dalam
pengeluaran dengan pendirian storan dan tadbir urus yang diperlukan organisasi anda&#46; Tetapi lihat semula ejen
Pelajaran 4&#58; setiap alat **dikodkan secara keras** ke dalam `main.py` — URL MCP Microsoft Learn, stor vektor carian fail, dan sebagainya&#46; Ini berfungsi untuk satu ejen&#46; Namun, ia
tidak **berskala** kepada
organisasi yang mempunyai berpuluh&#45;puluh ejen dan pasukan&#46;

Pelajaran ini memperkenalkan **Microsoft Toolbox**: cara Foundry membolehkan anda mentakrif set terpilih
alat **sekali**, mengurusnya **secara berpusat**, dan mendedahkannya kepada mana&#45;mana ejen melalui satu **titik akhir tunggal yang
dikawal selia**. Perkhidmatan [Toolbox tersedia secara umum](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
alat individu dan integrasi klien mungkin mempunyai status keluaran yang berbeza&#46;

## Objektif Pembelajaran

Pada akhir pelajaran ini, anda akan dapat&#58;

- Terangkan masalah lambakan alat yang diselesaikan oleh Toolbox&#46;
- Huraikan cara membina, menemukan, menggunakan dan mengawal selia alat toolbox&#46;
- **Bina** versi toolbox dengan Foundry SDK&#46;
- **Gunakan** toolbox daripada ejen Microsoft Agent Framework setempat melalui satu titik akhir MCP&#46;
- Gunakan **pemberversian** untuk menghantar perubahan alat tanpa perubahan kod ejen atau penggunaan semula&#46;
- Gunakan **tadbir urus**: RBAC, suntikan bukti kelayakan dan dasar perlindungan (RAI) &#46;

---

## Prasyarat

1. Selesaikan [Pelajaran 4](../lesson-4-agentdeployment/README.md) dan sebaik&#45;baiknya
   [Pelajaran 5](../lesson-5-hosted-agents-production/README.md).
2. Projek **Microsoft Foundry** dengan kebenaran untuk mencipta dan mengurus sumber toolbox&#46;
3. **Azure CLI** yang telah disahkan&#58; `az login`&#46; Sampel ini meminta token untuk
   `https://ai.azure.com/.default` menggunakan identiti pembangun anda&#46;
4. **Python 3.12+** dengan kebergantungan kursus dipasang (`python -m pip install -r requirements.txt`
   dari akar repositori).
5. Penggunaan model (contohnya `gpt-5.1`)&#46; Dalam akar `.env`, tetapkan `FOUNDRY_PROJECT_ENDPOINT`
   kepada titik akhir projek anda dan `FOUNDRY_MODEL` kepada **nama penggunaan**.

---

## 1&#46; Masalah&#58; lambakan alat

Satu ejen boleh bergantung pada banyak alat — API REST, pelayan MCP, penyambung dan aliran — setiap satunya
dengan model pengesahan dan pasukan pemilik tersendiri&#46; Apabila skala anda berkembang merentas organisasi&#58;

- Pasukan **melaksanakan semula alat yang sama** secara berasingan&#46;
- **Bukti kelayakan digandakan** merentas ejen dan repositori&#46;
- **Tadbir urus menjadi tidak konsisten** — setiap ejen menguatkuasakan (atau terlupa) dasar secara tersendiri&#46;
- Terdapat **sedikit keterlihatan** tentang alat yang wujud atau siapa yang menggunakannya&#46;

Pembangun tersekat — bukan kerana model tidak berkebolehan, tetapi kerana **integrasi alat menjadi
batasan**.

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

Perusahaan sudah mempunyai infrastruktur — get laluan, peti besi bukti kelayakan, dasar dan pemerhatian&#46;
Yang tiada ialah pengalaman pembangun yang membungkusnya menjadi sesuatu yang **boleh digunakan semula,
boleh ditemukan dan dikawal selia secara lalai**. Itulah Toolbox&#46;

---

## 2&#46; Apakah itu Toolbox

Sebuah **Toolbox** ialah **sumber Foundry terurus**. Anda mentakrif set alat terpilih sekali, mengurus
alat tersebut secara berpusat dalam Foundry dan mendedahkannya melalui **satu titik akhir yang serasi dengan MCP** yang boleh digunakan oleh mana&#45;mana
ejen&#46; Semasa masa jalan, platform mengendalikan **suntikan bukti kelayakan, penyegaran token dan
penguatkuasaan dasar perusahaan**.

Oleh sebab toolbox ialah sumber terurus, anda boleh menambah, membuang atau mengkonfigurasi semula alat **tanpa
mengubah kod dalam ejen anda** — ejen sentiasa bersambung ke titik akhir yang sama&#46;

Gambaran keseluruhan [Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
menerangkan empat cara menggunakan alat&#58;

| Tonggak | Fungsi yang disediakan |
|--------|-----------------|
| **Bina** | Pilih alat, konfigurasikan sambungannya dan terbitkan versi&#46; |
| **Temukan** | Gunakan carian alat untuk mencari alat yang berkaitan tanpa menyenaraikan setiap takrifan dalam setiap permintaan model&#46; |
| **Gunakan** | Sambungkan ejen ke satu titik akhir serasi MCP untuk menemukan dan memanggil alat&#46; |
| **Kawal selia** | Urus akses, dasar dan kenaikan taraf versi secara berpusat&#46; |

Antara muka penggunaan adalah **terbuka**: mana&#45;mana masa jalan atau klien serasi MCP boleh menggunakan toolbox —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio atau
kod tersuai&#46;

Toolbox dikongsi merentas jenis ejen, bukan dikhaskan untuk ejen terhos&#46;
Ejen gesaan yang menggunakan harness Microsoft Copilot **(pratonton)** boleh memanggil toolbox, tetapi identiti instansnya sendiri
memerlukan peranan **Foundry User** pada projek, berasingan daripada peranan pengguna anda&#46;
Berikan peranan itu hanya selepas ejen diwujudkan; lihat
[prasyarat identiti harness](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Jenis alat yang boleh dimuatkan dalam toolbox

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-to-Agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · rujukan Skill (pratonton), serta dasar
**Guardrail (RAI) yang** digunakan pada lapisan toolbox&#46;

> **Petua:** Gunakan nama yang berbeza dan perihalan yang jelas supaya model dapat membezakan alat yang serupa&#46;
> Semak [panduan toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> untuk sokongan mengikut alat, rantau, model dan klien&#46;

---

## 3&#46; Bina toolbox

Dengan `azure-ai-projects` pakej kursus, gunakan `project.toolboxes.create_version` dan kelas alat khusus toolbox&#46; Contoh berikut menerbitkan versi yang mengandungi carian dokumentasi
Microsoft Learn yang hanya boleh dibaca&#46;
Menjalankannya akan menulis ke projek Foundry anda **Jika anda sudah**. mempunyai toolbox, langkau langkah ini dan gunakan titik akhir penggunanya&#46;
Pelayan MCP Learn awam tidak memerlukan bukti kelayakan perkhidmatan hiliran&#46; Untuk pelayan terlindung,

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

konfigurasikan
sambungan Foundry **dan rujuk** nya; jangan letakkan kunci API `project_connection_id`dalam ejen anda&#46; Anda juga boleh mengurus toolbox dengan REST API,
, atau Foundry Toolkit&#46; `azd`4&#46; Gunakan toolbox daripada ejen anda

---

## Toolbox mendedahkan

titik akhir MCP **Terdapat dua corak&#58;**. Peranan

| Titik akhir | Bila hendak digunakan | Pengguna Toolbox |
|------|----------|-------------|
| **Sambungkan ejen&#46; Sentiasa menyediakan** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | versi lalai **Pembangun Toolbox**. |
| **Uji versi tertentu sebelum menaikkan tarafnya&#46;** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Sambungkan ejen ke titik akhir |

> **pengguna *Oleh sebab titik akhir itu sentiasa menyediakan versi lalai, anda* boleh menaikkan taraf versi baharu.** tanpa mengubah kod ejen atau menggunakan semula
> Sambungkan ejen setempat **menggunakan**.

### , yang disediakan oleh pakej

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) prapengeluaran `FoundryToolbox`&#46; Tidak seperti alat MCP terhos yang dipanggil oleh perkhidmatan model,
penyesuai ini berjalan dalam proses ejen anda&#46; Ia mengesahkan `agent-framework-foundry-hosting` kedua&#45;dua
penemuan alat dan panggilan alat **serta memetakan tetapan kelulusan setiap alat toolbox kepada permintaan kelulusan Agent Framework&#46;** Tetapkan pemboleh ubah ini dalam akar
anda&#46; Gunakan titik akhir HTTPS dipercayai milik toolbox anda sendiri&#58;

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

penyesuai menghantar token pembawa Foundry ke URL itu&#46; `.env`Sahkan dahulu
Gunakan klien MCP yang disahkan dengan titik akhir khusus

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **versi.** dan **untuk memeriksa nama alat&#46; Penyenaraian membuktikan penemuan, bukan akses hiliran&#58; uji panggilan alat** baca sahaja sebelum menaikkan taraf versi&#46;
> `tools/list` Jalankan sampel penggunaan
> Dari akar repositori&#58;

### Buka URL DevUI setempat yang dicetak untuk port

Jika diminta, gunakan token DevUI yang dicetak dalam

```bash
python lesson-6-toolbox/toolbox_agent.py
```

terminal anda; token itu hanya untuk sesi setempat ini&#46; Untuk contoh di atas, minta “Cari dalam **8096**. Microsoft Learn prasyarat untuk toolbox Foundry&#46;” Semak nama dan argumen alat sebelum
meluluskan carian&#46; Jika penemuan atau panggilan memulangkan
atau
, semak identiti yang mengakses toolbox dan, secara berasingan, sambungan yang mengakses perkhidmatan hilirannya&#46; `401` Untuk menyemak pendawaian sampel `403`tanpa Azure
jalankan

Ia menggunakan pelayan MCP gelung balik dan token sintetik, bukannya projek Foundry&#46; **5&#46; Pemberversian&#58; hantar perubahan alat dengan selamat**, Pemberversian Toolbox memberi anda kawalan jelas tentang masa perubahan berkuat kuasa&#58; `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Cipta

---

## versi toolbox baharu dengan set alat yang dikemas kini&#46;

Uji

1. **versi itu pada titik akhir khusus** pembangun
2. **&#46;** Naikkan taraf (kepada) apabila anda sudah bersedia&#46;
3. **Setiap ejen yang menghala ke titik akhir** pengguna `default_version` akan menggunakan versi yang dinaikkan taraf secara automatik —

tiada **perubahan kod, tiada penggunaan semula** Versi pertama yang anda cipta dinaikkan taraf secara automatik menjadi lalai&#46; **Ini ialah padanan tadbir urus alat bagi penggunaan biru
hijau&#58; anda mengesahkan perubahan secara berasingan,**. (kemudian menukar lalai untuk semua pengguna serentak&#46;)

6&#46; Tadbir urus&#58; cara Toolbox meningkatkan kawalan/Toolbox
dikawal selia secara lalai

---

## Tuil tadbir urus yang perlu anda ketahui&#58;

RBAC **Berikan peranan**. Foundry User

- **pada projek toolbox kepada.** pembangun **yang** mengurus versi dan, untuk aliran OAuth, setiap **pengguna akhir** yang identitinya diproksikan&#46;
  Ejen gesaan juga memerlukan penetapan pada identiti instans mereka sendiri&#46; Bagi ejen terhos, **sahkan identiti pemanggil dan keperluan pengesahan sambungan, bukannya menganggap** kebenaran pembangun anda turut terpakai pada masa jalan&#46;
  Bukti kelayakan berpusat
  Bukti kelayakan alat disimpan dalam
  sambungan
- **Foundry, bukannya dalam kod ejen.** atau **fail&#46; Platform menyuntikkannya dan menyegarkan token semasa masa jalan&#46;**, Guardrail
  Dasar `.env` RAI
- **Lampirkan dasar AI bertanggungjawab bernama pada versi toolbox melalui (&#46; Ia berjalan pada).** lapisan toolbox
  `policies.rai_config.rai_policy_name`secara berasingan daripada sebarang **penapis kandungan peringkat model, menyaring input dan output alat&#46;**, Kelulusan MCP
  melaporkan dasar bagi setiap alat&#46; Titik akhir toolbox
- **tidak.** `tools/list` menyekat **untuk**
  &#58; `tools/call` masa jalan ejen `require_approval="always"`mesti berhenti seketika dan menunggu **keputusan pengguna sebelum setiap panggilan&#46; Jangan gantikan dasar metadata penyesuai dengan tetapan menyeluruh “jangan sekali&#45;kali perlukan”&#46; Lihat** Kuatkuasakan kelulusan alat
  Rangkaian peribadi
  Toolbox menyokong konfigurasi rangkaian maya untuk perusahaan yang [mengekalkan trafik dalam rangkaian mereka&#46;](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Keterlihatan.** Oleh sebab alat dikatalogkan secara berpusat, akhirnya anda memperoleh inventori tentang perkara yang
  wujud dan siapa yang menggunakannya&#46;
- **Latihan amali.** Ubah suai Pelajaran 4
  Ejen Pelajaran 4 mengkodkan alat MCP Microsoft Learn secara keras&#46; Lakarkan cara anda

---

## akan memindahkan alat itu ke dalam

1. **toolbox dan menghalakan semula.** ke titik akhir pengguna toolbox&#46; Apakah yang berubah dalam
   ? Apakah yang tidak lagi berada di situ? `agent-tools` Rancang kenaikan versi `main.py` Anda perlu menambah alat Web Search ke toolbox langsung yang digunakan oleh lima
   ejen&#46; Huraikan urutan cipta → uji → naik taraf dan jelaskan sebab tiada satu pun daripada lima ejen itu `main.py`perlu digunakan semula&#46;
2. **Pilih identiti pengesahan.** Bagi ejen terhos yang memanggil alat MCP berasaskan OAuth melalui
   toolbox, senaraikan identiti yang memerlukan peranan
   Foundry User
3. **dan sebabnya&#46;.** Penempatan guardrail
   Terangkan perbezaan antara penapis kandungan peringkat model dengan **guardrail toolbox, dan berikan satu senario yang memerlukan guardrail toolbox secara khusus&#46;** Berkaitan&#58; skill
4. **Toolbox berkongsi.** alat
   perkara yang boleh dipanggil oleh ejen

---

## &#46; Sebuah

skill **berkongsi** (arahan)pakej pengetahuan berversi yang diikuti oleh ejen **Pelajaran 14** pratonton **membandingkan kedua&#45;duanya dan menunjukkan cara mencipta serta membuat versi skill&#46;** (Sumber). [Cipta, uji dan gunakan toolbox dalam Foundry](../lesson-14-memory-and-skills/README.md) (Katalog alat — Foundry Agent Service) Microsoft Agent Framework — penyedia Microsoft Foundry

---

## alat

- [Gambaran keseluruhan Guardrails](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Mulakan dengan Foundry dalam VS Code](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Foundry Toolkit (Model Context Protocol)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Gambaran keseluruhan Foundry Agent Service](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Ejen gesaan dalam Foundry Agent Service (Gunakan harness Microsoft Copilot dengan ejen gesaan)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [pratonton](https://modelcontextprotocol.io/)
- [Pengumuman harness Microsoft Copilot dan daya tahan ejen terhos](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Ejen berkuasa harness Microsoft Copilot dalam Copilot Studio](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copilot harness (alat)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [skills](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [alat](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Bandingkan ejen deklaratif dan ejen enjin tersuai untuk Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrasi Microsoft Agent Framework dengan Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Sebelumnya:** [Pelajaran 5 — Ejen Dihoskan untuk Pengeluaran](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Seterusnya:** [Pelajaran 7 — Berbilang Ejen & A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan perkhidmatan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Walaupun kami berusaha untuk ketepatan, sila ambil maklum bahawa terjemahan automatik mungkin mengandungi kesilapan atau ketidaktepatan. Dokumen asal dalam bahasa asalnya harus dianggap sebagai sumber yang sahih. Untuk maklumat penting, terjemahan oleh manusia profesional adalah disyorkan. Kami tidak bertanggungjawab terhadap sebarang salah faham atau salah tafsir yang timbul daripada penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
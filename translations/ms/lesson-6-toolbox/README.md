# Pelajaran 6: Microsoft Toolbox — Alat Terkawal untuk Ejen

Oleh [Pelajaran 5](../lesson-5-hosted-agents-production/README.md) ejen terhos anda berjalan dalam
pengeluaran dengan kedudukan storan dan tadbir urus yang diperlukan oleh organisasi anda. Tetapi lihat semula
ejen Lesson 4: setiap alat telah **dikodkan keras** ke dalam `main.py` — URL Microsoft Learn MCP, stor vektor carian fail dan sebagainya. Itu berfungsi untuk satu ejen. Ia
carian fail dan sebagainya. Itu berfungsi untuk satu ejen. Ia **tidak** boleh diskalakan kepada
organisasi yang mempunyai berpuluh-puluh ejen dan pasukan.

Pelajaran ini memperkenalkan **Microsoft Toolbox**: cara Foundry membolehkan anda menentukan set terpilih
alat **sekali**, menguruskannya **secara berpusat**, dan mendedahkannya kepada mana-mana ejen melalui satu **titik akhir tunggal
yang ditadbir**. Perkhidmatan [Toolbox tersedia secara umum](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
alat individu dan integrasi klien mungkin mempunyai status keluaran yang berbeza.

## Objektif Pembelajaran

Pada akhir pelajaran ini, anda akan dapat:

- Terangkan masalah lambakan alat yang diselesaikan oleh Toolbox.
- Huraikan cara membina, menemukan, menggunakan dan mentadbir alat toolbox.
- **Bina** versi toolbox dengan Foundry SDK.
- **Gunakan** toolbox daripada ejen Microsoft Agent Framework setempat melalui satu titik akhir MCP.
- Gunakan **pengversian** untuk melancarkan perubahan alat tanpa perubahan kod ejen atau penggunaan semula.
- Gunakan **tadbir urus**: RBAC, suntikan kelayakan dan dasar kawalan (RAI) .

---

## Prasyarat

1. Telah menamatkan [Lesson 4](../lesson-4-agentdeployment/README.md) dan sebaik-baiknya
   [Lesson 5](../lesson-5-hosted-agents-production/README.md).
2. Projek **Microsoft Foundry** dengan kebenaran untuk mencipta dan mengurus sumber toolbox.
3. **Azure CLI** telah disahkan: `az login`. Sampel meminta token untuk
   `https://ai.azure.com/.default` menggunakan identiti pembangun anda.
4. **Python 3.12+** dengan kebergantungan kursus dipasang (`python -m pip install -r requirements.txt`
   dari akar repositori).
5. Penggunaan model (contohnya `gpt-5.1`). Dalam akar `.env`, tetapkan `FOUNDRY_PROJECT_ENDPOINT`
   kepada titik akhir projek anda dan `FOUNDRY_MODEL` kepada **nama penggunaan**.

---

## 1. Masalah: lambakan alat

Satu ejen boleh bergantung pada banyak alat — API REST, pelayan MCP, penyambung dan aliran — setiap satunya
dengan model pengesahan dan pasukan pemiliknya sendiri. Apabila anda mengembangkannya merentas organisasi:

- Pasukan **melaksanakan semula alat yang sama** secara berasingan.
- **Kelayakan pendua diwujudkan** merentas ejen dan repositori.
- **Tadbir urus menjadi tidak konsisten** — setiap ejen menguatkuasakan (atau terlupa akan) dasar secara tersendiri.
- Terdapat **sedikit keterlihatan** tentang alat yang tersedia atau pihak yang menggunakannya.

Pembangun tersekat — bukan kerana model tidak berupaya, tetapi kerana **integrasi alat menjadi
kesesakan**.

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

Perusahaan sudah mempunyai infrastrukturnya — get laluan, peti besi kelayakan, dasar dan kebolehcerapan.
Perkara yang tiada ialah pengalaman pembangun yang membungkus semua itu menjadi sesuatu yang **boleh digunakan semula,
boleh ditemukan dan ditadbir secara lalai**. Itulah Toolbox.

---

## 2. Apakah itu Toolbox

Sebuah **Toolbox** ialah **sumber Foundry terurus**. Anda menentukan set alat terpilih sekali, mengurus
alat tersebut secara berpusat dalam Foundry dan mendedahkannya melalui **satu titik akhir yang serasi dengan MCP** yang boleh digunakan oleh mana-mana
ejen. Semasa masa jalan, platform mengendalikan **suntikan kelayakan, penyegaran token dan
penguatkuasaan dasar perusahaan**.

Oleh sebab toolbox ialah sumber terurus, anda boleh menambah, mengalih keluar atau mengkonfigurasi semula alat **tanpa
mengubah kod dalam ejen anda** — ejen sentiasa bersambung ke titik akhir yang sama.

Gambaran keseluruhan [Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
menerangkan empat cara untuk bekerja dengan alat:

| Aspek | Fungsi yang disediakan |
|--------|-----------------|
| **Bina** | Pilih alat, konfigurasikan sambungannya dan terbitkan versi. |
| **Temukan** | Gunakan carian alat untuk mencari alat yang berkaitan tanpa menyenaraikan setiap takrif dalam setiap permintaan model. |
| **Gunakan** | Sambungkan ejen kepada satu titik akhir serasi MCP untuk menemukan dan memanggil alat. |
| **Tadbir** | Urus akses, dasar dan kenaikan versi secara berpusat. |

Antara muka penggunaan adalah **terbuka**: mana-mana masa jalan atau klien serasi MCP boleh menggunakan toolbox —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio atau
kod tersuai.

Toolbox dikongsi merentas jenis ejen, bukan dikhaskan untuk ejen terhos.
Ejen prompt yang menggunakan harness Microsoft Copilot **(pratonton)** boleh memanggil toolbox, tetapi identiti tika miliknya sendiri
memerlukan peranan **Foundry User** pada projek, secara berasingan daripada peranan pengguna anda.
Berikan peranan itu hanya selepas ejen diwujudkan; lihat
[prasyarat identiti harness](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Jenis alat yang boleh terkandung dalam toolbox

Carian Web · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Ejen-ke-Ejen
(A2A)** · Fabric IQ · Carian Alat · Work IQ · Automasi Pelayar · Rujukan Kemahiran (pratonton), serta
**kawalan (RAI) dasar** yang digunakan pada lapisan toolbox.

> **Petua:** Gunakan nama yang berbeza dan perihalan yang jelas supaya model dapat membezakan alat yang serupa.
> Semak [panduan toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> untuk sokongan mengikut alat, rantau, model dan klien.

---

## 3. Bina toolbox

Dengan pakej kursus `azure-ai-projects` , gunakan `project.toolboxes.create_version` dan kelas alat khusus toolbox. Contoh berikut menerbitkan versi yang mengandungi carian dokumentasi
Microsoft Learn yang baca sahaja.
Menjalankannya akan menulis kepada projek Foundry anda **Jika anda sudah**. mempunyai toolbox, langkau langkah ini dan gunakan titik akhir penggunaannya.
Pelayan MCP Learn awam tidak memerlukan kelayakan perkhidmatan hiliran. Untuk pelayan yang dilindungi,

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

konfigurasikan sambungan Foundry
dan rujuk **nya; jangan letakkan kunci API** dalam ejen anda. Anda juga boleh mengurus toolbox dengan REST API, `project_connection_id`, atau Foundry Toolkit.
4. Gunakan toolbox daripada ejen anda `azd`Toolbox mendedahkan

---

## titik akhir MCP

Terdapat dua corak: **Peranan**. Titik akhir

| Masa penggunaan | Pengguna toolbox | Sambungkan ejen. Sentiasa menyediakan versi |
|------|----------|-------------|
| **lalai** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Pembangun toolbox **Uji versi tertentu sebelum menaikkannya.**. |
| **Sambungkan ejen ke titik akhir** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | pengguna |

> **Oleh sebab titik akhir itu sentiasa menyediakan versi lalai, anda *boleh menaikkan versi baharu* tanpa mengubah kod ejen atau menggunakan semula.** Sambungkan ejen setempat
> menggunakan **, yang disediakan oleh pakej**.

### prakeluaran

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) . Tidak seperti alat MCP terhos yang dipanggil oleh perkhidmatan model, `FoundryToolbox`penyesuai ini berjalan dalam proses ejen anda. Ia mengesahkan
kedua-dua `agent-framework-foundry-hosting` penemuan alat dan panggilan alat
serta memetakan tetapan kelulusan setiap alat dalam toolbox kepada permintaan kelulusan Agent Framework. **Tetapkan pemboleh ubah ini dalam akar** anda. Gunakan titik akhir HTTPS dipercayai milik toolbox anda sendiri:
penyesuai menghantar token pembawa Foundry ke URL tersebut.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Sahkan dahulu `.env`Gunakan klien MCP yang disahkan dengan titik akhir
khusus versi dan

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **untuk memeriksa nama alat. Penyenaraian membuktikan penemuan, bukan akses perkhidmatan hiliran: uji panggilan alat.** baca sahaja sebelum menaikkan versi. **Jalankan sampel penggunaan** Dari akar repositori:
> `tools/list` Buka URL DevUI setempat yang dipaparkan untuk port
> Jika diminta, gunakan token DevUI yang dipaparkan dalam terminal anda; token itu hanya untuk sesi setempat ini. Untuk contoh di atas, minta “Cari Microsoft Learn untuk prasyarat bagi toolbox Foundry.” Semak nama dan argumen alat sebelum meluluskan carian. Jika penemuan atau panggilan mengembalikan

### atau

, semak identiti yang mengakses toolbox dan, secara berasingan, sambungan yang mengakses perkhidmatan hilirannya.

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Untuk menyemak pendawaian sampel **8096**. tanpa Azure
jalankan
Ia menggunakan pelayan MCP gelung balik dan token sintetik, bukannya projek Foundry.
5. Pengversian: lancarkan perubahan alat dengan selamat `401` Pengversian toolbox memberi anda kawalan nyata tentang masa perubahan berkuat kuasa: `403`Cipta
versi toolbox baharu dengan set alat yang dikemas kini.

Uji **dengan titik akhir khusus versi**, pembangun `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
.

---

## Naikkan

kepada

1. **apabila anda sudah bersedia.** Setiap ejen yang menunjuk ke titik akhir
2. **pengguna** akan memperoleh versi yang dinaikkan secara automatik — (tiada) perubahan kod dan tiada penggunaan semula
3. **Versi pertama yang anda cipta dinaikkan secara automatik menjadi versi lalai.** Ini ialah padanan tadbir urus alat bagi pelaksanaan biru `default_version` hijau: anda mengesahkan perubahan secara terasing,

kemudian menukar versi lalai untuk semua pengguna serentak. **6. Tadbir urus: cara Toolbox meningkatkan kawalan** Toolbox **ditadbir secara lalai
Tuas tadbir urus yang perlu anda ketahui:**. (RBAC)

Berikan peranan/Foundry User
pada projek toolbox kepada

---

## pembangun

yang **mengurus versi dan, bagi aliran OAuth, kepada setiap**. pengguna akhir

- **yang identitinya diproksikan..** Ejen prompt juga memerlukan penetapan peranan itu pada identiti tika masing-masing. Bagi ejen terhos, **sahkan identiti pemanggil dan keperluan pengesahan sambungan, bukannya menganggap** kebenaran pembangun anda turut terpakai pada masa jalan. **Kelayakan berpusat** Kelayakan alat disimpan dalam
  sambungan **Foundry, bukan dalam kod ejen** atau
  fail. Platform menyuntikkannya dan menyegarkan token semasa masa jalan.
  Kawalan
  dasar RAI
- **Lampirkan dasar AI bertanggungjawab bernama pada versi toolbox melalui.** . Ia berjalan pada **lapisan toolbox**, secara berasingan daripada mana-mana
  penapis kandungan peringkat model, dengan menapis input dan output alat. `.env` Kelulusan MCP
- **melaporkan dasar bagi setiap alat. Titik akhir toolbox (tidak).** menyekat
  `policies.rai_config.rai_policy_name`untuk **: masa jalan ejen**, mesti berhenti seketika dan menunggu
  keputusan pengguna sebelum setiap panggilan. Jangan gantikan dasar metadata penyesuai dengan arahan menyeluruh “jangan sekali-kali memerlukan kelulusan”. Lihat
- **Kuatkuasakan kelulusan alat.** `tools/list` Rangkaian persendirian **Toolbox menyokong konfigurasi rangkaian maya untuk perusahaan yang**
  mengekalkan trafik di dalam rangkaian mereka. `tools/call` Keterlihatan `require_approval="always"`Oleh sebab alat dikatalogkan secara berpusat, akhirnya anda mendapat inventori tentang perkara yang **tersedia dan pihak yang menggunakannya.** Latihan amali
  Ubah suai Lesson 4
  Ejen Lesson 4 menetapkan alat MCP Microsoft Learn secara keras. Lakarkan cara anda [akan memindahkan alat itu ke dalam](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **toolbox dan mengarahkan semula.** ke pengguna toolbox
  titik akhir. Apakah yang berubah dalam
- **? Apakah yang tidak lagi berada di situ?.** Rancang peningkatan versi
  Anda perlu menambah alat Carian Web pada toolbox aktif yang digunakan oleh lima ejen. Huraikan urutan cipta → uji → naikkan dan terangkan sebab tiada satu pun daripada lima ejen itu

---

## perlu digunakan semula.

1. **Pilih identiti pengesahan.** Bagi ejen terhos yang memanggil alat MCP berasaskan OAuth melalui
   toolbox, senaraikan identiti yang memerlukan peranan `agent-tools` Foundry User `main.py` dan sebabnya.
   Penempatan kawalan `main.py`Terangkan perbezaan antara penapis kandungan peringkat model dengan kawalan
2. **toolbox, dan berikan satu senario yang memerlukan kawalan toolbox secara khusus..** Berkaitan: kemahiran
   Toolbox berkongsi
   alat
3. **perkara yang boleh dipanggil oleh ejen.** . Satu
   kemahiran **berkongsi** arahan
4. **pakej pengetahuan berpengversian yang diikuti oleh ejen.** Lesson 14
   pratonton

---

## membandingkan kedua-duanya serta menunjukkan cara mencipta dan mengversikan kemahiran.

Sumber **Cipta, uji dan gunakan toolbox dalam Foundry** (Katalog alat — Foundry Agent Service)Microsoft Agent Framework — Pembekal Microsoft Foundry **alat** Gambaran keseluruhan kawalan **Mulakan penggunaan Foundry dalam VS Code** (Foundry Toolkit). [Model Context Protocol](../lesson-14-memory-and-skills/README.md) (Gambaran keseluruhan Foundry Agent Service) Ejen prompt dalam Foundry Agent Service

---

## Gunakan harness Microsoft Copilot dengan ejen prompt

- [pratonton](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Pengumuman harness Microsoft Copilot dan daya tahan ejen terhos](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Ejen berkuasa harness Microsoft Copilot dalam Copilot Studio (Sumber tambahan: ejen dalam Copilot Studio)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [-](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [- (-)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [-](https://modelcontextprotocol.io/)
- [-](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [-](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [- (-)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [-](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [-](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Bandingkan ejen deklaratif dan ejen enjin tersuai untuk Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrasi Microsoft Agent Framework dengan Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Sebelumnya:** [Pelajaran 5 — Ejen Terhos untuk Produksi](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Seterusnya:** [Pelajaran 7 — Berbilang Ejen & A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan perkhidmatan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Walaupun kami berusaha untuk ketepatan, sila ambil maklum bahawa terjemahan automatik mungkin mengandungi kesilapan atau ketidaktepatan. Dokumen asal dalam bahasa asalnya harus dianggap sebagai sumber yang sahih. Untuk maklumat penting, terjemahan oleh manusia profesional adalah disyorkan. Kami tidak bertanggungjawab terhadap sebarang salah faham atau salah tafsir yang timbul daripada penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
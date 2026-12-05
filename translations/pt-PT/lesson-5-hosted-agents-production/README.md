# Aula 5: Agentes Hospedados em Produção — Armazenamento, Memória e Governança

Na [Lição 4](../lesson-4-agentdeployment/README.md) implementou o Agente de Integração para Desenvolvedores
como um **Agente Hospedado Microsoft Foundry** e colocou um frontend ChatKit diante dele. Essa
lição respondeu *"como envio um agente?"*. Esta lição responde às perguntas que surgem a seguir
numa empresa: **Onde são armazenados os dados do meu agente? Quem os controla? Como cumpro os requisitos de conformidade,
de redes e de governança?**

A ideia mais importante desta lição é a diferença entre um **Agente Hospedado** e um
**Host de Capacidades** — dois conceitos fáceis de confundir, mas que resolvem problemas completamente diferentes.






- Explicar o que é um **Host de Capacidades** e exatamente quando precisa de um.
- Escolher entre **configuração básica do agente** (armazenamento gerido pela Microsoft) e **configuração padrão do agente**
  (traga os seus próprios recursos do Azure).
- Compreender como o **histórico de conversas, carregamentos de ficheiros e armazenamentos vetoriais** são
  persistidos, e como redirecioná-los para o seu próprio Azure Cosmos DB, Azure Storage e Azure AI Search.
- Aplicar controlos de governança: soberania de dados, redes privadas e **aprovação da ferramenta Hosted MCP**.






1. Completo [Lesson 4](../lesson-4-agentdeployment/README.md) — já tem um agente alojado implementado.
2. Um projeto **Microsoft Foundry** e uma conta Azure com permissão para criar recursos
   (Cosmos DB, Storage, Azure AI Search) e atribuir funções na subscrição/grupo de recursos.
3. **Azure CLI** autenticada: `az login` (e `az account set --subscription <id>` se tiver
   mais do que uma subscrição).
4. **Azure Developer CLI** (`azd`) instalada — usada para o fluxo de provisionamento do setup padrão.
5. **Python 3.12+** com as dependências do curso instaladas (`pip install -r ../requirements.txt`).
6. Uma implantação de modelo atual, não descontinuada (por exemplo `gpt-5.1`). Evitar GPT-4o / GPT-4.1 descontinuados.

> Esta lição é maioritariamente conceptual e focada no plano de controlo. Pode lê-la de ponta a ponta sem
> provisionar nada, e depois usar os exercícios práticos quando estiver pronto para configurar um
> setup padrão.

---

## 1. Agentes Alojados: o que o Foundry gere para si

Um **Agente Alojado** é um agente cujo *ambiente de execução* é totalmente gerido pelo Microsoft
Foundry Agent Service. Quando implementa um agente alojado (como fez na Lesson 4), o Foundry fornece:

- **Computação** — o runtime que executa o código e ferramentas do agente.
- **Escalonamento** — réplicas que aumentam ou diminuem conforme a carga (ver `agent.yaml` `scale` na Lesson 4).
- **Identidade** — uma identidade gerida para o agente, que se autentica na Azure sem segredos.
- **Observabilidade** — tracing e telemetria (ver a secção de observabilidade na Lesson 3).
- **Gestão de sessões** — threads/conversas, para que chats de múltiplos turnos "lembrem-se" dos turnos anteriores.

> **Ponto chave:** Não precisa de configurar um Capability Host apenas para *executar* um Agente
> Alojado. Um agente alojado funciona imediatamente na infraestrutura gerida pela Microsoft.

---

## 2. Agentes Alojados vs Capability Hosts

**Agentes Alojados e Capability Hosts resolvem problemas diferentes.**

**Agentes Alojados** fornecem o ambiente de execução gerido pela Microsoft, incluindo computação, escalonamento,
identidade, observabilidade e gestão de sessões. Não precisa de Capability Hosts apenas para executar
um Agente Alojado.

**Capability Hosts** só são necessários quando quer que o Agent Service use **recursos propriedade do cliente**
em vez do armazenamento gerido pela Microsoft. Se estiver satisfeito com o armazenamento,
pesquisa vetorial e persistência de conversação geridos por padrão pela Microsoft, **não é necessária qualquer
configuração de Capability Host.**

Se a sua organização requer **soberania de dados, redes privadas, controlos de conformidade ou
armazenamento nas suas próprias instâncias Azure Cosmos DB, Azure Storage Account e Azure AI Search**, então
deve configurar Capability Hosts para ligar o Agent Service a esses recursos.

Em resumo:

> Um **Agente Alojado** é sobre *onde o seu agente corre*. Um **Capability Host** é sobre *onde vivem os dados do seu
> agente*.

| Assunto | Agente Alojado | Capability Host |
|---------|--------------|-----------------|
| Computação / escalonamento / identidade | ✅ Fornecido | — |
| Observabilidade / tracing | ✅ Fornecido | — |
| Gestão de sessões de conversa e threads | ✅ Fornecido | Redirecciona *onde é armazenado* |
| Onde o histórico da conversa é armazenado | Gerido pela Microsoft por padrão | A sua Azure Cosmos DB |
| Onde os ficheiros carregados são armazenados | Gerido pela Microsoft por defeito | A sua Conta de Armazenamento Azure |
| Onde as embeddings vetoriais são armazenadas | Gerido pela Microsoft por defeito | A sua Azure AI Search |
| Necessário para executar um agente? | ✅ Sim (é *o* host do agente) | ❌ Não — opcional |
| Necessário para soberania de dados / BYO armazenamento? | ❌ Não suficiente sozinho | ✅ Sim |

---

## 3. Configuração básica vs padrão do agente

Foundry descreve as duas configurações de dados como configuração de agente **básica** e **padrão**.

```mermaid
flowchart TD
    Q{"Do you need data sovereignty,<br/>private networking, or storage<br/>in your own Azure resources?"}
    Q -->|No| BASIC
    Q -->|Yes| STD

    subgraph BASIC["Basic agent setup (default)"]
        A1["Hosted Agent"]
        A1 --> M1["Microsoft-managed<br/>conversation storage"]
        A1 --> M2["Microsoft-managed<br/>file storage"]
        A1 --> M3["Microsoft-managed<br/>vector search"]
    end

    subgraph STD["Standard agent setup (Capability Hosts)"]
        B1["Hosted Agent"]
        B1 --> C1["Your Azure Cosmos DB<br/>(threadStorageConnections)"]
        B1 --> C2["Your Azure Storage Account<br/>(storageConnections)"]
        B1 --> C3["Your Azure AI Search<br/>(vectorStoreConnections)"]
    end
```

### Quando manter a configuração básica (sem Capability Host)

- Desenvolvimento, prototipagem e testes.
- Ferramentas internas onde o armazenamento gerido pela Microsoft satisfaz a sua política de tratamento de dados.
- Quer o caminho mais rápido para um agente funcional com a menor infraestrutura.

### Quando precisa de configuração padrão (Capability Hosts)

- **Soberania dos dados** — todos os dados do agente devem permanecer na sua subscrição/região Azure.
- **Controlo de segurança** — deve usar as suas próprias contas de armazenamento, bases de dados e serviços de pesquisa.
- **Conformidade** — possui requisitos regulatórios ou organizacionais sobre onde os dados residem.
- **Rede privada** — o tráfego deve permanecer dentro da sua rede virtual (BYO rede virtual).

> **Recomendação da Microsoft:** use contas/projetos Foundry *separados* para configuração padrão vs
> básica. Evite misturar tipos de configuração na mesma conta Foundry.

---

## 4. Como funcionam os Capability Hosts

Um **Capability Host** é um sub-recurso que configura em **dois âmbitos**: a **conta** Foundry
e o **projeto** Foundry. Indica ao Agent Service onde armazenar e processar os dados do agente:
histórico de conversas, ficheiros carregados e armazenamentos vetoriais.

Duas regras são as mais importantes:

1. **Conta antes do projeto.** Não pode criar um capability host de projeto a menos que um
   capability host a nível de conta já exista.
2. **Sem herança de configuração.** O capability host do **projeto** é o que o Agent Service
   realmente lê para decidir que recursos de armazenamento/conversa/vetor usar. As ligações a nível de conta não são
   automaticamente usadas por um projeto — o capability host do projeto deve
   referenciá-las explicitamente.

### Ligações necessárias para uma configuração padrão

Os capability hosts referenciam **ligações** (criadas na sua conta/projeto Foundry) que apontam para
os seus recursos Azure:

| Propriedade do capability host | Armazena | O seu recurso Azure |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Definições do agente + histórico de conversas | Azure Cosmos DB |
| `storageConnections` | Ficheiros carregados / armazenamento blob | Conta de Armazenamento Azure |
| `vectorStoreConnections` | Embeddings vetoriais para recuperação/pesquisa | Azure AI Search |
| `aiServicesConnections` *(opcional)* | As suas próprias implantações de modelos | Azure OpenAI |

Cada ligação deve ter preenchidos `authType`, `category`, `target` (o **URL do endpoint** do serviço, não o
ID do recurso), e `metadata.ResourceId` (o ID completo do recurso Azure), ou o Agent Service
não conseguirá resolver o recurso em tempo de execução.

### Configuração dos capability hosts (plano de controlo)

Os capability hosts são atualmente geridos através do **Azure Resource Manager REST API** (ainda não existe
SDK para gestão de capability hosts). Primeiro crie o capability host da **conta**:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Depois crie o capability host do **projeto** que referência as suas ligações:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/projects/{project}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": {
    "capabilityHostKind": "Agents",
    "threadStorageConnections": ["my-cosmosdb-connection"],
    "vectorStoreConnections":  ["my-ai-search-connection"],
    "storageConnections":      ["my-storage-connection"]
  }
}
```

> **Restrições a lembrar:**
> - **Um host de capacidade por âmbito.** Um segundo no mesmo âmbito retorna `409 Conflict`.
> - **Sem atualizações.** Para alterar a configuração deve **eliminar e recriar** o host de capacidade.
> - **A eliminação é destrutiva.** Eliminar um host de capacidade remove o acesso dos agentes aos ficheiros,
>   conversas e armazenamentos vetoriais que ele apontava.

### Verificar se funciona

Após configuração, execute uma conversa de teste e confirme que:

- As conversas aparecem na **sua Azure Cosmos DB**.
- Os ficheiros carregados aparecem na **sua conta Azure Storage**.
- Os dados vetoriais aparecem no **seu índice Azure AI Search**.

---

## 5. Gestão da memória e contexto

"Gestão de sessão" (uma funcionalidade do Agente Hospedado) e "onde os tópicos são armazenados" (uma
preocupação do Host de Capacidade) juntam-se para dar ao seu agente **memória**:

- Um **tópico** (conversa) contém as interações ordenadas de uma conversa. A API de Respostas junta
  os tópicos via `previous_response_id` (visto nos testes de Fumaça da Aula 4).
- No **configuração básica**, o estado do tópico/conversa vive num armazenamento gerido pela Microsoft.
- No **configuração standard**, esse mesmo estado é persistido na **sua Azure Cosmos DB** através do
  `threadStorageConnections` — dando-lhe um histórico de conversa duradouro, consultável e soberano.

Esta é a diferença entre um agente que "lembra dentro de uma sessão" e um sistema empresarial em
que todas as conversas são mantidas no seu próprio limite de conformidade.

---

## 6. Lista de verificação de governação e segurança

Utilize esta lista de verificação ao promover um agente hospedado de protótipo a produção:

- [ ] **Decida configuração básica vs standard** usando as questões no §3 — documente a decisão.
- [ ] **Soberania de dados:** se necessário, configure Hosts de Capacidade para que o histórico de conversas
      (Cosmos DB), ficheiros (Storage) e vetores (AI Search) fiquem na sua subscrição/região.
- [ ] **Rede privada:** para configuração standard, restrinja o tráfego com Bring Your Own Virtual
      Network para que os dados não possam sair da sua rede (ajuda a prevenir a exfiltração de dados).
- [ ] **RBAC:** conceda o menor privilégio. Criar hosts de capacidade requer **Colaborador** na
      conta Foundry; atribuir acesso aos seus recursos Azure requer **Administrador de Acesso de Utilizadores**
      ou **Proprietário**.
- [ ] **Governação da ferramenta MCP hospedada:** reveja cada servidor MCP que o seu agente pode chamar e
      defina um **modo de aprovação** (veja §7). Nunca exponha uma ferramenta externa não revista a um agente em produção.
- [ ] **Observabilidade:** confirme que o tracing/telemetria está ligado (Aula 3) para que possa auditar chamadas de ferramentas.
- [ ] **Custo:** os recursos BYO (Cosmos DB, AI Search, Storage) são faturados à *sua* subscrição —
      dimensione e monitorize-os. A configuração básica inclui armazenamento no serviço gerido.

---

## 7. Ferramentas MCP hospedadas & fluxos de aprovação

O Agente de Integração de Desenvolvedor na Aula 4 já utiliza uma **ferramenta MCP hospedada** — o
[servidor MCP Microsoft Learn](https://learn.microsoft.com/api/mcp) — adicionada com:

```python
client.get_mcp_tool(
    name="Microsoft Learn MCP",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

O **Protocolo de Contexto de Modelo (MCP)** é um standard aberto que permite a um agente descobrir e chamar
ferramentas externas através de uma interface uniforme. As **ferramentas MCP hospedadas** permitem que o Foundry chame um servidor MCP em
nome do agente. Dois mecanismos de governação são importantes em produção:

- **`approval_mode`** — controla se um humano/chamador deve aprovar cada invocação de ferramenta.
  - `never_require` é conveniente para um servidor apenas de leitura e de confiança, como o Microsoft Learn.
  - Para servidores que podem **escrever** ou aceder a sistemas sensíveis, exija aprovação para que uma chamada seja
    revista antes de ser executada. Este é o seu **fluxo de trabalho de aprovação**.
- **Lista de permissão de servidores** — conecte apenas servidores MCP que tenha revisto e em quem confie. Trate um
  URL MCP como qualquer outra dependência de produção.

> **Experimente:** altere o `approval_mode` do agente da Lição 4 para exigir aprovação, redeploy e
> observe como as chamadas de ferramentas agora pausam para confirmação antes de executar.

---

## Exercícios práticos

1. **Classifique um cenário.** Para cada um destes, decida configuração *básica* ou *padrão* e justifique:
   (a) uma demonstração de hackathon, (b) um assistente de onboarding em saúde que lida com PII, (c) um bot FAQ interno,
   (d) um agente bancário que deve manter todos os dados na região.
2. **Mapeie o armazenamento.** Para o agente da Lição 4, liste qual propriedade capability-host armazenaria
   (a) o histórico de chat, (b) ficheiros de funcionários carregados, (c) embeddings vetoriais.
3. **Desenhe um fluxo de aprovação.** Adicione uma ferramenta MCP hipotética de "criar ticket Jira" ao agente.
   Que `approval_mode` utilizaria e porquê?
4. **Compensação de custos.** Escreva duas ou três frases sobre as implicações de custo de passar de uma configuração básica
   para padrão para um agente de alto tráfego.

---

## Recursos

- [Capability hosts — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Configuração padrão de agentes (preparação empresarial integrada)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Use os seus próprios recursos](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Configurar o ambiente do seu agente (básico vs standard)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Configurar rede privada para o Serviço de Agente Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Adicionar uma ligação ao seu projeto](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Servidor Microsoft Learn MCP](https://learn.microsoft.com/training/support/mcp)
- [Protocolo de Contexto de Modelo](https://modelcontextprotocol.io/)

---

**Anterior:** [Lição 4 — Desdobramento do Agente](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Seguinte:** [Lição 6 — Caixa de Ferramentas Microsoft](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido utilizando o serviço de tradução automática [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, esteja ciente de que traduções automáticas podem conter erros ou imprecisões. O documento original na sua língua nativa deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas resultantes da utilização desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
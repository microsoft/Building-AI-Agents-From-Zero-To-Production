# Lição 5: Agentes Hospedados em Produção — Armazenamento, Memória e Governança

Na [Lição 4](../lesson-4-agentdeployment/README.md) você implantou o
Agente de Onboarding de Desenvolvedores como um **Hosted Agent do Microsoft Foundry** e colocou um frontend do ChatKit à frente dele. Aquela
lição respondeu *"como faço para lançar um agente?"*. Esta lição responde às perguntas que vêm a seguir
em uma empresa: **Onde os dados do meu agente são armazenados? Quem os controla? Como atendo aos requisitos de conformidade,
rede e governança?**

A ideia mais importante desta lição é a diferença entre um **Hosted Agent** e um
**Capability Host** — dois conceitos que podem ser facilmente confundidos, mas resolvem problemas completamente diferentes
.

## Objetivos de aprendizagem

Ao final desta lição, você será capaz de:

- Explicar o que um **Hosted Agent** oferece (execução gerenciada pela Microsoft) e o que ele **não**.
- Escolher quem controla a orquestração: um agente de prompt, o harness do Microsoft Copilot **(em versão prévia)** no
  Foundry ou o código do seu Hosted Agent.
- Explicar o que é um **Capability Host** e exatamente quando você precisa de um.
- Escolher entre a **configuração básica de agente** (armazenamento gerenciado pela Microsoft) e a **configuração padrão de agente**
  (recursos do Azure fornecidos por você).
- Entender como **o histórico de conversas, os uploads de arquivos e os repositórios de vetores** são persistidos e como
  redirecioná-los para seu próprio Azure Cosmos DB, Azure Storage e Azure AI Search.
- Aplicar controles de governança: soberania de dados, rede privada e **aprovação de ferramentas Hosted MCP**.

---

## Pré-requisitos

1. Concluir a [Lição 4](../lesson-4-agentdeployment/README.md) — você implantou um agente hospedado.
2. Um projeto do **Microsoft Foundry** e uma conta do Azure com permissão para criar recursos
   (Cosmos DB, Storage, Azure AI Search) e atribuir funções na assinatura/e no grupo de recursos.
3. **Azure CLI** autenticada: `az login` (e `az account set --subscription <id>` se você tiver
   mais de uma assinatura).
4. Se você seguir o procedimento opcional de provisionamento, **Azure CLI com Bicep** e cota para
   o modelo, SKU e região escolhidos. Não é necessário instalar pacotes do Python para esta lição.

> Esta lição é principalmente conceitual e voltada para o plano de controle. Você pode lê-la inteira sem
> provisionar nada e, depois, fazer os exercícios práticos quando estiver pronto para configurar uma
> configuração padrão.

---

## 1. Hosted Agents: o que o Foundry gerencia para você

Um **Hosted Agent** é um agente cujo *ambiente de execução* é totalmente gerenciado pela Microsoft
no Foundry Agent Service. Quando você implanta um Hosted Agent (como fez na Lição 4), o Foundry fornece:

- **Computação** — o ambiente de execução que executa o código e as ferramentas do agente.
- **Dimensionamento da computação** — o Foundry gerencia a alocação do sandbox; as `azure.yaml` solicitações
  da Lição 4 especificam a CPU e a memória de cada sandbox.
- **Identidade** — uma identidade gerenciada para o agente, para que ele se autentique no Azure sem segredos.
- **Observabilidade** — rastreamento e telemetria (consulte a seção sobre observabilidade da Lição 3).
- **Gerenciamento de sessões** — a plataforma gerencia as sessões hospedadas. Ainda cabe a quem faz as chamadas identificar
  a conversa, encadear as respostas ou enviar o histórico necessário para o próximo turno.

> **Ponto principal:** Você **não** precisa configurar um Capability Host simplesmente para *executar* um
> Hosted Agent. Um agente hospedado funciona pronto para uso na infraestrutura gerenciada pela Microsoft.

> **Opção de hospedagem (em versão prévia).** Por padrão, o Foundry também opera a computação. Se a sua
> organização precisar executar cargas de trabalho de agentes dentro de seu próprio limite de Kubernetes, o Foundry poderá hospedar
> o mesmo agente em contêiner em um **cluster AKS de sua propriedade**. Isso transfere para você as operações do cluster
> e apresenta diferenças de recursos. Consulte a [Lição 8](../lesson-8-hosted-agents-on-aks/README.md).

### Operar um Hosted Agent implantado

No **diretório da implantação inicializada** da Lição 4, inspecione a versão e o respectivo
endpoint invocável. `show` informa se a versão está ativa; `endpoint show` informa como os clientes podem
acessá-la. Nenhum dos comandos envia uma solicitação ao modelo.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Use o `agent_session_id` retornado por `create` para `SESSION_ID` abaixo (Bash). Esta sessão é
um sandbox isolado em uma VM, **não** uma transcrição. Normalmente, a primeira invocação cria uma para você;
crie uma explicitamente quando precisar preparar um arquivo antes da primeira solicitação.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` libera a computação em execução e preserva os arquivos de uma sessão comum; `delete` permanentemente
remove a sessão e seus arquivos. Nenhum deles substitui a exclusão de uma conversa de Responses.
O Foundry dimensiona **por sessão,**, não por réplica: a alocação de CPU e RAM da Lição 4 é cobrada
por cada sandbox ativo, inclusive durante períodos ociosos até a suspensão. Verifique a [disponibilidade regional e os preços de
Hosted Agents](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
antes de escolher uma região de implantação. Não são necessárias opções de versão prévia para este exercício.
Para invocar o agente automaticamente em um horário ou evento, consulte [Lição 10: rotinas](../lesson-10-routines/README.md) (em versão prévia).
Para gates de avaliação de pull requests, testes de fumaça, implantação em etapas e promoção, consulte
[Lição 13: CI/CD para Agentes](../lesson-13-agent-cicd/README.md).

---

## 2. Hosted Agent, agente de prompt ou harness do Copilot?

Na [Lição 1](../lesson-1-agent-design/README.md#choosing-an-agent-type), você escolheu um tipo de agente
antes de escolher os detalhes da implantação. Um **Hosted Agent** diz respeito a *onde seu agente é executado*, mas
a escolha do tipo e do ambiente de execução também determina **quem controla a orquestração**. A hospedagem no Foundry
não significa que seu código defina o fluxo de controle.

| Escolha no Foundry | Quem controla a orquestração? | O que você mantém | Escolha quando |
|---|---|---|---|
| **Agente de prompt** | O Foundry coordena o modelo configurado e as ferramentas com suporte | Uma definição versionada: modelo, instruções e ferramentas | A configuração atende à tarefa |
| **Agente de prompt com harness do Microsoft Copilot (em versão prévia)** | A Microsoft opera o loop gerenciado, as ferramentas, as habilidades, o espaço de trabalho sandbox e a delegação integrada a subagentes | A definição do agente de prompt e as ferramentas e habilidades revisadas | Você precisa de trabalho com várias etapas envolvendo ferramentas, habilidades, arquivos ou comandos, sem operar o ambiente de execução |
| **Hosted Agent** | Você controla o fluxo de controle da estrutura e do aplicativo; o Foundry gerencia a hospedagem | Código, contêiner, dependências, middleware e comportamento de recuperação | Você precisa de estado personalizado, ramificações, aprovações humanas, transferências ou orquestração de vários agentes |

O harness é uma **opção de ambiente de execução para um agente de prompt**, não é outro tipo de agente. Agentes de prompt
com ou sem o harness são invocados por meio da Responses API. Escolha um Hosted Agent se
precisar alterar a estrutura, as dependências ou o modelo de processo, em vez de configurar o
loop gerenciado. A resiliência de longa duração para Hosted Agents ficou disponível para todos em
**28 de outubro de 2026**; seu aplicativo ainda precisa de pontos de verificação e proteção contra ações duplicadas.
Ela não é habilitada simplesmente por manter uma conversa.

> **Ponto principal:** O harness do Microsoft Copilot no Foundry está em **(versão prévia)**. Selecione-o somente na
> criação do agente; não há suporte para alternar um agente existente. Não há suporte para modelos próprios, e a Microsoft não recomenda esse ambiente de execução em versão prévia para cargas de trabalho de produção.
> —

Mantenha a decisão sobre os dados separada. **Capability Hosts** ainda determinam onde ficam os dados compatíveis do Agent Service,
independentemente do tipo de agente escolhido; eles não selecionam o mecanismo de orquestração.
O espaço de trabalho de conversa do harness não substitui o armazenamento durável de resultados, e um
Capability Host não é uma opção para redirecionar todos os arquivos do sandbox ou os dados de ferramentas externas.
Revise os limites de armazenamento e aprovação de cada serviço conectado.

O Copilot Studio também oferece o harness do Microsoft Copilot junto com seu harness padrão.
A criação em linguagem natural **(em versão prévia)**, de habilidades, hooks, Code Interpreter nativo e memória
**(em versão prévia)** tem suporte próprio e cobrança baseada no uso de Copilot Credits.
A atualização do Studio **(em versão prévia)** cria um novo agente com harness a partir de um agente padrão, em vez de
alternar o agente existente no mesmo lugar.
Não transfira as restrições de versão prévia nem as premissas de cobrança do Foundry para outra plataforma.

---

## 3. Hosted Agents e Capability Hosts

**Hosted Agents e Capability Hosts resolvem problemas diferentes.**

**Hosted Agents** fornecem o ambiente de execução gerenciado pela Microsoft, incluindo computação, dimensionamento,
identidade, observabilidade e gerenciamento de sessões. Você **não** precisa de Capability Hosts apenas para executar
um Hosted Agent.

**Capability Hosts** só são necessários quando você quer que o Agent Service use **recursos de sua propriedade
em vez do armazenamento gerenciado pela Microsoft. Se você estiver satisfeito com o armazenamento, a pesquisa vetorial e a persistência de conversas** gerenciados pela Microsoft por padrão,
nenhuma configuração de **Capability Host
é necessária.**

Se a sua organização exigir **soberania de dados, controles de conformidade ou armazenamento em seus próprios recursos do
Azure Cosmos DB, Azure Storage Account e Azure AI Search,**, então
configure Capability Hosts para conectar o Agent Service a esses recursos.
Escolha a rede separadamente: há suporte para rede privada nas configurações básica ou padrão,
sujeito aos [requisitos de rede](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Em uma frase:

> Um **Hosted Agent** diz respeito a *onde seu agente é executado.*. Um **Capability Host** diz respeito a *onde ficam os dados do
> seu agente.*.

| Aspecto | Hosted Agent | Capability Host |
|---------|--------------|-----------------|
| Computação, / dimensionamento, / identidade | ✅ Fornecidos | — |
| Observabilidade, / rastreamento | ✅ Fornecida | — |
| Gerenciamento de sessões de conversa e threads | ✅ Fornecido | Redireciona *para onde são armazenados* |
| Onde o histórico de conversas é armazenado | Gerenciado pela Microsoft por padrão | Seu Azure Cosmos DB |
| Onde os arquivos enviados são armazenados | Gerenciado pela Microsoft por padrão | Sua Azure Storage Account |
| Onde as incorporações vetoriais são armazenadas | Gerenciado pela Microsoft por padrão | Seu Azure AI Search |
| Necessário para executar um agente? | Somente se você escolher o tipo Hosted Agent | ❌ Não — opcional |
| Necessário para soberania de dados / Armazenamento próprio? | ❌ Não é suficiente por si só | ✅ Sim |

---

## 4. Configuração básica ou padrão de agente

O Foundry descreve as duas configurações de dados como **básica** e **padrão** para agentes.

```mermaid
flowchart TD
    Q{"Do you need supported agent data<br/>stored in your own Azure resources?"}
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

### Quando permanecer na configuração básica (sem Capability Host)

- Desenvolvimento, prototipagem e testes.
- Ferramentas internas para as quais o armazenamento gerenciado pela Microsoft atende à sua política de tratamento de dados.
- Você quer o caminho mais rápido para ter um agente funcional, com o mínimo de infraestrutura.

### Quando você precisa da configuração padrão (Capability Hosts)

- **Soberania de dados** — os dados compatíveis do Agent Service devem permanecer na sua assinatura do Azure, na/região correspondente.
- **Controle de segurança** — você precisa usar suas próprias contas de armazenamento, bancos de dados e serviços de pesquisa.
- **Conformidade** — você tem requisitos regulatórios ou organizacionais sobre onde os dados ficam.

A rede privada, por si só, não exige a configuração padrão. As configurações básica e padrão oferecem suporte a
redes virtuais próprias; a configuração padrão também coloca os dados compatíveis do agente nos seus recursos.

> **Recomendação da Microsoft:** use *contas* e projetos do Foundry separados/para as configurações padrão e
> básica. As definições existentes dos agentes, os arquivos, as conversas e os repositórios de vetores **não são
> migrados** quando você troca o armazenamento. Não faça testes no projeto funcional da Lição 4.

---

## 5. Como funcionam os Capability Hosts

Um **Capability Host** é um sub-recurso configurado em **dois escopos:**: a conta do **Foundry**
e o projeto do **Foundry.**. Ele informa ao Agent Service onde armazenar e processar os dados do agente:
histórico de conversas, uploads de arquivos e repositórios de vetores.

Duas regras são as mais importantes:

1. **Conta antes do projeto.** Você não pode criar um Capability Host de projeto se ainda não houver um Capability Host no nível da
   conta.
2. **A configuração não é herdada.** O **Capability Host do** projeto é o que o Agent Service
   realmente consulta para decidir quais recursos de armazenamento,/conversa e/vetores usar. As conexões no nível da conta
   são *não* usadas automaticamente por um projeto — o Capability Host do projeto deve
   fazer referência explícita a elas.

### Conexões necessárias para uma configuração padrão

Os Capability Hosts fazem referência a **conexões** (criadas na sua conta ou no seu projeto do/Foundry) que apontam para
seus recursos do Azure:

| Propriedade do Capability Host | Armazena | Seu recurso do Azure |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Definições de agentes + histórico de conversas | Azure Cosmos DB |
| `storageConnections` | Uploads de arquivos / armazenamento de blobs | Azure Storage Account |
| `vectorStoreConnections` | Incorporações vetoriais para recuperação/pesquisa | Azure AI Search |
| `aiServicesConnections` *(opcional)* | Suas próprias implantações de modelos | Azure OpenAI |

Cada conexão deve ter o `authType`, `category`, `target` (do serviço **URL do endpoint**, e não o
ID do recurso), além do `metadata.ResourceId` (ID completo do recurso do Azure) preenchido; caso contrário, o Agent Service
não conseguirá resolver o recurso durante a execução.

### Configuração dos Capability Hosts (no plano de controle)

Para um novo ambiente de teste, use o [modelo Bicep de configuração padrão da Microsoft](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
Ele provisiona ou conecta os serviços de armazenamento, configura as conexões e as atribuições de função
e cria os Capability Hosts na ordem necessária. Leia os parâmetros do modelo **antes**
de implantá-lo: selecione a `gpt-5.1` versão e a capacidade do modelo compatíveis com sua região, em vez de
aceitar um modelo padrão, e revise os recursos opcionais de telemetria. Isso pode gerar cobranças
mesmo que ninguém invoque o agente. Use a configuração de [rede privada](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
em vez do modelo de rede pública quando necessário.

As seguintes **Azure Resource Manager** solicitações ilustram apenas os dois recursos do host de capacidades
; elas não **criam** os serviços de suporte, as permissões ou as conexões. Primeiro
crie o **host de capacidades da conta** e aguarde o provisionamento ser concluído com sucesso:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Em seguida, crie o **host de capacidades do projeto** que faz referência às suas conexões:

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

> **Restrições importantes:**
> - **Um host de capacidades por escopo.** Um segundo no mesmo escopo retorna `409 Conflict`.
> - **Sem atualizações.** Para alterar a configuração, é preciso **excluir e recriar** o host de capacidades.
> - **A exclusão é destrutiva.** Excluir um host de capacidades remove o acesso dos agentes aos arquivos,
>   às conversas e aos armazenamentos vetoriais aos quais ele estava conectado.

### Verifique se funciona

Após a configuração, execute uma conversa de teste e confirme que:

- As conversas aparecem no **seu Azure Cosmos DB**.
- Os arquivos carregados aparecem na **sua conta do Azure Storage**.
- Os dados vetoriais aparecem no **seu índice do Azure AI Search**.

---

## 6. Gerenciamento de memória e contexto

"Gerenciamento de sessão" (um recurso do Hosted Agent) e a questão de "onde os threads são armazenados" (um host de capacidades
se combinam) para fornecer ao seu agente **memória**:

- Uma **conversa** do Foundry contém itens de chat ordenados. Como alternativa, a Responses API pode
  encadear chamadas por meio de `previous_response_id`, como nos testes rápidos da Lição 4. Isso não é o
  mesmo que armazenar estados arbitrários de processo ou lembrar todos os chats anteriores.
- Na **configuração básica**, a conversa do/thread
- Na **configuração padrão**, o mesmo estado é persistido no **seu Azure Cosmos DB** por meio do
  `threadStorageConnections` — oferecendo um histórico de conversas durável, consultável e soberano.

O **thread do ChatKit** da Lição 4 é um registro separado no banco de dados SQLite do back-end. Os
itens recentes são reproduzidos na próxima solicitação. Um host de capacidades não **transfere** esse
banco de dados, os rastreamentos, o tráfego MCP ou os dados de ferramentas externas para o Cosmos DB. Considere essas cópias
separadamente ao definir políticas de retenção, acesso e exclusão.

**Memória de longo prazo (em versão prévia).** Uma conversa se lembra de um chat. Para lembrar fatos sobre um usuário
em conversas separadas, use um armazenamento de memória do Foundry, abordado na
[Lição 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Lista de verificação de governança e segurança

Use esta lista de verificação ao promover um agente hospedado de protótipo para produção:

- [ ] **Documente o tipo de agente e a escolha do runtime;** não coloque runtimes em versão prévia, como o
      harness do Microsoft Copilot, **(em versão prévia)** no Foundry, em produção.
- [ ] **Decida entre a configuração básica e a padrão** usando as perguntas da §4 — documente a decisão.
- [ ] **Soberania de dados:** se necessário, configure hosts de capacidades para que o histórico de conversas
      (no Cosmos DB), os arquivos (no Storage)e os vetores (no AI Search) permaneçam na região da sua/assinatura.
- [ ] **Rede privada:** escolha uma configuração de rede virtual BYO compatível para a configuração básica ou
      padrão e revise as dependências de saída, em vez de presumir que todo o tráfego das ferramentas permanece
      dentro da sua rede.
- [ ] **RBAC:** conceda o mínimo de privilégios. Para criar hosts de capacidades, é necessário ter a função **Contributor** na
      conta do Foundry; para atribuir acesso aos seus recursos do Azure, é necessário ter a função **User Access Administrator**
      ou **Owner**.
- [ ] **Governança de ferramentas MCP hospedadas:** revise cada servidor MCP que seu agente pode chamar e defina um
      **modo de aprovação** (consulte a §8). Nunca exponha uma ferramenta externa não revisada a um agente de produção.
- [ ] **Observabilidade:** confirme que o rastreamento/e a telemetria estão ativados (na Lição 3) para que você possa auditar as chamadas de ferramentas.
- [ ] **Custo:** Os recursos BYO (Cosmos DB, AI Search, Storage) são cobrados na *sua* assinatura —
      dimensione-os e monitore-os. A configuração básica inclui o armazenamento no serviço gerenciado.

---

## 8. Ferramentas MCP hospedadas e fluxos de trabalho de aprovação

O Developer Onboarding Agent da Lição 4 já usa uma **ferramenta MCP hospedada** — o
[servidor MCP do Microsoft Learn](https://learn.microsoft.com/en-us/training/support/mcp) — adicionada com:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

O **Model Context Protocol (MCP)** é um padrão aberto que permite que um agente descubra e chame
ferramentas externas por meio de uma interface uniforme. **As ferramentas MCP hospedadas** permitem que o Foundry chame um servidor MCP em nome do
agente. Dois mecanismos de governança são importantes em produção:

- **`approval_mode`** — controla se um usuário/que faz a chamada precisa aprovar cada invocação de ferramenta.
  - `never_require` é conveniente para um servidor confiável e somente leitura, como o Microsoft Learn.
  - Para servidores que podem **gravar** ou acessar sistemas confidenciais, exija aprovação para que a chamada seja
    revisada antes de ser executada. Esse é o seu **fluxo de trabalho de aprovação**.
- **Lista de permissões de servidores** — conecte somente servidores MCP que você revisou e nos quais confia. Trate uma
  URL como qualquer outra dependência de produção.

> **Exercício de design:** altere a política no papel para `always_require`. Onde você exibiria
> o nome e os argumentos da ferramenta, autenticaria o revisor e enviaria a aprovação ou rejeição dele
> de volta ao agente? O adaptador ChatKit somente de texto da Lição 4 não **implementa** essa interação de ida e volta;
> alterar apenas o sinalizador não cria uma interface de confirmação.

---

## O que foi validado

Verificado em 10 de dezembro de 2026 com `azd` 1.40.2 e `azure.ai.agents` 1.3.1 em relação a um projeto descartável do
Microsoft Foundry, usando o agente da Lição 4.

- **Executado ao vivo:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` e `delete --force`.
- **Executado ao vivo por meio do SDK, não da CLI,:** criando, listando e exibindo uma sessão. A latência de autenticação na
  máquina de teste fez com que as chamadas equivalentes `azd ai agent sessions create`, `list` e `show` falhassem de forma intermitente; portanto,
  os comandos exatos em [Operar um agente hospedado implantado](#operate-a-deployed-hosted-agent) não foram
  verificados ao vivo para esses três subcomandos (embora existam na ajuda da CLI).
- **Não executado:** uma configuração padrão com hosts de capacidades (seções 3 a 5), armazenamento próprio e a
  lista de verificação de governança. Considere essas seções como orientações de design e confira cada comando na página do
  Learn vinculada antes de executá-lo no seu ambiente.

---

## Exercícios práticos

1. **Classifique um cenário.** Para cada um destes cenários, decida entre a configuração *básica* ou *padrão* e justifique sua escolha:
   (a) uma demonstração em um hackathon, (b) um assistente de integração na área da saúde que lida com dados pessoais identificáveis, (c) um bot interno de
   perguntas frequentes, (d) um agente bancário que precisa manter todos os dados na região.
2. **Mapeie o armazenamento.** Para o agente da Lição 4, liste qual propriedade do host de capacidades armazenaria
   seu (a) histórico de chat, (b) arquivos de funcionários carregados, (c) incorporações vetoriais.
3. **Crie um fluxo de trabalho de aprovação.** Adicione ao agente uma ferramenta MCP hipotética de "criação de tíquete no Jira".
   O que `approval_mode` você usaria e por quê?
4. **Compensação de custos.** Escreva duas ou três frases sobre as implicações de custo de passar da configuração básica
   para a padrão para um agente com alto tráfego.
5. **Classifique um cenário: agente de prompt, agente de prompt + harness do Copilot ou agente hospedado.**
   Escolha para (a) um FAQ que usa ferramentas de pesquisa compatíveis, (b) um experimento apenas com recursos em versão prévia que pesquisa
   arquivos com habilidades e comandos de shell, e (c) um fluxo de trabalho de integração em produção com
   middleware personalizado, aprovações e encaminhamentos a especialistas. Explique quem é responsável pela orquestração e por que o
   harness do Microsoft Copilot **(em versão prévia)** no Foundry não é uma opção de produção.

---

## Recursos

- [Modelo Bicep de configuração padrão e pré-requisitos](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Hosts de capacidades — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Configuração padrão do agente (prontidão empresarial integrada)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Usar seus próprios recursos](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Configurar o ambiente do agente (básica versus padrão)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Configurar rede privada para o Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Adicionar uma conexão ao seu projeto](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Servidor MCP do Microsoft Learn](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Visão geral do Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agentes de prompt no Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Usar o harness do Microsoft Copilot com agentes de prompt (versão prévia)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anúncio do harness do Microsoft Copilot e resiliência de agentes hospedados](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agentes com tecnologia do harness do Microsoft Copilot no Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparar agentes declarativos e de mecanismo personalizado para o Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integração do Microsoft Agent Framework com o Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Resiliência para agentes hospedados de longa duração](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Opções de rede para o Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Agente hospedado em seu próprio cluster do AKS (versão prévia)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — consulte [Lição 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Harnesses no Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Atualizar para o harness do Microsoft Copilot no Copilot Studio (versão prévia)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Limpeza:** Se você provisionou um laboratório dedicado, revise os recursos e remova o grupo de recursos do
laboratório ao terminar. Excluir apenas o agente não interrompe a cobrança pelos recursos BYO de
pesquisa, banco de dados, armazenamento ou monitoramento. Não exclua recursos compartilhados.

**Anterior:** [Lição 4 — Implantação de agentes](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Próxima:** [Lição 6 — Caixa de ferramentas da Microsoft](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido usando o serviço de tradução por IA [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, por favor, esteja ciente de que traduções automatizadas podem conter erros ou imprecisões. O documento original em seu idioma nativo deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas decorrentes do uso desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
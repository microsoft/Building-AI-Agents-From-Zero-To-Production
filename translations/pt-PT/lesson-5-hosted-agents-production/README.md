# Lição 5: Agentes alojados em produção — armazenamento, memória e governação

Na [Lição 4](../lesson-4-agentdeployment/README.md) implementou o Developer Onboarding
Agent como um **Microsoft Foundry Hosted Agent** e colocou um frontend ChatKit à sua frente. Essa
lição respondeu à pergunta *"como disponibilizo um agente?"*. Esta lição responde às perguntas que se seguem
numa empresa: **Onde são armazenados os dados do meu agente? Quem os controla? Como cumpro os requisitos de conformidade,
rede e governação?**

A ideia mais importante desta lição é a diferença entre um **Hosted Agent** e um
**Capability Host** — dois conceitos que se confundem facilmente, mas que resolvem problemas completamente diferentes
.

## Objetivos de aprendizagem

No final desta lição, será capaz de:

- Explicar o que um **Hosted Agent** lhe oferece (execução gerida pela Microsoft) e o que **não**.
- Escolher quem controla a orquestração: um agente de prompt, o harness Microsoft Copilot **(em pré-visualização)** no
  Foundry ou o seu código de agente alojado.
- Explicar o que é um **Capability Host** e em que situações precisa dele, especificamente.
- Escolher entre a **configuração básica do agente** (armazenamento gerido pela Microsoft) e a **configuração padrão do agente**
  (recursos Azure próprios).
- Compreender como são persistidos o **histórico de conversas, os carregamentos de ficheiros e os arquivos vetoriais** e como
  os redirecionar para o seu próprio Azure Cosmos DB, Azure Storage e Azure AI Search.
- Aplicar controlos de governação: soberania dos dados, redes privadas e **aprovação de ferramentas Hosted MCP**.

---

## Pré-requisitos

1. Concluiu a [Lição 4](../lesson-4-agentdeployment/README.md) — tem um agente alojado implementado.
2. Um projeto do **Microsoft Foundry** e uma conta Azure com permissão para criar recursos
   (Cosmos DB, Storage, Azure AI Search) e atribuir funções na subscrição/e no grupo de recursos.
3. **Azure CLI** com autenticação: `az login` (e `az account set --subscription <id>` se tiver
   mais do que uma subscrição).
4. Se seguir o procedimento de aprovisionamento opcional, **Azure CLI com Bicep** e quota para
   o modelo, SKU e região escolhidos. Não é necessário instalar pacotes Python para esta lição.

> Esta lição é sobretudo conceptual e centra-se no plano de controlo. Pode lê-la na íntegra sem
> aprovisionar nada e, quando estiver preparado para configurar uma
> configuração padrão, utilizar os exercícios práticos.

---

## 1. Agentes alojados: o que o Foundry gere por si

Um **Hosted Agent** é um agente cujo *ambiente de execução* é totalmente gerido pela Microsoft
Foundry Agent Service. Quando implementa um agente alojado, (como fez na Lição 4), o Foundry fornece:

- **Computação** — o runtime que executa o código e as ferramentas do agente.
- **Dimensionamento da computação** — o Foundry gere a atribuição de ambientes de execução isolados; os `azure.yaml` pedidos
  da Lição 4 especificam a CPU e a memória de cada ambiente.
- **Identidade** — uma identidade gerida para o agente, para que se autentique no Azure sem segredos.
- **Observabilidade** — rastreios e telemetria (consulte a secção de observabilidade da Lição 3).
- **Gestão de sessões** — a plataforma gere as sessões alojadas. Os chamadores continuam a ter de identificar
  a conversa, encadear respostas ou enviar o histórico necessário para a interação seguinte.

> **Ponto-chave:** Não **precisa** de configurar um Capability Host apenas para *executar* um
> Hosted Agent. Um agente alojado funciona de imediato na infraestrutura gerida pela Microsoft.

> **Opção de alojamento (pré-visualização).** Por predefinição, o Foundry também gere a computação. Se a sua
> organização tiver de executar cargas de trabalho de agentes dentro do seu próprio limite Kubernetes, o Foundry pode alojar
> o mesmo agente em contentor num **cluster AKS que lhe pertence**. Isso transfere para si as operações do cluster
> e apresenta diferenças de funcionalidades. Consulte a [Lição 8](../lesson-8-hosted-agents-on-aks/README.md).

### Operar um agente alojado implementado

A partir do **diretório de implementação inicializado** da Lição 4, inspecione a versão e o respetivo
ponto final invocável. `show` indica se a versão está ativa; `endpoint show` indica como os clientes podem
aceder-lhe. Nenhum dos comandos envia um pedido ao modelo.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Utilize o `agent_session_id` devolvido por `create` para executar o comando `SESSION_ID` abaixo (Bash). Esta sessão é
um ambiente de execução isolado numa VM, **não** uma transcrição. Normalmente, a primeira invocação cria uma sessão;
crie uma explicitamente quando precisar de preparar um ficheiro antes do primeiro pedido.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` liberta a computação em execução e preserva os ficheiros de uma sessão normal; `delete` elimina
permanentemente a sessão e os respetivos ficheiros. Nenhum dos comandos substitui a eliminação de uma conversa Responses.
O Foundry dimensiona **por sessão,**, não por réplica: a alocação de CPU e RAM da Lição 4 é faturada
por cada ambiente isolado ativo, incluindo o tempo de inatividade até à suspensão. Consulte a [disponibilidade regional e os preços dos
agentes alojados](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
antes de escolher uma região de implementação. Não são necessárias opções de pré-visualização para este exercício.
Para invocar automaticamente o agente segundo um temporizador ou evento, consulte [Lição 10: rotinas](../lesson-10-routines/README.md) (em pré-visualização).
Para portas de avaliação de pedidos de alteração, testes de fumo, implementação faseada e promoção, consulte
[Lição 13: CI/e CD para agentes](../lesson-13-agent-cicd/README.md).

---

## 2. Agente alojado, agente de prompt ou harness Copilot?

Na [Lição 1](../lesson-1-agent-design/README.md#choosing-an-agent-type), escolheu um tipo de agente
antes de escolher os detalhes da implementação. Um **Hosted Agent** diz respeito *ao local onde o agente é executado,*, mas
a escolha do tipo e do runtime também determina **quem controla a orquestração**. O alojamento no Foundry
não significa que o seu código não defina o fluxo de controlo.

| Opção no Foundry | Quem controla a orquestração? | O que mantém | Escolha esta opção quando |
|---|---|---|---|
| **Agente de prompt** | O Foundry coordena o modelo configurado e as ferramentas suportadas | Uma definição com versões: modelo, instruções e ferramentas | A configuração abrange a tarefa |
| **Agente de prompt com harness Microsoft Copilot (em pré-visualização)** | A Microsoft opera o ciclo gerido, as ferramentas, as competências, a área de trabalho isolada e a delegação integrada a subagentes | A definição do agente de prompt e as ferramentas e competências revistas | Precisa de trabalho com ferramentas, competências, ficheiros ou comandos em várias etapas, sem operar o runtime |
| **Agente alojado** | Controla o framework e o fluxo de controlo da aplicação; o Foundry gere o alojamento | Código, contentor, dependências, middleware e comportamento de recuperação | Precisa de estado personalizado, ramificações, aprovações humanas, transferências ou orquestração multiagente |

O harness é uma **opção de runtime para um agente de prompt,**, não outro tipo de agente. Os agentes de prompt,
com ou sem harness, são invocados através da API Responses. Escolha um agente alojado se
precisar de alterar o framework, as dependências ou o modelo de processo em vez de configurar o
ciclo gerido. A resiliência de longa duração para agentes alojados ficou geralmente disponível em
**28 de outubro de 2026**; a sua aplicação continua a precisar de pontos de verificação e de proteção contra ações duplicadas.
Não é ativada apenas por manter uma conversa.

> **Ponto-chave:** O harness Microsoft Copilot no Foundry está em **(pré-visualização)**. Selecione-o apenas ao
> criar o agente; não é possível mudar um agente existente. Não é suportado o uso de modelos próprios,
> e a Microsoft não recomenda este runtime em pré-visualização para cargas de trabalho de produção.

Mantenha a decisão relativa aos dados separada. **Os Capability Hosts** continuam a determinar onde são armazenados os dados suportados do Agent Service,
independentemente do tipo de agente escolhido; não selecionam o motor de orquestração.
A área de trabalho de conversação do harness não substitui o armazenamento persistente de resultados, e um
Capability Host não é um interruptor para redirecionar todos os ficheiros do ambiente isolado ou os dados de ferramentas externas.
Reveja os limites de armazenamento e aprovação de cada serviço ligado.

O Copilot Studio também disponibiliza o harness Microsoft Copilot, a par do seu harness padrão.
A criação em linguagem natural **(em pré-visualização)**, de competências, hooks, Code Interpreter nativo e memória
**(em pré-visualização)** tem as suas próprias condições de suporte e faturação baseada na utilização, em Copilot Credits.
A atualização do Studio **(em pré-visualização)** cria um novo agente de harness a partir de um agente padrão, em vez de
mudar o agente existente no local.
Não transfira para outra plataforma as limitações nem os pressupostos de faturação da pré-visualização do Foundry.

---

## 3. Hosted Agents vs Capability Hosts

**Os Hosted Agents e os Capability Hosts resolvem problemas diferentes.**

**Os Hosted Agents** fornecem o ambiente de execução gerido pela Microsoft, incluindo computação, dimensionamento,
identidade, observabilidade e gestão de sessões. Não **precisa** de Capability Hosts apenas para executar
um Hosted Agent.

**Os Capability Hosts** só são necessários quando pretende que o Agent Service utilize **recursos próprios do
cliente** em vez do armazenamento gerido pela Microsoft. Se estiver satisfeito com o armazenamento, a pesquisa vetorial e a persistência de conversas
geridos pela Microsoft, **não é necessária qualquer configuração de
Capability Host.**

Se a sua organização exigir **soberania dos dados, controlos de conformidade ou armazenamento nos seus próprios recursos
Azure Cosmos DB, Azure Storage Account e Azure AI Search,**, então
configure Capability Hosts para ligar o Agent Service a esses recursos.
Escolha a rede em separado: a rede privada é suportada na configuração básica ou padrão,
sujeita aos [requisitos de rede](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Em suma:

> Um **Hosted Agent** diz respeito *ao local onde o agente é executado.*. Um **Capability Host** diz respeito *ao local onde vivem os dados do
> agente.*.

| Aspeto | Hosted Agent | Capability Host |
|---------|--------------|-----------------|
| Computação / dimensionamento / identidade | ✅ Fornecidos | — |
| Observabilidade / rastreamento | ✅ Fornecida | — |
| Gestão de sessões de conversação e de threads | ✅ Fornecida | Redireciona *o local onde são armazenados* |
| Onde é armazenado o histórico de conversas | Gerido pela Microsoft por predefinição | O seu Azure Cosmos DB |
| Onde são armazenados os ficheiros carregados | Gerido pela Microsoft por predefinição | A sua Azure Storage Account |
| Onde são armazenadas as incorporações vetoriais | Gerido pela Microsoft por predefinição | O seu Azure AI Search |
| Necessário para executar um agente? | Só se escolher o tipo de agente alojado | ❌ Não — opcional |
| Necessário para a soberania dos dados / Armazenamento próprio? | ❌ Não é suficiente por si só | ✅ Sim |

---

## 4. Configuração básica vs padrão do agente

O Foundry designa as duas configurações de dados como **básica** e **padrão** do agente.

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
- Ferramentas internas em que o armazenamento gerido pela Microsoft cumpre a sua política de tratamento de dados.
- Pretende o caminho mais rápido para ter um agente funcional, com o mínimo de infraestrutura.

### Quando precisa da configuração padrão (Capability Hosts)

- **Soberania dos dados** — os dados suportados do Agent Service têm de permanecer na região da sua subscrição Azure/.
- **Controlo de segurança** — tem de utilizar as suas próprias contas de armazenamento, bases de dados e serviços de pesquisa.
- **Conformidade** — tem requisitos regulamentares ou organizacionais relativos ao local onde os dados são armazenados.

A rede privada, por si só, não exige a configuração padrão. Tanto a configuração básica como a padrão suportam
redes virtuais próprias; além disso, a configuração padrão coloca os dados suportados do agente nos seus recursos.

> **Recomendação da Microsoft:** utilize *contas do Foundry* e projetos/separados para a configuração padrão e a
> configuração básica. As definições, os ficheiros, as conversas e os arquivos vetoriais existentes **não são
> migrados** quando muda o armazenamento. Não faça experiências no projeto funcional da Lição 4.

---

## 5. Como funcionam os Capability Hosts

Um **Capability Host** é um sub-recurso que configura em **dois âmbitos:**: a **conta**
e o **projeto**. do Foundry. Indica ao Agent Service onde armazenar e processar os dados do agente:
histórico de conversas, carregamentos de ficheiros e arquivos vetoriais.

Há duas regras especialmente importantes:

1. **Conta antes do projeto.** Não pode criar um capability host de projeto a menos que já exista um
   capability host ao nível da conta.
2. **A configuração não é herdada.** O **capability host do projeto** é o que o Agent Service
   consulta efetivamente para decidir que recursos de armazenamento,/conversa e/vetoriais deve utilizar. As ligações ao nível da conta
   são *não* utilizadas automaticamente por um projeto — o capability host do projeto tem de
   referenciá-las explicitamente.

### Ligações necessárias numa configuração padrão

Os capability hosts fazem referência a **ligações** (criadas na conta ou no projeto/do Foundry,) que apontam para
os seus recursos Azure:

| Propriedade do capability host | Armazena | O seu recurso Azure |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Definições de agentes + histórico de conversas | Azure Cosmos DB |
| `storageConnections` | Carregamentos de ficheiros / armazenamento de blobs | Azure Storage Account |
| `vectorStoreConnections` | Incorporações vetoriais para recuperação/pesquisa | Azure AI Search |
| `aiServicesConnections` *(opcional)* | As suas próprias implementações de modelos | Azure OpenAI |

Cada ligação tem de incluir `authType`, `category`, `target` (o **URL do ponto final do serviço,**, não o
ID do recurso,)e `metadata.ResourceId` (o ID de recurso Azure completo) preenchido, caso contrário o Agent Service
não consegue resolver o recurso em tempo de execução.

### Configurar os capability hosts (plano de controlo)

Para um novo ambiente de teste, utilize o [modelo Bicep de configuração padrão da Microsoft](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
Este aprovisiona ou liga os serviços de armazenamento, configura as ligações e as atribuições de funções,
e cria os capability hosts pela ordem necessária. Leia os parâmetros do modelo **antes**
da implementação: selecione a versão e a capacidade do `gpt-5.1` modelo suportadas para a sua região, em vez de
aceitar um modelo predefinido, e reveja os recursos de telemetria opcionais. Isto pode gerar custos
mesmo que ninguém invoque o agente. Utilize a [configuração de rede privada](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
em vez do modelo de rede pública, quando necessário.

Os seguintes **Azure Resource Manager** pedidos ilustram apenas os dois anfitriões de capacidades
de recursos; não **criam** os serviços de suporte, as permissões ou as ligações&#46; Primeiro,
crie o **anfitrião de capacidades da conta** e aguarde que o aprovisionamento seja concluído com êxito&#58;

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Em seguida, crie o **anfitrião de capacidades do projeto** que referencia as suas ligações&#58;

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

> **Restrições a ter em conta:**
> - **Um anfitrião de capacidades por âmbito.** Um segundo no mesmo âmbito devolve `409 Conflict`.
> - **Sem atualizações.** Para alterar a configuração, tem de **eliminar e recriar** o anfitrião de capacidades&#46;
> - **A eliminação é destrutiva.** A eliminação de um anfitrião de capacidades retira aos agentes o acesso aos ficheiros,
>   conversas e arquivos vetoriais para os quais apontava&#46;

### Verificar se funciona

Depois da configuração, execute uma conversa de teste e confirme que&#58;

- As conversas aparecem na **sua Azure Cosmos DB**.
- Os ficheiros carregados aparecem na **sua conta Azure Storage**.
- Os dados vetoriais aparecem no **seu índice Azure AI Search**.

---

## 6&#46; Gestão da memória e do contexto

A «gestão de sessões» (é uma funcionalidade do Hosted Agent) e a questão de «onde as conversas são armazenadas» (é uma preocupação do
Capability Host; em conjunto,) proporcionam ao seu agente **memória**:

- Uma **conversa** do Foundry contém itens de chat ordenados&#46; Em alternativa, a API Responses pode
  encadear chamadas através de `previous_response_id`, como nos testes rápidos da Lição 4&#46; Isto não é o
  mesmo que armazenar um estado arbitrário do processo ou recordar todas as conversas anteriores&#46;
- Numa **configuração básica,**, a conversa da/thread
- é armazenada em armazenamento gerido pela Microsoft&#46; **Numa**, configuração padrão, **esse mesmo estado é persistido na** sua Azure Cosmos DB
  `threadStorageConnections` através do

— proporcionando&#45;lhe um histórico de conversas duradouro, pesquisável e soberano&#46; **A** conversa do ChatKit
da Lição 4 é um registo separado na base de dados SQLite do backend&#46; Os **itens recentes são reproduzidos no pedido seguinte&#46; Um Capability Host não** transfere
essa
base de dados, os rastos, o tráfego MCP ou os dados de ferramentas externas para o Cosmos DB&#46; Tenha estas cópias em conta

**separadamente ao definir as políticas de retenção, acesso e eliminação&#46; (Memória de longo prazo).** em pré&#45;visualização
Uma conversa recorda uma sessão de chat&#46; Para recordar factos sobre um utilizador
[entre conversas distintas, utilize um arquivo de memória do Foundry, abordado na](../lesson-14-memory-and-skills/README.md).

---

## Lição 14

7&#46; Lista de verificação de governação e segurança

- [ ] **Utilize esta lista de verificação ao promover um agente alojado de protótipo a produção&#58;;** Documente o tipo de agente e a opção de runtime
      não coloque runtimes em pré&#45;visualização, como o **(ambiente Microsoft Copilot)** em pré&#45;visualização
- [ ] **no Foundry, em produção&#46;** Decida entre uma configuração básica e uma padrão
- [ ] **utilizando as perguntas da secção 4 — documente a decisão&#46;:** Soberania dos dados
      (se for necessária, configure os Capability Hosts para que o histórico de conversas)&#40;Cosmos DB&#41;, os ficheiros (&#40;Storage&#41;)e os vetores (&#40;AI Search&#41;) permaneçam na região da sua/subscrição&#46;
- [ ] **Redes privadas:** escolha uma configuração de rede virtual própria &#40;BYO&#41; compatível para a configuração básica ou
      padrão e reveja as dependências de saída, em vez de presumir que todo o tráfego das ferramentas permanece
      dentro da sua rede&#46;
- [ ] **RBAC:** conceda apenas os privilégios mínimos&#46; A criação de anfitriões de capacidades requer a função **Contributor** na
      conta do Foundry; a atribuição de acesso aos seus recursos do Azure requer a função **User Access Administrator**
      ou **Owner**.
- [ ] **Governação de ferramentas MCP alojadas:** reveja todos os servidores MCP que o seu agente pode chamar e defina um
      **modo de aprovação** (consulte a secção 8)&#46; Nunca exponha uma ferramenta externa não revista a um agente de produção&#46;
- [ ] **Observabilidade:** confirme que o rastreio e/a telemetria estão ativados (na Lição 3) para poder auditar as chamadas às ferramentas&#46;
- [ ] **Custos:** Os recursos BYO (&#40;Cosmos DB, AI Search, Storage&#41;) são faturados à *sua* subscrição —
      dimensione&#45;os e monitorize&#45;os&#46; Na configuração básica, o armazenamento está incluído no serviço gerido&#46;

---

## 8&#46; Ferramentas MCP alojadas e fluxos de trabalho de aprovação

O Developer Onboarding Agent da Lição 4 já utiliza uma **ferramenta MCP alojada** — o
[servidor MCP do Microsoft Learn](https://learn.microsoft.com/en-us/training/support/mcp) — adicionado com&#58;

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

O **Model Context Protocol (&#40;MCP&#41;)** é uma norma aberta que permite a um agente descobrir e chamar
ferramentas externas através de uma interface uniforme&#46; **As ferramentas MCP alojadas** permitem que o Foundry chame um servidor MCP em nome do
agente&#46; Em produção, são importantes dois mecanismos de governação&#58;

- **`approval_mode`** — controla se um utilizador/tem de aprovar cada invocação de ferramenta&#46;
  - `never_require` é conveniente para um servidor fidedigno e só de leitura, como o Microsoft Learn&#46;
  - Para servidores que podem **escrever** ou aceder a sistemas sensíveis, exija aprovação para que a chamada seja
    revista antes de ser executada&#46; Este é o seu **fluxo de trabalho de aprovação**.
- **Lista de servidores permitidos** — ligue&#45;se apenas a servidores MCP que tenha revisto e em que confie&#46; Trate um
  URL como qualquer outra dependência de produção&#46;

> **Exercício de conceção:** altere a política em teoria para `always_require`&#46; Onde apresentaria
> o nome e os argumentos da ferramenta, autenticaria a pessoa que revê o pedido e enviaria a aprovação ou rejeição dessa pessoa
> de volta ao agente? O adaptador ChatKit apenas textual da Lição 4 não **implementa** esse percurso de ida e volta;
> alterar apenas a opção não cria uma interface de confirmação&#46;

---

## O que foi validado

Verificado a 10 de dezembro de 2026 com `azd` 1&#46;40&#46;2 e `azure.ai.agents` 1&#46;3&#46;1 num projeto descartável do
Microsoft Foundry, utilizando o agente da Lição 4&#46;

- **Executado em ambiente real:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` e `delete --force`.
- **Executado em ambiente real através do SDK, não da CLI:** para criar, listar e mostrar uma sessão&#46; A latência de início de sessão na
  máquina de teste fez com que as chamadas equivalentes `azd ai agent sessions create`, `list` e `show` falhassem intermitentemente; por isso,
  os comandos exatos em [Operar um agente alojado implementado](#operate-a-deployed-hosted-agent) não foram
  verificados em ambiente real para esses três subcomandos (embora existam na ajuda da CLI).
- **Não executado:** uma configuração padrão com Capability Hosts (&#40;secções 3 a 5&#41;,)armazenamento próprio e a
  lista de verificação de governação&#46; Considere essas secções como orientações de conceção e verifique cada comando na página do
  Learn ligada antes de o executar no seu ambiente&#46;

---

## Exercícios práticos

1. **Classificar um cenário.** Para cada um destes cenários, decida entre uma configuração *básica* ou *padrão* e justifique a escolha&#58;
   (a&#41;) uma demonstração num hackathon, (b&#41;) um assistente de integração na área da saúde que trata dados pessoais, (c&#41;) um bot interno de
   perguntas frequentes, (d&#41;) um agente bancário que tem de manter todos os dados na região&#46;
2. **Mapear o armazenamento.** Para o agente da Lição 4, indique que propriedade do anfitrião de capacidades armazenaria
   o respetivo (a&#41;) histórico de conversas, (b&#41;) ficheiros de colaboradores carregados, (c&#41;) incorporações vetoriais&#46;
3. **Conceber um fluxo de trabalho de aprovação.** Adicione ao agente uma ferramenta MCP hipotética «criar um pedido do Jira»&#46;
   O que `approval_mode` utilizaria e porquê?
4. **Compromisso entre custos.** Escreva duas ou três frases sobre as implicações nos custos da transição de uma configuração básica
   para uma configuração padrão num agente com muito tráfego&#46;
5. **Classificar um cenário&#58; agente de prompt, agente de prompt &#43; ambiente Copilot ou agente alojado.**
   Escolha a opção adequada para (a&#41;) um bot de perguntas frequentes que utiliza ferramentas de pesquisa suportadas, (b&#41;) uma experiência apenas em pré&#45;visualização que pesquisa
   ficheiros com competências e comandos da shell, e (c&#41;) um fluxo de trabalho de integração em produção com middleware personalizado, aprovações e encaminhamentos para especialistas&#46; Explique quem é responsável pela orquestração e porquê, e porque é que o
   ambiente Microsoft Copilot
   em **(pré&#45;visualização)** no Foundry não é uma opção de produção&#46;

---

## Recursos

- [Modelo Bicep de configuração padrão e pré&#45;requisitos](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Anfitriões de capacidades — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Configuração padrão do agente (preparação empresarial integrada)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Utilizar os seus próprios recursos](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Configurar o ambiente do agente (básica vs&#46; padrão)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Configurar redes privadas para o Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Adicionar uma ligação ao seu projeto](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Servidor MCP do Microsoft Learn](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Descrição geral do Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agentes de prompt no Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Utilizar o ambiente Microsoft Copilot com agentes de prompt (em pré&#45;visualização)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anúncio do ambiente Microsoft Copilot e resiliência de agentes alojados](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agentes com tecnologia do ambiente Microsoft Copilot no Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparar agentes declarativos e de motor personalizado para o Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integração do Microsoft Agent Framework com o Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Resiliência para agentes alojados de longa duração](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Opções de rede para o Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Agente alojado no seu próprio cluster AKS (em pré&#45;visualização)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — consulte a [Lição 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Ambientes no Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Atualizar para o ambiente Microsoft Copilot no Copilot Studio (em pré&#45;visualização)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Limpeza:** Se tiver aprovisionado um laboratório dedicado, reveja os respetivos recursos e elimine o grupo de recursos do laboratório
quando terminar&#46; Eliminar apenas o agente não interrompe a faturação dos recursos BYO de
pesquisa, base de dados, armazenamento ou monitorização&#46; Não elimine recursos partilhados&#46;

**Anterior:** [Lição 4 — Implementação de agentes](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Seguinte:** [Lição 6 — Caixa de ferramentas Microsoft](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido utilizando o serviço de tradução automática [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, esteja ciente de que traduções automáticas podem conter erros ou imprecisões. O documento original na sua língua nativa deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas resultantes da utilização desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
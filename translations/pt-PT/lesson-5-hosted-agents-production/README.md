# Lição 5: Agentes alojados em produção — armazenamento, memória e governação

Na [Lição 4](../lesson-4-agentdeployment/README.md) implementou o Developer Onboarding
Agent como um **agente alojado no Microsoft Foundry** e colocou um frontend ChatKit à sua frente. Essa
lição respondeu a *"como publico um agente?"*. Esta lição responde às perguntas que se seguem
numa empresa: **Onde são armazenados os dados do meu agente? Quem os controla? Como cumpro os requisitos de conformidade,
rede e governação?**

A ideia mais importante desta lição é a diferença entre um **Agente alojado** e um
**Anfitrião de capacidades** — dois conceitos fáceis de confundir, mas que resolvem problemas completamente diferentes
.

## Objetivos de aprendizagem

No final desta lição, será capaz de:

- Explicar o que um **Agente alojado** lhe proporciona (execução gerida pela Microsoft) e o que **não**.
- Escolher quem é responsável pela orquestração: um agente de prompt, o harness do Microsoft Copilot **(em pré-visualização)** no
  Foundry ou o seu código de agente alojado.
- Explicar o que é um **Anfitrião de capacidades** e exatamente quando precisa de um.
- Escolher entre a **configuração básica do agente** (armazenamento gerido pela Microsoft) e a **configuração padrão do agente**
  (recursos Azure próprios).
- Compreender como são persistidos o **histórico de conversas, os carregamentos de ficheiros e os arquivos vetoriais** e como
  redirecioná-los para o seu próprio Azure Cosmos DB, Azure Storage e Azure AI Search.
- Aplicar controlos de governação: soberania dos dados, rede privada e **aprovação de ferramentas MCP alojadas**.

---

## Pré-requisitos

1. Concluiu a [Lição 4](../lesson-4-agentdeployment/README.md) — tem um agente alojado implementado.
2. Um projeto do **Microsoft Foundry** e uma conta Azure com permissão para criar recursos
   (Cosmos DB, Storage, Azure AI Search) e atribuir funções na subscrição/e no grupo de recursos.
3. **Azure CLI** autenticado: `az login` (e `az account set --subscription <id>` se tiver
   mais do que uma subscrição).
4. Se seguir o procedimento opcional de aprovisionamento, **Azure CLI com Bicep** e quota para
   o modelo, SKU e região escolhidos. Não é necessário instalar pacotes Python para esta lição.

> Esta lição é sobretudo conceptual e centrada no plano de controlo. Pode lê-la do princípio ao fim sem
> aprovisionar nada e, depois, utilizar os exercícios práticos quando estiver pronto para configurar uma
> configuração padrão.

---

## 1. Agentes alojados: o que o Foundry gere por si

Um **Agente alojado** é um agente cujo *ambiente de execução* é totalmente gerido pela Microsoft
Agent Service do Foundry. Quando implementa um agente alojado (como fez na Lição 4), o Foundry fornece:

- **Computação** — o runtime que executa o código e as ferramentas do agente.
- **Dimensionamento da computação** — o Foundry gere a atribuição de sandbox; os `azure.yaml` pedidos
  da Lição 4 especificam o CPU e a memória de cada sandbox.
- **Identidade** — uma identidade gerida para o agente, para que se autentique no Azure sem segredos.
- **Observabilidade** — rastreio e telemetria (consulte a secção de observabilidade da Lição 3).
- **Gestão de sessões** — a plataforma gere as sessões alojadas. Ainda assim, os clientes têm de identificar
  a conversa, encadear respostas ou enviar o histórico necessário para a interação seguinte.

> **Ponto essencial:** Não **precisa** de configurar um Anfitrião de capacidades simplesmente para *executar* um
> Agente alojado. Um agente alojado funciona de imediato na infraestrutura gerida pela Microsoft.

> **Opção de alojamento (pré-visualização).** Por predefinição, o Foundry também opera a computação. Se a sua
> organização tiver de executar cargas de trabalho de agentes dentro do seu próprio limite Kubernetes, o Foundry pode alojar
> o mesmo agente de contentor num **cluster AKS que lhe pertence**. Isso transfere para si as operações do cluster
> e implica diferenças de funcionalidades. Consulte a [Lição 8](../lesson-8-hosted-agents-on-aks/README.md).

### Operar um agente alojado implementado

A partir do **diretório de implementação inicializado** na Lição 4, inspecione a versão e o respetivo
ponto final invocável. `show` indica se a versão está ativa; `endpoint show` indica como os clientes podem
aceder-lhe. Nenhum dos comandos envia um pedido ao modelo.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Utilize o `agent_session_id` devolvido por `create` para o `SESSION_ID` seguinte (Bash). Esta sessão é um
sandbox isolado numa VM, **não** uma transcrição. Normalmente, a primeira invocação cria uma para si;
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
permanentemente a sessão e os respetivos ficheiros. Nenhuma das opções substitui a eliminação de uma conversa de Responses.
O Foundry dimensiona **por sessão**, e não por réplica: a alocação de CPU e RAM da Lição 4 é faturada
por cada sandbox ativo, incluindo o tempo de inatividade até à suspensão. Consulte a [disponibilidade regional de agentes
alojados e os preços](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
antes de escolher uma região de implementação. Não são necessárias opções de pré-visualização para este exercício.
Para invocar automaticamente o agente com base num temporizador ou evento, consulte [Lição 10: rotinas](../lesson-10-routines/README.md) (pré-visualização).
Para gates de avaliação de pedidos de integração, testes de fumo, implementação faseada e promoção, consulte
[Lição 13: CI/e CD para agentes](../lesson-13-agent-cicd/README.md).

---

## 2. Agente alojado, agente de prompt ou harness do Copilot?

Na [Lição 1](../lesson-1-agent-design/README.md#choosing-an-agent-type), escolheu um tipo de agente
antes de escolher os detalhes de implementação. Um **Agente alojado** diz respeito a *onde o seu agente é executado*, mas
a escolha do tipo e do runtime também determina **quem é responsável pela orquestração**. O alojamento pelo Foundry
não significa que o Foundry defina o fluxo de controlo do seu código.

| Opção no Foundry | Quem é responsável pela orquestração? | O que mantém | Escolha-a quando |
|---|---|---|---|
| **Agente de prompt** | O Foundry coordena o modelo configurado e as ferramentas suportadas | Uma definição com versões: modelo, instruções e ferramentas | A configuração é suficiente para a tarefa |
| **Agente de prompt com harness do Microsoft Copilot (pré-visualização)** | A Microsoft opera o ciclo gerido, as ferramentas, as competências, o espaço de trabalho sandbox e a delegação integrada a subagentes | A definição do agente de prompt e as ferramentas e competências revistas | Precisa de trabalho com ferramentas, competências, ficheiros ou comandos em várias etapas, sem operar o runtime |
| **Agente alojado** | É responsável pelo framework e pelo fluxo de controlo da aplicação; o Foundry gere o alojamento | Código, contentor, dependências, middleware e comportamento de recuperação | Precisa de estado personalizado, ramificações, aprovações humanas, transferências ou orquestração multiagente |

O harness é uma **opção de runtime para um agente de prompt**, e não outro tipo de agente. Os agentes de prompt
com ou sem o harness são invocados através da API Responses. Escolha um agente alojado se
precisar de alterar o framework, as dependências ou o modelo de processo, em vez de configurar o
ciclo gerido. A resiliência de execução prolongada para agentes alojados ficou geralmente disponível em
**28 de outubro de 2026**; a sua aplicação continua a precisar de pontos de verificação e de proteção contra ações duplicadas.
Não é ativada apenas por manter uma conversa.

> **Ponto essencial:** O harness do Microsoft Copilot no Foundry está em **(pré-visualização)**. Selecione-o apenas na
> criação do agente; não é possível mudar um agente existente. Não é suportado trazer o seu próprio modelo,
> e a Microsoft não recomenda este runtime de pré-visualização para cargas de trabalho de produção.

Mantenha separada a decisão relativa aos dados. **Os Anfitriões de capacidades** continuam a determinar onde ficam os dados do Agent Service
suportados, independentemente do tipo de agente escolhido; não selecionam o motor de orquestração.
O espaço de trabalho de conversação do harness não substitui o armazenamento persistente de resultados, e um
Anfitrião de capacidades não é um mecanismo para redirecionar todos os ficheiros sandbox ou os dados de ferramentas externas.
Reveja os limites de armazenamento e aprovação de cada serviço ligado.

O Copilot Studio também disponibiliza o harness do Microsoft Copilot, juntamente com o harness padrão.
A criação em linguagem natural **(em pré-visualização)**, de competências, hooks, Code Interpreter nativo e memória
**(em pré-visualização)** tem suporte próprio e faturação baseada na utilização em Créditos do Copilot.
A atualização do Studio **(em pré-visualização)** cria um novo agente de harness a partir de um agente padrão, em vez de
alterar o agente existente no local.
Não transfira para outra plataforma as limitações nem os pressupostos de faturação da pré-visualização do Foundry.

---

## 3. Agentes alojados vs. Anfitriões de capacidades

**Os Agentes alojados e os Anfitriões de capacidades resolvem problemas diferentes.**

**Os Agentes alojados** fornecem o ambiente de execução gerido pela Microsoft, incluindo computação, dimensionamento,
identidade, observabilidade e gestão de sessões. Não **precisa** de Anfitriões de capacidades simplesmente para executar
um Agente alojado.

**Os Anfitriões de capacidades** só são necessários quando pretende que o Agent Service utilize **recursos que lhe pertencem
em vez do armazenamento gerido pela Microsoft. Se estiver satisfeito com o armazenamento, a pesquisa vetorial e a persistência de conversas predefinidos** geridos pela Microsoft,
não é necessária **qualquer configuração de Anfitrião
de capacidades.**

Se a sua organização exigir **soberania dos dados, controlos de conformidade ou armazenamento nos seus próprios recursos
Azure Cosmos DB, Azure Storage Account e Azure AI Search**, então
configure Anfitriões de capacidades para ligar o Agent Service a esses recursos.
Escolha a rede separadamente: a rede privada é suportada nas configurações básica e padrão,
sujeita aos [requisitos de rede](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Em suma:

> Um **Agente alojado** diz respeito a *onde o seu agente é executado*. Um **Anfitrião de capacidades** diz respeito a *onde ficam os dados
> do seu agente*.

| Aspeto | Agente alojado | Anfitrião de capacidades |
|---------|--------------|-----------------|
| Computação / dimensionamento / identidade | ✅ Fornecido | — |
| Observabilidade / rastreio | ✅ Fornecido | — |
| Gestão de sessões de conversação e de threads | ✅ Fornecida | Redireciona *o local de armazenamento* |
| Local de armazenamento do histórico de conversas | Gerido pela Microsoft por predefinição | O seu Azure Cosmos DB |
| Local de armazenamento dos ficheiros carregados | Gerido pela Microsoft por predefinição | A sua Azure Storage Account |
| Local de armazenamento das incorporações vetoriais | Gerido pela Microsoft por predefinição | O seu Azure AI Search |
| Necessário para executar um agente? | Só se escolher o tipo de agente alojado | ❌ Não — opcional |
| Necessário para a soberania dos dados / Armazenamento próprio? | ❌ Insuficiente por si só | ✅ Sim |

---

## 4. Configuração básica vs. padrão do agente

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

### Quando manter a configuração básica (sem Anfitrião de capacidades)

- Desenvolvimento, prototipagem e testes.
- Ferramentas internas em que o armazenamento gerido pela Microsoft cumpre a sua política de tratamento de dados.
- Pretende o caminho mais rápido para ter um agente funcional, com o mínimo de infraestrutura.

### Quando precisa da configuração padrão (Anfitriões de capacidades)

- **Soberania dos dados** — os dados suportados pelo Agent Service têm de permanecer na sua subscrição Azure e na/região correspondentes.
- **Controlo de segurança** — tem de utilizar as suas próprias contas de armazenamento, bases de dados e serviços de pesquisa.
- **Conformidade** — tem requisitos regulamentares ou organizacionais relativos ao local onde os dados ficam armazenados.

A rede privada, por si só, não exige a configuração padrão. As configurações básica e padrão suportam
redes virtuais próprias; a configuração padrão também coloca os dados de agentes suportados nos seus recursos.

> **Recomendação da Microsoft:** utilize *contas do Foundry e* projetos/separados para as configurações padrão e
> básica. As definições de agentes, ficheiros, conversas e arquivos vetoriais existentes **não são
> migrados** quando muda o armazenamento. Não experimente no projeto funcional da Lição 4.

---

## 5. Como funcionam os Anfitriões de capacidades

Um **Anfitrião de capacidades** é um sub-recurso que configura em **dois âmbitos:**: a **conta**
do Foundry e o **projeto do Foundry**. Indica ao Agent Service onde armazenar e processar os dados dos agentes:
histórico de conversas, carregamentos de ficheiros e arquivos vetoriais.

Há duas regras especialmente importantes:

1. **Conta antes do projeto.** Não pode criar um anfitrião de capacidades ao nível do projeto, a menos que já exista um
   anfitrião de capacidades ao nível da conta.
2. **A configuração não é herdada.** O anfitrião de capacidades do **projeto** é aquele que o Agent Service
   consulta efetivamente para decidir que recursos de armazenamento,/conversas/e vetores deve utilizar. As
   ligações ao nível da conta *não* são utilizadas automaticamente por um projeto — o anfitrião de capacidades do projeto tem de
   as referenciar explicitamente.

### Ligações necessárias para uma configuração padrão

Os anfitriões de capacidades referenciam **ligações** (criadas no projeto da sua conta do Foundry/que apontam para) os seus recursos Azure:
os seus recursos Azure:

| Propriedade do anfitrião de capacidades | Armazena | O seu recurso Azure |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Definições de agentes e histórico de conversas | Azure Cosmos DB |
| `storageConnections` | Carregamentos de ficheiros / armazenamento de blobs | Azure Storage Account |
| `vectorStoreConnections` | Incorporações vetoriais para recuperação/pesquisa | Azure AI Search |
| `aiServicesConnections` *(opcional)* | As suas próprias implementações de modelos | Azure OpenAI |

Cada ligação tem de ter `authType`, `category`, `target` (o **URL do ponto final do serviço**, e não o
ID do recurso); e `metadata.ResourceId` (o ID completo do recurso Azure) preenchido, caso contrário o Agent Service
não consegue resolver o recurso durante a execução.

### Configurar os anfitriões de capacidades (no plano de controlo)

Para um novo ambiente de teste, utilize o [modelo Bicep de configuração padrão da Microsoft](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
Este aprovisiona ou liga os serviços de armazenamento, configura as ligações e as atribuições de funções
e cria os anfitriões de capacidades pela ordem necessária. Leia os parâmetros do modelo **antes**
de o implementar: selecione a `gpt-5.1` versão e capacidade do modelo suportadas para a sua região, em vez de
aceitar um modelo predefinido, e reveja os recursos de telemetria opcionais. Isto pode gerar custos
mesmo que ninguém invoque o agente. Utilize a [configuração de rede privada](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
em vez do modelo de rede pública, quando necessário.

Os seguintes **Azure Resource Manager** pedidos ilustram apenas os dois recursos de alojamento de capacidades
recursos; não **criam** os serviços de suporte, permissões ou ligações. Primeiro
crie o **anfitrião de capacidades da conta** e aguarde que o aprovisionamento seja concluído com êxito:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Em seguida, crie o **anfitrião de capacidades do projeto** que referencia as suas ligações:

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
> - **Um anfitrião de capacidades por âmbito.** Uma segunda instância no mesmo âmbito devolve um erro `409 Conflict`.
> - **Sem atualizações.** Para alterar a configuração, tem de **eliminar e recriar** o anfitrião de capacidades.
> - **A eliminação é destrutiva.** A eliminação de um anfitrião de capacidades remove o acesso dos agentes aos ficheiros,
>   conversas e arquivos vetoriais para os quais apontava.

### Verifique se funciona

Após a configuração, execute uma conversa de teste e confirme que:

- As conversas aparecem na **sua Azure Cosmos DB**.
- Os ficheiros carregados aparecem na **sua conta Azure Storage**.
- Os dados vetoriais aparecem no seu **índice Azure AI Search**.

---

## 6. Gestão da memória e do contexto

«Gestão de sessões» (uma funcionalidade do Hosted Agent) e «onde as conversas são armazenadas» (um
anfitrião de capacidades) combinam-se para dar ao seu agente **memória**:

- Uma **conversa** do Foundry contém itens de chat ordenados. Em alternativa, a API Responses pode
  encadear chamadas através de `previous_response_id`, como nos testes de verificação da Lição 4. Isto não é o
  mesmo que armazenar um estado de processo arbitrário ou recordar todas as conversas anteriores.
- Na **configuração básica**, a/conversa e o estado da conversa são armazenados numa infraestrutura gerida pela Microsoft.
- Na **configuração standard**, esse mesmo estado é persistido na **sua Azure Cosmos DB** através de
  `threadStorageConnections` — o que lhe proporciona um histórico de conversas duradouro, pesquisável e soberano.

A **conversa do ChatKit** da Lição 4 é um registo separado na base de dados SQLite do back-end. Os seus
itens recentes são reproduzidos no pedido seguinte. Um anfitrião de capacidades não **move** essa
base de dados, os rastreios, o tráfego MCP ou os dados de ferramentas externas para o Cosmos DB. Tenha estas cópias
em conta separadamente ao definir políticas de retenção, acesso e eliminação.

**Memória de longo prazo (em pré-visualização).** Uma conversa recorda uma sessão de chat. Para recordar factos sobre um utilizador
entre conversas distintas, utilize um arquivo de memória do Foundry, abordado na
[Lição 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Lista de verificação de governação e segurança

Utilize esta lista de verificação ao promover um agente alojado de protótipo para produção:

- [ ] **Documente o tipo de agente e a opção de runtime;** não coloque runtimes em pré-visualização, como o
      ambiente do Microsoft Copilot **(em pré-visualização)** no Foundry em produção.
- [ ] **Decida entre a configuração básica e a standard** utilizando as perguntas da §4 — documente a decisão.
- [ ] **Soberania dos dados:** se for necessária, configure os anfitriões de capacidades para que o histórico de conversas
      (Cosmos DB), os ficheiros (Storage)e os vetores (AI Search) permaneçam na sua subscrição, na/região.
- [ ] **Rede privada:** escolha uma configuração de rede virtual BYO suportada para a configuração básica ou
      standard e reveja as dependências de saída, em vez de presumir que todo o tráfego das ferramentas permanece
      dentro da sua rede.
- [ ] **RBAC:** conceda o mínimo de privilégios. Para criar anfitriões de capacidades, é necessário ter a função **Contributor** na
      conta Foundry; para atribuir acesso aos seus recursos do Azure, é necessária a função **User Access Administrator**
      ou **Owner**.
- [ ] **Governação das ferramentas MCP alojadas:** reveja cada servidor MCP a que o seu agente pode aceder e defina um
      **modo de aprovação** (consulte a §8). Nunca disponibilize uma ferramenta externa não revista a um agente de produção.
- [ ] **Observabilidade:** confirme que o rastreio/e a telemetria estão ativados (na Lição 3) para poder auditar as chamadas às ferramentas.
- [ ] **Custos:** Os recursos BYO (Cosmos DB, AI Search, Storage) são faturados na *sua* subscrição —
      dimensione-os e monitorize-os. A configuração básica inclui o armazenamento no serviço gerido.

---

## 8. Ferramentas MCP alojadas e fluxos de trabalho de aprovação

O Developer Onboarding Agent da Lição 4 já utiliza uma **ferramenta MCP alojada** — o
[servidor MCP do Microsoft Learn](https://learn.microsoft.com/en-us/training/support/mcp) — adicionado com:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

O **Model Context Protocol (MCP)** é uma norma aberta que permite a um agente descobrir e chamar
ferramentas externas através de uma interface uniforme. **As ferramentas MCP alojadas** permitem que o Foundry chame um servidor MCP em nome do
agente. Em produção, há dois mecanismos de governação importantes:

- **`approval_mode`** — determina se um/chamador humano tem de aprovar cada invocação de ferramenta.
  - `never_require` é conveniente para um servidor fidedigno e só de leitura, como o Microsoft Learn.
  - Para servidores que podem **escrever** ou aceder a sistemas sensíveis, exija aprovação para que uma chamada seja
    revista antes de ser executada. Este é o seu **fluxo de trabalho de aprovação**.
- **Lista de permissões de servidores** — ligue-se apenas a servidores MCP que tenha revisto e em que confie. Trate um
  URL como qualquer outra dependência de produção.

> **Exercício de conceção:** altere a política, em teoria, para `always_require`. Onde apresentaria
> o nome e os argumentos da ferramenta, autenticaria o revisor e enviaria a aprovação ou rejeição deste
> de volta ao agente? O adaptador ChatKit apenas de texto da Lição 4 não **implementa** essa interação de ida e volta;
> alterar apenas a opção não cria uma interface de confirmação.

---

## O que foi validado

Verificado em 10 de dezembro de 2026 com `azd` 1.40.2 e `azure.ai.agents` 1.3.1 num projeto Microsoft Foundry descartável, utilizando o agente da Lição 4.
Microsoft Foundry descartável, utilizando o agente da Lição 4.

- **Executado em tempo real:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` e `delete --force`.
- **Executado em tempo real através do SDK, não da CLI:** ao criar, listar e mostrar uma sessão. A latência do início de sessão na
  máquina de teste fez com que as chamadas equivalentes `azd ai agent sessions create`, `list` e `show` falhassem intermitentemente, pelo que
  os comandos exatos em [Operar um agente alojado implementado](#operate-a-deployed-hosted-agent) não foram
  verificados em tempo real para esses três subcomandos (embora existam na ajuda da CLI).
- **Não executado:** uma configuração standard com anfitriões de capacidades (secções 3 a 5), armazenamento próprio e a
  lista de verificação de governação. Considere estas secções como orientações de conceção e verifique cada comando na página do
  Learn associada antes de o executar no seu ambiente.

---

## Exercícios práticos

1. **Classifique um cenário.** Para cada um dos seguintes cenários, decida se se trata da configuração *básica* ou *standard* e justifique a sua escolha:
   (a) uma demonstração num hackathon, (b) um assistente de integração na área da saúde que trata dados pessoais, (c) um bot interno de
   perguntas frequentes, (d) um agente bancário que tem de manter todos os dados na região.
2. **Mapeie o armazenamento.** Para o agente da Lição 4, indique qual propriedade do anfitrião de capacidades armazenaria
   o seu (a) histórico de conversas, (b) ficheiros de funcionários carregados, (c) incorporações vetoriais.
3. **Conceba um fluxo de trabalho de aprovação.** Adicione ao agente uma ferramenta MCP hipotética para «criar um pedido no Jira».
   O que `approval_mode` utilizaria e porquê?
4. **Compromisso entre custos.** Escreva duas ou três frases sobre as implicações de custos da passagem da configuração básica
   para a configuração standard num agente com muito tráfego.
5. **Classifique um cenário: agente de pedidos, agente de pedidos + ambiente Copilot ou agente alojado.**
   Escolha para (a) um bot de perguntas frequentes que utiliza ferramentas de pesquisa suportadas, (b) uma experiência exclusiva de pré-visualização que pesquisa
   ficheiros com competências e comandos de shell, e (c) um fluxo de trabalho de integração em produção com
   middleware personalizado, aprovações e encaminhamentos para especialistas. Explique quem é responsável pela orquestração e por que motivo o
   ambiente do Microsoft Copilot **(em pré-visualização)** no Foundry não é uma opção para produção.

---

## Recursos

- [Modelo Bicep e pré-requisitos da configuração standard](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Anfitriões de capacidades — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Configuração standard do agente (prontidão empresarial integrada)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Utilizar os seus próprios recursos](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Configurar o ambiente do agente (básica vs. standard)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Configurar a rede privada para o Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Adicionar uma ligação ao projeto](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Servidor MCP do Microsoft Learn](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Descrição geral do Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agentes de pedidos no Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Utilizar o ambiente do Microsoft Copilot com agentes de pedidos (em pré-visualização)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anúncio do ambiente do Microsoft Copilot e resiliência dos agentes alojados](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agentes baseados no ambiente do Microsoft Copilot no Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparar agentes declarativos e de motor personalizado para o Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integração do Microsoft Agent Framework com o Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Resiliência para agentes alojados de longa duração](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Opções de rede para o Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Agente alojado no seu próprio cluster AKS (em pré-visualização)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — consulte [Lição 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Ambientes de execução no Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Atualizar para o ambiente do Microsoft Copilot no Copilot Studio (em pré-visualização)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Limpeza:** Se tiver aprovisionado um laboratório dedicado, reveja os respetivos recursos e elimine o grupo de recursos do laboratório
quando terminar. Eliminar apenas o agente não interrompe a faturação dos recursos BYO de
pesquisa, base de dados, armazenamento ou monitorização. Não elimine recursos partilhados.

**Anterior:** [Lição 4 — Implementação de agentes](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Seguinte:** [Lição 6 — Caixa de ferramentas Microsoft](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido utilizando o serviço de tradução automática [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, esteja ciente de que traduções automáticas podem conter erros ou imprecisões. O documento original na sua língua nativa deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas resultantes da utilização desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
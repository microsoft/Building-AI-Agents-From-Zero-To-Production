# Lição 4: Implantação de agentes com Microsoft Foundry Hosted Agents + ChatKit

Esta lição demonstra como implantar um agente que usa ferramentas no Microsoft Foundry como agente hospedado e criar um frontend baseado em ChatKit para interagir com ele.

## Arquitetura

O agente hospedado é um **único `DevOnboardingAgent`** (em execução em `gpt-5.1`) que responde a perguntas de integração de desenvolvedores usando duas ferramentas hospedadas: uma **File Search** ferramenta no armazenamento vetorial do diretório de funcionários e a ferramenta **Microsoft Learn MCP** . Um frontend React com ChatKit se comunica com um backend FastAPI, que chama o agente por meio da **Responses API**.

```mermaid
flowchart TD
    U["User's Browser<br/>ChatKit React frontend<br/>localhost:3000"] -->|HTTP / SSE| B["ChatKit Backend<br/>FastAPI + SQLite store<br/>localhost:8001"]
    B -->|Foundry Responses API| A

    subgraph F["Microsoft Foundry (Hosted Agent)"]
        A["DevOnboardingAgent<br/>model: gpt-5.1"]
        A --> T1["File Search tool<br/>employee-directory vector store"]
        A --> T2["Microsoft Learn MCP tool<br/>learn.microsoft.com/api/mcp"]
    end
```

## Pré-requisitos

1. **Projeto do Microsoft Foundry** em uma região com suporte a agentes hospedados e às ferramentas que você usa
   (North Central US é a região usada como exemplo no curso; confira a [disponibilidade atual](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** autenticado (`az login`)
3. **Azure Developer CLI** (`azd`) com a extensão do Microsoft Foundry para a implantação recomendada
4. **Python 3.13** para o runtime hospedado (O ChatKit também oferece suporte ao Python 3.12), e ao **Node.js 22.12+** para o Vite
5. Uma `gpt-5.1` implantação e um armazenamento vetorial do diretório de funcionários **no mesmo projeto**. Use o [script de configuração do armazenamento vetorial do curso](../../../setup_vector_store.py) se necessário.
6. A **função Foundry Project Manager** para implantar, além do acesso apropriado ao modelo e às ferramentas para a identidade do agente. Consulte [permissões de agentes hospedados](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Início rápido

> **Por que usar um agente hospedado?** Um agente de prompt permite que o Foundry execute uma configuração de modelo, instruções
> e ferramentas compatíveis; um agente hospedado executa seu próprio código e framework.
> Neste curso, a orquestração do Microsoft Agent Framework, as dependências e futuras
> transferências de controle continuam sob seu controle, enquanto o Foundry gerencia a hospedagem.
> A implantação abaixo começa com um único agente de integração que usa ferramentas, e não com o fluxo de trabalho completo de vários agentes
> das Lições 2 e 3.
> Consulte novamente [Como escolher um tipo de agente na Lição 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> antes de escolher um runtime para seu próprio cenário.

### 1. Configurar variáveis de ambiente

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Implantar o agente hospedado

**Opção A: Implantar o código-fonte com `azd` (recomendado; não requer Docker nem registro).** Comece em
`lesson-4-agentdeployment`. O manifesto usa o projeto e o modelo existentes; não provisiona
um projeto novo apenas para executar este exemplo. Com `azd` 1.40.2 e a `azure.ai.agents` 1.3.1
extensão, um scaffold Python não interativo usa por padrão a implantação de código. Aqui, o modelo
já a seleciona: `codeConfiguration` especifica Python 3.13 e `main.py`. `azd deploy` carrega
o código-fonte para uma compilação remota; ele não **cria** o Dockerfile adjacente. O arquivo
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) exclui o ambiente virtual, os arquivos `.env` e
outros artefatos locais do carregamento. As implantações e invocações podem gerar cobranças.

```bash
azd ext install microsoft.foundry
azd auth login
azd ai agent init --template ./hosted-agent/azure.yaml --src ./onboarding-deploy \
  --agent-name "<your-unique-agent-name>" --project-id "<existing-foundry-project-ARM-ID>" \
  --model-deployment "<existing-gpt-5.1-deployment-name>" --no-prompt
cd onboarding-deploy
azd env set MODEL_DEPLOYMENT "<existing-gpt-5.1-deployment-name>"
azd env set VECTOR_STORE_ID "<employee-directory-vector-store-id>"
azd deploy --no-prompt
azd ai agent show --output json
azd ai agent doctor
```

Use um diretório de destino novo para `init`; execute os `azd` comandos seguintes e faça alterações no agente nessa
cópia inicializada. Use o **ID do recurso** do projeto para `--project-id`, não o endpoint da API HTTPS.
A implantação lê o `azd` ambiente, **não** a lição `.env`. O Foundry injeta os valores do modelo e do armazenamento vetorial fornecidos pelo manifesto. Aguarde até que sua versão informe o status `FOUNDRY_PROJECT_ENDPOINT`;
ativo
**e então defina**, na lição `HOSTED_AGENT_NAME` como o `.env` nome do agente implantado **de**
. Reutilizar o nome do agente de outra pessoa criaria uma versão do agente dela. `show`Para inspecionar o endpoint, os arquivos de sessão e os logs, consulte
Operar um agente hospedado [implantado
Consulte](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Hospedagem com Agent Framework [Opção B: Registrar seu próprio contêiner Linux](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Use um registro existente. Você precisa ter acesso de envio por push.** e a identidade gerenciada do projeto Foundry precisa ter
AcrPull **ou** (Container Registry Repository **Reader
em um registro habilitado para ABAC** . Consulte)requisitos e permissões do contêiner [Defina](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
na lição `IMAGE_URI` como o servidor de login do registro, o repositório e uma tag exclusiva. `.env` De
o Foundry provisiona automaticamente cada versão registrada. O Bicep opcional do `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

registro [cria apenas um ACR e um grupo de recursos; não configura o Foundry nem atribui funções ao registro.](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
3. Iniciar o backend do ChatKit

### Em um

novo terminal na raiz do repositório **O servidor carrega**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

. Acesse `../.env`para verificar a prontidão local `http://127.0.0.1:8001/health` sem chamar o Foundry. Ele usa sua identidade de desenvolvedor e a versão padrão do agente nomeado
quando você envia uma mensagem. O ChatKit mantém seu próprio histórico local em SQLite e envia as mensagens recentes
a cada turno.
4. Iniciar o frontend do ChatKit

### Em outro

novo terminal na raiz do repositório **Abra**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

. O Vite encaminha as solicitações `http://localhost:3000`para `/chatkit` ; se você alterar a `127.0.0.1:8001`porta do backend, defina
ao iniciar o Vite. Os dois servidores são `BACKEND_URL` demonstrações locais para um único usuário **Não exponha o proxy nem o backend a outros usuários. Em produção, são necessários autenticação, um contexto de armazenamento específico para cada usuário, uma rota**.
de mesma origem
e um `/chatkit` público registrado `VITE_CHATKIT_API_DOMAIN_KEY`
no momento da compilação do frontend. O navegador também precisa ter acesso à CDN do OpenAI ChatKit.

### 5. Testar o aplicativo

Abra `http://localhost:3000` no navegador e experimente estas consultas:

**Pesquisa de funcionários:**
- "Acabei de chegar aqui! Alguém já trabalhou na Microsoft?"
- "Quem tem experiência com Azure Functions?"

**Recursos de aprendizagem:**
- "Crie um plano de aprendizado para Kubernetes"
- "Quais certificações devo buscar para arquitetura em nuvem?"

**Ajuda com programação:**
- "Ajude-me a escrever código Python para conectar ao CosmosDB"
- "Mostre-me como criar uma Azure Function"

**Perguntas que abrangem duas ferramentas:**
- "Estou começando como engenheiro de nuvem. Com quem devo me conectar e o que devo aprender?"

## Estrutura do projeto

```
lesson-4-agentdeployment/
├── .env.example                 # Environment variables template
├── README.md                    # This file
├── hosted-agent/               # Microsoft Foundry hosted agent
│   ├── main.py                 # Single tool-using onboarding agent
│   ├── requirements.txt        # Python dependencies
│   ├── Dockerfile              # Container definition
│   ├── deploy.py               # Optional SDK container registration
│   └── azure.yaml              # azd source deployment and runtime environment
└── chatkit-server/             # ChatKit server application
    ├── app.py                  # FastAPI backend
    ├── store.py                # SQLite persistence layer
    ├── requirements.txt        # Python dependencies
    └── frontend/               # React frontend
        ├── package.json
        ├── vite.config.ts
        ├── tsconfig.json
        ├── index.html
        └── src/
            ├── main.tsx
            ├── App.tsx
            ├── App.css
            └── index.css
```

## O agente e suas ferramentas

O agente hospedado é um **agente único** (`DevOnboardingAgent`, definido em `hosted-agent/main.py`) que abrange três domínios de integração. Em vez de orquestrar subagentes separados, ele disponibiliza cada capacidade como uma ferramenta (ou depende diretamente do modelo):

| Capacidade | Como é tratada | Ferramenta |
|-----------|------------------|------|
| **Pesquisa e conexões de funcionários** | File Search hospedado no Foundry sobre o armazenamento vetorial do diretório de funcionários | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Aprendizagem e treinamento** | Servidor Microsoft Learn MCP (ferramenta MCP hospedada) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Assistência com programação** | Tratada diretamente pelo `gpt-5.1` modelo — sem ferramenta externa | — |

O agente é criado com `Agent(client=client, ...)` e servido na porta 8088 com
`ResponsesHostServer(agent).run()`. O adaptador de hospedagem gerencia o histórico da Responses; o cliente do modelo interno
também não armazena uma transcrição duplicada.

> **Nota de projeto.** As versões anteriores desta lição usavam um `HandoffBuilder` fluxo de trabalho com vários agentes (Triagem → especialistas). O agente fornecido é um único agente que usa ferramentas, o que facilita a implantação e o raciocínio em perguntas e respostas de integração. Para ver um exemplo de orquestração e transferências de controle entre vários agentes, consulte as Lições 2 e 3.

## Teste rápido do agente hospedado (Etapa de CI)

Implantar um agente hospedado com "sucesso" prova apenas que o plano de controle aceitou a
definição — isso **não** prova que o agente realmente responde. Uma dependência ausente,
um roteamento incorreto do modelo ou uma conexão expirada pode deixar o agente aparentemente ativo, mas sem responder.

Esta lição inclui um **teste rápido** leve, que funciona como uma verificação pós-implantação rápida e barata
. Ele usa a ação do GitHub [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
para enviar solicitações POST com prompts ao endpoint de **Responses** do Foundry
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
e verificar o texto retornado. Em segundos, ele detecta implantações com falhas, regressões de autenticação,
desvios no prompt do sistema e problemas com encadeamento.

> Os testes rápidos **não são** um substituto para as avaliações completas da
> [Lição 3](../lesson-3-agent-evals/README.md) — eles são complementares. Os testes rápidos
> respondem *"se o agente está acessível, responde e segue as expectativas básicas do prompt?"*;
> enquanto as avaliações respondem *"qual é a qualidade da resposta?"*. Execute essa verificação barata em cada implantação.

### O que é testado

O catálogo está em [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
e exercita os três domínios do agente, além da conformidade com prompts e do encadeamento de vários turnos:

| Teste | O que verifica |
|------|------------------|
| `reachability` | O agente responde com texto não vazio e relevante ao escopo |
| `employee-search` | O domínio de pesquisa de arquivos retorna uma resposta válida `200` (a resposta depende dos dados) |
| `learning-path` | O domínio de aprendizagem repete o tema e produz uma resposta no formato de um plano |
| `coding-assistance` | O domínio de programação retorna uma resposta em Python com formato de código |
| `prompt-adherence-offtopic` | A resposta evita termos específicos de receitas de bolo; isso é um indicador indireto, não uma avaliação de qualidade |
| `threading-turn-1/2` | O estado da conversa é mantido entre turnos por meio de `previous_response_id` |

### Executar em CI

O [fluxo de validação do curso do Foundry](../../../.github/workflows/smoke-test-hosted-agent.yml)
verifica o comportamento do Python, as compilações do frontend, o empacotamento da implantação e a documentação sem uma
conta do Azure. Consulte [Validar os exemplos](../README.md#validate-the-samples) para ver os comandos locais.
O teste rápido conectado ao Azure é separado: em Actions, escolha **Foundry course validation → Run
workflow** em `main`, selecione `hosted` e indique um agente existente. Ele envia prompts sujeitos a cobrança;
não implanta recursos.

Configure estas **variáveis** e **segredos** do repositório para o trabalho de teste rápido:

| Tipo | Nome | Valor |
|------|------|-------|
| Variável | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Variável | `HOSTED_AGENT_NAME` | Nome do agente implantado (por exemplo, `dev-onboarding` — deve corresponder à sua implantação) |
| Segredo | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | Identidade federada OIDC para `azure/login` |

A identidade do executor precisa da função **Foundry User** no escopo do **projeto do Foundry** para as operações de Responses e conversas deste
exemplo. Essa função era chamada anteriormente de **Azure AI User**;
o ID da função não mudou. Use o ID da função durante a transição de nome:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Executar localmente

Você pode executar o mesmo catálogo antes de enviar as alterações. Obtenha um token do plano de dados com escopo para
`https://ai.azure.com/` e aponte o executor para sua implantação:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Códigos de saída: `0` todos passaram, `1` uma asserção falhou, `2` erro do executor (catálogo inválido / token).

## O que foi validado

Verificado em 10 de dezembro de 2026 em um projeto temporário do Microsoft Foundry com uma implantação de `gpt-5.1` deployment.

| Etapa | Resultado |
|------|--------|
| `setup_vector_store.py` aguarda a indexação e, em seguida, o agente responde a perguntas sobre o diretório de funcionários | Executado ao vivo |
| Execução do agente hospedado localmente: resposta fundamentada no diretório e resposta sobre programação | Executado ao vivo |
| Implantação do código-fonte da Opção A, `show`, `doctor`, duas invocações em uma sessão que recuperam o primeiro turno | Executado ao vivo com uma versão anterior da extensão `azure.ai.agents` extension (beta.22) e novamente com `azd` 1.40.2 e `azure.ai.agents` 1.3.1 |
| Casos de teste rápido em `hosted-agent/tests/smoke-tests.json` no agente implantado | A primeira execução passou em 6 de 7 porque o agente respondeu a uma solicitação fora do tema. As instruções de escopo em `main.py` foram reforçadas e a repetição passou então em 7 de 7, em ambas as cadeias de ferramentas |
| Backend do ChatKit conectado ao agente implantado: resposta transmitida em fluxo e reprodução da conversa após uma reinicialização | Executado ao vivo apenas com a versão anterior da extensão. O frontend foi compilado, mas não testado em um navegador |
| `azd ai agent delete --force` | Executado ao vivo; o agente e suas versões foram removidos |
| Testes offline (`hosted-agent` 2, `chatkit-server` 4), compilação do contêiner e `/readiness` sonda | Os testes e a compilação do contêiner passam localmente; `/readiness` retorna HTTP 200 e a verificação de integridade do Docker é aprovada. Essas verificações estão configuradas para CI de pull requests; o fluxo de trabalho reescrito ainda não foi executado no GitHub |

**Não executado:** Opção B (`deploy.py` enviar para seu próprio registro e registrar a imagem), o
trabalho manual de teste de fumaça do GitHub Actions e a compilação do contêiner de CI hospedada pelo GitHub.

## Solução de problemas

### Agente sem resposta
- Verifique se o agente hospedado está implantado e em execução no Microsoft Foundry
- Verifique se `HOSTED_AGENT_NAME` corresponde à sua implantação e se uma versão de lançamento está **ativa**

### Erros no armazenamento vetorial
- Certifique-se de que `VECTOR_STORE_ID` esteja configurado corretamente
- Verifique se o armazenamento vetorial contém os dados dos funcionários

### Erros de autenticação
- Execute `az login` para atualizar as credenciais
- Certifique-se de que você tenha acesso ao projeto do Microsoft Foundry

## Recursos

- [Agentes hospedados do Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Exemplos auto-hospedados do OpenAI ChatKit](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [Ação do GitHub para teste de fumaça de IA](https://github.com/marketplace/actions/ai-smoke-test)
- [Teste de fumaça dos agentes do Microsoft Foundry com o GitHub Actions (artigo do blog)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Visão geral do Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agentes de prompt no Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Usar o harness do Microsoft Copilot com agentes de prompt (versão prévia)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anúncio do harness do Microsoft Copilot e resiliência dos agentes hospedados](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agentes com tecnologia do harness do Microsoft Copilot no Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparar agentes declarativos e de mecanismo personalizado para o Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integração do Microsoft Agent Framework com o Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Controle de acesso baseado em função no Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Próximas etapas

Para um **agente de teste dedicado**, execute `azd ai agent show --output json` na cópia inicializada
e confirme o nome antes de executar `azd ai agent delete --force`. Isso exclui **todas as versões**
e encerra as sessões do agente. Remova todas as conversas de teste, o diretório de funcionários
armazenamento vetorial **e o arquivo de origem enviado separadamente** somente se você os criou para este exercício.
Remova todas as imagens que você criou. Exclua um grupo de recursos dedicado ao laboratório
somente depois de confirmar que ele não contém projetos, modelos ou dados compartilhados. Pare os
servidores locais e exclua `chatkit-server/chatkit_onboarding.db` se você não precisar mais da transcrição dele.

Seu agente é executado em uma infraestrutura gerenciada pela Microsoft. Para levá-lo à produção empresarial —
controlando onde os dados ficam (soberania dos dados, rede privada, uso da sua própria instância do Azure
Cosmos DB / Storage / AI Search) e controle de suas ferramentas — continue para
**[Lição 5: Agentes hospedados em produção](../lesson-5-hosted-agents-production/README.md)**, que
explica a diferença fundamental entre **Hosted Agents** e **Capability Hosts**.

Depois que o agente for implantado, você também poderá [executá-lo de acordo com uma agenda usando rotinas](../lesson-10-routines/README.md)
(versão prévia) e [monitorá-lo em produção](../lesson-12-production-monitoring/README.md).
Para controlar as alterações com testes de fumaça e avaliações e, em seguida, promover uma versão testada, consulte
[Lição 13: CI/CD para agentes](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido usando o serviço de tradução por IA [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, por favor, esteja ciente de que traduções automatizadas podem conter erros ou imprecisões. O documento original em seu idioma nativo deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas decorrentes do uso desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
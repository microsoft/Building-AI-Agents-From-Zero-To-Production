# Lição 4: Implementação de agentes com Microsoft Foundry Hosted Agents + ChatKit

Esta lição demonstra como implementar um agente que utiliza ferramentas no Microsoft Foundry como agente alojado e criar um frontend baseado em ChatKit para interagir com ele.

## Arquitetura

O agente alojado é um **único `DevOnboardingAgent`** (em execução no `gpt-5.1`) que responde a perguntas de integração de novos programadores utilizando duas ferramentas alojadas: uma ferramenta **File Search** sobre o arquivo vetorial do diretório de funcionários e a ferramenta **Microsoft Learn MCP** . Um frontend React com ChatKit comunica com um backend FastAPI, que chama o agente através da **Responses API**.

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

1. **Projeto Microsoft Foundry** numa região que suporte agentes alojados e as ferramentas que utiliza
   (North Central US é a região usada no exemplo do curso; consulte a [disponibilidade atual](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** autenticado (`az login`)
3. **Azure Developer CLI** (`azd`) com a extensão Microsoft Foundry, para a implementação recomendada
4. **Python 3.13** para o runtime alojado (O ChatKit também suporta Python 3.12)e **Node.js 22.12+** para o Vite
5. Uma `gpt-5.1` implementação e um arquivo vetorial do diretório de funcionários **no mesmo projeto**. Utilize o [script de configuração do arquivo vetorial do curso](../../../setup_vector_store.py) se necessário.
6. A **função Foundry Project Manager** para implementar, bem como o acesso adequado ao modelo e às ferramentas para a identidade do agente. Consulte [permissões dos agentes alojados](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Início rápido

> **Porquê um agente alojado?** Um agente baseado em prompts permite que o Foundry execute uma configuração de modelo, instruções
> e ferramentas suportadas; um agente alojado executa o seu próprio código e framework.
> Este curso mantém o controlo sobre a orquestração, as dependências e as futuras
> transferências do Microsoft Agent Framework, enquanto o Foundry gere o alojamento.
> A implementação abaixo começa com um único agente de integração que utiliza ferramentas, e não com o fluxo de trabalho completo multiagente
> das Lições 2–3.
> Consulte novamente [Escolher um tipo de agente na Lição 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> antes de escolher um runtime para o seu próprio cenário.

### 1. Configurar as variáveis de ambiente

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Implementar o agente alojado

**Opção A: Implementar o código-fonte com `azd` (recomendado; não é necessário Docker nem um registo).** Comece em
`lesson-4-agentdeployment`. O manifesto utiliza o projeto e o modelo existentes; não aprovisione
um projeto novo apenas para executar este exemplo. Com `azd` 1.40.2 e a `azure.ai.agents` 1.3.1
extensão, um scaffold Python não interativo utiliza por predefinição a implementação de código. Neste caso, o modelo
já a seleciona: `codeConfiguration` especifica Python 3.13 e `main.py`. `azd deploy` carrega
o código-fonte para uma compilação remota; não **cria** o Dockerfile adjacente. O ficheiro
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) exclui o ambiente virtual, os `.env` ficheiros
e outros artefactos locais do carregamento. As implementações e as invocações podem ter custos.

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

Utilize um diretório de destino novo para `init`; execute os `azd` comandos seguintes e faça alterações ao agente nessa
cópia inicializada. Utilize o **ID do recurso** do projeto para `--project-id`, e não o respetivo ponto final da API HTTPS.
A implementação lê o `azd` ambiente, **não** a sua lição `.env`. O Foundry injeta `FOUNDRY_PROJECT_ENDPOINT`;
os valores do modelo e do arquivo vetorial definidos no manifesto. Aguarde até que a sua versão indique
**ativo**, e, em seguida, defina `HOSTED_AGENT_NAME` na lição `.env` como o **nome do agente implementado**
de `show`. Reutilizar o nome de agente de outra pessoa criaria uma versão do agente dessa pessoa.
Para inspecionar o ponto final, os ficheiros de sessão e os registos, consulte [Operar um agente alojado
implementado](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Consulte [alojamento com o Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Opção B: Registar o seu próprio contentor Linux.** Utilize um registo existente. Precisa de acesso para efetuar envios
e a identidade gerida do projeto Foundry precisa de **AcrPull** (ou **Container Registry Repository Reader
num registo com ABAC ativado** . Consulte)requisitos e permissões dos contentores [Defina](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
na lição `IMAGE_URI` como o servidor de início de sessão do registo, o repositório e uma etiqueta exclusiva. `.env` A partir de
o Foundry aprovisiona automaticamente cada versão registada. O ficheiro opcional `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Bicep do registo [cria apenas um ACR e um grupo de recursos; não configura o Foundry nem atribui funções no registo.](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
3. Iniciar o backend do ChatKit

### Num

novo terminal na raiz do repositório **O servidor carrega**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

. Visite `../.env`para verificar a prontidão local `http://127.0.0.1:8001/health` sem chamar o Foundry. Quando envia uma mensagem, utiliza a identidade do programador e a versão predefinida do agente indicado
. O ChatKit mantém a sua própria transcrição local SQLite e envia as mensagens recentes
em cada turno.
4. Iniciar o frontend do ChatKit

### Noutro

novo terminal na raiz do repositório **Abra**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

. O Vite encaminha pedidos de `http://localhost:3000`para `/chatkit` ; se alterar a `127.0.0.1:8001`porta do backend, defina
ao iniciar o Vite. Ambos os servidores são `BACKEND_URL` demonstrações locais para um único utilizador **. Não exponha o proxy nem o backend a outros utilizadores. A produção requer autenticação, um contexto de arquivo específico do utilizador, uma**.
rota da mesma origem e um
público registado no momento da compilação do frontend. O browser também precisa de acesso ao CDN do OpenAI ChatKit. `/chatkit` 5. Testar a aplicação `VITE_CHATKIT_API_DOMAIN_KEY`
Abra

### no browser e experimente estas consultas:

Pesquisa de funcionários `http://localhost:3000` «Sou novo por aqui

**Alguém já trabalhou na Microsoft?»:**
- «Quem tem experiência com Azure Functions?»! Recursos de aprendizagem
- «Crie um percurso de aprendizagem para Kubernetes»

**«Que certificações devo obter para arquitetura na cloud?»:**
- Ajuda com programação
- «Ajude-me a escrever código Python para ligar ao CosmosDB»

**«Mostre-me como criar uma Azure Function»:**
- Perguntas que abrangem duas ferramentas
- «Vou começar como engenheiro de cloud. Com quem devo estabelecer contacto e o que devo aprender?»

**Estrutura do projeto:**
- O agente e as respetivas ferramentas

## O agente alojado é um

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

## agente único

, definido em **que abrange três áreas de integração. Em vez de orquestrar subagentes separados, expõe cada capacidade como uma ferramenta** (`DevOnboardingAgent`ou recorre diretamente ao modelo `hosted-agent/main.py`) Capacidade (Como é tratada):

| Ferramenta | Pesquisa e contactos de funcionários | File Search alojado no Foundry sobre o arquivo vetorial do diretório de funcionários |
|-----------|------------------|------|
| **Aprendizagem e formação** | Servidor Microsoft Learn MCP | `client.get_file_search_tool(vector_store_ids=[...])` |
| **ferramenta MCP alojada** | Assistência à programação (Tratada diretamente pelo) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **modelo — sem ferramenta externa** | O agente é criado com `gpt-5.1` e servido na porta 8088 com | — |

. O adaptador de alojamento trata do histórico da Responses API; o cliente do modelo interno `Agent(client=client, ...)` não armazena também uma transcrição duplicada.
`ResponsesHostServer(agent).run()`Nota de conceção
As versões anteriores desta lição utilizavam um

> **fluxo de trabalho multiagente.** Triagem → especialistas `HandoffBuilder` . O agente disponibilizado é um agente único que utiliza ferramentas, o que é mais simples de implementar e compreender para perguntas e respostas de integração. Para ver um exemplo de orquestração multiagente e transferências, consulte as Lições 2 e 3. (Testes rápidos do agente alojado)Verificação de CI

## Implementar um agente alojado «com sucesso» apenas prova que o plano de controlo aceitou a (definição — não)

prova
que o agente responde efetivamente. Uma dependência em falta, **um encaminhamento incorreto do modelo ou uma ligação expirada podem deixar um agente aparentemente ativo, mas sem resposta.** Esta lição inclui um
teste rápido

ligeiro, que funciona como uma verificação pós-implementação rápida e económica **. Utiliza a ação GitHub** AI Smoke Test
para enviar pedidos POST com prompts para o ponto final da [Responses](https://github.com/marketplace/actions/ai-smoke-test)
API do Foundry do agente **e verificar o texto devolvido. Deteta em segundos implementações danificadas, regressões de autenticação,** alterações inesperadas no prompt do sistema e problemas de encadeamento.
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
Os testes rápidos
não

> substituem as avaliações completas da **Lição 3** — complementam-nas. Os testes rápidos
> [respondem à pergunta](../lesson-3-agent-evals/README.md) «O agente está acessível, responde e segue as expectativas básicas do prompt?»;
> as avaliações respondem à pergunta *"«Qual é a qualidade da resposta?»?"*;
> Execute a verificação económica em cada implementação. *"O que é testado?"*. O catálogo está em

### e testa os três domínios do agente, bem como a adesão aos prompts e o encadeamento de vários turnos:

Teste [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
O que verifica

| O agente responde com texto não vazio e pertinente | O domínio de pesquisa de ficheiros devolve uma resposta válida |
|------|------------------|
| `reachability` | a resposta depende dos dados |
| `employee-search` | O domínio de aprendizagem repete o tema e produz uma resposta em formato de percurso `200` (O domínio de programação devolve uma resposta Python com formato de código) |
| `learning-path` | A resposta evita termos específicos de receitas de bolos; é um indicador indireto, não uma avaliação de qualidade |
| `coding-assistance` | O estado da conversa é mantido entre turnos através de |
| `prompt-adherence-offtopic` | Executar em CI |
| `threading-turn-1/2` | O fluxo de trabalho de validação do curso do `previous_response_id` |

### Foundry

verifica o comportamento de Python, as compilações do frontend, o pacote de implementação e a documentação, sem uma conta Azure. Consulte [Validar os exemplos](../../../.github/workflows/smoke-test-hosted-agent.yml)
para obter os comandos locais.
O teste rápido ligado ao Azure é separado: em Actions, selecione [Validação do curso Foundry → Executar](../README.md#validate-the-samples) fluxo de trabalho
em **, selecione
e indique um agente existente. Envia prompts sujeitos a cobrança;** não implementa recursos. `main`Configure estas `hosted` variáveis
e estes

segredos **do repositório para a tarefa de teste rápido:** Tipo **Nome** Valor

| Variável | Variável | Nome do agente implementado |
|------|------|-------|
| por exemplo, | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| — tem de corresponder à sua implementação | `HOSTED_AGENT_NAME` | Segredo (Identidade federada OIDC para `dev-onboarding` A identidade do executor precisa da função) |
| Foundry User | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | no âmbito do `azure/login` |

projeto Foundry **para as operações de Responses e de conversação deste** exemplo. Esta função chamava-se anteriormente **Azure AI User** o respetivo ID de função não foi alterado. Utilize o ID da função durante a transição de nome:
Executar localmente **Pode executar o mesmo catálogo antes de enviar as alterações. Obtenha um token do plano de dados com âmbito para**;
e indique ao executor a sua implementação:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Códigos de saída:

tudo aprovado,
`https://ai.azure.com/` uma asserção falhou,

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

erro do executor `0` catálogo `1` token `2` O que foi validado (Verificado em 10 de dezembro de 2026 num projeto Microsoft Foundry temporário com uma / implementação.).

## Passo

Resultado `gpt-5.1` aguarda a indexação e, em seguida, o agente responde a perguntas sobre o diretório de funcionários

| Execução real | Agente alojado executado localmente: resposta fundamentada no diretório e resposta de programação |
|------|--------|
| `setup_vector_store.py` Execução real | Implementação do código-fonte com a Opção A, |
| , duas invocações numa sessão que recuperam a primeira interação | Execução real com uma versão anterior da extensão |
| beta.22 `show`, `doctor`e novamente com | 1.40.2 e `azure.ai.agents` Casos de teste rápido em (contra o agente implementado) A primeira execução passou 6 dos 7 testes porque o agente respondeu a um pedido fora do âmbito. As instruções de âmbito em `azd` foram reforçadas e a repetição passou então 7 dos 7 testes, em ambas as toolchains `azure.ai.agents` 1.3.1 |
| Backend do ChatKit contra o agente implementado: resposta transmitida em fluxo, reprodução da conversa após um reinício `hosted-agent/tests/smoke-tests.json` Execução real apenas com a versão anterior da extensão. O frontend foi compilado, mas não foi utilizado num browser | Execução real; o agente e as respetivas versões foram removidos `main.py` Resultado |
| Resultado | Resultado |
| `azd ai agent delete --force` | Resultado |
| Testes offline (`hosted-agent` 2, `chatkit-server` 4), compilação do contentor e `/readiness` sonda | Os testes e a compilação do contentor são bem-sucedidos localmente; `/readiness` devolve HTTP 200 e a verificação de estado do Docker é aprovada. Estes estão configurados como verificações de CI de pedidos de pull; o fluxo de trabalho reescrito ainda não foi executado no GitHub |

**Não executado:** Opção B (`deploy.py` enviar para o seu próprio registo e registar a imagem), o
tarefa manual de smoke test do GitHub Actions e compilação do contentor de CI alojada no GitHub.

## Resolução de problemas

### O agente não responde
- Verifique se o agente alojado está implementado e em execução no Microsoft Foundry
- Verifique se `HOSTED_AGENT_NAME` corresponde à sua implementação e se uma versão de lançamento está **ativa**

### Erros do arquivo vetorial
- Certifique-se de que `VECTOR_STORE_ID` está configurado corretamente
- Verifique se o arquivo vetorial contém os dados dos funcionários

### Erros de autenticação
- Execute `az login` para atualizar as credenciais
- Certifique-se de que tem acesso ao projeto do Microsoft Foundry

## Recursos

- [Agentes alojados do Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Exemplos de alojamento próprio do OpenAI ChatKit](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [Ação AI Smoke Test do GitHub](https://github.com/marketplace/actions/ai-smoke-test)
- [Smoke Test dos agentes do Microsoft Foundry com o GitHub Actions (blogue)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Descrição geral do Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agentes de prompt no Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Utilizar a estrutura do Microsoft Copilot com agentes de prompt (pré-visualização)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anúncio da estrutura do Microsoft Copilot e resiliência dos agentes alojados](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agentes com tecnologia da estrutura do Microsoft Copilot no Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparar agentes declarativos e agentes de motor personalizado para o Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integração do Microsoft Agent Framework com o Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Controlo de acesso baseado em funções no Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Próximos passos

Para um **agente de teste dedicado**, execute-o `azd ai agent show --output json` na cópia inicializada
e confirme o nome antes de o executar `azd ai agent delete --force`. Isto elimina **todas as versões**
e termina as sessões do agente. Remova as conversas de teste, o diretório de funcionários
armazenamento vetorial **e o respetivo ficheiro de origem carregado separadamente** apenas se os tiver criado para este exercício.
Remova quaisquer imagens que tenha criado. Elimine um grupo de recursos de laboratório dedicado
apenas depois de confirmar que não contém projetos, modelos ou dados partilhados. Pare os
servidores locais e elimine `chatkit-server/chatkit_onboarding.db` se já não precisar da respetiva transcrição.

O seu agente é executado numa infraestrutura gerida pela Microsoft. Para o colocar em produção empresarial —
controlando a localização dos respetivos dados (soberania dos dados, redes privadas, utilização dos seus próprios serviços do Azure
Cosmos DB / Storage / AI Search) e controlando as respetivas ferramentas — continue para
**[Lição 5: Agentes alojados em produção](../lesson-5-hosted-agents-production/README.md)**, que
explica a diferença crucial entre **Hosted Agents** e **Capability Hosts**.

Depois de implementar o agente, também pode [executá-lo segundo um horário com rotinas](../lesson-10-routines/README.md)
(em pré-visualização) e [monitorizá-lo em produção](../lesson-12-production-monitoring/README.md).
Para controlar as alterações com testes smoke e avaliações e, em seguida, promover uma versão testada, consulte
[Lição 13: CI/CD para agentes](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido utilizando o serviço de tradução automática [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, esteja ciente de que traduções automáticas podem conter erros ou imprecisões. O documento original na sua língua nativa deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas resultantes da utilização desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
# Lição 4: Implementação de agentes com Hosted Agents do Microsoft Foundry + ChatKit

Esta lição demonstra como implementar um agente que utiliza ferramentas no Microsoft Foundry como hosted agent e criar um frontend baseado em ChatKit para interagir com ele.

## Arquitetura

O hosted agent é um **único `DevOnboardingAgent`** (executado em `gpt-5.1`) que responde a perguntas de integração de programadores na empresa utilizando duas ferramentas alojadas: uma ferramenta **File Search** sobre o arquivo vetorial do diretório de colaboradores e a ferramenta **Microsoft Learn MCP** . Um frontend React com ChatKit comunica com um backend FastAPI, que chama o agente através da **Responses API**.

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

1. **Projeto do Microsoft Foundry** numa região que suporte hosted agents e as ferramentas utilizadas
   (North Central US é a região usada como exemplo no curso; consulte a [disponibilidade atual](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** autenticado (`az login`)
3. **Azure Developer CLI** (`azd`) com a extensão do Microsoft Foundry, recomendada para a implementação
4. **Python 3.13** para o runtime alojado (O ChatKit também suporta Python 3.12)e **Node.js 22.12+** para o Vite
5. Uma `gpt-5.1` implementação e um arquivo vetorial do diretório de colaboradores **no mesmo projeto**. Se necessário, utilize o [script de configuração do arquivo vetorial do curso](../../../setup_vector_store.py) .
6. A **função Foundry Project Manager** para implementar, e o acesso adequado ao modelo e às ferramentas para a identidade do agente. Consulte [as permissões de hosted agents](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Início rápido

> **Porquê um hosted agent?** Um prompt agent permite que o Foundry execute uma configuração de modelo, instruções
> e ferramentas suportadas; um hosted agent executa o seu próprio código e framework.
> Neste curso, mantém-se o controlo sobre a orquestração do Microsoft Agent Framework, as dependências e futuras
> transferências de controlo, enquanto o Foundry gere o alojamento.
> A implementação abaixo começa com um único agente de integração que utiliza ferramentas, não com o fluxo de trabalho multiagente completo
> das Lições 2–3.
> Reveja [Escolher um tipo de agente na Lição 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> antes de escolher um runtime para o seu cenário.

### 1. Configurar as variáveis de ambiente

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Implementar o hosted agent

**Opção A: Implementar o código-fonte com `azd` (recomendado; não é necessário Docker nem um registo).** Comece em
`lesson-4-agentdeployment`. O manifesto utiliza o projeto e o modelo existentes; não aprovisione
um novo projeto apenas para executar este exemplo. Com `azd` 1.40.2 e a `azure.ai.agents` 1.3.1
extensão, um scaffold Python não interativo utiliza por predefinição a implementação do código. Neste caso, o modelo
já a seleciona: `codeConfiguration` especifica Python 3.13 e `main.py`. `azd deploy` carrega
o código-fonte para uma compilação remota; não **compila** o Dockerfile adjacente. O serviço
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) exclui o ambiente virtual, os `.env` ficheiros
e outros artefactos locais do carregamento. As implementações e invocações podem gerar custos.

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

Utilize um diretório de destino vazio para `init`; execute os comandos seguintes `azd` e faça alterações ao agente nessa
cópia inicializada. Utilize o ID do recurso do projeto **do recurso** para `--project-id`, não o respetivo ponto final da API HTTPS.
A implementação lê o `azd` ambiente, **não** o da sua lição `.env`. O Foundry injeta `FOUNDRY_PROJECT_ENDPOINT`;
os valores do modelo e do arquivo vetorial fornecidos pelo manifesto. Aguarde até que a sua versão indique
**ativo**, e, em seguida, defina `HOSTED_AGENT_NAME` na lição `.env` como o **nome do agente implementado**
a partir de `show`. Se reutilizar o nome do agente de outra pessoa, criará uma versão do agente dessa pessoa.
Para inspecionar o ponto final, os ficheiros da sessão e os registos, consulte [Operar um hosted
agent implementado](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Consulte [o alojamento com o Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Opção B: Registar o seu próprio contentor Linux.** Utilize um registo existente. Precisa de acesso de escrita
e a identidade gerida do projeto Foundry precisa da função **AcrPull** (ou **Container Registry Repository
Reader** num registo com ABAC ativado). Consulte [os requisitos e as permissões dos contentores](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Defina `IMAGE_URI` na lição `.env` como o servidor de início de sessão do registo, o repositório e uma etiqueta exclusiva.
A partir de `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

o Foundry aprovisiona automaticamente cada versão registada. O ficheiro Bicep opcional do [registo](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
apenas cria um ACR e um grupo de recursos; não configura o Foundry nem atribui funções ao registo.

### 3. Iniciar o backend do ChatKit

Num **novo terminal na raiz do repositório**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

O servidor carrega `../.env`. Visite `http://127.0.0.1:8001/health` para verificar se está pronto localmente
sem chamar o Foundry. Quando envia uma mensagem, utiliza a identidade do programador e a versão predefinida do agente com o nome indicado.
O ChatKit mantém a sua própria transcrição local SQLite e envia as mensagens recentes
em cada turno.

### 4. Iniciar o frontend do ChatKit

Noutro **novo terminal na raiz do repositório**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Abra `http://localhost:3000`. O Vite encaminha pedidos de proxy `/chatkit` para `127.0.0.1:8001`; se alterar a porta do
backend, defina `BACKEND_URL` ao iniciar o Vite. Ambos os servidores são **demonstrações locais para um único utilizador**.
O backend aceita `/chatkit` pedidos apenas da origem exata do browser
`http://localhost:3000` com um tipo de conteúdo `application/json` . Os pedidos sem cabeçalho Origin, com um cabeçalho
`null`ou com uma origem diferente são rejeitados, incluindo chamadas à API a partir da linha de comandos sem origem.
Estas verificações dos pedidos do browser não são autenticação.
Não exponha o proxy nem o backend a outros utilizadores. Em produção, são necessários autenticação, um contexto de arquivo específico do utilizador, uma rota
same-origin `/chatkit` e um `VITE_CHATKIT_API_DOMAIN_KEY`
público registado durante a compilação do frontend. O browser também precisa de acesso ao CDN do OpenAI ChatKit.

### 5. Testar a aplicação

Abra `http://localhost:3000` no browser e experimente estas consultas:

**Pesquisa de colaboradores:**
- «Sou novo aqui! Alguém já trabalhou na Microsoft?»
- «Quem tem experiência com Azure Functions?»

**Recursos de aprendizagem:**
- «Cria um percurso de aprendizagem para Kubernetes»
- «Que certificações devo obter para arquitetura de cloud?»

**Ajuda com programação:**
- «Ajuda-me a escrever código Python para estabelecer ligação ao CosmosDB»
- «Mostra-me como criar uma Azure Function»

**Perguntas que abrangem duas ferramentas:**
- «Vou começar como engenheiro de cloud. Com quem devo contactar e o que devo aprender?»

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

## O agente e as respetivas ferramentas

O hosted agent é um **agente único** (`DevOnboardingAgent`, definido em `hosted-agent/main.py`) que abrange três áreas de integração. Em vez de orquestrar subagentes separados, expõe cada capacidade como uma ferramenta (ou depende diretamente do modelo):

| Capacidade | Como é tratada | Ferramenta |
|-----------|------------------|------|
| **Pesquisa e ligações entre colaboradores** | File Search alojado no Foundry sobre o arquivo vetorial do diretório de colaboradores | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Aprendizagem e formação** | Servidor Microsoft Learn MCP (ferramenta MCP alojada) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Assistência à programação** | Tratada diretamente pelo `gpt-5.1` modelo — sem ferramenta externa | — |

O agente é criado com `Agent(client=client, ...)` e servido na porta 8088 com
`ResponsesHostServer(agent).run()`. O adaptador do anfitrião trata do histórico da Responses API; o cliente do modelo interno
também não armazena uma transcrição duplicada.

> **Nota de conceção.** As versões anteriores desta lição utilizavam um fluxo de trabalho `HandoffBuilder` multiagente (Triagem → especialistas). O agente disponibilizado é um agente único que utiliza ferramentas, o que facilita a implementação e a compreensão para perguntas de integração. Para ver um exemplo de orquestração multiagente e transferências de controlo, consulte a Lição 2 e a Lição 3.

## Testes básicos do hosted agent (Verificação de CI)

Implementar um hosted agent «com sucesso» apenas comprova que o plano de controlo aceitou a
definição — não **comprova** que o agente responde efetivamente. Uma dependência em falta,
um encaminhamento incorreto do modelo ou uma ligação expirada podem deixar um agente aparentemente ativo, mas sem resposta.

Esta lição inclui um **teste básico** leve, que funciona como uma verificação rápida e económica após a implementação
. Utiliza a ação do GitHub [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
para enviar pedidos POST com prompts para o ponto final **Responses** do Foundry
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
e verificar o texto devolvido. Deteta implementações com problemas, regressões de autenticação,
alterações ao prompt de sistema e falhas no encadeamento em segundos.

> Os testes básicos **não são** um substituto das avaliações completas da
> [Lição 3](../lesson-3-agent-evals/README.md) — complementam-nas. Os testes básicos
> respondem à pergunta *"o agente está acessível, responde e segue as expectativas básicas dos prompts?"*;
> as avaliações respondem à pergunta *"qual é a qualidade da resposta?"*. . Execute esta verificação económica em cada implementação.

### O que é testado

O catálogo encontra-se em [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
e testa as três áreas do agente, bem como a conformidade com os prompts e o encadeamento em várias interações:

| Teste | O que verifica |
|------|------------------|
| `reachability` | O agente responde com texto não vazio e pertinente |
| `employee-search` | O domínio de pesquisa de ficheiros devolve uma `200` (resposta saudável e dependente dos dados) |
| `learning-path` | O domínio de aprendizagem repete o tópico e produz uma resposta em formato de percurso |
| `coding-assistance` | O domínio de programação devolve uma resposta Python com formato de código |
| `prompt-adherence-offtopic` | A resposta evita termos específicos de receitas de bolos; este é um indicador indireto, não uma avaliação da qualidade |
| `threading-turn-1/2` | O estado da conversa é preservado entre turnos através de `previous_response_id` |

### Executar em CI

O [fluxo de trabalho de validação do curso Foundry](../../../.github/workflows/smoke-test-hosted-agent.yml)
verifica o comportamento de Python, as compilações do frontend, o pacote de implementação e a documentação sem uma conta
do Azure. Consulte [Validar os exemplos](../README.md#validate-the-samples) para conhecer os comandos locais.
O teste básico ligado ao Azure é separado: em Actions, escolha **Validação do curso Foundry → Executar
fluxo de trabalho** em `main`, selecione `hosted` e indique um agente existente. Envia prompts que podem gerar custos;
não implementa recursos.

Configure estas **variáveis** e **segredos** do repositório para a tarefa de teste básico:

| Tipo | Nome | Valor |
|------|------|-------|
| Variável | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Variável | `HOSTED_AGENT_NAME` | Nome do agente implementado (por exemplo, `dev-onboarding` — tem de corresponder à sua implementação) |
| Segredo | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | Identidade federada OIDC para `azure/login` |

A identidade do runner precisa da função **Foundry User** no âmbito do **projeto Foundry** para as operações Responses e de conversação deste
exemplo. Anteriormente, esta função chamava-se **Azure AI User**;
o respetivo ID de função não foi alterado. Utilize o ID da função durante o processo de alteração do nome:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Executar localmente

Pode executar o mesmo catálogo antes de enviar as alterações. Obtenha um token do plano de dados com âmbito definido para
`https://ai.azure.com/` e aponte o runner para a sua implementação:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Códigos de saída: `0` todos os testes passaram, `1` uma asserção falhou, `2` erro do runner (catálogo inválido / token).

## O que é validado

Verificado a 10 de dezembro de 2026 num projeto descartável do Microsoft Foundry com uma implementação de `gpt-5.1` .

| Passo | Resultado |
|------|--------|
| `setup_vector_store.py` aguarda pela indexação e, em seguida, o agente responde a perguntas sobre o diretório de colaboradores | Execução real |
| Execução local do hosted agent: resposta fundamentada no diretório e resposta de programação | Execução real |
| Implementação do código-fonte da Opção A, `show`, `doctor`, duas invocações na mesma sessão que recuperam a primeira interação | Execução real com uma versão anterior da `azure.ai.agents` extensão (beta.22) e novamente com `azd` 1.40.2 e `azure.ai.agents` 1.3.1 |
| Casos de teste básico em `hosted-agent/tests/smoke-tests.json` contra o agente implementado | A primeira execução passou 6 dos 7 testes porque o agente respondeu a um pedido fora do âmbito. As instruções de âmbito em `main.py` foram reforçadas e a repetição passou então 7 dos 7 testes, em ambas as cadeias de ferramentas |
| Backend do ChatKit perante o agente implementado: resposta em fluxo e reprodução da conversa após um reinício | Execução em direto apenas com a compilação anterior da extensão. O frontend foi compilado, mas não foi testado num navegador |
| `azd ai agent delete --force` | Execução em direto; o agente e as respetivas versões foram removidos |
| Testes offline (`hosted-agent` 2, `chatkit-server` 4), compilação do contentor e `/readiness` verificação | Os testes e a compilação do contentor são bem-sucedidos localmente; `/readiness` devolve HTTP 200 e a verificação de estado do Docker é bem-sucedida. Estes elementos estão configurados como verificações de CI para pedidos de pull; o fluxo de trabalho reescrito ainda não foi executado no GitHub |

**Não executado:** Opção B (`deploy.py` enviar para o seu próprio registo e registar a imagem), o
trabalho manual de teste de fumo do GitHub Actions e a compilação do contentor de CI alojada no GitHub.

## Resolução de problemas

### O agente não responde
- Verifique se o agente alojado está implementado e em execução no Microsoft Foundry
- Verifique se `HOSTED_AGENT_NAME` corresponde à sua implementação e se uma versão de lançamento está **ativa**

### Erros do arquivo vetorial
- Certifique-se de que `VECTOR_STORE_ID` está corretamente definido
- Verifique se o arquivo vetorial contém os dados dos colaboradores

### Erros de autenticação
- Execute `az login` para atualizar as credenciais
- Certifique-se de que tem acesso ao projeto do Microsoft Foundry

## Recursos

- [Agentes alojados do Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Exemplos de alojamento próprio do OpenAI ChatKit](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [Ação de teste de fumo de IA do GitHub](https://github.com/marketplace/actions/ai-smoke-test)
- [Testar agentes do Microsoft Foundry com o GitHub Actions (artigo de blogue)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Descrição geral do Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agentes de prompt no Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Utilizar o harness do Microsoft Copilot com agentes de prompt (pré-visualização)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anúncio do harness do Microsoft Copilot e resiliência dos agentes alojados](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agentes com tecnologia do harness do Microsoft Copilot no Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparar agentes declarativos e de motor personalizado para o Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integração do Microsoft Agent Framework com o Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Controlo de acesso baseado em funções no Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Passos seguintes

Para um **agente de teste dedicado**, execute `azd ai agent show --output json` na cópia inicializada
e confirme o nome antes de executar `azd ai agent delete --force`. Isto elimina **todas as versões**
e termina as sessões do agente. Remova quaisquer conversas de teste, o arquivo do diretório de colaboradores
vetorial **e o respetivo ficheiro de origem carregado separadamente** apenas se os tiver criado para este exercício.
Remova quaisquer imagens que tenha criado. Elimine um grupo de recursos dedicado ao laboratório
apenas depois de confirmar que não contém projetos, modelos ou dados partilhados. Pare os
servidores locais e elimine `chatkit-server/chatkit_onboarding.db` se já não precisar da transcrição.

O seu agente é executado numa infraestrutura gerida pela Microsoft. Para o levar à produção empresarial —
controlando a localização dos respetivos dados (soberania dos dados, rede privada, utilização da sua própria instância do Azure
Cosmos DB / Storage / AI Search) e governação das respetivas ferramentas — continue para
**[Aula 5: Agentes alojados para produção](../lesson-5-hosted-agents-production/README.md)**, que
explica a diferença crucial entre **Hosted Agents** e **Capability Hosts**.

Depois de implementar o agente, também pode [executá-lo segundo um horário com rotinas](../lesson-10-routines/README.md)
(em pré-visualização) e [monitorizá-lo em produção](../lesson-12-production-monitoring/README.md).
Para controlar as alterações com testes de fumo e avaliações e, em seguida, promover uma versão testada, consulte
[Aula 13: CI/CD para agentes](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido utilizando o serviço de tradução automática [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, esteja ciente de que traduções automáticas podem conter erros ou imprecisões. O documento original na sua língua nativa deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas resultantes da utilização desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
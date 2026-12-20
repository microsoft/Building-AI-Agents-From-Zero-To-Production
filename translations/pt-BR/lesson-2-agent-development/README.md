# Aula 2: Desenvolvimento de agentes

Na Aula 1, você mapeou perguntas de integração a ferramentas. Aqui, você vai configurar seu primeiro agente local, verificar uma resposta no diretório de funcionários e ver como um coordenador encaminha uma solicitação a um especialista.

## Ferramentas e instruções de configuração

### Microsoft Foundry

Os exemplos são executados no seu processo Python e usam [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) para inferência de modelos e ferramentas hospedadas. Abrir a DevUI deles não implanta um agente. O envio de mensagens e o armazenamento de arquivos podem gerar cobranças.

### Modelos OpenAI

Os exemplos de código de agentes deste curso estão configurados para usar modelos OpenAI por meio do [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Siga [Configurar recursos do Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) para implantar `gpt-5.1` para chat. Para solicitações de programação, implante também `gpt-5-codex` no mesmo projeto. Anote os **nomes das implantações**, que não precisam ser os nomes dos modelos.

### Microsoft Agent Framework

Como mencionado anteriormente, usaremos o [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) para criar e orquestrar nossos agentes de IA.

Na raiz do repositório, crie um ambiente virtual com **Python 3.12 ou posterior** e ative-o. Em seguida, instale os pacotes fixados do curso:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Autenticar-se no Azure

Os agentes se autenticam no Microsoft Foundry usando suas credenciais da CLI do Azure
(`AzureCliCredential`), portanto, você precisa entrar antes de executar qualquer exemplo:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Verifique se sua conta tem a função **Foundry User** no projeto do Foundry para poder criar
e testar agentes. Essa função era chamada anteriormente de **Azure AI User**; ; o ID da função e as principais
permissões não mudaram. Consulte [Controle de acesso baseado em função do Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
se o portal ainda exibir o nome antigo durante a atualização da renomeação.

### Configurar variáveis do .env

Para executar os exemplos de código deste curso, você precisará criar um `.env` arquivo na pasta raiz deste projeto. 

Para facilitar, você pode copiar o arquivo `.env.example` fornecido:

```bash
cp .env.example .env
``` 

Preencha estas configurações de implantação:

| Variável | O que é | Onde encontrar |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | O endpoint do seu projeto do Foundry **projeto** , terminando em `/api/projects/<project>` | Portal do Foundry → seu projeto → **Overview** → *Endpoints* |
| `FOUNDRY_MODEL` | O nome da implantação do modelo que seus agentes usarão (por exemplo `gpt-5.1`) | Portal do Foundry → **Models + endpoints** |
| `FOUNDRY_CODING_MODEL` | Implantação usada para programação (o padrão é `gpt-5-codex`) | Mesmo projeto → **Models + endpoints** |

### Criar o armazenamento vetorial de funcionários

O agente de funcionários, o fluxo de transferência e a Aula 3 pesquisam um diretório de funcionários armazenado em um
Microsoft Foundry **armazenamento vetorial**. Crie-o uma vez e copie o ID exibido para o seu `.env`
como `VECTOR_STORE_ID` (executado na raiz do repositório para que ele carregue seu `.env`):

```bash
python setup_vector_store.py
```

Os dois pontos de entrada de configuração carregam o mesmo [`data/employees.md`](../data/employees.md) para um novo armazenamento; execute apenas um. Se você usar sua própria conta de armazenamento, verifique as [permissões de pesquisa de arquivos](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), incluindo **Storage Blob Data Contributor** para carregamentos.

### Executar um exemplo

Cada agente executa sua própria DevUI local. Por exemplo:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Abra `http://localhost:8090`. Se a DevUI solicitar um token bearer, cole o **token da DevUI local** do terminal, não suas credenciais do Azure ou do GitHub. Pergunte “Quem gerencia a equipe de Engenharia de IA?” e confira a resposta no [`data/employees.md`](../data/employees.md). Encerre o servidor com Ctrl+C. Reutilize o armazenamento vetorial na Aula 3; quando terminar o curso, remova-o e exclua o arquivo carregado do projeto.

## Os agentes desta aula

Cada exemplo é um agente independente criado com o Microsoft Agent Framework. Juntos, eles
implementam os cenários que você projetou na [Aula 1](../lesson-1-agent-design/README.md):

| Exemplo | Cenário da Aula 1 | Ferramenta usada | Porta |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Cenário 1 — Pesquisa de funcionários | Hospedado no Foundry **pesquisa de arquivos** em um armazenamento vetorial | 8090 |
| `task-recommendation-agent.py` | Cenário 2 — Recomendação de tarefas | **servidor MCP do GitHub** servidor (ferramenta MCP hospedada) | 8095 |
| `azure-learning-agent.py` | Cenário 3 — Assistente de programação (pesquisa) | **servidor MCP do Microsoft Learn** servidor (ferramenta MCP hospedada) | 8092 |
| `coding-agent.py` | Cenário 3 — Assistente de programação (programação) | Modelo de programação diretamente; sem ferramenta Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | Agente de suporte | Learn MCP + raciocínio | 8091 |
| `agent-orchestration.py` | Encaminha perguntas sobre pessoas, aprendizado e programação (não chama o GitHub) | orquestração **de transferência** multiagente | 8094 |

Para testar uma transferência, inicie `python lesson-2-agent-development/agent-orchestration.py` e abra a porta 8094. Pergunte “Mostre um exemplo em Python de uma Azure Function acionada por HTTP”. Veja se a triagem encaminha a solicitação ao agente de aprendizado para obter a documentação e, em seguida, ao agente de programação para obter um trecho de código. Revise o código gerado antes de executá-lo por conta própria.

> **Observação sobre o agente de recomendação de tarefas.** `task-recommendation-agent.py` precisa de um
> `GITHUB_PERSONAL_ACCESS_TOKEN` na sua `.env` (crie um em
> <https://github.com/settings/personal-access-tokens/new>). Ele lê os commits recentes de um desenvolvedor no
> GitHub e os problemas abertos no repositório especificado. Use um
> token de curta duração e escopo granular, com acesso somente de leitura a **Contents** e **Issues** apenas nos repositórios desejados.
> O agente encaminha o token pelo Foundry para o GitHub. Não o cole na DevUI.

Para comparar esses agentes executados no processo com um recurso versionado no Foundry, continue para os exemplos de [agente de prompt salvo e harness do Microsoft Copilot](./saved-agents/README.md). Para permitir que um usuário converse com um agente em vez de digitar, consulte [Aula 11: agentes de voz](../lesson-11-voice-agents/README.md).

## Recursos

- [Visão geral do Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agentes de prompt no Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Usar o harness do Microsoft Copilot com agentes de prompt (versão prévia)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anúncio do harness do Microsoft Copilot e resiliência de agentes hospedados](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agentes com tecnologia do harness do Microsoft Copilot no Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparar agentes declarativos e de mecanismo personalizado para o Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integração do Microsoft Agent Framework com o Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Controle de acesso baseado em função no Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido usando o serviço de tradução por IA [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, por favor, esteja ciente de que traduções automatizadas podem conter erros ou imprecisões. O documento original em seu idioma nativo deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas decorrentes do uso desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
# Lição 2 Desenvolvimento de Agentes

Na Lição 1, associou perguntas de integração às ferramentas adequadas. Aqui, vai configurar o seu primeiro agente local, verificar uma resposta no diretório de colaboradores e ver como um coordenador encaminha um pedido para um especialista.

## Ferramentas e Instruções de Configuração

### Microsoft Foundry

Os exemplos são executados no seu processo Python e utilizam [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) para inferência de modelos e ferramentas alojadas. Abrir a respetiva DevUI não implementa um agente. O envio de mensagens e o armazenamento de ficheiros podem implicar custos.

### Modelos OpenAI

Os exemplos de código de agentes neste curso estão configurados para utilizar modelos da OpenAI através do [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Siga [Configure os recursos do Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) para implementar `gpt-5.1` para chat. Para pedidos de programação, implemente também `gpt-5-codex` no mesmo projeto. Registe os **nomes das implementações**, que não têm de ser os nomes dos modelos.

### Microsoft Agent Framework

Como mencionado anteriormente, iremos usar o [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) para criar e orquestrar os nossos Agentes de IA.

Na raiz do repositório, crie um ambiente virtual com **Python 3.12 ou posterior** e ative-o. Em seguida, instale os pacotes do curso com versões fixadas:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Autenticar com o Azure

Os agentes autenticam-se no Microsoft Foundry usando as suas credenciais do Azure CLI
(`AzureCliCredential`), portanto deve iniciar sessão antes de executar qualquer exemplo:

```bash
az login
# Se tiver mais do que uma subscrição, selecione aquela que contém o seu projeto Foundry:
az account set --subscription "<your-subscription-id>"
```

Certifique-se de que a sua conta tem a função de **Utilizador do Foundry** no projeto Foundry para poder criar
e testar agentes. Esta função era anteriormente denominada **Utilizador do Azure AI**; o respetivo ID de função e as permissões principais
não foram alterados. Consulte [controlo de acesso baseado em funções do Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
se o portal ainda apresentar o nome antigo durante a implementação gradual da alteração do nome.

### Setup .env Variables

Para executar os exemplos de código deste curso, será necessário criar um ficheiro `.env` no diretório raiz deste projeto. 

Para facilitar, pode copiar o ficheiro `.env.example` fornecido:

```bash
cp .env.example .env
``` 

Preencha estas definições de implementação:

| Variável | O que é | Onde encontrar |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Endpoint do seu **projeto** Foundry, que termina em `/api/projects/<project>` | Portal do Foundry → o seu projeto → **Descrição geral** → *Endpoints* |
| `FOUNDRY_MODEL` | O nome da implementação do modelo que os seus agentes utilizam (por exemplo `gpt-5.1`) | Portal do Foundry → **Modelos + endpoints** |
| `FOUNDRY_CODING_MODEL` | Implementação utilizada para programação (predefinida como `gpt-5-codex`) | Mesmo projeto → **Modelos + endpoints** |

### Create the employee vector store

O agente de funcionários, o fluxo de transferência e a pesquisa da Lição 3 procuram um diretório de funcionários mantido num
Microsoft Foundry **armazenamento vetorial**. Crie-o uma vez e copie o ID apresentado para o seu `.env`
como `VECTOR_STORE_ID` (execute a partir da raiz do repositório para que detete o seu `.env`):

```bash
python setup_vector_store.py
```

Ambos os pontos de entrada da configuração carregam o mesmo [`data/employees.md`](../data/employees.md) para um novo armazenamento; execute apenas um. Se utilizar a sua própria conta de armazenamento, verifique as [permissões de pesquisa de ficheiros](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), incluindo **Storage Blob Data Contributor** para carregamentos.

### Run a sample

Each agent runs its own local DevUI. For example:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Abra `http://localhost:8090`. Se a DevUI pedir um token bearer, cole o **token local da DevUI** do terminal, não as suas credenciais do Azure ou do GitHub. Experimente «Quem gere a Equipa de Engenharia de IA?» e verifique a resposta em relação a [`data/employees.md`](../data/employees.md). Pare o servidor com Ctrl+C. Reutilize o armazenamento vetorial para a Lição 3; remova-o e remova o ficheiro carregado do projeto quando terminar o curso.

## The agents in this lesson

Each sample is a standalone agent built with the Microsoft Agent Framework. Together they
implement the scenarios you designed in [Lição 1](../lesson-1-agent-design/README.md):

| Exemplo | Cenário da lição 1 | Ferramenta utilizada | Porta |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Cenário 1 — Pesquisa de funcionários | Alojado no Foundry **pesquisa de ficheiros** num armazenamento vetorial | 8090 |
| `task-recommendation-agent.py` | Cenário 2 — Recomendação de tarefas | **GitHub MCP** servidor (ferramenta MCP alojada) | 8095 |
| `azure-learning-agent.py` | Cenário 3 — Assistente de programação (investigação) | **Microsoft Learn MCP** servidor (ferramenta MCP alojada) | 8092 |
| `coding-agent.py` | Cenário 3 — Assistente de programação (programação) | Modelo de programação diretamente; sem ferramenta Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | Agente de apoio | Learn MCP + raciocínio | 8091 |
| `agent-orchestration.py` | Encaminha questões sobre pessoas, aprendizagem e programação (não invoca o GitHub) | Multiagente **transferência** orquestração | 8094 |

Para experimentar um encaminhamento, comece `python lesson-2-agent-development/agent-orchestration.py` e abra a porta 8094. Peça: «Mostra-me um exemplo em Python de uma Azure Function acionada por HTTP.» Veja se a triagem encaminha para o agente de aprendizagem para obter documentação e, em seguida, para o agente de programação para obter um excerto de código. Reveja o código gerado antes de o executar.

> **Nota sobre o Agente de Recomendação de Tarefas.** `task-recommendation-agent.py` precisa de um
> `GITHUB_PERSONAL_ACCESS_TOKEN` na sua `.env` (crie um em
> <https://github.com/settings/personal-access-tokens/new>). Lê os commits recentes de um programador
> do GitHub e as issues abertas no repositório que especificar. Utilize um token de âmbito granular e de curta duração
> com acesso, em modo só de leitura, a **Contents** e **Issues** apenas nos repositórios pretendidos.
> O agente encaminha o token através do Foundry para o GitHub. Não o cole no DevUI.

Para comparar estes agentes no mesmo processo com um recurso versionado no Foundry, continue para os [exemplos de agentes de prompt guardados e de harness do Microsoft Copilot](./saved-agents/README.md). Para permitir que um utilizador fale com um agente em vez de escrever, consulte [Lição 11: agentes de voz](../lesson-11-voice-agents/README.md).

## Recursos

- [Descrição geral do Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agentes de prompt no Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Utilizar o harness do Microsoft Copilot com agentes de prompt (versão prévia)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anúncio do harness do Microsoft Copilot e resiliência de agentes alojados](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agentes com tecnologia do harness do Microsoft Copilot no Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparar agentes declarativos e agentes de motor personalizado para o Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integração do Microsoft Agent Framework com o Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Controlo de acesso baseado em funções no Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido utilizando o serviço de tradução automática [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, esteja ciente de que traduções automáticas podem conter erros ou imprecisões. O documento original na sua língua nativa deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas resultantes da utilização desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
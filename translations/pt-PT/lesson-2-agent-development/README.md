# Desenvolvimento de agentes — Lição 2

Na Lição 1, associou perguntas de integração a ferramentas. Aqui, vai configurar o seu primeiro agente local, verificar uma resposta através do diretório de colaboradores e ver como um coordenador encaminha um pedido para um especialista.

## Ferramentas e instruções de configuração

### Microsoft Foundry

Os exemplos são executados no seu processo Python e utilizam [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) para a inferência do modelo e ferramentas alojadas. Abrir a respetiva DevUI não implementa um agente. O envio de mensagens e o armazenamento de ficheiros podem implicar custos.

### Modelos OpenAI

Os exemplos de código dos agentes neste curso estão configurados para utilizar modelos OpenAI através do [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Siga as instruções de [Configurar recursos do Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) para implementar `gpt-5.1` para chat. Para pedidos de programação, implemente também `gpt-5-codex` no mesmo projeto. Registe os **nomes das implementações**, que não têm de corresponder aos nomes dos modelos.

### Microsoft Agent Framework

Conforme referido anteriormente, vamos utilizar o [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) para criar e orquestrar os nossos agentes de IA.

Na raiz do repositório, crie um ambiente virtual com **Python 3.12 ou posterior** e ative-o. Em seguida, instale os pacotes do curso com versões fixas:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Autenticar-se no Azure

Os agentes autenticam-se no Microsoft Foundry com as suas credenciais da CLI do Azure
(`AzureCliCredential`), por isso, tem de iniciar sessão antes de executar qualquer exemplo:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Certifique-se de que a sua conta tem a função **Foundry User** no projeto do Foundry para poder criar
e testar agentes. Anteriormente, esta função chamava-se **Azure AI User**; ; o respetivo ID e as
permissões principais não foram alterados. Consulte [Controlo de acesso baseado em funções do Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
se o portal ainda apresentar o nome antigo durante a implementação da alteração.

### Configurar as variáveis .env

Para executar os exemplos de código deste curso, terá de criar um `.env` ficheiro na pasta raiz deste projeto. 

Para facilitar, pode copiar o ficheiro `.env.example` fornecido:

```bash
cp .env.example .env
``` 

Preencha estas definições de implementação:

| Variável | O que é | Onde encontrar |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | O ponto final do seu projeto do Foundry **do seu projeto** , com terminação em `/api/projects/<project>` | Portal do Foundry → o seu projeto → **Descrição geral** → *Pontos finais* |
| `FOUNDRY_MODEL` | O nome da implementação do modelo em que os seus agentes são executados (por exemplo `gpt-5.1`) | Portal do Foundry → **Modelos + pontos finais** |
| `FOUNDRY_CODING_MODEL` | Implementação utilizada para programação (por predefinição `gpt-5-codex`) | Mesmo projeto → **Modelos + pontos finais** |

### Criar o arquivo vetorial dos colaboradores

O agente de colaboradores, o fluxo de trabalho de transferência e a Lição 3 pesquisam um diretório de colaboradores guardado num
Microsoft Foundry **arquivo vetorial**. Crie-o uma vez e copie o ID apresentado para o seu `.env`
como `VECTOR_STORE_ID` (executar a partir da raiz do repositório para que detete o seu `.env`):

```bash
python setup_vector_store.py
```

Ambos os pontos de entrada da configuração carregam o mesmo [`data/employees.md`](../data/employees.md) para um novo arquivo; execute apenas um. Se utilizar a sua própria conta de armazenamento, verifique as [permissões de pesquisa de ficheiros](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), incluindo **Storage Blob Data Contributor** para carregamentos.

### Executar um exemplo

Cada agente executa a sua própria DevUI local. Por exemplo:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Abra `http://localhost:8090`. Se a DevUI pedir um token bearer, cole o **token da DevUI local** apresentado no terminal, e não as suas credenciais do Azure ou do GitHub. Experimente «Quem gere a equipa de engenharia de IA?» e verifique a resposta no [`data/employees.md`](../data/employees.md). Pare o servidor com Ctrl+C. Volte a utilizar o arquivo vetorial na Lição 3; quando terminar o curso, remova-o e elimine o ficheiro carregado do projeto.

## Os agentes desta lição

Cada exemplo é um agente autónomo criado com o Microsoft Agent Framework. Em conjunto,
implementam os cenários que concebeu na [Lição 1](../lesson-1-agent-design/README.md):

| Exemplo | Cenário da Lição 1 | Ferramenta utilizada | Porta |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Cenário 1 — Pesquisa de colaboradores | Alojado no Foundry **pesquisa de ficheiros** num arquivo vetorial | 8090 |
| `task-recommendation-agent.py` | Cenário 2 — Recomendação de tarefas | **servidor GitHub MCP** servidor (ferramenta MCP alojada) | 8095 |
| `azure-learning-agent.py` | Cenário 3 — Assistente de programação (investigação) | **servidor Microsoft Learn MCP** servidor (ferramenta MCP alojada) | 8092 |
| `coding-agent.py` | Cenário 3 — Assistente de programação (programação) | Modelo de programação diretamente; sem ferramenta Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | Agente de apoio | Learn MCP + raciocínio | 8091 |
| `agent-orchestration.py` | Encaminha perguntas sobre pessoas, aprendizagem e programação (não contacta o GitHub) | Transferência **entre agentes** orquestração | 8094 |

Para experimentar uma transferência, inicie `python lesson-2-agent-development/agent-orchestration.py` e abra a porta 8094. Pergunte «Mostre-me um exemplo em Python de uma função do Azure acionada por HTTP». Procure a transferência da triagem para o agente de aprendizagem, para consultar a documentação, e depois para o agente de programação, para obter um excerto de código. Reveja o código gerado antes de o executar.

> **Nota sobre o agente de recomendação de tarefas.** `task-recommendation-agent.py` necessita de um
> `GITHUB_PERSONAL_ACCESS_TOKEN` no seu `.env` (crie um em
> <https://github.com/settings/personal-access-tokens/new>). Este lê os
> commits recentes do GitHub e os problemas em aberto no repositório que especificar. Utilize um
> token de curta duração, só de leitura, com acesso a **Contents** e **Issues** apenas nos repositórios pretendidos.
> O agente encaminha o token através do Foundry para o GitHub. Não o cole na DevUI.

Para comparar estes agentes executados no processo com um recurso com controlo de versões no Foundry, avance para os exemplos de [agente de prompt guardado e harness do Microsoft Copilot](./saved-agents/README.md). Para permitir que um utilizador fale com um agente em vez de escrever, consulte [Lição 11: agentes de voz](../lesson-11-voice-agents/README.md).

## Recursos

- [Descrição geral do Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agentes de prompt no Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Utilizar o harness do Microsoft Copilot com agentes de prompt (pré-visualização)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anúncio do harness do Microsoft Copilot e resiliência de agentes alojados](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agentes com tecnologia do harness do Microsoft Copilot no Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparar agentes declarativos e de motor personalizado para o Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integração do Microsoft Agent Framework com o Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Controlo de acesso baseado em funções no Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido utilizando o serviço de tradução automática [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, esteja ciente de que traduções automáticas podem conter erros ou imprecisões. O documento original na sua língua nativa deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas resultantes da utilização desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
# Lição 2 Desenvolvimento de Agentes

Na Lição 1, você associou perguntas de integração a ferramentas. Aqui, você vai configurar seu primeiro agente local, verificar uma resposta no diretório de funcionários e ver como um coordenador encaminha uma solicitação a um especialista.

## Ferramentas e Instruções de Configuração

### Microsoft Foundry

As amostras são executadas no seu processo Python e usam [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) para inferência de modelos e ferramentas hospedadas. Abrir a DevUI não implanta um agente. O envio de mensagens e o armazenamento de arquivos podem gerar cobranças.

### OpenAI Models

Os exemplos de código do agente neste curso estão configurados para usar modelos da OpenAI por meio do [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Siga [Configurar recursos do Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) para implantar `gpt-5.1` para chat. Para solicitações de programação, implante também `gpt-5-codex` no mesmo projeto. Anote os **nomes das implantações**, que não precisam ser os nomes dos modelos.

### Microsoft Agent Framework

Como mencionado anteriormente, usaremos o [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) tanto para criar quanto para orquestrar nossos Agentes de IA.

Na raiz do repositório, crie um ambiente virtual com **Python 3.12 ou posterior** e ative-o. Em seguida, instale os pacotes do curso com versões fixadas:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Autenticar com o Azure

Os agentes se autenticam no Microsoft Foundry usando suas credenciais do Azure CLI
(`AzureCliCredential`), portanto você deve fazer login antes de executar qualquer exemplo:

```bash
az login
# Se você tiver mais de uma assinatura, selecione a que contém seu projeto Foundry:
az account set --subscription "<your-subscription-id>"
```

Certifique-se de que sua conta tenha a **Foundry User** função no projeto Foundry para que possa criar
e testar agentes. Essa função era chamada anteriormente de **Azure AI User**; ; seu ID de função e as permissões principais
permanecem inalterados. Consulte [controle de acesso baseado em função do Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
se o portal ainda exibir o nome antigo durante a implementação gradual da renomeação.

### Setup .env Variables

Para executar os exemplos de código deste curso, você precisará criar um arquivo `.env` no diretório raiz deste projeto. 

Para facilitar, você pode copiar o arquivo `.env.example` fornecido:

```bash
cp .env.example .env
``` 

Preencha estas configurações de implantação:

| Variável | O que é | Onde encontrar |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Seu **projeto** endpoint, terminando em `/api/projects/<project>` | Portal do Foundry → seu projeto → **Visão geral** → *Endpoints* |
| `FOUNDRY_MODEL` | O nome da implantação do modelo que seus agentes usam (por exemplo `gpt-5.1`) | Portal do Foundry → **Modelos + endpoints** |
| `FOUNDRY_CODING_MODEL` | Implantação usada para programação (o padrão é `gpt-5-codex`) | Mesmo projeto → **Modelos + endpoints** |

### Create the employee vector store

O agente de funcionários, o fluxo de transferência e a pesquisa da Lição 3 consultam um diretório de funcionários armazenado em um
Microsoft Foundry **armazenamento vetorial**. Crie-o uma vez e copie o ID exibido para o seu `.env`
como `VECTOR_STORE_ID` (execute na raiz do repositório para que ele reconheça seu `.env`):

```bash
python setup_vector_store.py
```

Ambos os pontos de entrada de configuração carregam o mesmo [`data/employees.md`](../data/employees.md) para um novo armazenamento; execute apenas um. Se você usar sua própria conta de armazenamento, verifique as [permissões de pesquisa de arquivos](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), incluindo **Storage Blob Data Contributor** para uploads.

### Run a sample

Cada agente executa sua própria DevUI local. Por exemplo:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Abra `http://localhost:8090`. Se o DevUI solicitar um token bearer, cole o **token local do DevUI** do terminal, não suas credenciais do Azure ou do GitHub. Experimente “Quem gerencia a equipe de Engenharia de IA?” e confira a resposta com [`data/employees.md`](../data/employees.md). Pare o servidor com Ctrl+C. Reutilize o armazenamento vetorial para a Lição 3; remova-o e o arquivo enviado do projeto ao terminar o curso.

## Os agentes nesta lição

Cada exemplo é um agente independente construído com o Microsoft Agent Framework. Juntos, eles
implementam os cenários que você projetou na [Lição 1](../lesson-1-agent-design/README.md):

| Exemplo | Cenário da lição 1 | Ferramenta usada | Porta |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Cenário 1 — Pesquisa de funcionários | Hospedado no Foundry **pesquisa de arquivos** em um armazenamento vetorial | 8090 |
| `task-recommendation-agent.py` | Cenário 2 — Recomendação de tarefas | **GitHub MCP** servidor (ferramenta MCP hospedada) | 8095 |
| `azure-learning-agent.py` | Cenário 3 — Assistente de código (pesquisa) | **Microsoft Learn MCP** servidor (ferramenta MCP hospedada) | 8092 |
| `coding-agent.py` | Cenário 3 — Assistente de código (código) | Modelo de codificação diretamente; sem ferramenta Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | Agente de apoio | Learn MCP + raciocínio | 8091 |
| `agent-orchestration.py` | Encaminha perguntas sobre pessoas, aprendizado e programação (não chama o GitHub) | Multiagente **encaminhamento** orquestração | 8094 |

Para testar um encaminhamento, inicie `python lesson-2-agent-development/agent-orchestration.py` e abra a porta 8094. Peça: “Mostre-me um exemplo em Python de uma Azure Function acionada por HTTP.” Veja se a triagem encaminha a solicitação ao agente de aprendizado para consultar a documentação e, em seguida, ao agente de programação para gerar um trecho de código. Revise o código gerado antes de executá-lo.

> **Observação sobre o Agente de Recomendação de Tarefas.** `task-recommendation-agent.py` precisa de um
> `GITHUB_PERSONAL_ACCESS_TOKEN` na sua `.env` (crie um em
> <https://github.com/settings/personal-access-tokens/new>). Ele lê os commits recentes de um desenvolvedor no
> GitHub e as issues abertas no repositório que você especificar. Use um token granular de curta duração
> token com acesso somente leitura a **Contents** e **Issues** somente nos repositórios desejados.
> O agente encaminha o token pelo Foundry para o GitHub. Não o cole no DevUI.

Para comparar esses agentes em processo com um recurso versionado no Foundry, continue para o [exemplos de agentes de prompt salvos e de harness do Microsoft Copilot](./saved-agents/README.md). Para permitir que um usuário converse com um agente em vez de digitar, veja [Lição 11: agentes de voz](../lesson-11-voice-agents/README.md).

## Recursos

- [Visão geral do Serviço de Agentes do Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agentes de prompt no Serviço de Agentes do Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Use o harness do Microsoft Copilot com agentes de prompt (versão prévia)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anúncio do harness do Microsoft Copilot e resiliência de agentes hospedados](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agentes baseados no harness do Microsoft Copilot no Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Compare agentes declarativos e de mecanismo personalizado para o Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integração do Microsoft Agent Framework com o Serviço de Agentes do Foundry](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Controle de acesso baseado em função no Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido usando o serviço de tradução por IA [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, por favor, esteja ciente de que traduções automatizadas podem conter erros ou imprecisões. O documento original em seu idioma nativo deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas decorrentes do uso desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
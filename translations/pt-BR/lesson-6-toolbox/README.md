# Lição 6: Microsoft Toolbox — ferramentas governadas para agentes

Da [Lição 5](../lesson-5-hosted-agents-production/README.md) seu agente hospedado é executado em
produção com o armazenamento e o nível de governança de que sua organização precisa. Mas relembre o
agente da Lição 4: todas as ferramentas eram **codificadas diretamente** no `main.py` — a URL do MCP do Microsoft Learn, o
armazenamento vetorial de pesquisa de arquivos e assim por diante. Isso funciona para um agente. Mas não **é** escalável para uma
organização com dezenas de agentes e equipes.

Esta lição apresenta o **Microsoft Toolbox**: modo como o Foundry permite definir um conjunto selecionado de
ferramentas **uma vez,**, gerenciá-las **centralmente**, e disponibilizá-las para qualquer agente por meio de um endpoint **único
e governado**. O [serviço Toolbox está disponível para o público em geral](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
ferramentas individuais e integrações de cliente podem ter um status de lançamento diferente.

## Objetivos de aprendizagem

Ao final desta lição, você poderá:

- Explicar o problema da proliferação de ferramentas que o Toolbox resolve.
- Descrever como criar, descobrir, consumir e governar ferramentas do Toolbox.
- **Criar** uma versão do Toolbox com o SDK do Foundry.
- **Consumir** um Toolbox a partir de um agente local do Microsoft Agent Framework por meio de um único endpoint MCP.
- Usar **o versionamento** para lançar alterações nas ferramentas sem alterar o código do agente nem reimplantá-lo.
- Aplicar **a governança**: RBAC, injeção de credenciais e políticas de proteção (de IA responsável) .

---

## Pré-requisitos

1. Ter concluído a [Lição 4](../lesson-4-agentdeployment/README.md) e, de preferência, a
   [Lição 5](../lesson-5-hosted-agents-production/README.md).
2. Um **projeto do Microsoft Foundry** com permissão para criar e gerenciar recursos do Toolbox.
3. **CLI do Azure** autenticada: `az login`. O exemplo solicita tokens para
   `https://ai.azure.com/.default` usando sua identidade de desenvolvedor.
4. **Python 3.12+** com as dependências do curso instaladas (`python -m pip install -r requirements.txt`
   na raiz do repositório).
5. Uma implantação de modelo (por exemplo `gpt-5.1`). Na raiz, `.env`defina `FOUNDRY_PROJECT_ENDPOINT`
   como o endpoint do seu projeto e `FOUNDRY_MODEL` como o **nome da implantação**.

---

## 1. O problema: proliferação de ferramentas

Um único agente pode depender de muitas ferramentas — APIs REST, servidores MCP, conectores e fluxos — cada um
com seu próprio modelo de autenticação e equipe responsável. À medida que você expande para toda a organização:

- As equipes **reimplementam as mesmas ferramentas** de forma independente.
- **As credenciais são duplicadas** entre agentes e repositórios.
- **A governança se torna inconsistente** — cada agente aplica (ou ignora) as políticas por conta própria.
- Há **pouca visibilidade** sobre quais ferramentas existem ou quem as está usando.

O desenvolvimento fica parado — não porque os modelos não sejam capazes, mas porque **a integração de ferramentas se torna
o gargalo**.

```mermaid
flowchart LR
    subgraph BEFORE["❌ Without Toolbox"]
        A1[Agent A] --> W1[Web API + creds]
        A1 --> M1[MCP server + creds]
        A2[Agent B] --> W2[Web API + creds again]
        A2 --> S1[AI Search + creds]
        A3[Agent C] --> M2[MCP server + creds again]
    end

    subgraph AFTER["✅ With Toolbox"]
        B1[Agent A] --> TB
        B2[Agent B] --> TB
        B3[Agent C] --> TB
        TB["Toolbox<br/>(single MCP endpoint)"] --> T1[Web Search]
        TB --> T2[MCP server]
        TB --> T3[Azure AI Search]
        TB -.governed by default.-> G[(Credentials · Policy · Observability)]
    end
```

As empresas já têm a infraestrutura — gateways, cofres de credenciais, políticas e observabilidade.
O que faltava era uma experiência de desenvolvimento que empacotasse tudo isso em algo **reutilizável,
fácil de descobrir e governado por padrão**. Isso é o Toolbox.

---

## 2. O que é um Toolbox

Um **Toolbox** é um **recurso gerenciado do Foundry**. Você define um conjunto selecionado de ferramentas uma vez, gerencia-as
centralmente no Foundry e as disponibiliza por meio de **um único endpoint compatível com MCP** que qualquer
agente pode consumir. Em tempo de execução, a plataforma cuida da **injeção de credenciais, da atualização de tokens e da
aplicação das políticas empresariais**.

Como um Toolbox é um recurso gerenciado, você pode adicionar, remover ou reconfigurar ferramentas **sem
alterar o código do agente** — o agente sempre se conecta ao mesmo endpoint.

A [visão geral do Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
descreve quatro maneiras de trabalhar com ferramentas:

| Pilar | O que permite fazer |
|--------|-----------------|
| **Criar** | Selecionar ferramentas, configurar suas conexões e publicar uma versão. |
| **Descobrir** | Usar a pesquisa de ferramentas para encontrar ferramentas relevantes sem listar todas as definições em cada solicitação ao modelo. |
| **Consumir** | Conectar um agente a um único endpoint compatível com MCP para descobrir e chamar ferramentas. |
| **Governar** | Gerenciar acesso, políticas e promoção de versões centralmente. |

A interface de consumo é **aberta**: qualquer cliente ou ambiente de execução compatível com MCP pode usar um Toolbox —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio ou
código personalizado.

Os Toolboxes são compartilhados entre tipos de agente, não são reservados para agentes hospedados.
Um agente de prompt que usa o harness do Microsoft Copilot **(em versão prévia)** pode chamar um Toolbox, mas a identidade da própria
instância precisa da função **Usuário do Foundry** no projeto, separadamente da função atribuída ao seu usuário.
Atribua essa função somente depois que o agente existir; consulte os
[pré-requisitos de identidade do harness](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Tipos de ferramenta que um Toolbox pode conter

Pesquisa na Web · MCP · Azure AI Search · Interpretador de Código · Pesquisa de Arquivos · OpenAPI · **Agente a Agente
(A2A)** · Fabric IQ · Pesquisa de Ferramentas · Work IQ · Automação do Navegador · Referências a habilidades (em versão prévia), além de uma política de
**proteção (de IA responsável) aplicada** na camada do Toolbox.

> **Dica:** Use nomes distintos e descrições claras para que o modelo consiga diferenciar ferramentas semelhantes.
> Consulte o [guia do Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> para verificar o suporte por ferramenta, região, modelo e cliente.

---

## 3. Criar um Toolbox

Com o `azure-ai-projects` pacote `project.toolboxes.create_version` do curso, use
e uma classe de ferramenta específica para Toolbox. O exemplo a seguir publica uma versão que contém a pesquisa somente leitura na documentação do
Microsoft Learn. **A execução grava no seu projeto do Foundry**. Se você já
tem um Toolbox, pule esta etapa e use o endpoint de consumo dele.

```python
import os

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPToolboxTool
from azure.identity import AzureCliCredential
from dotenv import load_dotenv

load_dotenv()
with AzureCliCredential() as credential, AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential
) as project:
    version = project.toolboxes.create_version(
        name="agent-tools",
        tools=[
            MCPToolboxTool(
                server_label="learn",
                server_url="https://learn.microsoft.com/api/mcp",
                allowed_tools=["microsoft_docs_search"],
                require_approval="always",
            )
        ],
    )
    print(version.name, version.version)
```

O servidor MCP público do Learn não precisa de credenciais para o serviço de destino. Para um servidor protegido,
configure uma **conexão** do Foundry e faça referência a ela em `project_connection_id`; não coloque uma chave de API
no agente. Você também pode gerenciar Toolboxes com a API REST, `azd`ou com o Foundry Toolkit.

---

## 4. Consumir um Toolbox no seu agente

Um Toolbox expõe um **endpoint MCP**. Há dois padrões:

| Função | Endpoint | Quando usar |
|------|----------|-------------|
| **Consumidor do Toolbox** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Conectar agentes. Sempre fornece a **versão padrão**. |
| **Desenvolvedor do Toolbox** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Testar uma versão específica antes de promovê-la. |

> **Conecte agentes ao endpoint de *consumo* do Toolbox.** Como ele sempre fornece a versão padrão, você
> pode promover novas versões **sem alterar o código do agente nem reimplantá-lo**.

### Conectar o agente local

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) usa `FoundryToolbox`, fornecido pelo pacote
pré-lançamento `agent-framework-foundry-hosting` . Diferentemente de uma ferramenta MCP hospedada e invocada pelo serviço de modelo,
este adaptador é executado no processo do agente. Ele autentica **tanto** a descoberta de ferramentas quanto as chamadas de ferramentas
e mapeia as configurações de aprovação por ferramenta do Toolbox para solicitações de aprovação do Agent Framework.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Defina estas variáveis na raiz do seu `.env`. Use o endpoint HTTPS confiável do seu próprio Toolbox:
o adaptador envia um token bearer do Foundry para essa URL.

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Verifique primeiro.** Use um cliente MCP autenticado com o endpoint específico da **versão** e
> `tools/list` para inspecionar os nomes das ferramentas. A listagem comprova a descoberta, não o acesso ao serviço de destino: teste uma
> chamada de ferramenta somente leitura antes de promover a versão.

### Executar o exemplo de consumo

Na raiz do repositório:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Abra a URL do DevUI local exibida para a porta **8096**. Se solicitado, use o token do DevUI exibido no
terminal; ele serve apenas para esta sessão local. No exemplo acima, peça: “Pesquise no Microsoft
Learn os pré-requisitos para um Toolbox do Foundry.” Confira o nome e os argumentos da ferramenta antes de
aprovar a pesquisa. Se a descoberta ou a chamada retornar `401` ou `403`, verifique qual identidade
acessa o Toolbox e, separadamente, qual conexão acessa o serviço de destino.

Para verificar a configuração do exemplo **sem o Azure,**, execute `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Ele usa um servidor MCP de loopback e um token sintético, não um projeto do Foundry.

---

## 5. Versionamento: lançar alterações nas ferramentas com segurança

O versionamento do Toolbox dá a você controle explícito sobre quando as alterações entram em vigor:

1. **Crie** uma nova versão do Toolbox com o conjunto de ferramentas atualizado.
2. **Teste** a versão no endpoint específico da (versão de desenvolvimento) .
3. **Promova** a versão para `default_version` quando estiver tudo pronto.

Todos os agentes conectados ao endpoint de **consumo** adotam automaticamente a versão promovida — **sem
alterações no código e sem reimplantação**. (A primeira versão criada é promovida automaticamente para ser a padrão.)

Isso equivale, na governança de ferramentas, a uma implantação blue/green: você valida uma alteração isoladamente,
e depois define a versão padrão para todos os consumidores de uma só vez.

---

## 6. Governança: como o Toolbox melhora o controle

O Toolbox é **governado por padrão**. Estas são as alavancas de governança que você deve conhecer:

- **RBAC.** Conceda a função **Usuário do Foundry** no projeto do Toolbox ao **desenvolvedor** que
  gerencia versões e, nos fluxos OAuth, a cada **usuário final** cuja identidade é intermediada.
  Agentes de prompt também precisam dessa atribuição à própria identidade da instância. Para agentes hospedados,
  verifique os requisitos de autenticação da identidade que faz a chamada e da conexão, em vez de presumir que
  suas permissões de desenvolvedor se aplicam ao ambiente de execução.
- **Credenciais centralizadas.** As credenciais das ferramentas ficam nas **conexões**, do Foundry, não no código do agente
  nem em `.env` arquivos. A plataforma as injeta e atualiza os tokens em tempo de execução.
- **Proteções (Política de IA responsável).** Anexe uma política de IA responsável identificada por nome a uma versão do Toolbox por meio de
  `policies.rai_config.rai_policy_name`. Ela é executada na **camada do Toolbox**, independentemente de qualquer
  filtro de conteúdo no nível do modelo, analisando entradas e saídas das ferramentas.
- **Aprovação MCP.** `tools/list` relata a política por ferramenta. O endpoint do Toolbox **não**
  bloqueia chamadas `tools/call` em nome do agente `require_approval="always"`: o **ambiente de execução do agente** precisa pausar e aguardar
  a decisão do usuário antes de cada chamada. Não substitua a política de metadados do adaptador por uma opção genérica de “nunca exigir”. Consulte
  a seção [Aplicar aprovação de ferramentas](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Rede privada.** O Toolbox oferece suporte a configurações de rede virtual para empresas que
  mantêm o tráfego dentro da própria rede.
- **Visibilidade.** Como as ferramentas são catalogadas centralmente, você finalmente tem um inventário do que
  existe e de quem consome cada ferramenta.

---

## Exercícios práticos

1. **Refatore a Lição 4.** O agente da Lição 4 codifica diretamente a ferramenta MCP do Microsoft Learn. Esboce como você
   moveria essa ferramenta para um `agent-tools` Toolbox e redirecionaria `main.py` para o endpoint de consumo do Toolbox. O que mudaria em
   ? O que deixaria de ficar lá? `main.py`?
2. **Planeje uma atualização de versão.** Você precisa adicionar uma ferramenta de Pesquisa na Web a um Toolbox ativo usado por cinco
   agentes. Descreva a sequência de criação → teste → promoção e explique por que nenhum dos cinco agentes
   precisaria ser reimplantado.
3. **Escolha as identidades de autenticação.** Para um agente hospedado que chama uma ferramenta MCP baseada em OAuth por meio de um
   Toolbox, indique quais identidades precisam da função **Usuário do Foundry** e por quê.
4. **Posicionamento das proteções.** Explique a diferença entre um filtro de conteúdo no nível do modelo e uma
   proteção do Toolbox e dê um exemplo de situação em que você precisa especificamente da proteção do Toolbox.

---

## Relacionado: habilidades

Um Toolbox compartilha **ferramentas** (— coisas que um agente pode chamar). Uma **habilidade** compartilha **instruções** (— um pacote versionado de conhecimento que o agente segue). [Lição 14](../lesson-14-memory-and-skills/README.md) (em versão prévia) compara os dois e mostra como criar e versionar uma habilidade.

---

## Recursos

- [Criar, testar e implantar um Toolbox no Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Catálogo de ferramentas — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — provedor do Microsoft Foundry (ferramentas)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Visão geral das proteções](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Introdução ao Foundry no VS Code (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Visão geral do Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agentes de prompt no Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Usar o harness do Microsoft Copilot com agentes de prompt (em versão prévia)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anúncio do harness do Microsoft Copilot e resiliência de agentes hospedados](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agentes com tecnologia do harness do Microsoft Copilot no Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Compare os agentes de mecanismo declarativo e personalizado para o Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integração do Microsoft Agent Framework ao Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Anterior:** [Lição 5 — Agentes hospedados em produção](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Próximo:** [Lição 7 — Multiagente e A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido usando o serviço de tradução por IA [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, por favor, esteja ciente de que traduções automatizadas podem conter erros ou imprecisões. O documento original em seu idioma nativo deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas decorrentes do uso desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
# Lição 6: Microsoft Toolbox — ferramentas governadas para agentes

Por [Lição 5](../lesson-5-hosted-agents-production/README.md) o seu agente alojado é executado em
produção com o armazenamento e a postura de governação de que a sua organização precisa. Mas reveja o agente da
Lição 4: todas as ferramentas estavam **codificadas** em `main.py` — o URL do Microsoft Learn MCP, o
arquivo vetorial de pesquisa de ficheiros, entre outros. Isso funciona para um agente. Mas não **é** escalável para uma
organização com dezenas de agentes e equipas.

Esta lição apresenta o **Microsoft Toolbox**: modo como o Foundry lhe permite definir um conjunto selecionado de
ferramentas **uma vez**, geri-las **centralmente**, e disponibilizá-las a qualquer agente através de um ponto final **único,
governado**. O [serviço Toolbox está geralmente disponível](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
as ferramentas individuais e as integrações de cliente podem ter um estado de lançamento diferente.

## Objetivos de aprendizagem

No final desta lição, será capaz de:

- Explicar o problema da proliferação de ferramentas que o Toolbox resolve.
- Descrever como criar, descobrir, consumir e governar ferramentas do Toolbox.
- **Criar** uma versão do Toolbox com o SDK do Foundry.
- **Consumir** um Toolbox a partir de um agente local do Microsoft Agent Framework através de um único ponto final MCP.
- Utilizar **o controlo de versões** para lançar alterações às ferramentas sem alterações ao código do agente nem novas implementações.
- Aplicar **a governação**: RBAC, injeção de credenciais e políticas de proteção (RAI) .

---

## Pré-requisitos

1. Ter concluído a [Lição 4](../lesson-4-agentdeployment/README.md) e, idealmente, a
   [Lição 5](../lesson-5-hosted-agents-production/README.md).
2. Um **projeto do Microsoft Foundry** com permissão para criar e gerir recursos do Toolbox.
3. **Azure CLI** autenticado: `az login`. O exemplo pede tokens para
   `https://ai.azure.com/.default` utilização com a sua identidade de programador.
4. **Python 3.12+** com as dependências do curso instaladas (`python -m pip install -r requirements.txt`
   a partir da raiz do repositório).
5. Uma implementação de modelo (por exemplo `gpt-5.1`). Na raiz `.env`, defina `FOUNDRY_PROJECT_ENDPOINT`
   com o ponto final do seu projeto e `FOUNDRY_MODEL` com o **nome da implementação**.

---

## 1. O problema: proliferação de ferramentas

Um único agente pode depender de muitas ferramentas — APIs REST, servidores MCP, conectores e fluxos — cada uma
com o seu próprio modelo de autenticação e equipa responsável. À medida que escala numa organização:

- As equipas **reimplementam as mesmas ferramentas** de forma independente.
- **As credenciais são duplicadas** entre agentes e repositórios.
- **A governação torna-se inconsistente** — cada agente aplica (ou ignora) a política por sua conta.
- Há **pouca visibilidade** sobre as ferramentas existentes ou quem as utiliza.

Os programadores ficam bloqueados — não por os modelos serem incapazes, mas porque **a integração de ferramentas se torna
o estrangulamento**.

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
O que faltava era uma experiência de programação que a integrasse num recurso **reutilizável,
detetável e governado por predefinição**. Isso é o Toolbox.

---

## 2. O que é um Toolbox

Um **Toolbox** é um **recurso gerido do Foundry**. Define um conjunto selecionado de ferramentas uma vez, gere-as
centralmente no Foundry e disponibiliza-as através de **um único ponto final compatível com MCP** que qualquer
agente pode utilizar. Em tempo de execução, a plataforma trata da **injeção de credenciais, da renovação de tokens e da
aplicação das políticas empresariais**.

Como um Toolbox é um recurso gerido, pode adicionar, remover ou reconfigurar ferramentas **sem
alterar o código do agente** — o agente liga-se sempre ao mesmo ponto final.

A [descrição geral do Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
apresenta quatro formas de trabalhar com ferramentas:

| Pilar | O que permite |
|--------|-----------------|
| **Criar** | Selecionar ferramentas, configurar as respetivas ligações e publicar uma versão. |
| **Descobrir** | Utilizar a pesquisa de ferramentas para encontrar ferramentas relevantes sem enumerar todas as definições em cada pedido ao modelo. |
| **Consumir** | Ligar um agente a um único ponto final compatível com MCP para descobrir e chamar ferramentas. |
| **Governar** | Gerir centralmente o acesso, as políticas e a promoção de versões. |

A interface de consumo é **aberta**: qualquer ambiente de execução ou cliente compatível com MCP pode utilizar um Toolbox —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio ou
código personalizado.

Os Toolboxes são partilhados entre tipos de agentes, não se destinam apenas a agentes alojados.
Um agente de prompt que utiliza o Microsoft Copilot harness **(pré-visualização)** pode chamar um Toolbox, mas a sua própria
identidade de instância precisa da função **Foundry User** no projeto, separadamente da função atribuída ao utilizador.
Atribua essa função apenas depois de o agente existir; consulte os
[pré-requisitos de identidade do harness](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Tipos de ferramentas que um Toolbox pode conter

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-to-Agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · referências de competências (pré-visualização), além de uma
**política de proteção (RAI) aplicada** ao nível do Toolbox.

> **Sugestão:** Utilize nomes distintos e descrições claras para que o modelo consiga distinguir ferramentas semelhantes.
> Consulte o [guia do Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> para obter informações sobre o suporte por ferramenta, região, modelo e cliente.

---

## 3. Criar um Toolbox

Com o pacote do curso `azure-ai-projects` , utilize `project.toolboxes.create_version` e uma classe de ferramenta específica do
Toolbox. O exemplo seguinte publica uma versão que inclui a pesquisa só de leitura da documentação do
Microsoft Learn. **A execução escreve no seu projeto do Foundry**. Se já
tiver um Toolbox, ignore este passo e utilize o respetivo ponto final de consumo.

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

O servidor MCP público do Learn não precisa de credenciais para o serviço a jusante. Para um servidor protegido,
configure uma **ligação** do Foundry e faça referência à mesma em `project_connection_id`; não coloque uma chave de API
no seu agente. Também pode gerir Toolboxes com a API REST, `azd`ou com o Foundry Toolkit.

---

## 4. Consumir um Toolbox a partir do seu agente

Um Toolbox expõe um **ponto final MCP**. Existem dois padrões:

| Função | Ponto final | Quando utilizar |
|------|----------|-------------|
| **Consumidor do Toolbox** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Ligar agentes. Disponibiliza sempre a **versão predefinida**. |
| **Programador do Toolbox** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Testar uma versão específica antes de a promover. |

> **Ligue agentes ao ponto final de *consumo* Como disponibiliza sempre a versão predefinida, pode.** promover novas versões
> sem alterar o código do agente nem voltar a implementá-lo **Ligar o agente local**.

### utiliza

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) , fornecido pelo pacote `FoundryToolbox`de pré-lançamento
. Ao contrário de uma ferramenta MCP alojada, invocada pelo serviço de modelos, `agent-framework-foundry-hosting` este adaptador é executado no processo do seu agente. Autentica
tanto **a descoberta de ferramentas como as chamadas às ferramentas** e mapeia as definições de aprovação por ferramenta do Toolbox para pedidos de aprovação do Agent Framework.
Defina estas variáveis na raiz do seu

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

. Utilize o ponto final HTTPS fidedigno do seu próprio Toolbox: `.env`o adaptador envia um token de portador do Foundry para esse URL.
Verifique primeiro

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Utilize um cliente MCP autenticado com o ponto final.** específico da versão **e** para inspecionar os nomes das ferramentas. A listagem confirma a descoberta, não o acesso ao serviço a jusante: teste uma
> `tools/list` chamada de ferramenta só de leitura antes de promover a versão.
> Execute o exemplo de consumo

### A partir da raiz do repositório:

Abra o URL local do DevUI apresentado para a porta

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Se for pedido, utilize o token do DevUI apresentado no **8096**. terminal; destina-se apenas a esta sessão local. No exemplo acima, peça: «Pesquise no Microsoft
Learn os pré-requisitos de um Toolbox do Foundry.» Reveja o nome e os argumentos da ferramenta antes de
aprovar a pesquisa. Se a descoberta ou a chamada devolver
ou `401` , verifique qual é a identidade que `403`acede ao Toolbox e, separadamente, qual é a ligação que acede ao serviço a jusante.
Para verificar a configuração do exemplo

sem Azure **execute**, Utiliza um servidor MCP de loopback e um token sintético, não um projeto do Foundry. `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
5. Controlo de versões: lançar alterações às ferramentas com segurança

---

## O controlo de versões do Toolbox permite controlar explicitamente quando as alterações entram em vigor:

Criar

1. **uma nova versão do Toolbox com o conjunto de ferramentas atualizado.** Testar
2. **a versão no ponto final específico da versão** de programador (.) Promover
3. **a versão para** quando estiver pronto. `default_version` Todos os agentes ligados ao ponto final de

consumo **obtêm automaticamente a versão promovida —** sem **alterações ao código nem nova implementação
.**. (A primeira versão que criar é promovida automaticamente a predefinida.)

Este é o equivalente, na governação de ferramentas, a uma implementação blue/green: valida uma alteração de forma isolada,
e depois muda a predefinição para todos os consumidores de uma só vez.

---

## 6. Governação: como o Toolbox melhora o controlo

O Toolbox é **governado por predefinição**. Os mecanismos de governação que deve conhecer:

- **RBAC.** Atribua a função **Foundry User** no projeto do Toolbox ao **programador** que
  gere versões e, nos fluxos OAuth, a cada **utilizador final** cuja identidade é delegada.
  Os agentes de prompt também precisam desta atribuição na identidade da sua própria instância. No caso dos agentes alojados,
  verifique os requisitos de autenticação da identidade que efetua a chamada e da ligação, em vez de presumir
  que as permissões de programador se aplicam também ao ambiente de execução.
- **Credenciais centralizadas.** As credenciais das ferramentas residem nas **ligações**, do Foundry, não no código do agente
  nem em `.env` ficheiros. A plataforma injeta-as e renova os tokens em tempo de execução.
- **Proteções (Política RAI).** Associe uma política de IA responsável com nome a uma versão do Toolbox através de
  `policies.rai_config.rai_policy_name`. É executada ao **nível do Toolbox**, independentemente de qualquer
  filtro de conteúdo ao nível do modelo, analisando as entradas e saídas das ferramentas.
- **A aprovação MCP.** `tools/list` comunica a política por ferramenta. O ponto final do Toolbox **não**
  bloqueia `tools/call` as chamadas por `require_approval="always"`: o **ambiente de execução do agente** tem de parar e aguardar
  a decisão do utilizador antes de cada chamada. Não substitua a política de metadados do adaptador por uma opção geral de «nunca exigir». Consulte
  Aplicar aprovação de ferramentas [Rede privada](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **O Toolbox suporta configurações de rede virtual para empresas que.** mantêm o tráfego dentro da respetiva rede.
  Visibilidade
- **Como as ferramentas são catalogadas centralmente, passa finalmente a ter um inventário do que.** existe e de quem o utiliza.
  Exercícios práticos

---

## Reestruturar a Lição 4

1. **O agente da Lição 4 codifica diretamente a ferramenta Microsoft Learn MCP. Esboce como.** moveria essa ferramenta para um
   Toolbox e redirecionaria `agent-tools` para o ponto final de consumo do Toolbox `main.py` . O que muda em
   ? O que deixa de estar aí? `main.py`Conceber uma atualização de versão
2. **Tem de adicionar uma ferramenta Web Search a um Toolbox em produção utilizado por cinco.** agentes. Descreva a sequência criar → testar → promover e explique por que razão nenhum dos cinco agentes
   precisa de ser novamente implementado.
   Escolher as identidades de autenticação
3. **Para um agente alojado que chama uma ferramenta MCP baseada em OAuth através de um.** Toolbox, indique que identidades precisam da função
   Foundry User **e porquê.** Posicionamento das proteções
4. **Explique a diferença entre um filtro de conteúdo ao nível do modelo e uma.** proteção do Toolbox e dê um exemplo de situação em que precisa especificamente da proteção do Toolbox.
   Relacionado: competências

---

## Um Toolbox partilha

ferramentas **— coisas que um agente pode chamar** (. Uma)competência **partilha** instruções **— um pacote versionado de conhecimentos que um agente segue** (. A). [Lição 14](../lesson-14-memory-and-skills/README.md) (pré-visualização) compara os dois e mostra como criar e controlar versões de uma competência.

---

## Recursos

- [Criar, testar e implementar um Toolbox no Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Catálogo de ferramentas — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — fornecedor Microsoft Foundry (ferramentas)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Descrição geral das proteções](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Introdução ao Foundry no VS Code (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Descrição geral do Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agentes de prompt no Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Utilizar o Microsoft Copilot harness com agentes de prompt (pré-visualização)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anúncio do Microsoft Copilot harness e resiliência dos agentes alojados](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agentes com tecnologia do Microsoft Copilot harness no Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Compare agentes declarativos e agentes com motor personalizado para o Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integração do Microsoft Agent Framework com o Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Anterior:** [Lição 5 — Agentes alojados em produção](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Seguinte:** [Lição 7 — Multiagente e A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido utilizando o serviço de tradução automática [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, esteja ciente de que traduções automáticas podem conter erros ou imprecisões. O documento original na sua língua nativa deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas resultantes da utilização desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
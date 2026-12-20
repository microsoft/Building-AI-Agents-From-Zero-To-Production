# Aula 6&#58; Microsoft Toolbox — Ferramentas governadas para agentes

Por [Aula 5](../lesson-5-hosted-agents-production/README.md) o seu agente alojado é executado em
produção, com a postura de armazenamento e governação de que a sua organização precisa&#46; Mas reveja o agente da
Aula 4&#58; todas as ferramentas estavam **codificadas diretamente** em `main.py` — o URL do MCP do Microsoft Learn, o
armazenamento vetorial de pesquisa de ficheiros, entre outros&#46; Funciona para um agente&#46; Mas **não** é escalável para uma
organização com dezenas de agentes e equipas&#46;

Esta aula apresenta o **Microsoft Toolbox**: modo como o Foundry permite definir um conjunto selecionado de
ferramentas **uma vez**, geri&#45;las **centralmente**, e disponibilizá&#45;las a qualquer agente através de um ponto final **único,
governado**. O [serviço Toolbox está geralmente disponível](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
as ferramentas individuais e as integrações de cliente podem ter um estado de lançamento diferente&#46;

## Objetivos de aprendizagem

No final desta aula, será capaz de&#58;

- Explicar o problema da proliferação de ferramentas que o Toolbox resolve&#46;
- Descrever como criar, descobrir, utilizar e governar ferramentas do toolbox&#46;
- **Criar** uma versão de um toolbox com o SDK do Foundry&#46;
- **Utilizar** um toolbox a partir de um agente local do Microsoft Agent Framework através de um único ponto final MCP&#46;
- Utilizar **o controlo de versões** para disponibilizar alterações às ferramentas sem alterar o código do agente nem voltar a implementá&#45;lo&#46;
- Aplicar **a governação**: RBAC, injeção de credenciais e políticas de proteção (RAI) &#46;

---

## Pré&#45;requisitos

1. Ter concluído [a Aula 4](../lesson-4-agentdeployment/README.md) e, idealmente,
   [a Aula 5](../lesson-5-hosted-agents-production/README.md).
2. Um projeto do **Microsoft Foundry** com permissões para criar e gerir recursos do toolbox&#46;
3. **Azure CLI** com autenticação efetuada&#58; `az login`&#46; O exemplo pede tokens
   `https://ai.azure.com/.default` utilizando a sua identidade de programador&#46;
4. **Python 3.12+** com as dependências do curso instaladas (`python -m pip install -r requirements.txt`
   a partir da raiz do repositório).
5. Uma implementação de modelo (por exemplo `gpt-5.1`)&#46; Na raiz, `.env`defina `FOUNDRY_PROJECT_ENDPOINT`
   como o ponto final do seu projeto e `FOUNDRY_MODEL` como o nome da **implementação**.

---

## 1&#46; O problema&#58; proliferação de ferramentas

Um único agente pode depender de muitas ferramentas — APIs REST, servidores MCP, conectores e fluxos — cada uma
com o seu próprio modelo de autenticação e equipa responsável&#46; À medida que a utilização se expande por uma organização&#58;

- As equipas **reimplementam as mesmas ferramentas** de forma independente&#46;
- **As credenciais são duplicadas** entre agentes e repositórios&#46;
- **A governação torna&#45;se inconsistente** — cada agente aplica (ou ignora) a política por si próprio&#46;
- Há **pouca visibilidade** sobre as ferramentas existentes ou quem as utiliza&#46;

Os programadores ficam bloqueados — não por falta de capacidade dos modelos, mas porque **a integração de ferramentas se torna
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

As empresas já dispõem da infraestrutura — gateways, cofres de credenciais, políticas e observabilidade&#46;
O que faltava era uma experiência de programação que reunisse tudo isto num recurso **reutilizável,
detetável e governado por predefinição**. É isso que o Toolbox oferece&#46;

---

## 2&#46; O que é um Toolbox

Um **Toolbox** é um **recurso gerido do Foundry**. Define um conjunto selecionado de ferramentas uma vez e gere&#45;as
centralmente no Foundry, disponibilizando&#45;as através de **um único ponto final compatível com MCP** que qualquer
agente pode utilizar&#46; Em tempo de execução, a plataforma trata da **injeção de credenciais, da renovação de tokens e da
aplicação de políticas empresariais**.

Como um toolbox é um recurso gerido, pode adicionar, remover ou reconfigurar ferramentas **sem
alterar o código do agente** — o agente liga&#45;se sempre ao mesmo ponto final&#46;

A [vista geral do Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
descreve quatro formas de trabalhar com ferramentas&#58;

| Pilar | O que permite fazer |
|--------|-----------------|
| **Criar** | Selecionar ferramentas, configurar as respetivas ligações e publicar uma versão&#46; |
| **Descobrir** | Utilizar a pesquisa de ferramentas para encontrar ferramentas relevantes sem enumerar todas as definições em cada pedido ao modelo&#46; |
| **Utilizar** | Ligar um agente a um único ponto final compatível com MCP para descobrir e chamar ferramentas&#46; |
| **Governar** | Gerir centralmente o acesso, as políticas e a promoção de versões&#46; |

A superfície de utilização é **aberta**: qualquer runtime ou cliente compatível com MCP pode utilizar um toolbox —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio ou
código personalizado&#46;

Os toolboxes são partilhados entre tipos de agentes, não se destinando exclusivamente a agentes alojados&#46;
Um agente baseado em pedidos que utilize o harness do Microsoft Copilot **(em pré&#45;visualização)** pode chamar um toolbox, mas a sua própria
identidade de instância precisa da função **Foundry User** no projeto, separadamente da função atribuída ao utilizador&#46;
Atribua essa função apenas depois de o agente existir; consulte os
[pré&#45;requisitos de identidade do harness](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Tipos de ferramentas que um toolbox pode conter

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-to-Agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · referências a competências (em pré&#45;visualização), além de uma política de
**proteção (RAI) aplicada** ao nível do toolbox&#46;

> **Sugestão:** Utilize nomes distintos e descrições claras para que o modelo consiga distinguir ferramentas semelhantes&#46;
> Consulte o [guia do toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> para saber que ferramentas, regiões, modelos e clientes são suportados&#46;

---

## 3&#46; Criar um toolbox

Com o pacote do curso, `azure-ai-projects` utilize `project.toolboxes.create_version` e uma classe de ferramenta específica do toolbox&#46; O exemplo seguinte publica uma versão que inclui a pesquisa, só de leitura, da documentação do
Microsoft Learn&#46;
Executar este código grava dados no seu projeto do Foundry&#46; **Se já**. tiver um toolbox, ignore este passo e utilize o ponto final de consumo correspondente&#46;
O servidor MCP público do Learn não precisa de credenciais para o serviço a jusante&#46; Para um servidor protegido,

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

configure uma ligação do Foundry
e faça referência à respetiva **; não inclua uma chave de API** no agente&#46; Também pode gerir toolboxes com a API REST, `project_connection_id`ou com o Foundry Toolkit&#46;
4&#46; Utilizar um toolbox a partir do agente `azd`Um toolbox disponibiliza um

---

## ponto final MCP

Existem dois padrões&#58; **Função**. Ponto final

| Quando utilizar | Consumidor do toolbox | Ligar agentes&#46; Disponibiliza sempre a |
|------|----------|-------------|
| **versão predefinida** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Programador do toolbox **Testar uma versão específica antes de a promover&#46;**. |
| **Ligue agentes ao ponto final do** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | consumidor |

> **Como disponibiliza sempre a versão predefinida, pode *promover novas versões* sem alterar o código do agente nem voltar a implementá&#45;lo.** Ligar o agente local
> utiliza **, disponibilizado pelo pacote**.

### pré&#45;lançamento

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) &#46; Ao contrário de uma ferramenta MCP alojada e invocada pelo serviço do modelo, `FoundryToolbox`este adaptador é executado no processo do agente&#46; Autentica
tanto `agent-framework-foundry-hosting` a descoberta de ferramentas como as chamadas às ferramentas
e mapeia as definições de aprovação por ferramenta do toolbox para pedidos de aprovação do Agent Framework&#46; **Defina estas variáveis na raiz do seu** &#46; Utilize o ponto final HTTPS fidedigno do seu próprio toolbox&#58;
o adaptador envia um token do portador do Foundry para esse URL&#46;

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Verifique primeiro `.env`Utilize um cliente MCP autenticado com o ponto final
específico da versão e

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **para inspecionar os nomes das ferramentas&#46; A listagem comprova a descoberta, não o acesso ao serviço a jusante&#58; teste uma chamada a uma.** ferramenta só de leitura antes de promover a versão&#46; **Execute o exemplo de utilização** A partir da raiz do repositório&#58;
> `tools/list` Abra o URL local do DevUI indicado para a porta
> Se lhe for pedido, utilize o token do DevUI apresentado no

### terminal; destina&#45;se apenas a esta sessão local&#46; No exemplo acima, peça&#58; «Pesquise no Microsoft

Learn os pré&#45;requisitos de um toolbox do Foundry&#46;» Reveja o nome e os argumentos da ferramenta antes de

```bash
python lesson-6-toolbox/toolbox_agent.py
```

aprovar a pesquisa&#46; Se a descoberta ou a chamada devolver **8096**. ou
, verifique qual é a identidade que
acede ao toolbox e, separadamente, qual é a ligação que acede ao respetivo serviço a jusante&#46;
Para verificar a configuração do exemplo `401` sem Azure, `403`execute
Este exemplo utiliza um servidor MCP de loopback e um token sintético, não um projeto do Foundry&#46;

5&#46; Controlo de versões&#58; disponibilizar alterações às ferramentas em segurança **O controlo de versões do Toolbox permite&#45;lhe controlar explicitamente quando as alterações entram em vigor&#58;**, Crie `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
uma nova versão do toolbox com o conjunto de ferramentas atualizado&#46;

---

## Teste

a versão através do ponto final específico para programadores

1. **de** &#46;
2. **Promova** a versão para (quando estiver tudo pronto&#46;) Todos os agentes ligados ao ponto final do
3. **consumidor** utilizam automaticamente a versão promovida — `default_version` sem

alterações ao código e sem nova implementação **A primeira versão que criar é promovida automaticamente para predefinida&#46;** Este é o equivalente, para a governação de ferramentas, a uma implementação azul **e verde&#58; valida uma alteração de forma isolada,
e depois altera a versão predefinida para todos os consumidores de uma só vez&#46;**. (6&#46; Governação&#58; como o Toolbox melhora o controlo)

O Toolbox é/governado por predefinição
As medidas de governação que deve conhecer&#58;

---

## RBAC

Atribua a função **Foundry User**. no projeto do toolbox ao

- **programador.** que **gere versões e, nos fluxos OAuth, a cada** utilizador final **cuja identidade é utilizada como proxy&#46;** Os agentes baseados em pedidos também precisam da atribuição na respetiva identidade de instância&#46; Para agentes alojados,
  verifique os requisitos de autenticação da identidade de chamada e da ligação, em vez de presumir **que as permissões de programador se aplicam ao runtime&#46;** Credenciais centralizadas
  As credenciais das ferramentas ficam nas
  ligações
  do Foundry,
- **não no código do agente.** nem em **ficheiros&#46; A plataforma injeta&#45;as e renova os tokens em tempo de execução&#46;**, Proteções
  Política RAI `.env` Associe uma política de IA responsável com nome a uma versão do toolbox através de
- **&#46; É executada ao (nível do toolbox).** independentemente de qualquer
  `policies.rai_config.rai_policy_name`filtro de conteúdo ao nível do modelo, analisando as entradas e saídas das ferramentas&#46; **A aprovação MCP**, apresenta a política por ferramenta&#46; O ponto final do toolbox
  não
- **bloqueia.** `tools/list` as chamadas por **&#58; o**
  runtime do agente `tools/call` tem de pausar e aguardar `require_approval="always"`a decisão do utilizador antes de cada chamada&#46; Não substitua a política de metadados do adaptador por uma opção geral «nunca exigir»&#46; Consulte **Aplicar a aprovação de ferramentas** Rede privada
  O Toolbox suporta configurações de redes virtuais para empresas que
  mantêm o tráfego dentro da respetiva rede&#46; [Visibilidade](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Como as ferramentas são catalogadas centralmente, passa finalmente a dispor de um inventário do que.** existe e de quem o utiliza&#46;
  Exercícios práticos
- **Refatorizar a Aula 4.** O agente da Aula 4 codifica diretamente a ferramenta MCP do Microsoft Learn&#46; Esboce como
  a moveria para um

---

## toolbox e redirecionaria

1. **para o ponto final de consumidor do toolbox&#46; O que muda em.** ? O que deixa de estar lá?
   Planear uma atualização de versão `agent-tools` Precisa de adicionar uma ferramenta Web Search a um toolbox ativo utilizado por cinco `main.py` agentes&#46; Descreva a sequência criar → testar → promover e explique por que motivo nenhum dos cinco agentes
   precisa de ser novamente implementado&#46; `main.py`Escolher as identidades de autenticação
2. **Para um agente alojado que chama uma ferramenta MCP baseada em OAuth através de um.** toolbox, indique quais as identidades que precisam da função
   Foundry User
   e porquê&#46;
3. **Posicionamento das proteções.** Explique a diferença entre um filtro de conteúdo ao nível do modelo e uma
   proteção do toolbox e dê um exemplo de situação em que é necessária especificamente a proteção do toolbox&#46; **Relacionado&#58; competências** Um toolbox partilha
4. **ferramentas.** — coisas que um agente pode invocar
   &#46; Uma

---

## competência

partilha **instruções** (— um pacote de conhecimento com versões que um agente segue)A **Aula 14** em pré&#45;visualização **compara as duas e mostra como criar e versionar uma competência&#46;** (Recursos). [Criar, testar e implementar um toolbox no Foundry](../lesson-14-memory-and-skills/README.md) (Catálogo de ferramentas — Foundry Agent Service) Microsoft Agent Framework — fornecedor do Microsoft Foundry

---

## ferramentas

- [Descrição geral das proteções](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Começar a utilizar o Foundry no VS Code](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Foundry Toolkit (Model Context Protocol)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Descrição geral do Foundry Agent Service](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Agentes baseados em pedidos no Foundry Agent Service (Utilizar o harness do Microsoft Copilot com agentes baseados em pedidos)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [em pré&#45;visualização](https://modelcontextprotocol.io/)
- [Anúncio do harness do Microsoft Copilot e resiliência dos agentes alojados](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agentes com tecnologia do harness do Microsoft Copilot no Copilot Studio](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Anúncio do harness do Microsoft Copilot e resiliência dos agentes alojados (Agentes com tecnologia do harness do Microsoft Copilot no Copilot Studio)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Agentes com tecnologia do harness do Microsoft Copilot no Copilot Studio](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agentes com tecnologia do harness do Microsoft Copilot no Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparar agentes declarativos e agentes de motor personalizado para o Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integração do Microsoft Agent Framework com o Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Anterior:** [Lição 5 — Agentes alojados em produção](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Seguinte:** [Lição 7 — Multiagente e A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido utilizando o serviço de tradução automática [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, esteja ciente de que traduções automáticas podem conter erros ou imprecisões. O documento original na sua língua nativa deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas resultantes da utilização desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
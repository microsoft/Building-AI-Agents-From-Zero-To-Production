# Lição 7: Orquestração multiagente e agente a agente (A2A)

Por [Lição 6](../lesson-6-toolbox/README.md) pode criar ferramentas governadas e agentes alojados.
Mas os sistemas reais raramente utilizam **um** agente. À medida que aumenta a escala, compõe **muitos** agentes — alguns que
controla, alguns controlados por outras equipas e alguns executados noutras organizações. Esta lição aborda
a forma como os agentes trabalham **em conjunto**.

Já conheceu uma forma de conceber sistemas multiagente em
[da Lição 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md): o padrão de **transferência**
, em que um agente de triagem encaminha pedidos para especialistas **num único processo**. Nesta lição, vamos
subir um nível — até à **comunicação agente a agente (A2A)**, , o protocolo aberto para agentes executados como
**serviços em rede** que comunicam entre si através de limites de processos, equipas e organizações.

## Objetivos de aprendizagem

No final desta lição, será capaz de:

- Explicar a diferença entre **orquestração no mesmo processo** (e/fluxos de trabalho) de
  **comunicação agente a agente (A2A)** , e escolher a opção adequada.
- Descrever os blocos de construção do A2A: **Cartão do agente**, **competências**, **tarefas**, e **descoberta**.
- **Disponibilizar** um agente do Microsoft Agent Framework como serviço A2A com `A2AExecutor`.
- **Consumir** um agente remoto como entidade par em rede com `A2AAgent`.
- Aplicar considerações empresariais ao A2A: **segurança, identidade, governação, observabilidade e custos**.

---

## Pré-requisitos

1. Concluiu a [Lição 2](../lesson-2-agent-development/README.md) (desenvolvimento e orquestração de agentes).
2. Para o **servidor**, um **projeto do Microsoft Foundry** com uma implementação `gpt-5-codex` , e
   **a CLI do Azure** autenticada com `az login`. O cliente local não precisa de credenciais do Azure.
3. **Python 3.12+** com as dependências do curso instaladas (`python -m pip install -r requirements.txt`
   a partir da raiz do repositório). O `agent-framework-a2a` **adaptador** está em pré-lançamento; o exemplo utiliza
   o SDK Python A2A 1.x com o extra `http-server` e o Uvicorn para servir HTTP.
4. Defina `FOUNDRY_PROJECT_ENDPOINT` na raiz `.env`. Se a sua implementação de código tiver um
   nome personalizado, defina `FOUNDRY_CODING_MODEL` com esse nome; o valor predefinido é `gpt-5-codex`.

---

## 1. Duas formas de os agentes trabalharem em conjunto

Não existe um único padrão «multiagente». Escolha o que corresponde ao seu **limite**:

| Padrão | Onde são executados os agentes | Como se ligam | Utilizar quando |
|---------|------------------|------------------|----------|
| **Transferência / Fluxo de trabalho** (Lição 2) | Um processo, uma base de código | Grafo em memória (`HandoffBuilder`, `WorkflowBuilder`) | Controla todos os agentes e implementa-os em conjunto. |
| **Comunicação agente a agente (A2A)** (esta lição) | Serviços separados, ciclos de vida separados | Protocolo **A2A aberto** por HTTP, descoberto através de **Cartões do agente** | Os agentes são controlados por equipas diferentes/e organizações, têm escala independente ou foram criados com estruturas diferentes. |

A transferência diz respeito ao **encaminhamento dentro de uma aplicação**. O A2A diz respeito à **composição de agentes como
serviços independentes** — o equivalente, para agentes, à passagem de chamadas de funções para microsserviços.

A orquestração multiagente personalizada e as entidades pares A2A em rede que cria aqui enquadram-se no percurso de
**agente alojado** no Foundry; os **agentes de motor personalizado do Microsoft 365 Copilot** também suportam
cenários agente a agente.
O ambiente de execução do Microsoft Copilot **(em pré-visualização)** no Foundry pode delegar em subagentes integrados, mas
isso não equivale ao limite de entidades pares A2A em rede, implementadas de forma independente.
A [ferramenta A2A gerida](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
do Foundry é uma forma distinta de **invocar** agentes remotos: `a2a` para o protocolo 1.0 está disponível em geral;
`a2a_preview` para o protocolo 0.3 continua em pré-visualização. Aqui, executa o **servidor e o cliente por sua conta**;
nenhum dos dois é implementado pelo exemplo.

```mermaid
flowchart LR
    subgraph INPROC["In-process orchestration (Lesson 2)"]
        T[Triage] --> E[Employee Search]
        T --> L[Learning]
        L --> C[Coding]
    end

    subgraph A2A["Agent-to-Agent (this lesson)"]
        O[Orchestrator Agent] -->|A2A protocol| S1[Coding Assistant<br/>Team A · own URL]
        O -->|A2A protocol| S2[HR Agent<br/>Team B · own URL]
        O -->|A2A protocol| S3[Partner Agent<br/>another org]
        S1 -.publishes.-> AC[(Agent Card)]
    end
```

> **Composição.** Um orquestrador que criar com `HandoffBuilder` pode ter **agentes A2A remotos**
> como participantes — encaminhamento dentro do processo para serviços que, por sua vez, podem ser executados em qualquer lugar.

---

## 2. Os blocos de construção do A2A

O A2A é um **protocolo aberto** (que não é específico da Microsoft), por isso, um agente A2A pode ser consumido pelo Microsoft
Agent Framework, pelo LangGraph, por código personalizado ou pela plataforma de outra empresa. Há quatro conceitos importantes:

- **Cartão do agente** — um pequeno documento JSON, publicado em
  `/.well-known/agent-card.json`, que anuncia o **nome, a descrição, o URL, a versão,
  as competências e capacidades do agente**. É assim que um cliente **descobre** o que um agente remoto pode fazer.
- **Competências** — as ações que o agente declara poder executar (`id`, `name`, `description`, `tags`,
  `examples`). Os clientes (e os modelos) utilizam-nas para decidir se o devem invocar.
- **Tarefas** — um serviço pode devolver uma mensagem diretamente ou acompanhar um pedido como uma **tarefa** (submetida →
  em curso → concluída/ou falhada). Este servidor acompanha as tarefas em memória e publica o
  texto transmitido em fluxo pelo agente como um **artefacto**: — o resultado que o cliente lê na tarefa concluída.
- **Descoberta** — um cliente a quem seja fornecido apenas um URL obtém o Cartão do agente e fica a saber como o invocar.

---

## 3. Disponibilizar um agente como serviço A2A — `a2a_server.py`

O lado **de criação/de disponibilização** envolve o assistente de programação com `A2AExecutor`. Em
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` faz duas coisas. Primeiro, o Cartão do agente
declara `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: o cliente
fica a saber tanto para onde enviar uma mensagem como de que forma a codificar. Em segundo lugar, o servidor monta duas rotas:

```python
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
from starlette.applications import Starlette

# `agent`, `card`, and `FoundryTextExecutor` come from the server sample.
handler = DefaultRequestHandler(
    agent_executor=FoundryTextExecutor(agent, stream=True),
    task_store=InMemoryTaskStore(),
    agent_card=card,
)
app = Starlette(routes=[*create_agent_card_routes(card), *create_jsonrpc_routes(handler, "/")])
```

Repare que o código do agente permanece **inalterado** — `A2AExecutor` adapta o seu agente existente ao protocolo.
O `FoundryTextExecutor` do exemplo mantém um detalhe do fluxo Responses: o
instantâneo de texto final **substitui** os fragmentos transmitidos em fluxo, em vez de acrescentar a resposta uma segunda vez.
O Cartão do agente permite que este seja **descoberto** por qualquer cliente A2A.

---

## 4. Consumir um agente remoto — `a2a_client.py`

O lado de **consumo** liga-se a um agente remoto **por URL**, , obtém o respetivo Cartão do agente e invoca-o
exatamente como faria com um agente local. Consulte [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

```python
import httpx
from a2a.client import A2ACardResolver
from agent_framework.a2a import A2AAgent

async with httpx.AsyncClient(timeout=60) as http:
    card = await A2ACardResolver(http, url).get_agent_card()
    async with A2AAgent(agent_card=card, http_client=http) as remote_agent:
        result = await remote_agent.run("Write a Python function that reverses a string.")
        print(result.text)
```

Aqui `url` está o URL base do servidor fidedigno. Se passar apenas `url` a `A2AAgent` seria construído
um cartão mínimo, em vez de se obter o cartão publicado.

Esse é o objetivo do A2A: do lado de quem faz a chamada, um agente remoto comporta-se como qualquer outro
`agent_framework` agente, pelo que pode integrá-lo num fluxo de trabalho ou transferir-lhe o pedido — embora seja executado
num processo diferente, numa máquina diferente e seja controlado por uma equipa diferente.

### Executar de ponta a ponta

Execute estes comandos a partir da **raiz do repositório**, com o ambiente do curso, em ambos os terminais.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

A resposta do assistente de programação será apresentada através do protocolo A2A. Abra
`http://localhost:9000/.well-known/agent-card.json` num browser para ver o Cartão do agente publicado.
Se a porta 9000 estiver ocupada, altere ambos os valores `A2A_PORT` e `A2A_SERVER_URL` em `.env`. Mantenha `A2A_HOST`
no loopback: a demonstração não tem **autenticação**. . Pare o servidor com Ctrl+C.

**Sem Azure:** execute `python -m unittest discover -s tests -p test_toolbox_a2a.py`. O teste A2A
inicia um servidor numa porta loopback disponível, descobre o Cartão do agente e envia um pedido
JSON-RPC real através de `A2AAgent`. Apenas o agente que depende do modelo é substituído por um agente determinístico.

---

## 5. Considerações empresariais

Transformar agentes em serviços em rede introduz as mesmas preocupações que qualquer sistema distribuído —
e também algumas específicas da IA:

- **Identidade e autenticação.** Os campos do Cartão do agente `security_schemes` e `security_requirements`
  **descrevem**, , mas não impõem, a autenticação. Antes de implementar, imponha a autenticação e
  autorize as IDs de tarefa e de contexto de cada autor da chamada. Os clientes podem anexar credenciais através de um
  `auth_interceptor`; utilize HTTPS e URLs de agentes fidedignos para entidades pares em rede.
- **Governação.** Combine o A2A com a [Caixa de ferramentas da Lição 6](../lesson-6-toolbox/README.md): um agente remoto
  pode ser publicado como uma **ferramenta A2A** dentro de uma caixa de ferramentas governada, para que o RBAC, a injeção de credenciais
  e as políticas de proteção sejam aplicados centralmente.
- **Observabilidade.** Um pedido passa agora por limites de processos, pelo que deve propagar o rastreio ao longo da chamada.
  Ative a [Observabilidade do Foundry / e o OpenTelemetry](../lesson-3-agent-evals/README.md) em **ambos** : o
  orquestrador e cada agente remoto, para obter um único rastreio de ponta a ponta.
- **Controlo de versões.** O Cartão do agente tem uma `version`. Trate-o como uma API: as alterações aditivas são seguras;
  alterar de forma incompatível o contrato de uma competência exige uma nova versão e um período de migração para os consumidores.
- **Fiabilidade.** Os agentes remotos podem falhar de forma independente. Defina tempos limite (`A2AAgent(timeout=...)`) e
  trate as falhas parciais. `InMemoryTaskStore` perde as tarefas ao reiniciar; as réplicas de produção precisam de
  um armazenamento partilhado e duradouro, com verificações de propriedade.
- **Custos.** Um agente remoto pode fazer zero, uma ou várias chamadas a modelos. A distribuição pode multiplicar o consumo de
  tokens; prefira encaminhar o pedido para **um** agente adequado, em vez de o difundir por muitos.

Para um agente que deva ser executado mais tarde, com base numa agenda ou num evento, em vez de invocar imediatamente uma entidade par, consulte
[Lição 10: rotinas](../lesson-10-routines/README.md) (pré-visualização).

---

## Exercícios práticos

1. **Adicionar um segundo serviço.** Copie `a2a_server.py` para disponibilizar o agente **de pesquisa de funcionários** na porta
   9001, com o seu próprio Cartão do agente e competências. Execute ambos e faça com que um cliente invoque cada um.
2. **Orquestrar entidades pares remotas.** Crie um pequeno `HandoffBuilder` (ou encaminhador simples) cujos participantes
   incluam dois `A2AAgent`a apontar para os seus dois serviços. Encaminhe uma consulta para o serviço adequado.
3. **Proteger.** Adicione um `auth_interceptor` ao cliente e exija um token de portador no servidor.
   O que falha se o token estiver em falta? Onde armazenaria o token em produção?
4. **Transferência vs. A2A.** Escreva dois parágrafos curtos: em que situações manteria a
   transferência dentro do processo da Lição 2 e quando se justifica a complexidade adicional do A2A? Dê um exemplo concreto de cada caso.

---

## Recursos

- [Agentes A2A autoalojados — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Capacidades de fluxos de trabalho e orquestração multiagente — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [Especificação do protocolo A2A](https://a2a-protocol.org/)
- [SDK Python A2A (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Ligar a um ponto final A2A a partir do Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Descrição geral do Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agentes de prompt no Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Utilizar o ambiente de execução do Microsoft Copilot com agentes de prompt (pré-visualização)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anúncio do ambiente de execução do Microsoft Copilot e resiliência de agentes alojados](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agentes com tecnologia do ambiente de execução do Microsoft Copilot no Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparar agentes declarativos e de motor personalizado para o Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integração do Microsoft Agent Framework com o Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Ligar a agentes A2A remotos com o Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Anterior:** [Lição 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido utilizando o serviço de tradução automática [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, esteja ciente de que traduções automáticas podem conter erros ou imprecisões. O documento original na sua língua nativa deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas resultantes da utilização desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
# Lição 7: Orquestração multiagente e agente a agente (A2A)

Com [Lição 6](../lesson-6-toolbox/README.md) você pode criar ferramentas governadas e agentes hospedados.
Mas sistemas reais raramente usam **um** agente. À medida que você escala, compõe **vários** agentes — alguns que você
possui, alguns pertencentes a outras equipes e alguns executados em outras organizações. Esta lição trata de
como os agentes trabalham **juntos**.

Você já conheceu uma forma de design multiagente na
[Lição 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md): o padrão de **transferência**
, em que um agente de triagem encaminha solicitações a especialistas **em um único processo**. Esta lição sobe
um nível — para **Agente a Agente (A2A)**, o protocolo aberto para agentes executados como
**serviços em rede** e que chamam uns aos outros entre processos, equipes e organizações.

## Objetivos de aprendizagem

Ao final desta lição, você será capaz de:

- Explicar a diferença entre **orquestração no mesmo processo** (de transferência/fluxos de trabalho) e
  **Agente a Agente (A2A)** e escolher a opção certa.
- Descrever os componentes básicos do A2A: **Cartão do agente**, **habilidades**, **tarefas**, e **descoberta**.
- **Disponibilizar** um agente do Microsoft Agent Framework como serviço A2A com `A2AExecutor`.
- **Consumir** um agente remoto como par em rede com `A2AAgent`.
- Aplicar considerações empresariais ao A2A: **segurança, identidade, governança, observabilidade e custo**.

---

## Pré-requisitos

1. Ter concluído a [Lição 2](../lesson-2-agent-development/README.md) (desenvolvimento e orquestração de agentes).
2. Para o **servidor**, um **projeto do Microsoft Foundry** com uma implantação, e `gpt-5-codex` implantação, e
   **Azure CLI** autenticado com `az login`. O cliente local não precisa de credenciais do Azure.
3. **Python 3.12+** com as dependências do curso instaladas (`python -m pip install -r requirements.txt`
   a partir da raiz do repositório). O `agent-framework-a2a` **adaptador** está em versão prévia; o exemplo usa
   o SDK A2A para Python 1.x com seu extra `http-server` e Uvicorn para servir HTTP.
4. Defina `FOUNDRY_PROJECT_ENDPOINT` na raiz `.env`. Se sua implantação de codificação tiver um
   nome personalizado, defina `FOUNDRY_CODING_MODEL` com esse nome; o padrão é `gpt-5-codex`.

---

## 1. Duas formas de os agentes trabalharem juntos

Não existe um único padrão de "multiagente". Escolha o que corresponde ao seu **limite**:

| Padrão | Onde os agentes são executados | Como se conectam | Use quando |
|---------|------------------|------------------|----------|
| **Transferência / Fluxo de trabalho** (Lição 2) | Um processo, uma base de código | Grafo em memória (`HandoffBuilder`, `WorkflowBuilder`) | Você controla todos os agentes e os implanta juntos. |
| **Agente a Agente (A2A)** (esta lição) | Serviços separados, ciclos de vida separados | Protocolo **A2A aberto** por HTTP, descobertos por meio de **Cartões de agente** | Os agentes pertencem a equipes/ou organizações diferentes, escalam de forma independente ou foram escritos em frameworks diferentes. |

A transferência trata do **roteamento dentro de um aplicativo**. O A2A trata da **composição de agentes como
serviços independentes** — o equivalente, para agentes, à mudança de chamadas de função para microsserviços.

A orquestração multiagente personalizada e os pares A2A em rede criados aqui se encaixam no caminho de
**agentes hospedados** no Foundry; os agentes do Microsoft 365 Copilot com **mecanismo personalizado** também oferecem suporte a
cenários de agente a agente.
O ambiente de execução do Microsoft Copilot **(em prévia)** no Foundry pode delegar a subagentes integrados, mas
esse não é o mesmo limite que o dos pares A2A em rede implantados de forma independente.
A ferramenta A2A gerenciada do [Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
é outra forma de **chamar** agentes remotos: `a2a` para o protocolo 1.0 está em disponibilidade geral;
`a2a_preview` para o protocolo 0.3 continua em versão prévia. Aqui, você executa o **servidor e o cliente por conta própria**;
nenhum dos dois é implantado pelo exemplo.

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

> **Eles se compõem.** Um orquestrador criado com `HandoffBuilder` pode ter **agentes A2A remotos**
> como participantes — roteamento no mesmo processo para serviços que, por sua vez, podem ser executados em qualquer lugar.

---

## 2. Os componentes básicos do A2A

O A2A é um **protocolo aberto** (que não é específico da Microsoft), portanto, um agente A2A pode ser consumido pelo Microsoft
Agent Framework, LangGraph, código personalizado ou pela pilha de outra empresa. Quatro conceitos são importantes:

- **Cartão do agente** — um pequeno documento JSON, publicado em
  `/.well-known/agent-card.json`, que anuncia o **nome, a descrição, a URL, a versão,
  as habilidades e os recursos do agente**. É assim que um cliente **descobre** o que um agente remoto pode fazer.
- **Habilidades** — as ações que o agente declara poder realizar (`id`, `name`, `description`, `tags`,
  `examples`). Os clientes (e os modelos) usam essas informações para decidir se devem chamá-lo.
- **Tarefas** — um serviço pode retornar uma mensagem diretamente ou acompanhar uma solicitação como uma **tarefa** (enviada →
  em andamento → concluída/com falha). Este servidor acompanha as tarefas em memória e publica o
  texto transmitido como um **artefato**: a saída que o cliente lê da tarefa concluída.
- **Descoberta** — um cliente que recebe apenas uma URL busca o Cartão do agente e sabe como chamá-lo.

---

## 3. Disponibilizar um agente como serviço A2A — `a2a_server.py`

O lado de **criação/serviço** envolve o assistente de codificação com `A2AExecutor`. Em
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` faz duas coisas. Primeiro, o Cartão do agente
declara `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: o cliente
descobre tanto para onde enviar uma mensagem quanto como codificá-la. Segundo, o servidor monta duas rotas:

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

Observe que o código do agente permanece **inalterado** — `A2AExecutor` adapta seu agente existente ao protocolo.
O `FoundryTextExecutor` do exemplo preserva um detalhe do fluxo de Responses: o
instantâneo do texto **substitui** os fragmentos transmitidos, em vez de acrescentar a resposta uma segunda vez.
O Cartão do agente é o que o torna **detectável** por qualquer cliente A2A.

---

## 4. Consumir um agente remoto — `a2a_client.py`

O lado de **consumo** conecta-se a um agente remoto **por URL**, busca seu Cartão do agente e o chama
exatamente como um agente local. Veja [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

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

Aqui `url` está a URL base do servidor confiável. Passar apenas `url` para `A2AAgent` criaria
um cartão mínimo, em vez de buscar o cartão publicado.

Esse é o propósito do A2A: do ponto de vista de quem faz a chamada, um agente remoto se comporta como qualquer outro
`agent_framework` agente, então você pode inseri-lo em um fluxo de trabalho ou encaminhar a solicitação a ele — embora seja executado
em outro processo, em outra máquina e pertença a outra equipe.

### Execute do início ao fim

Execute estes comandos a partir da **raiz do repositório**, usando o ambiente do curso nos dois terminais.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Você verá a resposta do assistente de codificação chegar pelo protocolo A2A. Abra
`http://localhost:9000/.well-known/agent-card.json` em um navegador para ver o Cartão do agente publicado.
Se a porta 9000 estiver ocupada, altere tanto `A2A_PORT` quanto `A2A_SERVER_URL` em `.env`. Mantenha `A2A_HOST`
no loopback: a demonstração não tem **autenticação**. Interrompa o servidor com Ctrl+C.

**Sem Azure:** execute `python -m unittest discover -s tests -p test_toolbox_a2a.py`. O teste A2A
inicia um servidor em uma porta loopback disponível, descobre o Cartão do agente e envia uma solicitação
JSON-RPC real por meio de `A2AAgent`. Um agente determinístico substitui apenas o agente que usa o modelo.

---

## 5. Considerações empresariais

Transformar agentes em serviços em rede introduz as mesmas preocupações de qualquer sistema distribuído —
além de algumas específicas de IA:

- **Identidade e autenticação.** O Cartão do agente contém `security_schemes` e `security_requirements`
  **descrevem**, mas não impõem a autenticação. Antes da implantação, imponha a autenticação e
  autorize as IDs de tarefa e de contexto de cada solicitante. Os clientes podem anexar credenciais com um
  `auth_interceptor`; use HTTPS e URLs de agentes confiáveis para pares em rede.
- **Governança.** Combine o A2A com a [Caixa de ferramentas da Lição 6](../lesson-6-toolbox/README.md): um agente remoto
  pode ser publicado como uma **ferramenta A2A** dentro de uma caixa de ferramentas governada, para que o RBAC, a injeção de credenciais
  e as políticas de proteção sejam aplicados centralmente.
- **Observabilidade.** Agora, uma solicitação atravessa limites de processos, portanto, propague o rastreamento entre as chamadas.
  Habilite a [Observabilidade do Foundry / OpenTelemetry](../lesson-3-agent-evals/README.md) em **ambos** o
  orquestrador e cada agente remoto para obter um único rastreamento de ponta a ponta.
- **Controle de versão.** O Cartão do agente tem uma `version`. Trate-o como uma API: alterações aditivas são seguras;
  alterar de forma incompatível o contrato de uma habilidade exige uma nova versão e um período de migração para os consumidores.
- **Confiabilidade.** Agentes remotos falham de forma independente. Defina tempos limite (`A2AAgent(timeout=...)`) e
  trate falhas parciais. `InMemoryTaskStore` perde tarefas ao reiniciar; réplicas de produção precisam de
  um armazenamento compartilhado e durável, com verificações de propriedade.
- **Custo.** Um agente remoto pode fazer zero, uma ou várias chamadas ao modelo. A distribuição pode multiplicar o consumo de tokens;
  prefira direcionar a solicitação a **um** agente adequado em vez de transmiti-la a muitos.

Para um agente que deve ser executado mais tarde, conforme um agendamento ou evento, em vez de chamar um par imediatamente, consulte
[Lição 10: rotinas](../lesson-10-routines/README.md) (em prévia).

---

## Exercícios práticos

1. **Adicione um segundo serviço.** Copie `a2a_server.py` para disponibilizar o agente **employee-search** na porta
   9001, com seu próprio Cartão do agente e suas habilidades. Execute os dois e faça um cliente chamar cada um.
2. **Orquestre pares remotos.** Crie um pequeno `HandoffBuilder` (ou roteador simples) cujos participantes
   incluam dois `A2AAgent`s apontando para seus dois serviços. Encaminhe uma consulta ao agente adequado.
3. **Proteja o serviço.** Adicione um `auth_interceptor` ao cliente e exija um token bearer no servidor.
   O que falha se o token estiver ausente? Onde você armazenaria o token em produção?
4. **Transferência vs. A2A.** Escreva dois parágrafos curtos: quando você manteria a
   transferência no mesmo processo da Lição 2 e quando a complexidade adicional do A2A se justifica? Dê um exemplo concreto de cada caso.

---

## Recursos

- [Agentes A2A auto-hospedados — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Recursos de fluxo de trabalho e orquestração multiagente — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [Especificação do protocolo A2A](https://a2a-protocol.org/)
- [SDK A2A para Python (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Conectar a um endpoint A2A do Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Visão geral do Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agentes de prompt no Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Usar o ambiente de execução do Microsoft Copilot com agentes de prompt (em prévia)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anúncio do ambiente de execução do Microsoft Copilot e resiliência de agentes hospedados](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agentes com tecnologia do ambiente de execução do Microsoft Copilot no Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparar agentes declarativos e agentes com mecanismo personalizado para o Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integração do Microsoft Agent Framework com o Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Conectar-se a agentes A2A remotos com o Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Anterior:** [Lição 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido usando o serviço de tradução por IA [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, por favor, esteja ciente de que traduções automatizadas podem conter erros ou imprecisões. O documento original em seu idioma nativo deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas decorrentes do uso desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
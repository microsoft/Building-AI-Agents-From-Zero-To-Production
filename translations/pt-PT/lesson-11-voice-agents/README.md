# Aula 11: Dê voz ao seu agente com agentes de voz do Foundry

> **Estado (verificado no Microsoft Learn em 10 de dezembro de 2026).** Os agentes de voz do Microsoft Foundry **estão
> geralmente disponíveis (GA)**. Algumas funcionalidades associadas ainda estão em **pré-visualização**: agentes de voz GPT-Live
> (`sub_protocol: live`), o `microsoft-realtime-flash-1` modelo, associações SIP, campanhas de telefonia,
> entrega pós-chamada, subagentes inline e WebRTC. Esta aula utiliza apenas o percurso GA e assinala cada funcionalidade em
> . *Pré-visualização* significa que não existe um contrato de nível de serviço, as funcionalidades podem mudar e a Microsoft
> não recomenda a utilização em produção.

> **O que foi validado.** Executado em direto a 10 de dezembro de 2026 num projeto Foundry descartável:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), criando o
> agente de voz gerido e `voice_client.py` com `--text` e `--wav` (saudação, chamada de ferramenta, transcrição e áudio
> de resposta). **Não executado:** `azd deploy` até à conclusão (consulte a última secção), o cliente de microfone, o
> percurso com wrapper alojado e o playground. Os testes offline são executados no CI sem uma conta Azure.

Na [Aula 2](../lesson-2-agent-development/README.md) criou agentes de texto. Muitos utilizadores reais não
querem escrever: querem falar, sem usar as mãos, e ouvir uma resposta em menos de um segundo. Um **agente de voz**
faz exatamente isso. Nesta aula, cria um com um único `azd` comando, implementa-o e mantém uma
conversa com ele a partir de Python **sem microfone**.

## O que vai aprender

- Em que difere um agente de voz dos agentes de texto que criou anteriormente.
- As duas formas de executar um: **gerido** (o Foundry aloja tudo) ou um **wrapper alojado** (o seu código
  gera as respostas).
- O que fazem as definições do modelo em tempo real, da voz, da deteção de turnos e da transcrição.
- Como um cliente se liga através de um WebSocket e a ordem dos eventos que verá numa conversa.
- Como testar com texto escrito ou um ficheiro de áudio gravado e, (opcionalmente,) com um microfone.
- Noções básicas de latência, custo, região e segurança.

## Pré-requisitos

1. [Aula 2](../lesson-2-agent-development/README.md) (sabe o que são um agente, instruções e uma ferramenta).
2. Um projeto do Microsoft Foundry numa região onde os agentes de voz estão disponíveis (consulte
   [regiões suportadas](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   e a página **Modelos** do seu projeto).
3. A função **Utilizador do Foundry** no projeto (permite criar e invocar agentes).
4. Azure CLI com sessão iniciada (`az login`), **Azure Developer CLI (`azd`) 1.37.0 ou posterior** com a
   `azure.ai.agents` extensão **1.0.0 ou posterior** (a aula foi executada com azd 1.40.2 e extensão 1.3.1), e
   **Python 3.12 ou posterior**.
5. **Nota sobre custos.** Os agentes de voz são cobrados pela entrada e saída do modelo em tempo real, (tokens de áudio), reconhecimento de fala para a transcrição e quaisquer funcionalidades de telefone ou avatar que adicionar. Uma conversa de teste curta
   custa cêntimos; deixar uma sessão aberta não. Consulte
   Preços de agentes baseados em voz
   [Preços de agentes baseados em voz](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

Configure o Python a partir da pasta da aula:

```powershell
cd lesson-11-voice-agents
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

```bash
cd lesson-11-voice-agents
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## 1. Agente de voz ou agente de texto?

Um **agente de voz** é um agente do Foundry cujo runtime é uma sessão ativa de **fala para fala** em vez de um
pedido e resposta. O áudio flui em ambas as direções através de uma única ligação aberta. O Foundry executa a
sessão através do **Voice Live**, o serviço que trata do reconhecimento de fala, **gestão de turnos** ((saber
quando deixou de falar), do modelo e da síntese de fala.

| | Agente de texto (Aula 2) | Agente de voz |
|---|---|---|
| Entrada e saída | Texto, um pedido e uma resposta | Áudio em fluxo contínuo em ambas as direções (o texto também funciona) |
| Ligação | HTTPS (API de Respostas) | Um WebSocket por conversa |
| Quem decide quando termina um turno | Você (envia uma mensagem) | O serviço (deteção de turnos) |
| O utilizador pode interromper? | Não | Sim (interrupção) |
| Testar com `azd ai agent invoke` | Sim | **Não.** Não é um cliente de voz. Utilize o playground ou um cliente Voice Live, como o desta aula |
| Modo de interação | Alterável | **Fixo no momento da criação.** Para mudar, crie outro agente |

Existem duas **arquiteturas** . O serviço escolhe uma com base no modelo selecionado:

| Arquitetura | Fluxo | Escolha-a quando |
|---|---|---|
| **Fala para fala nativa** (modelo em tempo real) | áudio de entrada, modelo, áudio de saída | Pretende a conversa mais natural e com menor latência. Esta aula utiliza-a |
| **Em cascata** | reconhecimento de fala, modelo de texto, síntese de fala | Precisa de um modelo de texto, controlo total da transcrição ou das vozes do Azure e aceita maior latência |

## 2. Wrapper gerido ou alojado?

| Opção | Onde é executada a sua lógica | Estado | Utilize quando |
|---|---|---|---|
| **Agente de voz gerido** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Sem código, sem contentor, **sem implementação de modelo própria** | GA | As instruções e ferramentas são suficientes. **Esta aula** |
| Agente de voz gerido com modelo próprio (`modelType: self_deployed`) | Foundry, numa implementação criada por si | GA | Tem de utilizar a sua própria implementação (quota, conformidade, modelo de texto em cascata) |
| **Wrapper de voz alojado** (`conversationEngine: { type: hosted_agent }`) | O seu agente alojado ([Aula 4](../lesson-4-agentdeployment/README.md)) gera o texto da resposta; um wrapper de voz adiciona fala | Consulte o artigo do Learn: algumas partes estão marcadas como pré-visualização | A sua lógica precisa de código personalizado, como uma framework ou acesso a dados privados |

Ambas as opções geridas proporcionam a mesma experiência de cliente. O wrapper alojado adiciona dois serviços numa
`azure.yaml` (o destino alojado e um wrapper de voz que aponta para ele com `conversationEngine`). Esta aula
não o implementa; comece pelo
[tutorial do Learn](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Definições que moldam uma conversa

| Definição | O que faz | Nesta aula |
|---|---|---|
| **Modelo** (`model.id`) | O modelo de fala em tempo real. Com `modelType: managed`, o **serviço** aloja-o | `gpt-realtime-2.1` |
| **Voz** (`voice`, ou `audio.output.voice`) | O som do agente. Vozes padrão do Azure, como `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Deteção de turnos** (`audio.input.turnDetection`) | Quando o interlocutor terminou de falar. Ativada por predefinição. Os tipos incluem `server_vad` (baseada no silêncio), `semantic_vad` e os tipos semânticos do Azure | Predefinição |
| **Transcrição** (`audio.input.transcription`) | Texto do que o interlocutor disse, para registos e apresentação. Um *nome* de modelo, como `azure-speech`, não uma implementação | Predefinição |
| **Saudação** (`greeting`) | O que o agente diz quando uma sessão começa | Um modelo |
| **Instruções** | As instruções de voz são breves: personalidade, contexto («numa chamada»), tom, objetivo, limites de segurança | Consulte `azure.yaml` |
| **Ferramentas** (`tools`) | Funções que o agente pode invocar. O seu cliente executa uma `function` ferramenta e devolve o resultado | `get_onboarding_checklist` |
| **Formato de áudio** | PCM mono, 24 kHz, 16 bits, por predefinição | Igual |

Abra `azure.yaml` nesta pasta. Tudo o que definir acima é um único bloco de serviço, sem código.
O Learn indica a lista completa de campos avançados
[Configurar um agente de voz](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Escolha o modelo com o calendário de descontinuação aberto.** Os modelos em tempo real têm um calendário de
> descontinuação publicado. Em 10 de dezembro de 2026, o Learn indicava `gpt-realtime` (2025-08-28) com descontinuação a 2 de março de 2027 (substituição
> `gpt-realtime-2.1`), `gpt-realtime-mini` a 15 de junho de 2027 (substituição `gpt-realtime-2.1-mini`) e
> `gpt-live-1` a 10 de setembro de 2027 (substituição `gpt-live-1.1`). O `azd` tópico de ajuda continua a apresentar
> `gpt-realtime` como predefinição, pelo que esta aula define `gpt-realtime-2.1` explicitamente. Consulte o
> [calendário de descontinuação de modelos](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> antes de criar. A política do curso de `gpt-5.1` para agentes de texto não se aplica aos modelos em tempo real. São
> famílias de modelos distintas, com datas próprias.

## 4. Criar e implementar o agente de voz

`azd ai agent init --kind prompt-voice` cria o manifesto por si. Este repositório já inclui o
resultado com as instruções, saudação e ferramenta do Dev Buddy, pelo que pode ignorar `init` e utilizar `azure.yaml` tal como está.
Para ver o que `init` gera, execute-o numa pasta temporária vazia:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

O comando escreve `kind: prompt-voice`, `modelType: managed`, `model.id` e `voice`. A `--voice`
opção **novos** agentes de voz: para alterar uma voz mais tarde, edite `azure.yaml`. Tenha em atenção que `init` num
projeto existente também escreve o ponto final do projeto em `azure.yaml`. Não submeta esse ficheiro com o seu ponto final
real.

Para implementar o agente desta aula, copie `azure.yaml` para uma pasta vazia e, em seguida, execute `azd ai agent init`
e escolha o seu projeto ou indique um projeto que já tenha. Os passos abaixo pressupõem que está numa pasta
cujo `azure.yaml` define o `dev-onboarding-voice` serviço e um ambiente azd:

```powershell
azd provision
azd deploy dev-onboarding-voice
azd ai agent show dev-onboarding-voice --output json
azd ai agent endpoint show dev-onboarding-voice --output json
```

```bash
azd provision
azd deploy dev-onboarding-voice
azd ai agent show dev-onboarding-voice --output json
azd ai agent endpoint show dev-onboarding-voice --output json
```

`azd provision` só é necessária quando o projeto ainda não existe; se reutilizar um projeto existente,
ignore-a. No resultado do ponto final, procure `endpoints.voice` com terminação em `/endpoint/protocols/voice?api-version=v1`.
Esse é o endereço WebSocket do protocolo de voz.

## 5. Ligar a partir de Python sem microfone

`voice_client.py` abre um WebSocket Voice Live para o seu agente através do SDK do Foundry
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) e da sua própria sessão iniciada
(`DefaultAzureCredential`). Só precisa do ponto final do projeto e do nome do agente:

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:VOICE_AGENT_NAME = "dev-onboarding-voice"
python voice_client.py --text "What should I do on day two?" --save-audio reply.wav
```

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export VOICE_AGENT_NAME="dev-onboarding-voice"
python voice_client.py --text "What should I do on day two?" --save-audio reply.wav
```

O cliente apresenta a saudação, processa a sua pergunta, responde localmente a qualquer chamada de ferramenta e apresenta a transcrição,
a quantidade de áudio recebida, o tempo até ao primeiro áudio e os tipos de eventos recebidos. Para o fazer ouvir uma
pergunta como se fosse proveniente de um microfone, passe um ficheiro WAV mono de 24 kHz e 16 bits com `--wav question.wav`; o cliente
transmite-o à velocidade em tempo real, seguido de um segundo de silêncio para que a deteção de turnos perceba que parou.

### O fluxo de eventos

Não precisa de memorizar o protocolo, mas conhecer a ordem ajuda a depurar:

| Passo | Evento (do servidor para o cliente, salvo indicação em contrário) | Significado |
|---|---|---|
| 1 | `session.created`, `session.updated` | A sessão foi iniciada com as definições do agente |
| 2 | `response.created`, seguido de `response.output_audio.delta` e `response.output_audio_transcript.*` | A saudação é reproduzida |
| 3 | `conversation.item.create` e `response.create` (do cliente para o servidor) | Envia um turno de texto. Com áudio, envia `input_audio_buffer.append` em vez disso |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | A deteção de turnos detetou o início e o fim da sua fala (apenas áudio) |
| 5 | `conversation.item.input_audio_transcription.completed` | O texto do que disse |
| 6 | `response.function_call_arguments.done` | O agente pretende utilizar a sua ferramenta. Responda com um `function_call_output` elemento e `response.create` |
| 7 | `response.output_audio.delta` (vários), `response.output_audio_transcript.done` | A resposta falada, em pequenos segmentos reproduzidos à medida que chegam |
| 8 | `response.done` | O turno terminou. `status` é `completed`, ou indica por que motivo |

Tudo é texto JSON numa única ligação WebSocket; o áudio é base64 dentro de `delta`.
os mesmos eventos, motivo pelo qual o SDK os expõe como objetos tipados.

## 6. Opcional: usar um microfone

`voice_mic.py` transmite o áudio do microfone para o agente e reproduz a resposta, com interrupção da reprodução (quando fala,
o áudio em fila é descartado). Use auscultadores para que o agente não se ouça a si próprio.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Este passo é **opcional e não foi validado** neste curso: a máquina de teste não tinha hardware de áudio. Se
> se comportar de forma inesperada, teste o mesmo agente no ambiente de testes do portal do Foundry (**Criar > Agentes >** o seu agente **> Abrir
> no ambiente de testes**) para distinguir um problema do cliente de um problema do agente.

## 7. Latência, custo, regiões e segurança

- **Latência.** Uma conversa natural precisa de áudio inicial bem abaixo de um segundo. O cliente apresenta
  *tempo até ao primeiro áudio*. As chamadas de ferramentas aumentam esse tempo, por isso mantenha as ferramentas rápidas e use uma resposta intermédia (breve
  «um momento») para as mais lentas. Uma arquitetura em cascata acrescenta um salto por etapa.
- **Custo.** Os custos dependem dos tokens de áudio e dos serviços de voz, pelo que até uma sessão longa e silenciosa continua a
  ter custos. Feche as sessões de que já não precisa. O `response.done` evento pode incluir um custo estimado que
  o cliente apresenta. Considere-o uma estimativa, não uma fatura.
- **Regiões e modelos.** A disponibilidade depende da região do projeto, do modelo, da voz e da subscrição.
  Consulte a página **Modelos** do portal, não apenas esta lição.
- **Segurança.** A aplicação Python inicia sessão com
  a sua identidade do Microsoft Entra ID. Uma aplicação de browser deve obter uma credencial de curta duração a partir do **seu próprio
  back-end**, que detém a identidade e a função Utilizador do Foundry. Não registe áudio completo nem transcrições: uma
  voz pode identificar uma pessoa, razão pela qual `.gitignore` exclui `*.wav`.
- **Proteções.** Indique nas instruções que o agente não deve pedir palavras-passe nem tokens, tal como fazem as instruções desta
  lição, e adicione uma política de segurança de conteúdo, como na [Lição 5](../lesson-5-hosted-agents-production/README.md).

## 8. Limpeza

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Adicione `--force` porque um agente com sessões ativas ou recentes não será eliminado de outra forma. Elimine os ficheiros locais
`reply.wav` Se `azd` criou um projeto dedicado para si, `azd down` remove o **recurso
inteiro**: nunca o execute num projeto que partilha.

## Resolução de problemas

| Sintoma | Causa | Solução |
|---|---|---|
| `azd ai agent invoke` indica que não consegue iniciar uma conversa por voz | Os agentes de voz não são agentes de texto | Use `voice_client.py` ou o ambiente de testes |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | A variável está em falta | Defina-a como o ponto final do projeto (com `/api/projects/<project>`) |
| `Could not get an access token` | Não tem sessão iniciada | Execute `az login` |
| `403` ou ocorre um erro de permissões ao ligar-se | Função em falta | Peça **Utilizador do Foundry** no projeto |
| O modelo ou a voz são rejeitados durante a implementação | Não disponível na sua região | Escolha outro modelo ou voz na página **Modelos** do portal, ou noutra região |
| `needs 24 kHz, 16-bit, mono PCM` | Formato WAV incorreto | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| O agente termina sem áudio | Modalidade de saída de áudio removida | Mantenha `outputModalities` como predefinição ou inclua `audio` |
| Não há transcrição do que disse | Transcrição desativada | Defina `audio.input.transcription.model` como `azure-speech` |
| O agente continua a responder a si próprio | Os altifalantes captam o som no microfone | Use auscultadores |
| `Timed out waiting for the agent` | Ferramenta lenta ou falta de capacidade | Aumente `--timeout`, verifique a ferramenta |

## O que foi validado

Testado em direto, com `azure-ai-projects` 2.11.0 e o modelo gerido `gpt-realtime-2.1` (não foi necessário nenhum modelo
nem qualquer implementação própria):

- **`azd ai agent init`** com `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  produziu a estrutura do manifesto utilizada aqui (`modelType: managed`, `model.id`, de nível superior `voice`)Escreve
  o ponto final real do projeto no ficheiro gerado `azure.yaml`, por isso não submeta esse ficheiro ao controlo de versões.
- **`azd deploy`** aceitou o manifesto e chegou a «Deploying voice agent», mas, na máquina de teste,
  falhou três vezes com `AzureDeveloperCLICredential: exit status 1`: um pedido de `az` token excedeu
  o curto tempo limite de início de sessão do azd. Em vez disso, criámos a mesma versão do agente com o SDK Python
  (`agents.create_version` com o mesmo modelo, instruções, saudação e ferramenta). Se vir este erro,
  aqueça previamente com `az account get-access-token`, e tente novamente. Este curso não confirmou uma implementação limpa com azd.
- **`--text "What should I do on day two?"`**: a saudação chegou em formato de áudio (cerca de 9 s), o agente chamou
  `get_onboarding_checklist` com `{"day": 2}`, leu os três itens de volta e transmitiu cerca de 14 s de áudio
  com uma transcrição. O tempo até ao primeiro áudio foi de 0,78 s, incluindo a chamada à ferramenta. Cerca de 120 eventos, sobretudo
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` e `response.output_item.added`. O serviço indicou cerca de
  0,013 USD por interação (uma estimativa).
- **`--wav`** com um ficheiro mono de 24 kHz transmitido em tempo real: o agente respondeu e chamou a ferramenta
  (primeiro áudio aos 1,5 s), mas o cliente apresentou `Heard: (nothing)`, pelo que não foi devolvida nenhuma transcrição da entrada
  nessa execução. Considere não confirmada a transcrição da sua própria fala.
- Limpeza: o agente foi eliminado com force e uma listagem posterior não mostrou nenhum agente restante.

## Fontes

- [Guia de início rápido: criar um agente de prompt baseado em voz](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Configurar um agente de voz](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agentes no Microsoft Foundry (agentes de voz, funcionalidades GA e de pré-visualização)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Implementar um agente de voz alojado](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Preços dos agentes baseados em voz](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Regiões e limites suportados](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Calendário de descontinuação de modelos](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Próximos passos

- Voltar a [Lição 2: criar agentes](../lesson-2-agent-development/README.md).
- Em seguida, [Lição 12: monitorizar agentes em produção](../lesson-12-production-monitoring/README.md). Os gráficos de voz
  como os da latência da ligação requerem o Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido utilizando o serviço de tradução automática [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, esteja ciente de que traduções automáticas podem conter erros ou imprecisões. O documento original na sua língua nativa deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas resultantes da utilização desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
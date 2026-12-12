# Lição 11: Dê voz ao seu agente com agentes de voz do Foundry

> **Estado (verificado com o Microsoft Learn em 10 de dezembro de 2026).** Os **agentes de voz do Microsoft Foundry estão
> geralmente disponíveis (GA)**. Alguns componentes relacionados ainda estão em **pré-visualização**: agentes de voz GPT-Live
> (`sub_protocol: live`), o `microsoft-realtime-flash-1` modelo, associações SIP, campanhas de telefonia,
> entrega pós-chamada, subagentes inline e WebRTC. Esta lição usa apenas o percurso GA e identifica todos os componentes em
> pré-visualização. *Pré-visualização* significa que não existe um contrato de nível de serviço, as funcionalidades podem mudar e a Microsoft
> não o recomenda para produção.

> **O que foi validado.** Executado em direto a 10 de dezembro de 2026 num projeto Foundry descartável:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), criação do agente de voz gerido, e
> com `voice_client.py` e `--text` e `--wav` (saudação, chamada de ferramenta, transcrição e áudio
> de volta). **Não executado:** `azd deploy` até ao fim (consulte a última secção), o cliente de microfone, o
> percurso com wrapper alojado e o ambiente de teste. Os testes offline são executados no CI sem uma conta do Azure.

Na [Lição 2](../lesson-2-agent-development/README.md) criou agentes de texto. Muitos utilizadores reais não
querem escrever: querem falar, com as mãos livres, e ouvir uma resposta em menos de um segundo. Um **agente de voz**
faz exatamente isso. Nesta lição, cria um com um único `azd` comando, implementa-o e mantém uma
conversa com ele a partir de Python **sem microfone**.

## O que vai aprender

- Em que difere um agente de voz dos agentes de texto que criou anteriormente.
- As duas formas de executar um: **gerido** (o Foundry aloja tudo) ou um **wrapper alojado** (o seu código
  gera as respostas).
- O que fazem as definições do modelo em tempo real, da voz, da deteção de turnos e da transcrição.
- Como um cliente se liga através de um WebSocket e a ordem dos eventos que vê numa conversa.
- Como testar com texto escrito ou um ficheiro de áudio gravado e (opcionalmente) com um microfone.
- Noções básicas sobre latência, custo, região e segurança.

## Pré-requisitos

1. [Lição 2](../lesson-2-agent-development/README.md) (sabe o que são um agente, instruções e uma ferramenta).
2. Um projeto Microsoft Foundry numa região onde os agentes de voz estão disponíveis (consulte
   [as regiões suportadas](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   e a página **Modelos** do seu projeto).
3. A função **Utilizador do Foundry** no projeto (permite-lhe criar e chamar agentes).
4. Sessão iniciada na CLI do Azure (`az login`), **Azure Developer CLI (`azd`) 1.37.0 ou posterior** com a extensão
   `azure.ai.agents` extension **1.0.0 ou posterior** (a lição foi executada com azd 1.40.2 e a extensão 1.3.1), e
   **Python 3.12 ou posterior**.
5. **Nota sobre os custos.** Os agentes de voz são faturados com base nos tokens de entrada e saída do modelo em tempo real (de áudio), no reconhecimento
   de voz para a transcrição e em quaisquer funcionalidades de telefone ou avatar que adicionar. Uma conversa de teste curta
   custa cêntimos; deixar uma sessão aberta não. Consulte
   [Preços dos agentes baseados em voz](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

Configure o Python a partir da pasta da lição:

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

Um **agente de voz** é um agente do Foundry cujo runtime é uma sessão em direto de **voz para voz** em vez de um pedido e uma resposta. O áudio flui em ambas as direções através de uma única ligação aberta. O Foundry executa a
sessão através do
Voice Live **o serviço que trata do reconhecimento de voz, da**, gestão de turnos **e da identificação** (do momento
em que deixou de falar), do modelo e da síntese de voz.

| | Agente de texto (Lição 2) | Agente de voz |
|---|---|---|
| Entrada e saída | Texto, um pedido e uma resposta | Áudio em fluxo contínuo nas duas direções (o texto também funciona) |
| Ligação | HTTPS (API de Respostas) | Um WebSocket por conversa |
| Quem decide quando termina um turno | Você (envia uma mensagem) | O serviço (deteção de turnos) |
| O utilizador pode interromper? | Não | Sim (interrupção) |
| Testar com `azd ai agent invoke` | Sim | **Não.** Não é um cliente de voz. Use o ambiente de teste ou um cliente Voice Live, como o desta lição |
| Modo de interação | Pode ser alterado | **Fixo na criação.** Para mudar, crie outro agente |

Existem **arquiteturas** duas. O serviço escolhe uma com base no modelo que selecionar:

| Arquitetura | Fluxo | Escolha quando |
|---|---|---|
| **Voz para voz nativa** (modelo em tempo real) | entrada de áudio, modelo, saída de áudio | Pretende a conversa mais natural e com menor latência. Esta lição utiliza-a |
| **Em cascata** | reconhecimento de voz, modelo de texto, síntese de voz | Precisa de um modelo de texto, de controlo total sobre a transcrição ou as vozes do Azure e aceita maior latência |

## 2. Wrapper gerido ou alojado?

| Opção | O que executa a sua lógica | Estado | Utilize quando |
|---|---|---|---|
| **Agente de voz gerido** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Sem código, sem contentor, **sem implementação de modelo própria** | GA | As instruções e as ferramentas são suficientes. **Esta lição** |
| Agente de voz gerido com o seu próprio modelo (`modelType: self_deployed`) | Foundry, numa implementação criada por si | GA | Tem de utilizar a sua própria implementação (quota, conformidade, um modelo de texto em cascata) |
| **Wrapper de voz alojado** (`conversationEngine: { type: hosted_agent }`) | O seu agente alojado ([Lição 4](../lesson-4-agentdeployment/README.md)) gera o texto da resposta; um wrapper de voz adiciona a voz | Consulte o artigo do Learn: algumas partes estão marcadas como pré-visualização | A sua lógica precisa de código personalizado, como uma framework ou acesso a dados privados |

As duas opções geridas proporcionam a mesma experiência ao cliente. O wrapper alojado adiciona dois serviços num só
`azure.yaml` (o destino alojado e um wrapper de voz que aponta para ele com `conversationEngine`). Esta lição
não o implementa; comece pelo
[tutorial do Learn](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. As definições que moldam uma conversa

| Definição | O que faz | Nesta lição |
|---|---|---|
| **Modelo** (`model.id`) | O modelo de voz em tempo real. Com `modelType: managed`, o **serviço** aloja-o | `gpt-realtime-2.1` |
| **Voz** (`voice`, ou `audio.output.voice`) | O som do agente. Vozes padrão do Azure, como `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Deteção de turnos** (`audio.input.turnDetection`) | Quando o interlocutor terminou de falar. Ativada por predefinição. Os tipos incluem `server_vad` (com base no silêncio), `semantic_vad` e os tipos semânticos do Azure | Predefinição |
| **Transcrição** (`audio.input.transcription`) | Texto do que o interlocutor disse, para registos e apresentação. Um *nome* de modelo, como `azure-speech`, não uma implementação | Predefinição |
| **Saudação** (`greeting`) | O que o agente diz quando uma sessão começa | Um modelo |
| **Instruções** | Os pedidos de voz são curtos: personalidade, ambiente («numa chamada»), tom, objetivo e limites de segurança | Consulte `azure.yaml` |
| **Ferramentas** (`tools`) | Funções que o agente pode chamar. O seu cliente executa uma `function` ferramenta e devolve o resultado | `get_onboarding_checklist` |
| **Formato de áudio** | PCM mono, 24 kHz, 16 bits, por predefinição | Igual |

Abra `azure.yaml` nesta pasta. Tudo o que definiu acima corresponde a um bloco de serviço, sem código.
O Learn apresenta a lista completa dos campos avançados
[Configurar um agente de voz](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Escolha o modelo com o calendário de descontinuação aberto.** Os modelos em tempo real são descontinuados de acordo com um
> calendário publicado. A 10 de dezembro de 2026, o Learn indicava que `gpt-realtime` (2025-08-28) seria descontinuado a 2 de março de 2027 (substituição
> `gpt-realtime-2.1`), `gpt-realtime-mini` a 15 de junho de 2027 (substituição `gpt-realtime-2.1-mini`) e
> `gpt-live-1` a 10 de setembro de 2027 (substituição `gpt-live-1.1`). A `azd` documentação de ajuda continua a apresentar
> `gpt-realtime` como predefinição, por isso esta lição define `gpt-realtime-2.1` explicitamente. Consulte o
> [calendário de descontinuação dos modelos](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> antes de começar. A política do curso de `gpt-5.1` para agentes de texto não se aplica aos modelos em tempo real. São
> famílias de modelos separadas, com datas próprias.

## 4. Criar e implementar o agente de voz

`azd ai agent init --kind prompt-voice` cria o manifesto por si. Este repositório já inclui o
resultado com as instruções, a saudação e a ferramenta do Dev Buddy, pelo que pode ignorar `init` e utilizar `azure.yaml` tal como está.
Para ver o que `init` gera, execute-o numa pasta temporária vazia:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

O comando escreve `kind: prompt-voice`, `modelType: managed`, `model.id` e `voice`. O `--voice`
sinalizador só se aplica a agentes de voz **novos** : para alterar uma voz mais tarde, edite `azure.yaml`. Tenha em atenção que `init` num
projeto existente também escreve o ponto final do projeto em `azure.yaml`. Não submeta esse ficheiro com o seu ponto final real
incluído.

Para implementar o agente desta lição, copie `azure.yaml` para uma pasta vazia e, em seguida, execute `azd ai agent init`
e escolha o seu projeto, ou indique um projeto que já tenha. Os passos abaixo pressupõem que está numa
pasta cujo ficheiro `azure.yaml` define o `dev-onboarding-voice` serviço e um ambiente azd:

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

`azd provision` só é necessário se o projeto ainda não existir; se reutilizar um projeto existente,
ignore-o. Na saída do ponto final, procure `endpoints.voice` terminado em `/endpoint/protocols/voice?api-version=v1`.
Esse é o endereço WebSocket do protocolo de voz.

## 5. Ligar a partir do Python sem um microfone

`voice_client.py` abre um WebSocket Voice Live para o seu agente através do SDK do Foundry
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) e da sua própria autenticação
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

O cliente apresenta a saudação, faz a pergunta, responde localmente a qualquer chamada de ferramenta e apresenta a transcrição,
a quantidade de áudio recebida, o tempo até ao primeiro áudio e os tipos de eventos recebidos. Para o cliente ouvir uma
pergunta como se fosse feita através de um microfone, passe um ficheiro WAV mono de 24 kHz e 16 bits com `--wav question.wav`; o cliente
transmite-o à velocidade em tempo real, seguido de um segundo de silêncio para que a deteção de turnos detete que deixou de falar.

### O fluxo de eventos

Não precisa de memorizar o protocolo, mas conhecer a ordem ajuda a depurar:

| Passo | Evento (do servidor para o cliente, salvo indicação em contrário) | Significado |
|---|---|---|
| 1 | `session.created`, `session.updated` | A sessão foi aberta com as definições do seu agente |
| 2 | `response.created`, depois `response.output_audio.delta` e `response.output_audio_transcript.*` | A saudação é reproduzida |
| 3 | `conversation.item.create` e `response.create` (do cliente para o servidor) | Envia um turno escrito. Com áudio, envia `input_audio_buffer.append` em vez disso |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | A deteção de turnos detetou o início e o fim da fala (apenas áudio) |
| 5 | `conversation.item.input_audio_transcription.completed` | O texto do que disse |
| 6 | `response.function_call_arguments.done` | O agente pretende utilizar a sua ferramenta. Responde com um item `function_call_output` e um `response.create` |
| 7 | `response.output_audio.delta` (vários), `response.output_audio_transcript.done` | A resposta falada, em pequenos segmentos reproduzidos à medida que chegam |
| 8 | `response.done` | O turno terminou. `status` é `completed`, ou indica o motivo |

Tudo é texto JSON num único WebSocket; o áudio é base64 dentro de `delta`. Num browser, utilizaria
os mesmos eventos, razão pela qual o SDK os expõe como objetos tipados.

## 6. Opcional: utilizar um microfone

`voice_mic.py` transmite o áudio do microfone para o agente e reproduz a resposta, permitindo interrompê-la (quando fala,
o áudio em fila é descartado). Utilize auscultadores para que o agente não se ouça a si próprio.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Este passo é **opcional e não foi validado** neste curso: a máquina de teste não tinha equipamento de áudio. Se
> não funcionar corretamente, teste o mesmo agente no ambiente de teste do portal Foundry (**Criar > Agentes >** o seu agente **> Abrir
> no ambiente de teste**) para distinguir um problema do cliente de um problema do agente.

## 7. Latência, custo, regiões e segurança

- **Latência.** Uma conversa natural precisa de receber o primeiro áudio em bem menos de um segundo. O cliente apresenta
  *o tempo até ao primeiro áudio*. As chamadas a ferramentas aumentam esse tempo, por isso mantenha as ferramentas rápidas e utilize uma resposta intermédia (uma breve
  «um momento») para as mais lentas. Uma arquitetura em cascata acrescenta uma etapa por fase.
- **Custo.** Os custos dependem dos tokens de áudio e dos serviços de voz, por isso até uma sessão longa e silenciosa
  tem custos. Feche as sessões de que já não precisa. O `response.done` evento pode incluir um custo estimado que
  o cliente apresenta. Considere-o uma estimativa, não uma fatura.
- **Regiões e modelos.** A disponibilidade depende da região do projeto, do modelo, da voz e da subscrição.
  Consulte a página **Modelos** do portal, não apenas esta lição.
- **Segurança.** Nunca inclua chaves ou tokens numa página Web ou numa aplicação móvel. O cliente Python inicia sessão com
  a sua identidade do Microsoft Entra ID. Uma aplicação de browser deve obter uma credencial de curta duração a partir do **seu próprio
  back-end**, que detém a identidade e a função Foundry User. Não registe áudio nem transcrições completas: uma
  voz pode identificar uma pessoa, razão pela qual `.gitignore` exclui `*.wav`.
- **Proteções.** Indique nas instruções que o agente não deve pedir palavras-passe nem tokens, tal como acontece nas instruções desta
  lição, e adicione uma política de segurança de conteúdos, como na [Lição 5](../lesson-5-hosted-agents-production/README.md).

## 8. Limpeza

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Adicione `--force` porque, caso contrário, um agente com sessões ativas ou recentes não será eliminado. Elimine os ficheiros
`reply.wav` locais. Se `azd` tiver criado um projeto dedicado para si, `azd down` elimina o **grupo de recursos
inteiro**: nunca o execute num projeto que partilhe.

## Resolução de problemas

| Sintoma | Causa | Solução |
|---|---|---|
| `azd ai agent invoke` indica que não consegue iniciar uma conversa por voz | Os agentes de voz não são agentes de texto | Utilize `voice_client.py` ou o ambiente de teste |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | A variável não está definida | Defina-a como o ponto final do projeto (com `/api/projects/<project>`) |
| `Could not get an access token` | Não tem sessão iniciada | Execute `az login` |
| `403` ou ocorre um erro de permissões ao ligar | Função em falta | Peça a função **Foundry User** no projeto |
| O modelo ou a voz são rejeitados durante a implementação | Não disponível na sua região | Escolha outro modelo ou outra voz na página **Modelos** do portal, ou escolha outra região |
| `needs 24 kHz, 16-bit, mono PCM` | Formato WAV incorreto | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| O agente termina sem áudio | Modalidade de saída de áudio removida | Mantenha `outputModalities` como predefinição ou inclua `audio` |
| Não há transcrição do que disse | Transcrição desativada | Defina `audio.input.transcription.model` como `azure-speech` |
| O agente continua a responder a si próprio | O som das colunas é captado pelo microfone | Utilize auscultadores |
| `Timed out waiting for the agent` | Ferramenta lenta ou falta de capacidade | Aumente `--timeout`, verifique a ferramenta |

## O que foi validado

Testado em direto, com `azure-ai-projects` 2.11.0 e o modelo gerido `gpt-realtime-2.1` (não foi necessário implementar um modelo
próprio):

- **`azd ai agent init`** com `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  produziu a estrutura do manifesto utilizada aqui (`modelType: managed`, `model.id`, de nível superior `voice`)Grava
  o ponto final real do seu projeto no ficheiro gerado `azure.yaml`, por isso não submeta esse ficheiro para controlo de versões.
- **`azd deploy`** aceitou o manifesto e chegou a «A implementar agente de voz», mas, na máquina de teste,
  falhou três vezes com `AzureDeveloperCLICredential: exit status 1`: um pedido de token `az` demorado excedeu
  o curto tempo limite de início de sessão do azd. Criámos a mesma versão do agente com o SDK Python, em vez disso,
  (`agents.create_version` com o mesmo modelo, as mesmas instruções, a mesma saudação e a mesma ferramenta). Se vir este erro,
  prepare com `az account get-access-token`, e tente novamente. Este curso não confirmou uma implementação limpa com azd.
- **`--text "What should I do on day two?"`**: a saudação chegou em áudio (cerca de 9 s)o agente chamou
  `get_onboarding_checklist` com `{"day": 2}`, leu os três itens e transmitiu cerca de 14 s de áudio
  com uma transcrição. O tempo até ao primeiro áudio foi de 0,78 s, incluindo a chamada à ferramenta. Cerca de 120 eventos, principalmente
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` e `response.output_item.added`. O serviço indicou cerca de
  0,013 USD para a interação (uma estimativa).
- **`--wav`** com um ficheiro mono de 24 kHz transmitido em tempo real: o agente respondeu e chamou a ferramenta
  (primeiro áudio aos 1,5 s), mas o cliente apresentou `Heard: (nothing)`, pelo que não foi devolvida nenhuma transcrição da entrada
  nessa execução. Considere não confirmada a transcrição da sua própria fala.
- Limpeza: o agente foi eliminado com a opção force e uma listagem posterior confirmou que já não havia nenhum.

## Fontes

- [Início rápido: criar um agente de pedidos baseado em voz](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Configurar um agente de voz](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agentes no Microsoft Foundry (agentes de voz, funcionalidades geralmente disponíveis e em pré-visualização)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Implementar um agente de voz alojado](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Preços dos agentes baseados em voz](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Regiões e limites suportados](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Calendário de descontinuação de modelos](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Passos seguintes

- Voltar a [Lição 2: criar agentes](../lesson-2-agent-development/README.md).
- A seguir, [Lição 12: monitorizar agentes em produção](../lesson-12-production-monitoring/README.md). Os gráficos de voz
  como a latência de ligação necessitam do Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido utilizando o serviço de tradução automática [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, esteja ciente de que traduções automáticas podem conter erros ou imprecisões. O documento original na sua língua nativa deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas resultantes da utilização desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
# Lição 11: dê voz ao seu agente com agentes de voz do Foundry

> **Status (verificado no Microsoft Learn em 10 de dezembro de 2026).** Os agentes de voz do Microsoft Foundry **estão
> disponíveis em geral (GA)**. Alguns recursos relacionados ainda estão em **versão prévia**: agentes de voz GPT-Live
> (`sub_protocol: live`), o `microsoft-realtime-flash-1` modelo, associações SIP, campanhas de telefonia,
> entrega pós-chamada, subagentes em linha e WebRTC. Esta lição usa apenas o caminho GA e identifica todos os recursos de
> versão prévia. *Versão prévia* significa que não há contrato de nível de serviço, os recursos podem mudar e a Microsoft
> não recomenda o uso em produção.

> **O que foi validado.** Executado ao vivo em 10 de dezembro de 2026 em um projeto descartável do Foundry:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), criando o
> agente de voz gerenciado, e `voice_client.py` com `--text` e `--wav` (saudação, chamada de ferramenta, transcrição e áudio
> de retorno). **Não executado:** `azd deploy` até a conclusão (consulte a última seção), o cliente de microfone, o
> caminho do wrapper hospedado e o playground. Os testes offline são executados no CI sem uma conta do Azure.

Na [Lição 2](../lesson-2-agent-development/README.md) você criou agentes de texto. Muitos usuários reais não
querem digitar: querem falar, com as mãos livres, e ouvir uma resposta em menos de um segundo. Um **agente de voz**
faz exatamente isso. Nesta lição, você cria um com um único `azd` comando, implanta-o e conversa
com ele usando Python **sem microfone**.

## O que você aprenderá

- Como um agente de voz difere dos agentes de texto que você criou antes.
- As duas maneiras de executar um: **gerenciado** (o Foundry hospeda tudo) ou um **wrapper hospedado** (seu código
  gera as respostas).
- O que fazem as configurações do modelo em tempo real, da voz, da detecção de turnos e da transcrição.
- Como um cliente se conecta por WebSocket e qual é a ordem dos eventos que você verá em uma conversa.
- Como testar com texto digitado ou um arquivo de áudio gravado e, (opcionalmente,) com um microfone.
- Noções básicas sobre latência, custo, região e segurança.

## Pré-requisitos

1. [Lição 2](../lesson-2-agent-development/README.md) (você sabe o que são um agente, instruções e uma ferramenta).
2. Um projeto do Microsoft Foundry em uma região onde os agentes de voz estão disponíveis (consulte
   [as regiões com suporte](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   e a página **Modelos** do seu projeto).
3. A função **Usuário do Foundry** no projeto (ela permite criar e chamar agentes).
4. CLI do Azure com sessão iniciada (`az login`), **Azure Developer CLI (`azd`) 1.37.0 ou posterior** com a extensão
   `azure.ai.agents` de **1.0.0 ou posterior** (a lição foi executada com azd 1.40.2 e a extensão 1.3.1), e
   **Python 3.12 ou posterior**.
5. **Observação sobre custos.** Os agentes de voz são cobrados pelo áudio de entrada e saída do modelo em tempo real (tokens de áudio), pelo reconhecimento
   de fala da transcrição e por quaisquer recursos de telefone ou avatar adicionados. Uma conversa de teste curta
   custa centavos; deixar uma sessão aberta não. Consulte
   [Preços de agentes baseados em voz](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

Configure o Python na pasta da lição:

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

Um **agente de voz** é um agente do Foundry cujo runtime é uma sessão ativa de **fala para fala** em vez de uma
solicitação e resposta. O áudio flui nas duas direções por uma única conexão aberta. O Foundry executa a
sessão por meio do **Voice Live**, o serviço que lida com reconhecimento de fala, **alternância de turnos** (saber
quando você parou de falar), o modelo e a síntese de fala.

| | Agente de texto (Lição 2) | Agente de voz |
|---|---|---|
| Entrada e saída | Texto, uma solicitação e uma resposta | Áudio transmitido nas duas direções (texto também funciona) |
| Conexão | HTTPS (Responses API) | Um WebSocket por conversa |
| Quem decide quando um turno termina | Você (você envia uma mensagem) | O serviço (detecção de turnos) |
| O usuário pode interromper? | Não | Sim (interrupção) |
| Testar com `azd ai agent invoke` | Sim | **Não.** Não é um cliente de voz. Use o playground ou um cliente do Voice Live, como o desta lição |
| Modo de interação | Alterável | **Definido na criação.** Para trocar, crie outro agente |

Existem duas **arquiteturas** . O serviço escolhe uma com base no modelo selecionado:

| Arquitetura | Fluxo | Escolha quando |
|---|---|---|
| **Fala para fala nativa** (modelo em tempo real) | entrada de áudio, modelo, saída de áudio | Você quer uma conversa mais natural e com a menor latência possível. Esta lição usa essa opção |
| **Em cascata** | reconhecimento de fala, modelo de texto, síntese de fala | Você precisa de um modelo de texto, controle total da transcrição ou das vozes do Azure e aceita mais latência |

## 2. Gerenciado ou wrapper hospedado?

| Opção | Onde sua lógica é executada | Status | Use quando |
|---|---|---|---|
| **Agente de voz gerenciado** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Sem código, sem contêiner, **sem implantação própria de modelo** | GA | Instruções e ferramentas são suficientes. **Esta lição** |
| Agente de voz gerenciado com seu próprio modelo (`modelType: self_deployed`) | Foundry, em uma implantação criada por você | GA | Você precisa usar sua própria implantação (cota, conformidade ou um modelo de texto em cascata) |
| **Wrapper de voz hospedado** (`conversationEngine: { type: hosted_agent }`) | Seu agente hospedado ([Lição 4](../lesson-4-agentdeployment/README.md)) gera o texto da resposta; um wrapper de voz adiciona a fala | Consulte o artigo do Learn: algumas partes estão marcadas como versão prévia | Sua lógica precisa de código personalizado, como uma estrutura ou acesso a dados privados |

As duas opções gerenciadas oferecem a mesma experiência de cliente. O wrapper hospedado adiciona dois serviços em um:
`azure.yaml` (o destino hospedado e um wrapper de voz que aponta para ele com `conversationEngine`). Esta lição
não o implanta; comece pelo
[passo a passo do Learn](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. As configurações que moldam uma conversa

| Configuração | O que faz | Nesta lição |
|---|---|---|
| **Modelo** (`model.id`) | O modelo de fala em tempo real. Com `modelType: managed`, o **serviço** o hospeda | `gpt-realtime-2.1` |
| **Voz** (`voice`, ou `audio.output.voice`) | Como o agente soa. Vozes padrão do Azure, como `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Detecção de turnos** (`audio.input.turnDetection`) | Quando o chamador terminou de falar. Ativada por padrão. Os tipos incluem `server_vad` (baseada em silêncio), `semantic_vad` e os tipos semânticos do Azure | Padrão |
| **Transcrição** (`audio.input.transcription`) | Texto do que o chamador disse, para registros e exibição. Um *nome* de modelo, como `azure-speech`, não uma implantação | Padrão |
| **Saudação** (`greeting`) | O que o agente diz quando uma sessão começa | Um modelo |
| **Instruções** | As instruções de voz são curtas: personalidade, contexto ("em uma chamada"), tom, objetivo e limites | Consulte `azure.yaml` |
| **Ferramentas** (`tools`) | Funções que o agente pode chamar. Seu cliente executa uma `function` ferramenta e retorna o resultado | `get_onboarding_checklist` |
| **Formato de áudio** | PCM mono de 24 kHz e 16 bits por padrão | Igual |

Abra `azure.yaml` nesta pasta. Tudo o que você configurou acima está em um bloco de serviço, sem código.
O Learn apresenta a lista completa de campos avançados
[Configurar um agente de voz](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Escolha o modelo com o cronograma de descontinuação aberto.** Os modelos em tempo real são descontinuados de acordo com um
> cronograma publicado. Em 10 de dezembro de 2026, o Learn indicava que `gpt-realtime` (2025-08-28) será descontinuado em 2 de março de 2027 (substituição
> `gpt-realtime-2.1`), `gpt-realtime-mini` em 15 de junho de 2027 (substituição `gpt-realtime-2.1-mini`) e
> `gpt-live-1` em 10 de setembro de 2027 (substituição `gpt-live-1.1`). A `azd` ajuda ainda mostra
> `gpt-realtime` como padrão, então esta lição define `gpt-realtime-2.1` explicitamente. Consulte o
> [cronograma de descontinuação de modelos](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> antes de criar. A política do curso de `gpt-5.1` para agentes de texto não se aplica aos modelos em tempo real. Eles
> são famílias de modelos distintas, com datas próprias.

## 4. Criar e implantar o agente de voz

`azd ai agent init --kind prompt-voice` cria o manifesto para você. Este repositório já inclui o
resultado com as instruções, a saudação e a ferramenta do Dev Buddy; assim, você pode ignorar `init` e usar `azure.yaml` como está.
Para ver o que `init` gera, execute-o em uma pasta temporária vazia:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

O comando grava `kind: prompt-voice`, `modelType: managed`, `model.id` e `voice`. O `--voice`
sinalizador só serve para **novos** agentes de voz: para alterar uma voz posteriormente, edite `azure.yaml`. Observe que `init` em um
projeto existente também grava o ponto de extremidade do projeto em `azure.yaml`. Não faça commit desse arquivo com seu ponto de extremidade real
nele.

Para implantar o agente desta lição, copie `azure.yaml` para uma pasta vazia e execute `azd ai agent init`
e escolha seu projeto, ou aponte para um projeto que já exista. As etapas abaixo pressupõem que você está em uma
pasta cujo `azure.yaml` define o `dev-onboarding-voice` serviço e um ambiente azd:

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

`azd provision` só é necessário quando o projeto ainda não existe; se você reutilizar um projeto existente,
ignore-o. Na saída do ponto de extremidade, procure `endpoints.voice` que termina em `/endpoint/protocols/voice?api-version=v1`.
Esse é o endereço WebSocket do protocolo de voz.

## 5. Conectar-se pelo Python sem microfone

`voice_client.py` abre um WebSocket do Voice Live para seu agente usando o SDK do Foundry
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) e suas próprias credenciais
(`DefaultAzureCredential`). Ele precisa apenas do ponto de extremidade do projeto e do nome do agente:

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

O cliente exibe a saudação, faz sua pergunta, responde localmente a qualquer chamada de ferramenta e exibe a transcrição,
a quantidade de áudio recebida, o tempo até o primeiro áudio e os tipos de eventos recebidos. Para que ele ouça uma
pergunta gravada como se viesse de um microfone, passe um arquivo WAV mono de 24 kHz e 16 bits com `--wav question.wav`; o cliente
transmite o áudio em velocidade real, seguido por um segundo de silêncio, para que a detecção de turnos perceba que você parou.

### O fluxo de eventos

Você não precisa memorizar o protocolo, mas conhecer a ordem ajuda na depuração:

| Etapa | Evento (do servidor para o cliente, salvo indicação em contrário) | Significado |
|---|---|---|
| 1 | `session.created`, `session.updated` | A sessão foi aberta com as configurações do seu agente |
| 2 | `response.created`, depois `response.output_audio.delta` e `response.output_audio_transcript.*` | A saudação é reproduzida |
| 3 | `conversation.item.create` e `response.create` (do cliente para o servidor) | Você envia um turno de texto. Com áudio, você envia `input_audio_buffer.append` no lugar |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | A detecção de turnos percebeu que você começou e parou de falar (somente áudio) |
| 5 | `conversation.item.input_audio_transcription.completed` | O texto do que você disse |
| 6 | `response.function_call_arguments.done` | O agente solicita sua ferramenta. Você responde com um `function_call_output` item e `response.create` |
| 7 | `response.output_audio.delta` (vários), `response.output_audio_transcript.done` | A resposta falada, em pequenos trechos reproduzidos assim que chegam |
| 8 | `response.done` | O turno terminou. `status` é `completed`, ou informa o motivo |

Tudo é texto JSON em um único WebSocket; o áudio é codificado em base64 dentro de `delta`.
os mesmos eventos, por isso o SDK os expõe como objetos tipados.

## 6. Opcional: usar um microfone

`voice_mic.py` transmite o áudio do microfone para o agente e reproduz a resposta, permitindo interrompê-la (quando você fala,
o áudio na fila é descartado). Use um headset para que o agente não ouça a si mesmo.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Esta etapa é **opcional e não foi validada** neste curso: a máquina de teste não tinha hardware de áudio. Se
> ele apresentar problemas, teste o mesmo agente no playground do portal do Foundry (**Criar > Agentes >** seu agente **> Abrir
> no playground**) para distinguir um problema do cliente de um problema do agente.

## 7. Latência, custo, regiões e segurança

- **Latência.** Uma conversa natural precisa começar a reproduzir áudio em bem menos de um segundo. O cliente imprime
  *tempo até o primeiro áudio*. As chamadas de ferramentas aumentam esse tempo, então mantenha as ferramentas rápidas e use uma resposta provisória (uma curta
  “só um instante”) para as mais lentas. Uma arquitetura em cascata adiciona uma etapa a cada fase.
- **Custo.** As cobranças são por tokens de áudio e pelos serviços de fala, então até uma sessão longa em silêncio ainda
  custa. Feche as sessões de que não precisa mais. O `response.done` evento pode incluir um custo estimado que
  o cliente imprime. Considere-o uma estimativa, não uma fatura.
- **Regiões e modelos.** A disponibilidade depende da região do projeto, do modelo, da voz e da assinatura.
  Consulte a página **Modelos** do portal, não apenas esta lição.
- **Segurança.** Nunca coloque chaves ou tokens em uma página da Web ou em um aplicativo móvel. O cliente Python autentica-se com
  sua identidade do Microsoft Entra ID. Um aplicativo de navegador deve obter uma credencial de curta duração do **seu próprio
  back-end**, que mantém a identidade e a função Foundry User. Não registre áudio completo nem transcrições: uma
  voz pode identificar uma pessoa, por isso `.gitignore` exclui `*.wav`.
- **Proteções.** Diga nas instruções que o agente não deve pedir senhas ou tokens, como fazem as instruções desta
  lição, e adicione uma política de segurança de conteúdo como na [Lição 5](../lesson-5-hosted-agents-production/README.md).

## 8. Limpeza

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Adicione `--force` pois um agente com sessões ativas ou recentes não será excluído caso contrário. Exclua os arquivos
`reply.wav` locais. Se `azd` criou um projeto dedicado para você, `azd down` remove o **grupo de recursos inteiro
nunca o execute em um projeto compartilhado.**: Nunca o execute em um projeto compartilhado.

## Solução de problemas

| Sintoma | Causa | Solução |
|---|---|---|
| `azd ai agent invoke` informa que não consegue iniciar uma conversa por voz | Agentes de voz não são agentes de texto | Use `voice_client.py` ou o playground |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | A variável está ausente | Defina-a como o endpoint do projeto (com `/api/projects/<project>`) |
| `Could not get an access token` | Não autenticado | Execute `az login` |
| `403` ou ocorre um erro de permissão ao conectar | Função ausente | Solicite a função **Foundry User** no projeto |
| O modelo ou a voz é rejeitado na implantação | Não disponível na sua região | Escolha outro modelo ou outra voz na página **Modelos** do portal, ou outra região |
| `needs 24 kHz, 16-bit, mono PCM` | Formato WAV incorreto | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| O agente termina sem áudio | Modalidade de saída de áudio removida | Mantenha `outputModalities` como padrão ou inclua `audio` |
| Nenhuma transcrição do que você disse | Transcrição desativada | Defina `audio.input.transcription.model` como `azure-speech` |
| O agente continua respondendo a si mesmo | Os alto-falantes captam o microfone | Use um headset |
| `Timed out waiting for the agent` | Ferramenta lenta ou falta de capacidade | Aumente `--timeout`, verifique a ferramenta |

## O que foi validado

Verificado ao vivo, com `azure-ai-projects` 2.11.0 e o modelo gerenciado `gpt-realtime-2.1` (nenhum modelo
próprio precisou ser implantado):

- **`azd ai agent init`** com `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  produziu o formato de manifesto usado aqui (`modelType: managed`, `model.id`, de nível superior `voice`)Ele grava
  o endpoint real do seu projeto no arquivo gerado `azure.yaml`, portanto, não faça commit desse arquivo.
- **`azd deploy`** aceitou o manifesto e chegou a "Implantando agente de voz", mas, na máquina de teste,
  falhou três vezes com `AzureDeveloperCLICredential: exit status 1`: uma solicitação de `az` token demorou mais que
  o curto tempo limite de autenticação do azd. Em vez disso, criamos a mesma versão do agente com o SDK do Python
  (`agents.create_version` com o mesmo modelo, as mesmas instruções, a mesma saudação e a mesma ferramenta). Se você vir esse erro,
  aqueça com `az account get-access-token`, depois tente novamente. Este curso não confirmou uma implantação azd bem-sucedida.
- **`--text "What should I do on day two?"`**: a saudação chegou como áudio (cerca de 9 s), o agente chamou
  `get_onboarding_checklist` com `{"day": 2}`, leu os três itens de volta e transmitiu cerca de 14 s de áudio
  com uma transcrição. O tempo até o primeiro áudio foi de 0,78 s, incluindo a chamada da ferramenta. Cerca de 120 eventos, principalmente
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` e `response.output_item.added`. O serviço informou cerca de
  0,013 USD pela interação (uma estimativa).
- **`--wav`** com um arquivo mono de 24 kHz transmitido em tempo real: o agente respondeu e chamou a ferramenta
  (o primeiro áudio chegou em 1,5 s), mas o cliente imprimiu `Heard: (nothing)`, então nenhuma transcrição da entrada foi retornada
  nessa execução. Considere não confirmada a transcrição da sua própria fala.
- Limpeza: o agente foi excluído à força, e uma listagem posterior não mostrou nenhum agente restante.

## Fontes

- [Início rápido: criar um agente de prompt baseado em voz](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Configurar um agente de voz](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agentes no Microsoft Foundry (agentes de voz, recursos em disponibilidade geral e em pré-visualização)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Implantar um agente de voz hospedado](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Preços de agentes baseados em voz](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Regiões e limites compatíveis](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Cronograma de descontinuação de modelos](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Próximas etapas

- Volte para [Lição 2: criar agentes](../lesson-2-agent-development/README.md).
- Em seguida, [Lição 12: monitorar agentes em produção](../lesson-12-production-monitoring/README.md). Os gráficos de voz
  como os de latência de conexão precisam do Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido usando o serviço de tradução por IA [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, por favor, esteja ciente de que traduções automatizadas podem conter erros ou imprecisões. O documento original em seu idioma nativo deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas decorrentes do uso desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
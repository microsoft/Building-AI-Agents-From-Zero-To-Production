# Lição 11: Dê voz ao seu agente com agentes de voz do Foundry

> **Status (verificado no Microsoft Learn em 10 de dezembro de 2026).** Os agentes de voz do Microsoft Foundry **estão
> disponíveis em geral (disponibilidade geral)**. Alguns recursos relacionados ainda estão em **versão prévia**: agentes de voz GPT-Live
> (`sub_protocol: live`), o `microsoft-realtime-flash-1` modelo, associações SIP, campanhas de telefonia,
> entrega pós-chamada, subagentes em linha e WebRTC. Esta lição usa somente o caminho disponível em geral e identifica cada recurso em
> versão prévia. *Versão prévia* significa que não há contrato de nível de serviço, os recursos podem mudar e a Microsoft
> não recomenda o uso em produção.

> **O que foi validado.** Executado ao vivo em 10 de dezembro de 2026 em um projeto descartável do Foundry:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), criando o
> agente de voz gerenciado e `voice_client.py` com `--text` e `--wav` (saudação, chamada de ferramenta, transcrição e áudio
> de volta). **Não executados:** `azd deploy` até o fim (consulte a última seção), o cliente de microfone, o
> caminho do wrapper hospedado e o playground. Os testes offline são executados na CI sem uma conta do Azure.

Na [Lição 2](../lesson-2-agent-development/README.md) você criou agentes de texto. Muitos usuários reais não
querem digitar: querem falar, com as mãos livres, e ouvir uma resposta em menos de um segundo. Um **agente de voz**
faz exatamente isso. Nesta lição, você cria um com um único `azd` comando, implanta-o e mantém uma
conversa com ele usando Python **sem microfone**.

## O que você vai aprender

- Como um agente de voz difere dos agentes de texto que você criou antes.
- As duas maneiras de executar um: **gerenciado** (o Foundry hospeda tudo) ou um **wrapper hospedado** (seu código
  gera as respostas).
- O que fazem as configurações de modelo em tempo real, voz, detecção de turnos e transcrição.
- Como um cliente se conecta por WebSocket e a ordem dos eventos que você vê em uma conversa.
- Como testar com texto digitado ou um arquivo de áudio gravado e (opcionalmente) com um microfone.
- Noções básicas de latência, custo, região e segurança.

## Pré-requisitos

1. [Lição 2](../lesson-2-agent-development/README.md) (você sabe o que são um agente, instruções e uma ferramenta).
2. Um projeto do Microsoft Foundry em uma região onde os agentes de voz estão disponíveis (consulte
   [as regiões com suporte](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   e a página **Modelos** do seu projeto).
3. A função **Usuário do Foundry** no projeto (ela permite criar e chamar agentes).
4. Azure CLI conectado (`az login`), **Azure Developer CLI (`azd`) 1.37.0 ou posterior** com a extensão
   `azure.ai.agents` do **1.0.0 ou posterior** (a lição foi executada com azd 1.40.2 e extensão 1.3.1)e
   **Python 3.12 ou posterior**.
5. **Observação sobre custos.** Os agentes de voz são cobrados pelo áudio de entrada e saída do modelo em tempo real (tokens de áudio), reconhecimento de fala
   para a transcrição e quaisquer recursos de telefone ou avatar que você adicionar. Uma conversa de teste curta
   custa centavos; deixar uma sessão aberta, não. Consulte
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

Um **agente de voz** é um agente do Foundry cujo runtime é uma sessão ao vivo de **fala para fala** em vez de uma solicitação e resposta. O áudio flui nas duas direções por uma única conexão aberta. O Foundry executa a
sessão por meio do
Voice Live, **o serviço que processa o reconhecimento de fala,**, a alternância de turnos, **ou seja, saber** (quando você parou de falar
o modelo e a síntese de fala.)Um agente de texto

| | Lição 2 (Agente de voz) | Entrada e saída |
|---|---|---|
| Texto, uma solicitação e uma resposta | Áudio transmitido em fluxo nas duas direções | texto também funciona (Conexão) |
| HTTPS | API de Respostas (Um WebSocket por conversa) | Quem decide quando um turno termina |
| Você | você envia uma mensagem (O serviço) | detecção de turnos (O usuário pode interromper?) |
| Não | Sim | interrupção durante a fala (Testar com) |
| Sim `azd ai agent invoke` | Não | **Não é um cliente de voz. Use o playground ou um cliente do Voice Live, como o desta lição.** Modo de interação |
| Alterável | Fixo na criação | **Para mudar, crie outro agente.** Existem duas |

arquiteturas **. O serviço escolhe uma com base no modelo selecionado:** Arquitetura

| Fluxo | Escolha quando | Fala para fala nativa |
|---|---|---|
| **modelo em tempo real** (áudio de entrada, modelo, áudio de saída) | Você quer a conversa mais natural e com a menor latência. Esta lição usa essa opção | Em cascata |
| **reconhecimento de fala, modelo de texto, síntese de fala** | Você precisa de um modelo de texto, controle total da transcrição ou das vozes do Azure e aceita mais latência | 2. Wrapper gerenciado ou hospedado? |

## Opção

| Onde sua lógica é executada | Status | Use quando | Agente de voz gerenciado |
|---|---|---|---|
| **Foundry. Sem código, sem contêiner,** (`kind: prompt-voice`, `modelType: managed`) | sem implantação própria do modelo **Disponibilidade geral** | Instruções e ferramentas são suficientes. | Esta lição **Agente de voz gerenciado com seu próprio modelo** |
| Foundry, em uma implantação criada por você (`modelType: self_deployed`) | Disponibilidade geral | Você precisa usar sua própria implantação | cota, conformidade, modelo de texto em cascata (Wrapper de voz hospedado) |
| **Seu agente hospedado** (`conversationEngine: { type: hosted_agent }`) | Lição 4 ([gera o texto da resposta; um wrapper de voz adiciona a fala](../lesson-4-agentdeployment/README.md)) Consulte o artigo do Learn: algumas partes estão marcadas como versão prévia | Sua lógica precisa de código personalizado, como uma estrutura ou acesso a dados privados | As duas opções gerenciadas oferecem a mesma experiência de cliente. O wrapper hospedado adiciona dois serviços em um |

o destino hospedado e um wrapper de voz que aponta para ele com
`azure.yaml` (. Esta lição `conversationEngine`)não o implanta; comece pelo
guia passo a passo do Learn
[3. Configurações que moldam uma conversa](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## Configuração

| O que faz | Nesta lição | Modelo |
|---|---|---|
| **O modelo de fala em tempo real. Com** (`model.id`) | , o `modelType: managed`serviço **o hospeda** Voz | `gpt-realtime-2.1` |
| **, ou** (`voice`Como o agente soa. Vozes padrão do Azure, como `audio.output.voice`) | Detecção de turnos `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Quando a pessoa que ligou terminou de falar. Ativada por padrão. Os tipos incluem** (`audio.input.turnDetection`) | baseada em silêncio `server_vad` (e os tipos semânticos do Azure), `semantic_vad` Padrão | Transcrição |
| **Texto do que a pessoa que ligou disse, para registros e exibição. Um modelo** (`audio.input.transcription`) | nome *como* , não uma implantação `azure-speech`Padrão | Saudação |
| **O que o agente diz quando uma sessão começa** (`greeting`) | Um modelo | Instruções |
| **As instruções de voz são curtas: personalidade, contexto** | "em uma chamada" (, tom, objetivo, limites)Consulte | Ferramentas `azure.yaml` |
| **Funções que o agente pode chamar. Seu cliente executa uma** (`tools`) | ferramenta e retorna o resultado `function` Formato de áudio | `get_onboarding_checklist` |
| **PCM mono de 24 kHz e 16 bits por padrão** | Igual | Abra |

nesta pasta. Tudo o que você configurou acima é um único bloco de serviço, sem código. `azure.yaml` O Learn chama a lista completa de campos avançados
Configurar um agente de voz
[Escolha o modelo com o cronograma de descontinuação aberto](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Os modelos em tempo real são descontinuados de acordo com um.** cronograma publicado. Em 10 de dezembro de 2026, o Learn listava
> com descontinuação em 2 de março de 2027 `gpt-realtime` (2025-08-28) substituição (em 15 de junho de 2027
> `gpt-realtime-2.1`), `gpt-realtime-mini` substituição (e `gpt-realtime-2.1-mini`) em 10 de setembro de 2027
> `gpt-live-1` substituição (. A `gpt-live-1.1`)ajuda ainda mostra `azd` como padrão, então esta lição define
> `gpt-realtime` explicitamente. Consulte o `gpt-realtime-2.1` cronograma de descontinuação dos modelos
> [antes de criar. A política do curso de](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> para agentes de texto não se aplica aos modelos em tempo real. Eles `gpt-5.1` são famílias de modelos separadas, com suas próprias datas.
> 4. Criar e implantar o agente de voz

## cria o manifesto para você. Este repositório já inclui o

`azd ai agent init --kind prompt-voice` resultado com as instruções, a saudação e a ferramenta do Dev Buddy, então você pode pular
e usá-lo `init` como está. `azure.yaml` Para ver o que
gera, execute-o em uma pasta temporária vazia: `init` O comando grava

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

e `kind: prompt-voice`, `modelType: managed`, `model.id` . O `voice`sinalizador é apenas para `--voice`
novos **agentes de voz: para alterar uma voz mais tarde, edite** . Observe que `azure.yaml`em um `init` projeto existente também grava o endpoint do projeto em
. Não confirme esse arquivo com seu endpoint real `azure.yaml`dentro dele.
Para implantar o agente desta lição, copie

para uma pasta vazia e execute `azure.yaml` e escolha seu projeto, ou indique um projeto que você já tenha. As etapas abaixo presumem que você está em uma `azd ai agent init`
pasta cujo
define o `azure.yaml` serviço e um ambiente azd: `dev-onboarding-voice` só é necessário quando o projeto ainda não existe; se você reutilizar um projeto existente,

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

`azd provision` ignore-o. Na saída do endpoint, procure por
terminado em `endpoints.voice` Esse é o endereço WebSocket do protocolo de voz. `/endpoint/protocols/voice?api-version=v1`.
5. Conectar usando Python sem microfone

## abre um WebSocket do Voice Live para seu agente usando o SDK do Foundry

`voice_client.py` e sua própria autenticação
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) . Ele precisa apenas do endpoint do projeto e do nome do agente:
(`DefaultAzureCredential`)O cliente exibe a saudação, processa sua pergunta, responde localmente a qualquer chamada de ferramenta e mostra a transcrição,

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

a quantidade de áudio recebida, o tempo até o primeiro áudio e os tipos de evento recebidos. Para que ele ouça uma
pergunta como se viesse de um microfone, passe um arquivo WAV mono de 24 kHz e 16 bits com
; o cliente `--wav question.wav`transmite o áudio na velocidade em tempo real, seguido de um segundo de silêncio para que a detecção de turnos perceba que você parou.
O fluxo de eventos

### Você não precisa memorizar o protocolo, mas conhecer a ordem ajuda na depuração:

Etapa

| Evento | servidor para cliente, salvo indicação em contrário (Significado) | A sessão foi aberta com as configurações do seu agente |
|---|---|---|
| 1 | `session.created`, `session.updated` | , depois |
| 2 | `response.created`e `response.output_audio.delta` A saudação é reproduzida `response.output_audio_transcript.*` | e |
| 3 | `conversation.item.create` cliente para servidor `response.create` (Você envia um turno digitado. Com áudio, você envia) | em vez disso `input_audio_buffer.append` A detecção de turnos percebeu que você começou e parou de falar |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | somente áudio (O texto do que você disse) |
| 5 | `conversation.item.input_audio_transcription.completed` | O agente quer usar sua ferramenta. Você responde com um |
| 6 | `response.function_call_arguments.done` | item e `function_call_output` muitos `response.create` |
| 7 | `response.output_audio.delta` (A resposta falada, em pequenos trechos reproduzidos à medida que chegam), `response.output_audio_transcript.done` | O turno terminou. |
| 8 | `response.done` | é `status` , ou informa o motivo `completed`. |

Tudo é texto JSON em um único WebSocket; o áudio é codificado em base64 dentro de `delta`. Em um navegador, você usaria
os mesmos eventos, por isso o SDK os expõe como objetos tipados.

## 6. Opcional: use um microfone

`voice_mic.py` transmite o áudio do microfone para o agente e reproduz a resposta, com interrupção da reprodução (quando você fala,
o áudio enfileirado é descartado). Use um headset para que o agente não ouça a si mesmo.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Esta etapa é **opcional e não foi validada** neste curso: a máquina de teste não tinha hardware de áudio. Se
> ela se comportar mal, teste o mesmo agente no playground do portal do Foundry (**Criar > Agentes >** seu agente **> Abrir
> no playground**) para diferenciar um problema do cliente de um problema do agente.

## 7. Latência, custo, regiões e segurança

- **Latência.** Uma conversa natural precisa que o primeiro áudio chegue bem antes de um segundo. O cliente exibe
  *o tempo até o primeiro áudio*. As chamadas de ferramentas aumentam esse tempo, então mantenha as ferramentas rápidas e use uma resposta intermediária (curta
  "um momento") para as mais lentas. Uma arquitetura em cascata adiciona um salto por etapa.
- **Custo.** As cobranças são baseadas nos tokens de áudio e nos serviços de fala, então até mesmo uma sessão longa em silêncio ainda
  custa. Encerre as sessões de que não precisa mais. O `response.done` evento pode incluir um custo estimado que
  o cliente exibe. Trate-o como uma estimativa, não como uma fatura.
- **Regiões e modelos.** A disponibilidade depende da região do projeto, do modelo, da voz e da assinatura.
  Consulte a página **Modelos** do portal, não apenas esta lição.
- **Segurança.** Nunca coloque chaves ou tokens em uma página da Web ou em um aplicativo móvel. O cliente Python entra usando
  sua identidade do Microsoft Entra ID. Um aplicativo de navegador deve obter uma credencial de curta duração de **seu próprio
  back-end**, que mantém a identidade e a função Foundry User. Não registre áudio completo nem transcrições: uma
  voz pode identificar uma pessoa, por isso `.gitignore` exclui `*.wav`.
- **Mecanismos de proteção.** Diga nas instruções que o agente não deve pedir senhas ou tokens, como fazem as instruções desta
  lição, e adicione uma política de segurança de conteúdo como na [Lição 5](../lesson-5-hosted-agents-production/README.md).

## 8. Limpeza

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Adicione `--force` porque um agente com sessões ativas ou recentes não será excluído de outra forma. Exclua os arquivos locais.
`reply.wav` Se `azd` criou um projeto dedicado para você, `azd down` remove o **grupo de recursos
inteiro**: nunca execute isso em um projeto que você compartilha.

## Solução de problemas

| Sintoma | Causa | Solução |
|---|---|---|
| `azd ai agent invoke` informa que não consegue iniciar uma conversa por voz | Agentes de voz não são agentes de texto | Use `voice_client.py` ou o playground |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | A variável está ausente | Defina-a como o endpoint do projeto (com `/api/projects/<project>`) |
| `Could not get an access token` | Não conectado | Execute `az login` |
| `403` ou um erro de permissão ao conectar | Função ausente | Solicite **Foundry User** no projeto |
| Modelo ou voz rejeitado durante a implantação | Indisponível na sua região | Escolha outro modelo ou voz na página **Modelos** do portal, ou outra região |
| `needs 24 kHz, 16-bit, mono PCM` | Formato WAV incorreto | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| O agente termina sem áudio | Modalidade de saída de áudio removida | Mantenha `outputModalities` como padrão ou inclua `audio` |
| Nenhuma transcrição do que você disse | Transcrição desativada | Defina `audio.input.transcription.model` como `azure-speech` |
| O agente continua respondendo a si mesmo | Os alto-falantes captam o áudio do microfone | Use um headset |
| `Timed out waiting for the agent` | Ferramenta lenta ou capacidade insuficiente | Aumente `--timeout`, verifique a ferramenta |

## O que foi validado

Verificado ao vivo, com `azure-ai-projects` 2.11.0 e o modelo gerenciado `gpt-realtime-2.1` (nenhuma implantação de modelo
próprio foi necessária):

- **`azd ai agent init`** com `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  produziu o formato do manifesto usado aqui (`modelType: managed`, `model.id`, no nível superior `voice`). Ele grava
  o endpoint real do seu projeto no `azure.yaml`, portanto, não faça commit desse arquivo.
- **`azd deploy`** aceitou o manifesto e chegou a "Implantando agente de voz", mas, na máquina de teste,
  falhou três vezes com `AzureDeveloperCLICredential: exit status 1`: uma solicitação de `az` token lenta excedeu
  o curto tempo limite de autenticação do azd. Criamos a mesma versão do agente com o SDK Python
  (`agents.create_version` com o mesmo modelo, instruções, saudação e ferramenta). Se você vir esse erro,
  aqueça usando `az account get-access-token`, e tente novamente. Este curso não confirmou uma implantação azd sem erros.
- **`--text "What should I do on day two?"`**: a saudação chegou como áudio (cerca de 9 s), o agente chamou
  `get_onboarding_checklist` com `{"day": 2}`, leu os três itens de volta e transmitiu cerca de 14 s de áudio
  com uma transcrição. O tempo até o primeiro áudio foi de 0,78 s, incluindo a chamada da ferramenta. Cerca de 120 eventos, principalmente
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` e `response.output_item.added`. O serviço informou cerca de
  0,013 USD para a interação (uma estimativa).
- **`--wav`** com um arquivo mono de 24 kHz transmitido em tempo real: o agente respondeu e chamou a ferramenta
  (primeiro áudio em 1,5 s), mas o cliente exibiu `Heard: (nothing)`, então nenhuma transcrição da entrada foi retornada nessa
  execução. Considere não confirmada a transcrição da sua própria fala.
- Limpeza: o agente foi excluído com force, e uma listagem posterior não mostrou nenhum agente restante.

## Fontes

- [Início rápido: criar um agente de prompt baseado em voz](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Configurar um agente de voz](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agentes no Microsoft Foundry (agentes de voz, recursos GA e de visualização)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Implantar um agente de voz hospedado](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Preços de agentes baseados em voz](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Regiões e limites compatíveis](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Cronograma de descontinuação de modelos](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Próximas etapas

- Voltar para [Lição 2: criar agentes](../lesson-2-agent-development/README.md).
- Em seguida, [Lição 12: monitorar agentes em produção](../lesson-12-production-monitoring/README.md). Gráficos de voz
  como os de latência de conexão precisam do Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido usando o serviço de tradução por IA [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, por favor, esteja ciente de que traduções automatizadas podem conter erros ou imprecisões. O documento original em seu idioma nativo deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas decorrentes do uso desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
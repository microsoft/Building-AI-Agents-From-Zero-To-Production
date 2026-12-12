# Execute a mesma tarefa de integração com dois runtimes de prompts do Foundry

Um [agente de prompts guardado](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) tem um nome e uma versão no seu projeto do Foundry. O Foundry executa as respetivas instruções. É diferente de uma amostra DevUI da Lição 2, na qual o Python orquestra as chamadas ao modelo, e de [agente alojado da Lição 4](../../lesson-4-agentdeployment/README.md), em que o Foundry executa **o seu código**.

| Experimente | O que deve observar |
| --- | --- |
| [Runtime de prompts predefinido](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Um agente com versão responde a uma pergunta sobre uma lista de verificação. Sem contentor, orquestração personalizada ou ferramentas de harness. |
| [Harness do Microsoft Copilot (pré-visualização)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Continua a ser um agente de prompts. Pode escrever a lista de verificação no seu espaço de trabalho gerido e lê-la no turno seguinte. Não é necessária nenhuma imagem Docker nem harness local. |

## 1. Criar um agente de prompts predefinido

Instale os [requisitos da raiz](../../../../requirements.txt), inicie sessão com `az login`, e copie [`.env.example`](../../../../.env.example) para `.env` no diretório raiz do repositório. Defina `FOUNDRY_PROJECT_ENDPOINT` e `FOUNDRY_MODEL` para o seu **projeto** endpoint e **nome da implementação**. A sua identidade precisa de acesso **Foundry User** a esse projeto.

Na raiz do repositório:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Procure `Created onboarding-…, version …` seguido de uma lista de verificação não vazia. O script cria um agente com um nome exclusivo, inicia uma conversa, chama o endpoint Responses do agente e elimina a conversa e o agente de exemplo ao terminar. O SDK `allow_preview=True` ativa o **cliente com âmbito do agente**; ; não ativa o harness do Copilot. Esta chamada gera utilização do modelo. Se interromper o processo antes da limpeza, elimine apenas o agente de exemplo indicado no Foundry.

## 2. Experimentar o harness gerido do Copilot (pré-visualização pública)

Utilize um **novo nome de agente**: não pode adicionar nem remover o harness alterando uma versão de agente existente durante esta pré-visualização. Consulte primeiro as [regiões e os modelos suportados](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) . A implementação tem de suportar raciocínio e chamadas de ferramentas; as implementações de modelos próprios não são suportadas. Esta pré-visualização não tem um SLA de produção.

Utilize um **projeto de aprendizagem existente** e uma implementação de modelo. Instale [o azd e as extensões do Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), inicie sessão com `azd auth login`, e abra `managed-harness` num terminal. Ative a pré-visualização para essa shell:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Em Bash, utilize `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Defina explicitamente o ambiente azd: é separado do ambiente Python `.env`do repositório. Substitua os marcadores de posição abaixo pelos valores existentes. Se `onboarding-checklist` já estiver a ser utilizado, altere o `name` do serviço em `azure.yaml` para um nome novo antes da implementação.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Verifique a versão publicada: a respetiva definição deve ter `kind: prompt`, `harness.type: microsoft_copilot_preview`, e apenas leitura de ficheiros/ativada no conjunto de ferramentas do harness. O exemplo não precisa de shell, acesso à Web, subagentes ou ligação a ferramentas.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Procure as operações de ficheiros no rastreio da resposta, e não apenas uma afirmação de que foi escrito um ficheiro. No resultado do SDK, são `function_call` itens como `create` e `view`, cada um seguido de um `function_call_output`. O segundo turno tem de utilizar a **mesma conversa**. . Uma conversa nova tem um espaço de trabalho separado e não consegue ver o ficheiro; isto não é armazenamento persistente de documentos. No código do SDK, utilize o endpoint **Responses do agente** e uma conversa explícita em cada pedido. Neste caso, o endpoint Responses ao nível do projeto não é equivalente.

Ler a lista de verificação como texto é diferente de devolver um ficheiro transferível. Para devolver ficheiros gerados ou utilizar um Toolbox, a **identidade do agente** também precisa de ter a função Foundry User no projeto; não basta atribuí-la apenas ao programador. Este laboratório não precisa de nenhuma destas capacidades.

Quando terminar, execute `azd ai agent delete` no diretório deste exemplo. Reveja o nome do destino na mensagem de confirmação; não **elimine** o projeto partilhado nem o grupo de recursos. Num script, `--no-prompt` também precisa de `--force` consentimento explícito. Consulte [Utilizar o harness do Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) para conhecer os limites atuais das ferramentas, dos ficheiros, da identidade e da pré-visualização.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido utilizando o serviço de tradução automática [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, esteja ciente de que traduções automáticas podem conter erros ou imprecisões. O documento original na sua língua nativa deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas resultantes da utilização desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
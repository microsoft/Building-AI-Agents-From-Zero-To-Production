# Execute a mesma tarefa de integração com dois ambientes de execução de prompts do Foundry

Um [agente de prompts guardado](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) tem um nome e uma versão no seu projeto do Foundry. O Foundry executa as respetivas instruções. Isto é diferente de um exemplo DevUI da Lição 2, em que o Python orquestra as chamadas ao modelo, e de [agente alojado da Lição 4](../../lesson-4-agentdeployment/README.md), em que o Foundry executa **o seu código**.

| Experimente | O que deve observar |
| --- | --- |
| [Ambiente de execução de prompts predefinido](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Um agente com versão responde a uma pergunta de uma lista de verificação. Sem contentor, orquestração personalizada ou ferramentas de harness. |
| [Harness do Microsoft Copilot (pré-visualização)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Continua a ser um agente de prompts. Pode escrever a lista de verificação no respetivo espaço de trabalho gerido e lê-la na interação seguinte. Não precisa de uma imagem Docker nem de um harness local para executar. |

## 1. Criar um agente de prompts predefinido

Instale os [requisitos da raiz](../../../../requirements.txt), inicie sessão com `az login`e copie [`.env.example`](../../../../.env.example) para `.env` na raiz do repositório. Defina `FOUNDRY_PROJECT_ENDPOINT` e `FOUNDRY_MODEL` para o seu **projeto** endpoint e **nome da implementação**. A sua identidade precisa de **permissão Foundry User** nesse projeto.

Na raiz do repositório:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Procure `Created onboarding-…, version …` seguido de uma lista de verificação não vazia. O script cria um agente com um nome único, inicia uma conversa, chama o endpoint Responses do agente e elimina a conversa e o agente de exemplo ao sair. O `allow_preview=True` ativa o **cliente com âmbito do agente**; ; não ativa o harness do Copilot. Esta chamada implica consumo do modelo. Se interromper o processo antes da limpeza, elimine apenas o agente de exemplo indicado no Foundry.

## 2. Experimente o harness gerido do Copilot (pré-visualização pública)

Use um **novo nome de agente**: não é possível adicionar nem remover o harness alterando uma versão existente do agente durante esta pré-visualização. Consulte primeiro as [regiões e os modelos suportados](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) . A implementação tem de suportar raciocínio e chamadas a ferramentas; não são suportadas implementações de modelos próprios. Esta pré-visualização não tem um SLA de produção.

Use um **projeto de aprendizagem existente** e uma implementação de modelo. Instale [azd e as extensões do Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), inicie sessão com `azd auth login`e abra `managed-harness` num terminal. Ative a pré-visualização para essa shell:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

No Bash, use `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Defina explicitamente o ambiente azd: é separado do ambiente Python do repositório `.env`. Substitua os marcadores abaixo pelos seus valores existentes. Se `onboarding-checklist` já estiver a ser utilizado, altere o `name` do serviço em `azure.yaml` para um nome novo antes da implementação.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Verifique a versão publicada: a definição deve ter `kind: prompt`, `harness.type: microsoft_copilot_preview`e apenas a leitura de ficheiros e/escrita ativadas no conjunto de ferramentas do harness. O exemplo não precisa de shell, acesso à Web, subagentes ou ligação a ferramentas.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Procure as operações de ficheiros no rastreio da resposta, não apenas uma afirmação de que foi escrito um ficheiro. No resultado do SDK, são `function_call` elementos como `create` e `view`, cada um seguido de um `function_call_output`. A segunda interação tem de usar a **mesma conversa**. Uma nova conversa tem um espaço de trabalho separado e não consegue ver o ficheiro; isto não é armazenamento duradouro de documentos. No código do SDK, use o **do agente** e uma conversa explícita em cada pedido. O endpoint Responses ao nível do projeto não é intercambiável neste caso.

Ler a lista de verificação de volta como texto é diferente de devolver um ficheiro transferível. Para devolver ficheiros gerados ou usar um Toolbox, a **identidade do agente** também precisa de Foundry User no projeto; conceder acesso apenas ao programador não é suficiente. Este laboratório não precisa de nenhuma destas capacidades.

Quando terminar, execute `azd ai agent delete` no diretório deste exemplo. Reveja o nome do destino no pedido de confirmação; **não** elimine o projeto partilhado nem o grupo de recursos. Num script, `--no-prompt` também precisa de `--force` como consentimento explícito. Consulte [Utilizar o harness do Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) para conhecer os limites atuais das ferramentas, ficheiros, identidade e pré-visualização.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido utilizando o serviço de tradução automática [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, esteja ciente de que traduções automáticas podem conter erros ou imprecisões. O documento original na sua língua nativa deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas resultantes da utilização desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
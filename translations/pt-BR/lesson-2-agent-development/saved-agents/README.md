# Execute a mesma tarefa de configuração inicial com dois runtimes de prompt do Foundry

Um [agente de prompt salvo](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) tem um nome e uma versão no seu projeto do Foundry. O Foundry executa as instruções dele. Isso é diferente de uma amostra do DevUI da Lição 2, em que o Python orquestra chamadas ao modelo, e de [agente hospedado da Lição 4](../../lesson-4-agentdeployment/README.md), em que o Foundry executa **seu código**.

| Experimente | O que observar |
| --- | --- |
| [Runtime de prompt padrão](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Um agente com versão responde a uma pergunta de checklist. Sem contêiner, orquestração personalizada ou ferramentas de harness. |
| [Harness do Microsoft Copilot (versão prévia)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Continua sendo um agente de prompt. Ele pode gravar o checklist no espaço de trabalho gerenciado e lê-lo na próxima interação. Não é necessário executar uma imagem do Docker nem um harness local. |

## 1. Criar um agente de prompt padrão

Instale os [requisitos na raiz](../../../../requirements.txt), entre com `az login`e copie [`.env.example`](../../../../.env.example) para `.env` na raiz do repositório. Defina `FOUNDRY_PROJECT_ENDPOINT` e `FOUNDRY_MODEL` como seu **projeto** endpoint e **nome da implantação**. Sua identidade precisa ter acesso **de Usuário do Foundry** a esse projeto.

Na raiz do repositório:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Procure por `Created onboarding-…, version …` seguido de um checklist não vazio. O script cria um agente com nome exclusivo, inicia uma conversa, chama o endpoint Responses do agente e exclui a conversa e o agente de exemplo ao sair. O `allow_preview=True` do SDK habilita o **cliente com escopo de agente**; mas não habilita o harness do Copilot. Essa chamada gera uso do modelo. Se você interromper o processo antes da limpeza, exclua somente o agente de exemplo impresso no Foundry.

## 2. Experimente o harness gerenciado do Copilot (versão prévia pública)

Use um **novo nome de agente**: não é possível adicionar nem remover o harness alterando uma versão existente do agente durante esta versão prévia. Consulte primeiro as [regiões e os modelos compatíveis](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) . A implantação deve oferecer suporte a raciocínio e chamadas de ferramentas; implantações de modelo próprio não são compatíveis. Esta versão prévia não tem SLA de produção.

Use um **projeto de aprendizagem existente** e uma implantação de modelo. Instale [azd e as extensões do Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), entre com `azd auth login`e abra `managed-harness` em um terminal. Habilite a versão prévia para esse shell:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

No Bash, use `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Defina explicitamente o ambiente do azd: ele é separado do Python do repositório `.env`. Substitua os espaços reservados abaixo pelos seus valores existentes. Se `onboarding-checklist` já estiver em uso, altere o `name` do serviço em `azure.yaml` para um nome novo antes da implantação.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Confira a versão publicada: a definição deve incluir `kind: prompt`, `harness.type: microsoft_copilot_preview`, e somente leitura de arquivos e/gravação habilitadas no conjunto de ferramentas do harness. O exemplo não precisa de shell, acesso à Web, subagentes ou conexão com ferramentas.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Procure pelas operações de arquivo no rastreamento da resposta, não apenas por uma afirmação de que um arquivo foi gravado. Na saída do SDK, elas são `function_call` itens como `create` e `view`, cada um seguido de um `function_call_output`. A segunda interação deve usar a **mesma conversa**. . Uma nova conversa recebe um espaço de trabalho separado e não consegue acessar o arquivo; isso não é armazenamento durável de documentos. No código do SDK, use o endpoint **Responses do agente** e uma conversa explícita em cada solicitação. O endpoint Responses no nível do projeto não é intercambiável neste caso.

Ler o checklist de volta como texto é diferente de retornar um arquivo para download. Para retornar arquivos gerados ou usar um Toolbox, a **identidade do agente** também precisa ter acesso de Usuário do Foundry ao projeto; concedê-lo apenas ao desenvolvedor não é suficiente. Este laboratório não precisa de nenhum desses recursos.

Quando terminar, execute `azd ai agent delete` no diretório deste exemplo. Confira o nome do destino na solicitação de confirmação; não **exclua** o projeto compartilhado nem o grupo de recursos. Em um script, `--no-prompt` também exige `--force` como consentimento explícito. Consulte [Usar o harness do Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) para ver os limites atuais de ferramentas, arquivos, identidade e versão prévia.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido usando o serviço de tradução por IA [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, por favor, esteja ciente de que traduções automatizadas podem conter erros ou imprecisões. O documento original em seu idioma nativo deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas decorrentes do uso desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
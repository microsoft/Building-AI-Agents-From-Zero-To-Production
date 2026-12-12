# Lição 14: Memória de longo prazo e skills reutilizáveis para agentes do Foundry (prévia)

> **Status: prévia. Verificado no Learn em 10 de dezembro de 2026.** Os repositórios de memória, a ferramenta de pesquisa de memória, as skills do Foundry
> e o harness do Microsoft Copilot são todos recursos em versão prévia. Nomes, limites e regiões podem
> mudar. Consulte os [Termos de Uso Complementares para Versões Prévias do Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## O que você vai aprender

- Como um **repositório de memória** mantém fatos sobre um usuário entre conversas e como isso difere do
  armazenamento de conversas da [Lição 5](../lesson-5-hosted-agents-production/README.md).
- Como definir o escopo da memória por usuário, anexá-la a um agente com a ferramenta de pesquisa de memória e excluir as
  memórias do usuário.
- Como criar uma **skill** (um pacote versionado `SKILL.md` versionado), publicar a versão 2 e anexar uma versão fixada
  a um agente.
- Como as skills diferem das ferramentas e dos servidores MCP que você governou na [Lição 6](../lesson-6-toolbox/README.md).

## Pré-requisitos

| Requisito | Detalhes |
|------|--------|
| Projeto do Foundry | Projeto do Microsoft Foundry em uma região que ofereça suporte à memória (e ao harness do Copilot para a etapa de anexação da skill). Consulte as páginas do Learn em [Fontes](#sources). |
| Função | Foundry User no projeto |
| Modelo de chat | Uma `gpt-5.1` implantação (`FOUNDRY_MODEL`) |
| Modelo de embedding | Uma implantação de embedding no mesmo projeto (`MEMORY_EMBEDDING_MODEL`). O exemplo do Learn usa `text-embedding-3-small`. Consulte o cronograma de desativação de modelos antes de escolher. |
| Ferramentas | Python 3.12 ou posterior, Azure CLI autenticado (`az login`), `azd` 1.40.2 ou posterior com a extensão `azure.ai.skills` 1.0.1 |
| Pacotes | `pip install -r requirements.txt` (usa `azure-ai-projects` 2.11.0) |
| Custo | A implantação de embedding, as chamadas ao modelo e a extração de memória são cobradas. Mantenha a capacidade baixa e limpe os recursos ao final. |

## 1. Conceitos

### Memória versus histórico de conversas

| | Armazenamento de conversas (Lição 5) | Repositório de memória (esta lição, versão prévia) | Histórico que você armazena por conta própria |
|---|---|---|---|
| Armazena | Cada turno de uma conversa | Fatos sobre o usuário, resumos e instruções aprendidas, destilados | O que você projetar |
| Duração | Uma conversa | Entre conversas, indexada por um `scope` | Até você excluí-la |
| Extração | Nenhuma (reprodução) | Feita para você por um modelo de chat e, em seguida, incorporada para pesquisa | Você escreve |
| Requer | Um ID de conversa | Modelo de chat, modelo de embedding e um escopo por usuário | Um banco de dados e código de recuperação |
| Excluir | Excluir a conversa | `delete_scope` de um usuário ou excluir o repositório | Seu código |

Use a memória para fatos que o agente *aprendeu* sobre uma pessoa. Use o Foundry IQ ou o AI Search para conhecimentos selecionados da
empresa e a pesquisa de arquivos para os próprios documentos do usuário.

### Skills versus ferramentas versus MCP

| | Ferramenta ou servidor MCP ([Lição 6](../lesson-6-toolbox/README.md)) | Skill (esta lição, versão prévia) |
|---|---|---|
| O que é | Um endpoint chamável que *faz* algo | Uma pasta com um `SKILL.md` que diz ao modelo *como* fazer algo |
| Versionamento | Versões da caixa de ferramentas | Versões imutáveis de skills e um padrão que pode ser alterado |
| Executa código | Sim, no servidor | Não, são instruções (mais arquivos de referência opcionais) |

Uma skill pode ser fixada em um agente de prompt que usa o harness do Microsoft Copilot (versão prévia), anexada a
uma caixa de ferramentas ou baixada para um projeto de agente.

## 2. Memória

### Criar a implantação de embedding

Um repositório de memória precisa de uma implantação de embedding. Crie uma na sua conta do Foundry (as implantações ficam na
conta, não na assinatura). A capacidade 1 é suficiente para esta lição. Se `Standard` não estiver disponível
na sua região, use `GlobalStandard`.

**PowerShell**

```powershell
az cognitiveservices account deployment create `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding --model-name text-embedding-3-small `
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

**bash**

```bash
az cognitiveservices account deployment create \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding --model-name text-embedding-3-small \
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

### Definir o ambiente

Copie `.env.example`, preencha e exporte. Exemplo para uma sessão:

**PowerShell**

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:MEMORY_EMBEDDING_MODEL = "lesson14-embedding"
$env:MEMORY_STORE_NAME = "lesson14-memory"
$env:MEMORY_AGENT_NAME = "lesson14-memory-agent"
```

**bash**

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export FOUNDRY_MODEL="gpt-5.1"
export MEMORY_EMBEDDING_MODEL="lesson14-embedding"
export MEMORY_STORE_NAME="lesson14-memory"
export MEMORY_AGENT_NAME="lesson14-memory-agent"
```

### Criar o repositório e o agente e, em seguida, executar a demonstração

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` cria o repositório de memória (`MemoryStoreDefaultDefinition` com seus modelos de chat e de embedding,
com o perfil do usuário e o resumo do chat habilitados) e um agente de prompt com `MemorySearchPreviewTool`. O escopo da ferramenta
é `{{$userId}}`, preenchido pelo Foundry com base no `x-memory-user-id` cabeçalho enviado em cada chamada.

`demo` executa três conversas:

1. Alice diz que é vegetariana, gosta de café de torra escura e trabalha com Python.
2. O script aguarda **uma vez** (70 s por padrão) porque a extração é assíncrona e tem um período de espera para evitar chamadas repetidas de
   `update_delay`.
3. Uma conversa completamente nova com Alice pergunta o que pedir. O agente se lembra dos fatos sobre ela.
4. Uma nova conversa com Bob faz a mesma pergunta. O agente não sabe nada sobre ele.

Saída observada (resumida):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### Inspecionar e excluir as memórias de um usuário

```text
python memory_agent.py show alice
python memory_agent.py forget alice
python memory_agent.py show alice
```

```text
5 memories for alice
Deleted all memories for alice
0 memories for alice
```

Os cinco itens incluíam fatos do perfil, um resumo de conversa e dois itens *procedurais* itens (instruções
aprendidas). A memória procedural é ativada por padrão, então espere mais do que os fatos que você digitou.

### Privacidade e segurança

- Os repositórios de memória armazenam dados pessoais. Informe aos usuários o que é mantido e ofereça uma maneira de excluir
  (`delete_scope` por usuário; a exclusão do repositório é irreversível).
- Use `user_profile_details` para excluir dados confidenciais e `default_ttl_seconds` (defina na criação)
  a expiração automática.
- A memória pode ser envenenada por injeção de prompt. Use o Content Safety e faça testes adversariais.
- Limites: 100 escopos por repositório e 10.000 memórias por escopo. Não há suporte para VNet.

## 3. Skills

As duas versões de skill nesta pasta são `skills/dev-onboarding/v1` e `v2`. A versão 2 adiciona uma etapa obrigatória de treinamento de segurança. Cada pasta tem um
com `SKILL.md` e `name` e `description` front
matter (ambos sem aspas; o nome usa letras minúsculas, números e hífens, com no máximo 64 caracteres).

### Com azd

O grupo de comandos está no `azd ai skill` (singular). O front matter `name` deve ser igual ao nome da skill,
então use uma cópia da pasta cujo `name` corresponda à skill que você criar.

**PowerShell**

```powershell
azd ai skill create dev-onboarding --file .\skills\dev-onboarding\v1 --no-prompt
azd ai skill update dev-onboarding --file .\skills\dev-onboarding\v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir .\downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

**bash**

```bash
azd ai skill create dev-onboarding --file ./skills/dev-onboarding/v1 --no-prompt
azd ai skill update dev-onboarding --file ./skills/dev-onboarding/v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir ./downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

`update` nunca altera uma versão existente; cria a próxima versão. `--set-default-version` define o
padrão para reverter a versão.

### Com o SDK

`manage_skill.py` usa `project.beta.skills`. Ele compacta a pasta (com `SKILL.md` na raiz do arquivo
compactado), verifica o nome e faz o upload.

```text
python manage_skill.py create dev-onboarding skills/dev-onboarding/v1
python manage_skill.py version dev-onboarding skills/dev-onboarding/v2
python manage_skill.py versions dev-onboarding
python manage_skill.py default dev-onboarding 1
python manage_skill.py list
```

```text
uploaded version 1, default version 1
uploaded version 2, default version 2
default version is now 1
dev-onboarding  default=1  latest=2
```

O upload de uma versão também a tornou o padrão; portanto, execute `default` quando quiser reverter a versão.

### Anexar a um agente e fazer uma pergunta

A anexação requer uma região e um projeto que ofereçam suporte ao harness do Microsoft Copilot (versão prévia). Fixe uma
versão para que o agente não mude quando o padrão mudar:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

A resposta seguiu a lista de verificação da skill, incluindo a etapa de segurança da versão 2. Os agentes do harness
só podem ser acessados pelo próprio endpoint de agente e precisam de uma conversa em cada chamada, o que
`ask` gerencia.

## 4. Limpeza

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Exclua o agente de skill com a API de agentes (`force`), depois exclua a implantação de embedding:

**PowerShell**

```powershell
az cognitiveservices account deployment delete `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding
```

**bash**

```bash
az cognitiveservices account deployment delete \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding
```

## Solução de problemas

| Sintoma | Solução |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | Use `--sku-name GlobalStandard`. |
| A segunda sessão de Alice não recupera informações | A extração é assíncrona. Aguarde mais do que `MEMORY_UPDATE_DELAY`, ou aumente `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` falha com um erro de autenticação | O azd mantém sua própria autenticação: execute `azd auth login`. O script do SDK usa `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Use `get_openai_client(agent_name=...)` como `manage_skill.py ask` faz. |
| `conversation parameter is required` | Crie uma conversa primeiro e passe o ID dela. |
| Upload da skill rejeitado | Sem aspas `name` e `description`, o nome deve ser igual ao nome da skill e são permitidos no máximo 512 arquivos. |

## O que foi validado

**Ao vivo (10 de dezembro de 2026, projeto descartável, North Central US):** criação da implantação de embedding,
do repositório de memória e do agente; recuperação entre conversas para um usuário e isolamento para outro;
`search_memories`, `delete_scope`, exclusão do repositório e do agente; criação de skill pelo SDK, segunda versão, listagem de
versões, alteração do padrão, anexação a um agente do harness do Copilot, um `ask`, e exclusão da implantação
de embedding.

**Não verificado ao vivo:** os `azd ai skill` comandos (a autenticação do azd falhou no ambiente de teste
e, por isso, foram verificados offline apenas com base na ajuda da CLI), `azd ai skill download`, e
a anexação de uma skill a uma caixa de ferramentas.

**Verificações offline:** `tests/test_memory_and_skills.py` verifica o front matter e as versões da skill, os comandos do README
e os auxiliares de exemplo, sem conexão de rede.

## Fontes

- [Memória no Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Criar e usar memória](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Skills](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Usar ferramentas e skills com o harness do Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Cronograma de desativação de modelos](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Formato Agent Skills](https://agentskills.io)

## Próximas etapas

Volte para a [Lição 5](../lesson-5-hosted-agents-production/README.md) para o armazenamento de conversas, ou
vá para a [Lição 6](../lesson-6-toolbox/README.md) para governar ferramentas e anexar skills a uma caixa de ferramentas.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido usando o serviço de tradução por IA [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, por favor, esteja ciente de que traduções automatizadas podem conter erros ou imprecisões. O documento original em seu idioma nativo deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas decorrentes do uso desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
# Lição 14: Memória a longo prazo e competências reutilizáveis para agentes Foundry (pré-visualização)

> **Estado: pré-visualização. Consultado no Learn a 10 de dezembro de 2026.** Os repositórios de memória, a ferramenta de pesquisa de memória, as competências do Foundry
> e o harness do Microsoft Copilot são funcionalidades em pré-visualização. Os nomes, limites e regiões podem
> mudar. Consulte os [Termos de Utilização Suplementares para Pré-visualizações do Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## O que vai aprender

- Como um **repositório de memória** guarda factos sobre um utilizador entre conversas e em que difere do
  armazenamento de conversas da [Lição 5](../lesson-5-hosted-agents-production/README.md).
- Como definir o âmbito da memória por utilizador, associá-la a um agente com a ferramenta de pesquisa de memória e eliminar as
  memórias de um utilizador.
- Como criar uma **skill** (um pacote com versões `SKILL.md` versionado), publicar a versão 2 e associar uma versão
  fixa a um agente.
- Como as skills diferem das ferramentas e dos servidores MCP cuja governação aprendeu na [Lição 6](../lesson-6-toolbox/README.md).

## Pré-requisitos

| Requisito | Detalhes |
|------|--------|
| Projeto Foundry | Projeto Microsoft Foundry numa região que suporte memória (e o harness do Copilot para a etapa de associação da skill). Consulte as páginas do Learn em [Fontes](#sources). |
| Função | Foundry User no projeto |
| Modelo de chat | Uma `gpt-5.1` implementação (`FOUNDRY_MODEL`) |
| Modelo de embeddings | Uma implementação de embeddings no mesmo projeto (`MEMORY_EMBEDDING_MODEL`). O exemplo do Learn utiliza `text-embedding-3-small`. Consulte o calendário de descontinuação de modelos antes de escolher. |
| Ferramentas | Python 3.12+, sessão iniciada na CLI do Azure (`az login`), `azd` 1.40.2 ou posterior com a extensão `azure.ai.skills` 1.0.1 |
| Pacotes | `pip install -r requirements.txt` (utiliza `azure-ai-projects` 2.11.0) |
| Custo | A implementação de embeddings, as chamadas ao modelo e a extração de memória são cobradas. Mantenha a capacidade reduzida e limpe tudo no final. |

## 1. Conceitos

### Memória vs. histórico de conversas

| | Armazenamento de conversas (Lição 5) | Repositório de memória (esta lição, pré-visualização) | Histórico que armazena por iniciativa própria |
|---|---|---|---|
| Contém | Cada turno de uma conversa | Factos do utilizador destilados, resumos e instruções aprendidas | O que conceber |
| Duração | Uma conversa | Entre conversas, indexada por um `scope` | Até ser eliminada |
| Extração | Nenhuma (reprodução) | Feita por si por um modelo de chat e, em seguida, integrada para pesquisa | É o próprio utilizador que a escreve |
| Necessita de | Um ID de conversa | Um modelo de chat, um modelo de embeddings e um âmbito por utilizador | Uma base de dados e código de recuperação |
| Eliminar | Eliminar a conversa | `delete_scope` de um utilizador ou eliminar o repositório | O seu código |

Utilize a memória para guardar factos que o agente *aprendeu* sobre uma pessoa. Utilize o Foundry IQ ou o AI Search para conhecimento empresarial selecionado
e a pesquisa de ficheiros para os documentos do próprio utilizador.

### Skills vs. ferramentas vs. MCP

| | Ferramenta ou servidor MCP ([Lição 6](../lesson-6-toolbox/README.md)) | Skill (esta lição, pré-visualização) |
|---|---|---|
| O que é | Um ponto final invocável que *faz* algo | Uma pasta com um `SKILL.md` que indica ao modelo *como* fazer algo |
| Versionamento | Versões da caixa de ferramentas | Versões imutáveis da skill e um valor predefinido móvel |
| Executa código | Sim, no servidor | Não, são instruções (e ficheiros de referência opcionais) |

Uma skill pode ser fixada num agente de prompt que utiliza o harness do Microsoft Copilot (pré-visualização), associada a
uma caixa de ferramentas ou transferida para um projeto de agente.

## 2. Memória

### Criar a implementação de embeddings

Um repositório de memória precisa de uma implementação de embeddings. Crie uma na sua conta Foundry (as implementações estão na
conta, não na subscrição). A capacidade 1 é suficiente para esta lição. Se `Standard` não estiver disponível
na sua região, utilize `GlobalStandard`.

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

`setup` cria o repositório de memória (`MemoryStoreDefaultDefinition` com os seus modelos de chat e de embeddings,
com o perfil de utilizador e o resumo do chat ativados) e um agente de prompt com `MemorySearchPreviewTool`. O
âmbito da ferramenta é `{{$userId}}`, que o Foundry preenche com base no cabeçalho `x-memory-user-id` que envia em cada chamada.

`demo` executa três conversas:

1. A Alice diz que é vegetariana, gosta de café de torra escura e trabalha com Python.
2. O script aguarda **uma vez** (70 s por predefinição) porque a extração é assíncrona e está sujeita a um período de espera para agrupar pedidos
   `update_delay`.
3. Numa conversa totalmente nova, a Alice pergunta o que deve encomendar. O agente recorda-se dos factos sobre ela.
4. Numa conversa nova, o Bob faz a mesma pergunta. O agente não sabe nada sobre ele.

Resultado observado (abreviado):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### Inspecionar e eliminar as memórias de um utilizador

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

Os cinco itens incluíam factos do perfil, um resumo de conversa e duas instruções *procedimentais* itens (aprendidas
instruções). A memória procedimental está ativada por predefinição, por isso espere mais do que os factos que introduziu.

### Privacidade e segurança

- Os repositórios de memória armazenam dados pessoais. Informe os utilizadores sobre o que é guardado e dê-lhes uma forma de o eliminar
  (`delete_scope` por utilizador; a eliminação do repositório é irreversível).
- Utilize `user_profile_details` para excluir dados confidenciais e `default_ttl_seconds` (definido na criação)
  para a expiração automática.
- A memória pode ser contaminada por injeção de prompts. Utilize o Content Safety e teste-a com tentativas adversariais.
- Limites: 100 âmbitos por repositório e 10 000 memórias por âmbito. Não é suportado com uma VNet.

## 3. Skills

As duas versões da skill nesta pasta são `skills/dev-onboarding/v1` e `v2`. A versão 2 acrescenta uma etapa
obrigatória de formação em segurança. Cada pasta tem um ficheiro `SKILL.md` com `name` e `description` front
matter (ambos sem aspas; o nome contém letras minúsculas, algarismos e hífenes, com um máximo de 64 caracteres).

### Com azd

O grupo de comandos está no `azd ai skill` (singular). O front matter `name` tem de corresponder ao nome da skill,
por isso utilize uma cópia da pasta cujo `name` corresponda à skill que criar.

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

`update` nunca altera uma versão existente; cria a versão seguinte. `--set-default-version` altera o
valor predefinido para reverter.

### Com o SDK

`manage_skill.py` utiliza `project.beta.skills`. Comprime a pasta num ficheiro zip (com `SKILL.md` na raiz do arquivo
raiz), verifica o nome e carrega o ficheiro.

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

O carregamento de uma versão também a tornou a predefinida, por isso execute `default` quando quiser reverter.

### Associar a um agente e fazer uma pergunta

A associação requer uma região e um projeto que suportem o harness do Microsoft Copilot (pré-visualização). Fixe uma versão
para que o agente não mude quando o valor predefinido mudar:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

A resposta seguiu a lista de verificação da skill, incluindo a etapa de segurança da versão 2. Os agentes do harness
só estão acessíveis através do respetivo ponto final do agente e precisam de uma conversa em cada chamada, que
`ask` trata.

## 4. Limpeza

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Elimine o agente de skill com a API de agentes (`force`), e depois elimine a implementação de embeddings:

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

## Resolução de problemas

| Sintoma | Solução |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | Utilize `--sku-name GlobalStandard`. |
| A segunda sessão da Alice não recupera as memórias | A extração é assíncrona. Aguarde mais do que `MEMORY_UPDATE_DELAY`ou aumente `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` falha com um erro de autenticação | O azd mantém a sua própria sessão iniciada: execute `azd auth login`. O script do SDK utiliza `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Utilize `get_openai_client(agent_name=...)` como `manage_skill.py ask` faz. |
| `conversation parameter is required` | Crie primeiro uma conversa e transmita o respetivo ID. |
| Carregamento da skill rejeitado | Sem aspas `name` e `description`, o nome corresponde ao nome da skill e há um máximo de 512 ficheiros. |

## O que foi validado

**Em funcionamento (10 de dezembro de 2026, projeto descartável, North Central US):** a criação da implementação de embeddings,
do repositório de memória e do agente; a recuperação entre conversas para um utilizador e o isolamento para outro;
`search_memories`, `delete_scope`, a eliminação do repositório e do agente; a criação de uma skill com o SDK, a segunda versão, a listagem de
versões, a alteração do valor predefinido, a associação a um agente do harness do Copilot, um `ask`e a eliminação; a eliminação da implementação de
embeddings.

**Não verificado em funcionamento:** os `azd ai skill` comandos (a autenticação do azd falhou no ambiente de teste
e, por isso, foram apenas verificados offline com a ajuda da CLI), `azd ai skill download`, bem como
a associação de uma skill a uma caixa de ferramentas.

**Verificações offline:** `tests/test_memory_and_skills.py` verifica o front matter e as versões da skill, os comandos do README
e os exemplos auxiliares, sem acesso à rede.

## Fontes

- [Memória no Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Criar e utilizar memória](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Skills](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Utilizar ferramentas e skills com o harness do Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Calendário de descontinuação de modelos](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Formato Agent Skills](https://agentskills.io)

## Passos seguintes

Volte a [Lição 5](../lesson-5-hosted-agents-production/README.md) para o armazenamento de conversas, ou
avance para [Lição 6](../lesson-6-toolbox/README.md) para governar ferramentas e associar skills a uma caixa de ferramentas.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido utilizando o serviço de tradução automática [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, esteja ciente de que traduções automáticas podem conter erros ou imprecisões. O documento original na sua língua nativa deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas resultantes da utilização desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
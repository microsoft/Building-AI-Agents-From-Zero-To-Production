# Aula 14: Memória a longo prazo e competências reutilizáveis para agentes Foundry (pré-visualização)

> **Estado: pré-visualização. Verificado em 10 de dezembro de 2026.** Os repositórios de memória, a ferramenta de pesquisa de memória, as competências do Foundry
> e o Microsoft Copilot harness são funcionalidades em pré-visualização. Os nomes, limites e regiões podem
> mudar. Consulte os [Termos de Utilização Suplementares para Pré-visualizações do Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## O que vai aprender

- Como um **repositório de memória** mantém factos sobre um utilizador entre conversas e em que difere do
  armazenamento de conversas da [Aula 5](../lesson-5-hosted-agents-production/README.md).
- Como definir o âmbito da memória por utilizador, associá-la a um agente com a ferramenta de pesquisa de memória e eliminar as
  memórias de um utilizador.
- Como criar uma **skill** (um pacote com versões `SKILL.md` versionado), publicar a versão 2 e associar uma versão
  específica a um agente.
- Em que diferem as skills das ferramentas e dos servidores MCP que governou na [Aula 6](../lesson-6-toolbox/README.md).

## Pré-requisitos

| Requisito | Detalhes |
|------|--------|
| Projeto Foundry | Projeto Microsoft Foundry numa região que suporte memória (e o Copilot harness para o passo de associação da skill). Consulte as páginas do Learn em [Fontes](#sources). |
| Função | Foundry User no projeto |
| Modelo de chat | Uma `gpt-5.1` implementação (`FOUNDRY_MODEL`) |
| Modelo de incorporação | Uma implementação de incorporação no mesmo projeto (`MEMORY_EMBEDDING_MODEL`). O exemplo do Learn utiliza `text-embedding-3-small`. Consulte o calendário de descontinuação de modelos antes de escolher. |
| Ferramentas | Python 3.12+, sessão iniciada na CLI do Azure (`az login`), `azd` 1.40.2 ou posterior com a extensão `azure.ai.skills` 1.0.1 |
| Pacotes | `pip install -r requirements.txt` (utiliza `azure-ai-projects` 2.11.0) |
| Custo | A implementação de incorporação, as chamadas ao modelo e a extração de memória são faturadas. Mantenha a capacidade reduzida e limpe tudo no final. |

## 1. Conceitos

### Memória vs. histórico de conversas

| | Armazenamento de conversas (Aula 5) | Repositório de memória (esta aula, pré-visualização) | Histórico que armazena por conta própria |
|---|---|---|---|
| Contém | Cada turno de uma conversa | Factos sobre o utilizador, resumos e instruções aprendidas, destilados | O que quer que conceba |
| Duração | Uma conversa | Entre conversas, com uma chave `scope` | Até ser eliminado |
| Extração | Nenhuma (reprodução) | Feita automaticamente por um modelo de chat e, depois, incorporada para pesquisa | É feita por si |
| Necessita de | Um ID de conversa | Modelo de chat, modelo de incorporação e um âmbito por utilizador | Uma base de dados e código de recuperação |
| Eliminar | Eliminar a conversa | `delete_scope` de um utilizador ou eliminar o repositório | O seu código |

Utilize a memória para factos que o agente *aprendeu* sobre uma pessoa. Utilize o Foundry IQ ou o AI Search para conhecimento empresarial selecionado
e a pesquisa de ficheiros para os documentos do próprio utilizador.

### Skills vs. ferramentas vs. MCP

| | Ferramenta ou servidor MCP ([Aula 6](../lesson-6-toolbox/README.md)) | Skill (esta aula, pré-visualização) |
|---|---|---|
| O que é | Um ponto final invocável que *faz* algo | Uma pasta com um ficheiro `SKILL.md` que indica ao modelo *como* fazer algo |
| Controlo de versões | Versões da caixa de ferramentas | Versões imutáveis da skill e um valor predefinido que pode ser alterado |
| Executa código | Sim, no servidor | Não, são instruções (e ficheiros de referência opcionais) |

Uma skill pode ser fixada num agente de prompt que utiliza o Microsoft Copilot harness (pré-visualização), associada a
uma caixa de ferramentas ou transferida para um projeto de agente.

## 2. Memória

### Criar a implementação de incorporação

Um repositório de memória necessita de uma implementação de incorporação. Crie uma na sua conta Foundry (as implementações existem na
conta, não na subscrição). A capacidade 1 é suficiente para esta aula. Se `Standard` não estiver disponível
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

`setup` cria o repositório de memória (`MemoryStoreDefaultDefinition` com os seus modelos de chat e de incorporação,
com o perfil do utilizador e o resumo do chat ativados) e um agente de prompt com `MemorySearchPreviewTool`. O âmbito da ferramenta
é `{{$userId}}`, que o Foundry preenche com base no `x-memory-user-id` cabeçalho que envia em cada chamada.

`demo` executa três conversas:

1. Alice diz que é vegetariana, gosta de café de torra escura e trabalha em Python.
2. O script aguarda **uma vez** (70 s por predefinição) porque a extração é assíncrona e tem um período de espera reajustável por
   `update_delay`.
3. Uma conversa totalmente nova com Alice pergunta o que deve pedir. O agente recorda-se dos factos sobre ela.
4. Uma nova conversa com Bob faz a mesma pergunta. O agente não sabe nada sobre ele.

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

Os cinco itens incluíam factos do perfil, um resumo de chat e dois *procedimentais* itens (de instruções
aprendidas). A memória procedimental está ativada por predefinição, por isso espere mais do que os factos que introduziu.

### Privacidade e segurança

- Os repositórios de memória contêm dados pessoais. Informe os utilizadores sobre o que é guardado e disponibilize uma forma de o eliminarem
  (`delete_scope` por utilizador; a eliminação do repositório é irreversível).
- Utilize `user_profile_details` para excluir dados confidenciais e `default_ttl_seconds` (definido na criação)
  para expiração automática.
- A memória pode ser adulterada através de injeção de comandos. Utilize o Content Safety e teste com ataques adversariais.
- Limites: 100 âmbitos por repositório e 10 000 memórias por âmbito. Não suportado com uma VNet.

## 3. Skills

As duas versões da skill nesta pasta são `skills/dev-onboarding/v1` e `v2`. A versão 2 acrescenta uma
etapa obrigatória de formação em segurança. Cada pasta tem um ficheiro `SKILL.md` com `name` e `description` metadados
de front matter (ambos sem aspas; o nome contém letras minúsculas, algarismos e hífenes e tem, no máximo, 64 carateres).

### Com azd

O grupo de comandos é `azd ai skill` (singular). O front matter `name` tem de corresponder ao nome da skill,
por isso, utilize uma cópia da pasta cujo `name` corresponda à skill que criar.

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

`update` nunca altera uma versão existente; cria a seguinte. `--set-default-version` define a
predefinição para reversão.

### Com o SDK

`manage_skill.py` utiliza `project.beta.skills`. Compacta a pasta (com `SKILL.md` na raiz do arquivo
compactado), verifica o nome e carrega-o.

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

Carregar uma versão também a definiu como predefinida, por isso execute `default` quando quiser reverter.

### Associar a um agente e fazer uma pergunta

A associação requer uma região e um projeto que suportem o Microsoft Copilot harness (pré-visualização). Fixe uma
versão para que o agente não mude quando o valor predefinido mudar:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

A resposta seguiu a lista de verificação da skill, incluindo a etapa de segurança da versão 2. Os agentes harness
só estão acessíveis através do respetivo ponto final de agente e necessitam de uma conversa em cada chamada, o que
`ask` é tratado por.

## 4. Limpeza

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Elimine o agente skill com a API de agentes (`force`), e depois elimine a implementação de incorporação:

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
| A segunda sessão de Alice não recupera as memórias | A extração é assíncrona. Aguarde mais do que `MEMORY_UPDATE_DELAY`, ou aumente `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` falha com um erro de autenticação | azd gere a sua própria sessão iniciada: execute `azd auth login`. O script do SDK utiliza `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Utilize `get_openai_client(agent_name=...)` como `manage_skill.py ask` faz. |
| `conversation parameter is required` | Crie primeiro uma conversa e transmita o respetivo ID. |
| Carregamento da skill rejeitado | Sem aspas `name` e `description`, o nome corresponde ao da skill e há, no máximo, 512 ficheiros. |

## O que foi validado

**Em tempo real (10 de dezembro de 2026, projeto temporário, North Central US):** a criação da implementação de incorporação,
do repositório de memória e do agente; a recuperação entre conversas para um utilizador e o isolamento para outro;
`search_memories`, `delete_scope`, a eliminação do repositório e do agente; a criação de uma skill com o SDK, segunda versão, listagem de
versões, mudança do valor predefinido, associação a um agente Copilot harness, um `ask`, e eliminação; a eliminação da implementação de incorporação
.

**Não verificado em tempo real:** os `azd ai skill` comandos (a autenticação do azd falhou no ambiente de teste
e, por isso, foram verificados offline apenas com base na ajuda da CLI), `azd ai skill download`, bem como
a associação de uma skill a uma caixa de ferramentas.

**Verificações offline:** `tests/test_memory_and_skills.py` verifica o front matter e as versões da skill, os comandos do README
e os auxiliares de exemplo, sem ligação à rede.

## Fontes

- [Memória no Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Criar e utilizar memória](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Skills](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Utilizar ferramentas e skills com o Copilot harness](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Calendário de descontinuação de modelos](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Formato Agent Skills](https://agentskills.io)

## Próximos passos

Regresse à [Aula 5](../lesson-5-hosted-agents-production/README.md) para o armazenamento de conversas, ou
avance para a [Aula 6](../lesson-6-toolbox/README.md) para governar ferramentas e associar skills a uma caixa de ferramentas.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido utilizando o serviço de tradução automática [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, esteja ciente de que traduções automáticas podem conter erros ou imprecisões. O documento original na sua língua nativa deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas resultantes da utilização desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
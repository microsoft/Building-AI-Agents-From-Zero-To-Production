# Registo de alterações

Todas as alterações relevantes a **Criar agentes de IA do zero até à produção** estão documentadas aqui.

O formato baseia-se em [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Este curso é um currículo em constante evolução, e não um pacote de software com versões, por isso as entradas estão agrupadas
pela data em que um conjunto de alterações foi integrado, e não por um número de versão semântica.

## 11 de dezembro de 2026

- Atualizada a imagem base pública do dev container para
  `mcr.microsoft.com/devcontainers/python:3-3.12-bookworm`, mantendo o
  runtime Python 3.12 do curso e a fixação explícita da versão principal da imagem.
- Adicionada cobertura de CI que compila o dev container completo, executa o respetivo comando de configuração,
  verifica as dependências e executa o conjunto de testes da raiz como o utilizador não root `vscode` .
  Um teste de contrato offline impede que as atualizações da imagem alterem silenciosamente a versão de Python
  sem atualizar a matriz de CI do curso.

## 10 de dezembro de 2026

- Adicionada a [Lição 8: Agentes alojados no seu próprio cluster AKS](./lesson-8-hosted-agents-on-aks/README.md)
  para a **pré-visualização** da opção de utilizar o seu próprio AKS. Abrange quando a escolher, o modelo operacional partilhado
  e as identidades, as limitações da pré-visualização (incluindo a ausência de implementação de código-fonte, pelo que é necessária uma
  imagem de contentor), redes e permissões, e um passo a passo para implementar, invocar e monitorizar
  o agente. Inclui um agente de exemplo baseado num contentor com um `azure.yaml` que utiliza
  `agentHosting`, e uma `aks_preflight.py` ferramenta que verifica um cluster AKS face aos requisitos
  documentados. Inclui-se também uma nova `aks-hosted-agents` competência e testes offline. O
  agente de exemplo e a respetiva imagem de contentor foram executados numa `gpt-5.1` implementação ativa fora do AKS.
  O aprovisionamento do cluster, a implementação no AKS e a monitorização seguem o Microsoft Learn e o exemplo
  oficial e não foram executados de ponta a ponta, pois requerem uma subscrição com pré-visualização ativada e
  nós Kata sujeitos a custos.
- Adicionado um laboratório de [agentes com prompts guardados e ambiente de teste do Microsoft Copilot](./lesson-2-agent-development/saved-agents/README.md).
  Os formandos podem comparar uma definição de prompt com controlo de versões, um ambiente de teste de pré-visualização com uma área de trabalho
  de ficheiros por conversa e o runtime Python alojado existente. O exemplo do ambiente de teste permite ler ficheiros/e escrever
  sem ativar comandos de shell, obtenção de conteúdo da Web ou subagentes.
- Atualizadas as amostras executáveis para componentes do SDK compatíveis e com versões fixas. Corrigidos o registo do DevUI,
  a indexação do vector store, os dados de entrada da avaliação, a implementação alojada, a reprodução de conversas do ChatKit,
  a deteção autenticada do Toolbox e o tratamento de pedidos e/respostas A2A.
- Alargado o [CI do curso](./README.md#validate-the-samples) da compilação de bytes e das ligações para documentos alterados
  a testes de contrato em runtime, verificações do frontend e compilações de contentores que iniciam os agentes alojados da Lição 4
  e da Lição 8 para AKS, verificações das definições azd e todos os ficheiros Markdown mantidos.
  Os pedidos de pull e as execuções semanais não necessitam de credenciais do Azure. Um teste manual de fumo separado pode
  ter como destino uma implementação alojada existente, de prompt predefinido ou de ambiente de teste gerido. Os fluxos de trabalho do GitHub Actions
  são verificados com o actionlint, incluindo os modelos de implementação e avaliação da Lição 13.
  A primeira execução alojada no GitHub detetou dois defeitos que as execuções locais não podiam detetar: o lychee 0.24 voltou a empacotar
  o seu arquivo, pelo que o verificador de ligações passou para a versão `lychee-action` 2.9.0, e as sondas do contentor
  repetem agora qualquer erro de ligação, porque o Docker no Linux reinicia a ligação a uma porta publicada
  até o servidor dentro do contentor estar a escutar.
- Alargado o Dependabot para além do GitHub Actions, abrangendo os sete conjuntos de requisitos Python com versões fixas, o frontend do ChatKit
  e as imagens base dos contentores. As atualizações são agrupadas em pedidos de pull semanais, após um
  período de espera de sete dias, para que o fluxo de validação do curso as teste antes da integração.
- Atualizada a cadeia de ferramentas validada para **azd 1.40.2** e para a extensão **Foundry agents 1.3.1**
  (anterior. Os pedidos de pull testam estas versões fixas. A execução semanal também testa `1.0.0-beta.22`)a versão mais recente do azd e da
  extensão `azd ext install microsoft.foundry`, o método de instalação que as lições
  ensinam, para que uma nova versão a montante seja detetada antes de chegar aos formandos. O
  `microsoft.foundry` pacote não inclui a extensão Beta evaluations
  (`azure.ai.evaluations`, utilizada por `azd ai eval`) nem a extensão Beta dataset
  (`azure.ai.dataset`, utilizada por `azd ai dataset`); as lições que delas necessitam instalam-nas explicitamente.
  Uma execução de instalação limpa revelou que os comandos de conjuntos de dados da limpeza da Lição 9 não passavam a
  verificação da documentação enquanto a extensão não estivesse fixada.
- Adicionados testes de contrato offline do repositório (`tests/test_repository_contracts.py`). A execução da verificação de CI
  contra um manifesto deliberadamente incorreto revelou que o `azd ai agent doctor --local-only` azd
  não verifica se existe um ponto de entrada de implementação de código, pelo que os testes verificam a pasta do projeto,
  o ponto de entrada, o Dockerfile e as variáveis documentadas de cada definição azd. Também falham quando um conjunto de testes não está
  integrado no CI e analisam o código-fonte à procura de modelos descontinuados, clientes antigos e identificadores ou segredos ativos.
  Confirmou-se que cada regra falha perante uma violação inserida para o efeito, sem imprimir o valor correspondente.
- Adicionada uma verificação da documentação, `.github/scripts/check_azd_docs.py`, que resolve os `azd` comandos nos
  exemplos Markdown e nos blocos do GitHub Actions `run:` face às opções da CLI instalada, `--help`e falha
  perante um subcomando ou sinalizador desconhecido. É executada no CI com as versões das extensões fixadas em
  `.github/azd-extensions.txt`, e semanalmente com a versão mais recente, para que a alteração do nome de um sinalizador seja detetada
  antes de afetar um formando. A execução local final, numa configuração azd limpa que continha apenas as extensões
  fixadas, verificou 337 comandos (em 64 blocos distintos) sem comandos desatualizados. Uma verificação anterior de um
  documento com seis erros inseridos detetou os seis.
- Documentado o ciclo de vida dos modelos e adicionado um mecanismo de proteção semanal. O Microsoft Learn indica que `gpt-5-codex` o modelo será descontinuado
  a 17 de março de 2027 e `gpt-5.1` a 13 de julho de 2027, pelo que o README da raiz e o `AGENTS.md` curso indicam agora essas datas e
  explicam como mudar para um modelo mais recente. `.github/scripts/check_model_lifecycle.py` O
  consulta o calendário de descontinuação do Learn, encontra todos os modelos mencionados no código-fonte e emite um aviso 180 dias antes da descontinuação,
  falhando 60 dias antes. É executado segundo o calendário semanal, e não nos pedidos de pull. Os próprios modelos do curso
  não foram alterados e continuam a necessitar de uma decisão antes dessas datas.
- Executadas as Lições 1–7 num projeto Microsoft Foundry ativo (`gpt-5.1`) e corrigidos os problemas detetados.
  O cliente da Lição 7 lê agora o Agent Card A2A antes de chamar o servidor, e o servidor já não
  repete a resposta final. O primeiro teste de fumo ativo do agente alojado da Lição 4 respondeu a um pedido
  fora do âmbito, pelo que as instruções de âmbito são agora mais rigorosas e todo o conjunto de testes de fumo passa. Um
  exemplo da Lição 2 que requer um token pessoal do GitHub não foi executado, e os passos da Lição 5 para utilizar o seu próprio
  armazenamento e alojar capacidades não foram testados num ambiente ativo.
- Adicionada a [Lição 9: Otimizador de agentes](./lesson-9-agent-optimizer/README.md) (de pré-visualização), com um ciclo de
  otimização orientada por avaliação e análise de candidatos. O vencedor em ambiente ativo melhorou a pontuação medida,
  mas ajustou-se em excesso ao pequeno conjunto de dados, pelo que a lição exige uma avaliação com dados reservados antes da utilização.
- Adicionada a [Lição 10: Rotinas](./lesson-10-routines/README.md) (de pré-visualização), com execuções de agentes agendadas e
  acionadas por eventos, histórico de execuções, gestão do ciclo de vida e limpeza. As rotinas únicas e as de cinco minutos
  foram testadas em ambiente ativo; os percursos acionados por eventos estão documentados, mas não foram verificados.
- Adicionada a [Lição 11: Agentes de voz](./lesson-11-voice-agents/README.md), que aborda o percurso de voz gerido de disponibilidade geral
  e os limites da pré-visualização relacionados com funcionalidades em tempo real, telefonia e outras. Os clientes de texto escrito e WAV
  foram testados em ambiente ativo; um `azd deploy` percurso limpo e a entrada por microfone continuam por verificar.
- Adicionada a [Lição 12: Monitorização em produção](./lesson-12-production-monitoring/README.md), que aborda
  os rastos do Application Insights, KQL e a avaliação contínua. As consultas finais filtradas de execuções, volume e
  erros foram novamente executadas em ambiente ativo e contam uma vez os spans do agente do lado do servidor.
- Adicionada a [Lição 13: CI/CD para agentes](./lesson-13-agent-cicd/README.md), com modelos do GitHub Actions
  para verificações offline de pedidos de pull, testes de fumo em ambiente de teste, critérios de avaliação, promoção e reversão.
  Os comandos foram reproduzidos num projeto temporário; não foi executada uma execução alojada no GitHub nem o
  `azd pipeline config` foi executado.
- Adicionada a [Lição 14: Memória e competências](./lesson-14-memory-and-skills/README.md) (de pré-visualização), que aborda
  a memória entre conversas, o isolamento dos utilizadores, a eliminação de memória e as competências reutilizáveis com controlo de versões. Os
  fluxos de trabalho do SDK foram testados em ambiente ativo; as operações da `azd ai skill` CLI continuam por verificar.

## 2 de dezembro de 2026

### Adicionada a
- **Escolha do tipo de agente** na Lição 1: agentes de prompt do Foundry, de prompt com voz e agentes alojados;
  chamadas diretas à API Responses; agentes declarativos do Microsoft 365 Copilot e agentes de mecanismo personalizado; e
  o ambiente de teste do Microsoft Copilot como opção de runtime, e não como outro tipo de agente.
- Breves ligações nas Lições 4–7 que explicam por que razão o Developer Onboarding Agent utiliza um agente
  alojado, como os toolboxes abrangem vários tipos de agentes e em que diferem os subagentes integrados dos pares A2A em rede.
- Uma comparação para produção, um ponto de verificação de governação de runtime e um exercício de classificação de cenários
  na Lição 5, além de ligações para fontes atuais em todas as lições.

### Alterada a
- Validação da atualização face à documentação da Microsoft em **2 de dezembro de 2026**. O ambiente de teste do Microsoft
  Copilot no Foundry continua em **(pré-visualização)**, , com seleção apenas na criação, sem suporte para
  modelos próprios e sem recomendação para produção.
- Distinguida a atualização da pré-visualização do Copilot Studio **(de pré-visualização)**, , que cria um novo agente de ambiente de teste a partir de um
  agente padrão, da opção de runtime do Foundry, disponível apenas na criação.
- Corrigidas as orientações antigas: **Azure AI User → Foundry User**, gratuito/rastreio sempre ativo →
  telemetria configurada explicitamente com possíveis custos; migração em curso → o exemplo já
  migrado; e afirmações sobre o Code Interpreter → o exemplo de programação apenas com modelos fornecido.
- Separadas as redes privadas da opção básica de armazenamento/padrão: a rede virtual própria
  é compatível com ambas. Mantida a distinção entre Hosted Agent e Capability Host.
- Assinalados os excertos anteriores do SDK Toolbox como históricos ou ilustrativos e adicionadas ligações para as orientações atuais de gestão,
  sem alterar os exemplos de código nem as dependências fixadas. Clarificado que o guia de migração
  regista as assinaturas do SDK de julho, e não as versões atuais das dependências.
- Substituído o marcador de posição relativo às futuras opções de alojamento no README da raiz por uma visão geral dos tipos de agentes e
  alteradas para o passado as orientações sobre a descontinuação do GitHub Models.
- Reparadas as ligações para recursos do ChatKit e A2A que tinham mudado, ligada a documentação Learn MCP em vez do respetivo
  endpoint programático e removida da Lição 4 uma entrada inexistente do plano de implementação.

### Obsoleto / Removido
- **Os fluxos de trabalho declarativos do Foundry (em pré-visualização) foram descontinuados a 1 de dezembro de 2026.** Utilize uma orquestração baseada em código
  com o Microsoft Agent Framework num agente alojado. Isto não descontinua os fluxos de trabalho do Agent
  Framework. Consulte as [orientações de migração do serviço](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` continua a ser uma referência ao SDK de julho de 2026, e não um guia de alterações ao serviço.

## 13 de julho de 2026

### Adicionada a
- **higiene do repositório para partilha pública** — reforçada `.gitignore` com uma secção dedicada a
  Python, / blocos de notas, / segredos e / sistemas operativos (variantes de ficheiros de ambiente, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)mantendo todos os ficheiros `*.env.example`
  sob controlo de versões. Adicionados este `CHANGELOG.md`registo de alterações, um `AGENTS.md` guia do agente/para colaboradores e ficheiros de competências do curso
  .

### Alterada a
- preparação do repositório para partilha pública: removidos identificadores pessoais e de ambientes ativos
  (— nomes de contas, projetos, grupos de recursos e identidades —) da documentação publicada, e retirado do repositório o relatório interno de
  modernização/e análise de lacunas (cujo resumo dirigido aos formandos está incluído neste
  registo de alterações).

## [2026 Foundry modernisation]

Uma atualização técnica, terminológica e curricular completa, alinhando o curso com a plataforma
**Microsoft Foundry 2026** . Consulte `MIGRATION-GUIDE.md` os detalhes da migração ao nível do código.

### Adicionada a
- **Lição 5 – Agentes alojados em produção** (`lesson-5-hosted-agents-production/`): Hosted Agents vs
  Capability Hosts, Cosmos DB próprio / Storage, / AI Search, memória e persistência de threads,
  fluxos de aprovação Hosted MCP e uma lista de verificação de governação.
- **Lição 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): definir ferramentas uma única vez e geri-las
  centralmente, além de um exemplo executável de utilização (`toolbox_agent.py`) que acede a um toolbox através de um
  único endpoint MCP.
- **Lição 7 – Multi-Agent e A2A** (`lesson-7-multi-agent-a2a/`): expor um agente através do protocolo aberto
  Agent-to-Agent (A2A) e utilizar um agente remoto como par (`a2a_server.py`) por meio do protocolo
  (`a2a_client.py`). Validado de ponta a ponta em ambiente ativo.
- **Agente de recomendação de tarefas** (`lesson-2-agent-development/task-recommendation-agent.py`):
  implementa o Cenário 2 da Lição 1 utilizando o servidor MCP remoto do GitHub como ferramenta.
- **Script de configuração do armazenamento vetorial** (`setup_vector_store.py`): cria e preenche o armazenamento vetorial
  de que o agente de pesquisa de funcionários depende (anteriormente mencionado, mas em falta).
- **Teste rápido de CI + verificação estática** (`.github/workflows/smoke-test-hosted-agent.yml`): um `static` trabalho é executado
  `py_compile` e o markdown-link-check em cada PR/push; um `smoke` trabalho executa a ação AI Smoke Test
  contra um agente alojado e implementado (OIDC, `workflow_dispatch`).
- **Pré-requisitos e instruções de configuração** adicionados a cada lição e ao README raiz
  (Python 3.12+, `az login`, recomendações sobre modelos, custos e limpeza).
- **Novo documento de referência**: `MIGRATION-GUIDE.md`.

### Alterações
- **Mudança de marca**: *Azure AI Foundry* → **Microsoft Foundry** em todo o curso.
- **Migração do SDK** para a superfície atual do Microsoft Agent Framework — os exemplos passam agora a utilizar
  `agent-framework` `1.2.0` com `FoundryChatClient` e a **API Responses**, em substituição dos
  anteriores `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` padrões.
- **Dependências fixadas**: `requirements.txt` fixa agora `agent-framework`, `agent-framework-foundry`
  e os pacotes relacionados em vez de instalar versões pré-lançamento sem versão fixada, tornando os exemplos reproduzíveis.
- **Variáveis de ambiente** uniformizadas entre `deploy.py`, `agent.yaml`, `main.py` e os
  `.env.example` ficheiros.
- Os diagramas de arquitetura do README e o/catálogo de cenários do agente foram reescritos para corresponder ao código disponibilizado.

### Corrigido
- o link quebrado no README raiz para a Lição 4 (`lesson-4-agentdeployment`).
- Criado o README da Lição 3, que estava vazio (avaliações + observabilidade).
- Substituído o padrão obsoleto `asyncio.get_event_loop().run_until_complete` no agente de
  recomendação de aprendizagem.

### Obsoleto / Removido
- Removida toda a utilização dos modelos descontinuados **GPT-4o / GPT-4.1** Os exemplos de chat e avaliação utilizam agora os modelos
  **gpt-5.1**; os exemplos de programação utilizam **gpt-5-codex**.
- Documentado que **GitHub Models** será descontinuado a (30 de julho de 2026); o curso disponibiliza todos os modelos
  através do Microsoft Foundry e não depende do GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido utilizando o serviço de tradução automática [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, esteja ciente de que traduções automáticas podem conter erros ou imprecisões. O documento original na sua língua nativa deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas resultantes da utilização desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
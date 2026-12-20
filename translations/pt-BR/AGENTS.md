# AGENTS.md

Orientações para agentes de codificação de IA (e colaboradores humanos) que trabalham neste repositório. Se você é um
agente automatizado fazendo alterações aqui, leia este arquivo primeiro e siga-o.

## O que é este repositório

**Building AI Agents from Zero to Production** é um curso de aprendizado da Microsoft. Ele ensina desenvolvedores
a projetar, construir, avaliar, implantar e operar agentes de IA no **Microsoft Foundry** usando o
**Microsoft Agent Framework (MAF)**. O conteúdo está organizado como uma sequência de lições, cada uma com um
`README.md` e exemplos executáveis em Python.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
lesson-8-hosted-agents-on-aks/    Hosted agents on your own AKS cluster (preview) + AKS preflight check
lesson-9-agent-optimizer/         Improve an agent with the Agent Optimizer (preview)
lesson-10-routines/               Run agents on a schedule or an event with routines (preview)
lesson-11-voice-agents/           Voice agents: a managed voice agent and a no-microphone client
lesson-12-production-monitoring/  Tracing, KQL and continuous evaluation in production
lesson-13-agent-cicd/             Evaluation and smoke-test gates for agents in GitHub Actions
lesson-14-memory-and-skills/      Long-term memory and reusable skills (preview)
```

Documentação principal: `README.md` (comece aqui), `MIGRATION-GUIDE.md` (detalhes da migração do SDK), `CHANGELOG.md`.

## Regras de ouro

1. **Nunca faça commit de segredos.** Somente `*.env.example` arquivos são rastreados; os arquivos reais `.env` são
   ignorados pelo git. Não codifique endpoints, chaves, tokens ou strings de conexão em exemplos ou documentação.
2. **Não altere `translations/` nem `translated_images/`.** Eles são gerados automaticamente por uma
   Ação do GitHub de tradução. Nunca os edite manualmente; faça alterações na fonte apenas nos arquivos de lição do nível superior
   somente.
3. **Não use modelos obsoletos.** Use **`gpt-5.1`** para chat/avaliação e **`gpt-5-codex`** para programação.
   Deve **evitar** introduzir `gpt-4o`, `gpt-4.1`, ou qualquer modelo descontinuado, e não use *GitHub Models*
   (descontinuado em 30 de julho de 2026) — todos os modelos são disponibilizados pelo Microsoft Foundry. Os modelos são descontinuados de acordo com
   [o cronograma publicado pelo Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   em 10 de dezembro de 2026, `gpt-5-codex` será descontinuado em 17 de março de 2027 e `gpt-5.1` em 13 de julho de 2027. A execução semanal
   `check_model_lifecycle.py` avisa com 180 dias de antecedência e falha com 60 dias de antecedência. Quando isso acontecer, implante o
   substituto, altere os padrões, `.env.example` arquivos, `azure.yaml` e a documentação em conjunto e repita as
   verificações ao vivo das lições antes de fazer merge.
4. **Use a superfície atual do SDK.** Os exemplos têm como alvo os pacotes de componente do Agent Framework fixados em `requirements.txt`
   com `FoundryChatClient` e a **Responses API**. Não reintroduza os antigos
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` padrões.
5. **Mantenha a terminologia atual**: *Microsoft Foundry* (não “Azure AI Foundry”), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *agente hospedado no seu próprio cluster AKS (BYO AKS, versão prévia)*.

## Configuração

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # os exemplos se autenticam com sua identidade de desenvolvedor
cp .env.example .env         # então preencha o endpoint do seu projeto Foundry + modelo
```

Requisitos: **Python 3.12+**, o **Azure CLI**, e acesso a um projeto **Microsoft Foundry**
com um modelo da série GPT-5 implantado. Cada README da lição lista seus próprios pré-requisitos e as variáveis de ambiente
que precisa (veja o `.env.example` no nível da lição quando presente).

## Executando exemplos

A maioria dos exemplos da lição 2 inicia uma **DevUI** local em uma porta dedicada (por exemplo 8090–8096); o servidor A2A
na lição 7 escuta na porta 9000. Verifique o docstring/README de cada exemplo para o comando exato
e a porta. Como os exemplos chamam endpoints do Foundry ao vivo, eles precisam de um `.env` válido e `az login`.

## Validando alterações

Use os [comandos de validação no README](./README.md#validate-the-samples).
Execute cada suíte de testes de contrato do Python no ambiente específico do próprio `requirements.txt`.

- **Verificação estática (deve passar antes do commit):** compile cada exemplo em bytecode.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  No Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Links Markdown:** A CI verifica todo o Markdown de origem usando lychee. Confira as âncoras locais offline
  e os links públicos com `.github/lychee.toml`.
- **Testes de contrato offline:** `tests/test_repository_contracts.py` faz a compilação falhar quando um azd
  `azure.yaml` aponta para um projeto, ponto de entrada ou Dockerfile inexistente, lê uma variável não documentada em nenhum README ou
  `.env.example` documento, ou quando uma suíte de testes está ausente da matriz de CI. Também verifica os arquivos-fonte em busca de
  modelos descontinuados, clientes legados, endpoints do GitHub Models e identificadores ou segredos ativos. Suas
  mensagens identificam o arquivo e a regra, nunca o valor correspondente.
- **Definições do azd e comandos documentados:** o `manifests` job de CI instala as extensões do azd listadas
  em `.github/azd-extensions.txt`, executa `azd ai agent doctor --local-only` em cada `azure.yaml` que
  encontrar e executa `python .github/scripts/check_azd_docs.py`, que verifica exemplos em Markdown e
  GitHub Actions `run:` blocos em busca de `azd` comandos, subcomandos e sinalizadores ausentes da
  CLI instalada. Os pull requests usam as versões fixadas do azd e das
  extensões; a programação semanal também executa a versão mais recente (`azd ext install
  microsoft.foundry`), para que uma alteração upstream apareça ali antes de chegar aos alunos. Coloque
  `docs-check: skip` na linha anterior a um bloco de código para isentar um exemplo intencional de um comando descontinuado.
  Localmente, instale as mesmas extensões e execute o script a partir da raiz do repositório.
- **Ciclo de vida dos modelos:** na programação semanal e nas execuções manuais (não em pull requests, porque consulta
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` localiza todos os nomes de modelos usados nos
  arquivos-fonte e os compara com a programação de descontinuação do Learn. Emite um aviso 180 dias antes da descontinuação e falha
  60 dias antes ou assim que um modelo é descontinuado. Os modelos proibidos pelo curso são ignorados.
- **Teste de fumaça:** `.github/workflows/smoke-test-hosted-agent.yml` pode invocar uma implantação hospedada existente,
  um prompt padrão ou uma implantação gerenciada do harness (`workflow_dispatch` em `main`, OIDC).
  As verificações de PR não exigem credenciais nem implantações do Azure. A lição de hospedagem do AKS
  (Lição 8) é coberta apenas offline: testes unitários e `azd ai agent doctor --local-only`.

A CI descobre automaticamente `.py` arquivos e `azure.yaml` definições, então novos exemplos são incluídos sem editar
o fluxo de trabalho. Uma nova suíte de testes (uma `tests/` pasta ao lado de uma `requirements.txt`) precisa de uma entrada na
`python-samples` matriz; o teste de contrato falha até que ela seja adicionada. Não faça commit de código que falha
`py_compile`.

## Convenções de commit

- Escreva commits focados com mensagens claras e no imperativo.
- Inclua o trailer de co-autor em commits assistidos por agente:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Não comite caches gerados, ambientes virtuais ou arquivos `.env` (todos git-ignored).

## Onde fazer alterações específicas

| Alteração | Localização |
|--------|----------|
| Narrativa do curso / texto da aula | `lesson-*/README.md` (somente na origem — nunca `translations/`) |
| Código executável | `lesson-*/**.py`, `setup_vector_store.py` |
| Dependências | `requirements.txt` arquivos (mantenha as versões fixadas). O Dependabot abre atualizações semanais agrupadas; faça merge delas somente quando o fluxo de validação do curso passar |
| Documentação de variáveis de ambiente | `.env.example`, no nível da aula `.env.example` |
| CI / verificação estática | `.github/workflows/` |
| Habilidades do curso para assistentes de IA | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido usando o serviço de tradução por IA [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, por favor, esteja ciente de que traduções automatizadas podem conter erros ou imprecisões. O documento original em seu idioma nativo deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas decorrentes do uso desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
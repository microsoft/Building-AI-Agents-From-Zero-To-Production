# Criar agentes de IA do zero à produção

![Criar agentes de IA do zero à produção](../../translated_images/pt-PT/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Suporte multilingue

#### Traduções mantidas com o [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Árabe](../ar/README.md) | [Bengali](../bn/README.md) | [Búlgaro](../bg/README.md) | [Birmanês (Myanmar)](../my/README.md) | [Chinês (Simplificado)](../zh-CN/README.md) | [Chinês (Tradicional, Hong Kong)](../zh-HK/README.md) | [Chinês (Tradicional, Macau)](../zh-MO/README.md) | [Chinês (Tradicional, Taiwan)](../zh-TW/README.md) | [Croata](../hr/README.md) | [Checo](../cs/README.md) | [Dinamarquês](../da/README.md) | [Neerlandês](../nl/README.md) | [Estónio](../et/README.md) | [Finlandês](../fi/README.md) | [Francês](../fr/README.md) | [Alemão](../de/README.md) | [Grego](../el/README.md) | [Hebraico](../he/README.md) | [Hindi](../hi/README.md) | [Húngaro](../hu/README.md) | [Indonésio](../id/README.md) | [Italiano](../it/README.md) | [Japonês](../ja/README.md) | [Canarês](../kn/README.md) | [Khmer](../km/README.md) | [Coreano](../ko/README.md) | [Lituano](../lt/README.md) | [Malaio](../ms/README.md) | [Malayalam](../ml/README.md) | [Marata](../mr/README.md) | [Nepalês](../ne/README.md) | [Pidgin nigeriano](../pcm/README.md) | [Norueguês](../no/README.md) | [Persa (Farsi)](../fa/README.md) | [Polaco](../pl/README.md) | [Português (Brasil)](../pt-BR/README.md) | [Português (Portugal)](./README.md) | [Punjabi (Gurmukhi)](../pa/README.md) | [Romeno](../ro/README.md) | [Russo](../ru/README.md) | [Sérvio (Cirílico)](../sr/README.md) | [Eslovaco](../sk/README.md) | [Esloveno](../sl/README.md) | [Espanhol](../es/README.md) | [Suaíli](../sw/README.md) | [Sueco](../sv/README.md) | [Tagalo (Filipino)](../tl/README.md) | [Tâmil](../ta/README.md) | [Telugu](../te/README.md) | [Tailandês](../th/README.md) | [Turco](../tr/README.md) | [Ucraniano](../uk/README.md) | [Urdu](../ur/README.md) | [Vietnamita](../vi/README.md)

> **Preferir clonar localmente?**
>
> Este repositório inclui traduções em mais de 50 idiomas, o que aumenta significativamente o tamanho da transferência. Para clonar sem as traduções, use o checkout esparso:
>
> **Bash / macOS / Linux:**
> ```bash
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone '/*' '!translations' '!translated_images'
> ```
>
> **CMD (Windows):**
> ```cmd
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone "/*" "!translations" "!translated_images"
> ```
>
> Isto dá-lhe tudo o que precisa para concluir o curso com uma transferência muito mais rápida.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Um curso que ensina os fundamentos do ciclo de vida de desenvolvimento de agentes de IA

[![Licença do GitHub](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![Contribuidores do GitHub](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![Problemas do GitHub](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![Pedidos de pull do GitHub](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![Aceitamos pedidos de pull](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Discord do Microsoft Foundry](https://discord.gg/Kuaw3ktsu6)

## 🌱 Como começar

Este curso inclui lições que abordam os fundamentos da criação e implementação de agentes de IA.

Cada lição baseia-se na anterior, por isso recomendamos que comece pelo início e avance até ao fim.

Se quiser explorar mais tópicos relacionados com agentes de IA, pode consultar o [Curso de agentes de IA para principiantes](https://aka.ms/ai-agents-beginners).

### Conheça outros alunos e obtenha respostas às suas perguntas

Se ficar bloqueado ou tiver dúvidas sobre a criação de agentes de IA, junte-se ao nosso canal dedicado do Discord no [Discord do Microsoft Foundry](https://discord.gg/Kuaw3ktsu6).

### O que precisa

As lições 1 e 5 centram-se em decisões de conceção e produção. As restantes lições incluem exemplos executáveis. Pode [criar um fork deste repositório](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) para criar a sua própria cópia.

Atualmente, este curso utiliza:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — um projeto com um modelo **da série GPT-5** implementado (por exemplo `gpt-5.1`). **Não** utilize os modelos GPT-4o descontinuados / GPT-4.1.
- [CLI do Azure](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — inicie sessão com `az login` antes de executar qualquer exemplo
- **Python 3.12 ou posterior**

Certifique-se de que tem acesso a estes serviços antes de começar.

**Ciclo de vida dos modelos:** Os modelos do Foundry são descontinuados de acordo com um calendário publicado. A 10 de dezembro de 2026, o Microsoft Learn indica que `gpt-5-codex` (o modelo do agente de programação) será descontinuado a **17 de março de 2027** e que `gpt-5.1` a **13 de julho de 2027**; os modelos GPT-5 e GPT-6 mais recentes estão geralmente disponíveis. A maioria dos exemplos de agentes de texto lê o nome da implementação a partir de uma variável de ambiente, como `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` ou `MODEL_DEPLOYMENT`; alguns exigem-na, enquanto outros fornecem um valor predefinido. Para mudar para um modelo mais recente, implemente-o e altere a variável do exemplo ou a configuração guardada do agente. Alguns manifestos definem diretamente um modelo, incluindo o da Lição 8, `azure.yaml`. Consulte o [calendário de descontinuação de modelos](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) antes de começar. Uma verificação semanal de CI avisa quando um modelo mencionado neste curso está próximo da descontinuação.

### Desenvolver num contentor

A [configuração do devcontainer](../../.devcontainer/devcontainer.json) utiliza a imagem pública
`mcr.microsoft.com/devcontainers/python:3-3.12-bookworm` e fornece Python 3.12,
Node.js 22, Azure CLI, Azure Developer CLI (`azd`), Docker CLI e extensões de Python e Bicep
para o VS Code. Também funciona no GitHub Codespaces. O prefixo `3-` fixa a versão principal da
imagem; `3.12` fixa o Python à versão utilizada pela CI do curso.
A configuração do contentor não requer um registo privado nem iniciar sessão no Azure.

1. Para desenvolvimento local, instale o Docker Desktop (ou outro runtime compatível com Docker) e a extensão do VS Code **Dev Containers** , e inicie o Docker.
2. Abra este repositório no VS Code e execute **Dev Containers: Reopen in Container** na Paleta de Comandos, ou crie um Codespace para o repositório.
3. Aguarde que a configuração instale os requisitos de Python na raiz em `/home/vscode/.venvs/course`, selecionado automaticamente para Python e novos terminais. Não ative um ambiente virtual criado no sistema operativo anfitrião.
4. Crie um ficheiro `.env` na raiz, a partir de [`.env.example`](../../.env.example), preservando os valores existentes, e preencha as definições do projeto do Microsoft Foundry e do modelo.
5. No terminal do contentor, inicie sessão com `az login --use-device-code`. Para as lições de implementação, execute também `azd auth login --use-device-code`.

Siga as instruções da lição para executar os exemplos. As portas da DevUI **8090-8096**, do A2A
a porta do servidor **9000**, e as portas do ChatKit **3000** e **8001** são encaminhadas automaticamente.
Não são iniciados agentes nem aprovisionados recursos do Azure durante a configuração do contentor.

A Lição 4 inclui dependências adicionais para o backend, o agente alojado e o frontend. Siga as respetivas
[instruções de configuração](./lesson-4-agentdeployment/README.md), utilizando ambientes virtuais separados
para os componentes Python, para que cada um utilize os seus próprios requisitos.
Instale os pacotes do frontend com `npm ci`
a partir do respetivo diretório do frontend.

O Python 3.12 do contentor de desenvolvimento pode executar os exemplos do curso e o ChatKit. Para o
próprio runtime alojado, utilize o Dockerfile de Python 3.13 ou o `azd` código-fonte de implementação
da lição; ambos selecionam o runtime independentemente do contentor de desenvolvimento.

Ao utilizar o GitHub Codespaces no browser, inicie o frontend a partir desse diretório
com o respetivo nome de anfitrião encaminhado explicitamente autorizado, executando
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

O contentor pode aceder ao daemon Docker do anfitrião para criar imagens da Lição 4. Abra apenas
repositórios fidedignos no contentor, pois o acesso ao Docker permite controlar o daemon do anfitrião.
As credenciais do Azure não são montadas a partir do anfitrião; inicie novamente sessão
no contentor depois de o reconstruir. Os ficheiros `.env` existentes nunca são substituídos pela configuração do contentor.

> **💰 Custos e limpeza.** As lições práticas criam recursos reais do Azure — um projeto do Microsoft Foundry
> e uma implementação de modelo, um arquivo vetorial e (nas Lições 4–6,) agentes alojados e caixas de ferramentas.
> Estes recursos podem gerar custos enquanto existirem. Quando terminar uma lição — ou o curso — elimine os
> recursos de que já não precisa. A forma mais simples é colocar tudo num grupo de recursos dedicado
> e eliminar o grupo inteiro quando terminar:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Também pode eliminar agentes individuais, arquivos vetoriais e caixas de ferramentas no portal do Foundry.

> **Nota sobre os modelos.** Este curso disponibiliza todos os modelos através do **Microsoft Foundry**. e **não**
> utiliza o *GitHub Models*, , que foi descontinuado a **30 de julho de 2026** — o Microsoft Foundry é o
> percurso oficial de migração. Se tiver código antigo que chama o GitHub Models, aponte-o para uma implementação de modelo do Foundry
> em alternativa.

Comece por [Escolher um tipo de agente](./lesson-1-agent-design/README.md#choosing-an-agent-type)
para comparar os agentes de prompt e alojados do Foundry, o harness do Microsoft Copilot **(em pré-visualização)** no
Foundry e os agentes do Microsoft 365 Copilot. O curso mantém a lógica do Developer Onboarding Agent
no seu código, enquanto o Foundry gere o respetivo alojamento em produção.

Para ver a diferença no código, execute o laboratório do [agente de prompt guardado e do harness gerido](./lesson-2-agent-development/saved-agents/README.md). O agente de prompt predefinido devolve uma lista de verificação de integração. O exemplo do harness guarda-a num espaço de trabalho de conversação e lê-a na interação seguinte. Utilize a [Lição 4](./lesson-4-agentdeployment/README.md) em alternativa, quando precisar que o Foundry execute o seu próprio processo Python. Consulte a [tabela de disponibilidade do Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) antes de escolher um modelo, ferramenta ou runtime de pré-visualização.

## 🗃️ Lições

| **Lição**         | **Descrição**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Conceção de agentes](./lesson-1-agent-design/README.md)       | Introdução ao nosso caso de utilização do agente «Developer Onboarding» e à conceção de agentes eficazes  |
| [Desenvolvimento de agentes](./lesson-2-agent-development/README.md)  | Com o Microsoft Agent Framework, (MAF), crie um conjunto de agentes especializados para ajudar os novos programadores a integrarem-se.       |
| [Avaliações de agentes](./lesson-3-agent-evals/README.md)  | Utilize o Microsoft Foundry para avaliar o desempenho dos nossos agentes de IA e descobrir como melhorá-lo. |
| [Implementação de agentes](./lesson-4-agentdeployment/README.md)   | Utilize agentes alojados do Microsoft Foundry e o OpenAI ChatKit para ver como implementar um agente de IA em produção.       |
| [Agentes alojados em produção](./lesson-5-hosted-agents-production/README.md)   | Leve um agente alojado até à produção empresarial: agentes alojados vs. anfitriões de capacidades, armazenamento próprio, memória e governação.       |
| [Caixa de ferramentas Microsoft](./lesson-6-toolbox/README.md)   | Defina ferramentas uma vez e faça a gestão centralizada: crie uma caixa de ferramentas, utilize-a a partir de um agente através de um único ponto final MCP e versione ferramentas em segurança.       |
| [Multiagente e A2A](./lesson-7-multi-agent-a2a/README.md)   | Componha agentes como serviços em rede: exponha um agente através do protocolo aberto Agent-to-Agent (A2A) e utilize um agente remoto como peer.       |
| [Agentes alojados no seu próprio AKS (Pré-visualização)](./lesson-8-hosted-agents-on-aks/README.md)   | Execute um agente alojado num cluster Kubernetes que gere: utilize o seu próprio AKS, o modelo operacional partilhado, uma verificação prévia do cluster e um guia de implementação.       |
| [Otimizador de agentes (Pré-visualização)](./lesson-9-agent-optimizer/README.md)   | Melhore um agente através de um ciclo orientado por avaliações: avalie uma linha de base, deixe o Agent Optimizer propor candidatos e, em seguida, reveja e aplique o melhor.       |
| [Rotinas (Pré-visualização)](./lesson-10-routines/README.md)   | Execute um agente segundo uma agenda ou em resposta a um evento, consulte o histórico de execuções e elimine rotinas para que deixem de consumir tokens.       |
| [Agentes de voz](./lesson-11-voice-agents/README.md)   | Dê voz a um agente: crie um agente de voz gerido, interaja com ele a partir de Python sem microfone e aborde o fluxo de eventos, a latência e a segurança.       |
| [Monitorização em produção](./lesson-12-production-monitoring/README.md)   | Opere um agente após o lançamento: envie rastreios para o Application Insights, consulte-os com KQL e avalie o tráfego em tempo real através de avaliação contínua (pré-visualização).       |
| [CI/CD para agentes](./lesson-13-agent-cicd/README.md)   | Evite regressões nos agentes: execute avaliações e testes de fumo no GitHub Actions e promova uma versão testada para produção.       |
| [Memória e competências (Pré-visualização)](./lesson-14-memory-and-skills/README.md)   | Dê a um agente memória de longo prazo entre conversas e empacote competências reutilizáveis e versionadas que associa aos agentes.       |


## Validar os exemplos

O [fluxo de trabalho de validação do curso](../../.github/workflows/smoke-test-hosted-agent.yml) é executado em pedidos pull, envios para `main`e semanalmente. A execução semanal deteta alterações fora deste repositório, incluindo dependências, novas versões de azd ou da extensão Foundry e documentação movida. Estes trabalhos precisam de acesso à rede para instalar pacotes, mas **não precisam de uma conta Azure, implementação de modelo, PAT ou `.env`**.

| Verificação | Reproduzir localmente |
| --- | --- |
| Comportamento dos exemplos Python e compatibilidade do SDK | Utilize um **ambiente virtual separado** na raiz do repositório (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13, em conformidade com o respetivo runtime)e `lesson-4-agentdeployment/chatkit-server` (3.12)Em cada um, execute `python -m pip install -r requirements.txt`, `python -m pip check`e, em seguida, execute `python -m unittest discover -v -s tests`. |
| Contentor de desenvolvimento | A CI compila a `.devcontainer` configuração completa, incluindo as funcionalidades e `postCreateCommand`e, em seguida, executa `python -m pip check` e a suite de testes da raiz como `vscode` no ambiente virtual do curso. Para reproduzir, recrie o contentor de desenvolvimento no VS Code ou no Codespaces e execute essas verificações no respetivo terminal. Os testes de contrato do repositório também exigem que a versão de Python corresponda à matriz de CI do curso. |
| Contratos do repositório | Parte da suite de testes da raiz (`tests/test_repository_contracts.py`). Falha quando uma definição azd aponta para um ponto de entrada, Dockerfile ou pasta de projeto inexistente, lê uma variável não documentada ou tem uma suite de testes que a CI não executa. Também analisa o código-fonte em busca de modelos descontinuados, clientes legados e identificadores ou segredos ativos. |
| Frontend do ChatKit | Em `lesson-4-agentdeployment/chatkit-server/frontend`, execute `npm ci` e `npm run build` com Node.js 22. |
| Empacotamento da implementação | A CI compila o Bicep opcional do registo, cria as imagens Docker do agente alojado da Lição 4 e do agente AKS da Lição 8 a partir dos respetivos requisitos fixados e verifica `/readiness` em cada uma. Executa `azd ai agent doctor --local-only` com um ponto final de teste não encaminhável em cada `azure.yaml` no curso (alojado, harness gerido e [alojado em AKS](./lesson-8-hosted-agents-on-aks/README.md) atualmente). Os pedidos pull utilizam versões fixadas do azd e das extensões (`.github/azd-extensions.txt`); a execução semanal também instala as versões mais recentes com `azd ext install microsoft.foundry`. Não implementa um agente. |
| Sintaxe dos fluxos de trabalho | A CI executa o actionlint no fluxo de trabalho do curso e nos modelos de implementação e avaliação da Lição 13. Localmente, execute `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| Comandos azd documentados | `python .github/scripts/check_azd_docs.py` verifica exemplos Markdown e blocos do GitHub Actions `run:` e falha quando um `azd` comando, subcomando ou sinalizador não existe na CLI instalada. Execute-o depois de instalar as extensões indicadas em `.github/azd-extensions.txt`; não precisa de iniciar sessão. |
| Ciclo de vida dos modelos | Na execução semanal, `python .github/scripts/check_model_lifecycle.py` compara todos os modelos mencionados no código-fonte com [o calendário de descontinuação do Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule). Emite um aviso 180 dias antes da descontinuação e falha 60 dias antes. |
| Documentação e sintaxe | A CI compila os ficheiros Python controlados pelo controlo de versões e verifica os caminhos locais, as âncoras e as ligações públicas no Markdown de origem. As traduções geradas não são editadas. |

**O que requer o Azure:** as verificações locais não conseguem determinar se um modelo está disponível na sua região, se uma identidade consegue ler os seus dados ou se um agente dá uma resposta útil. Para realizar um teste de fumo a uma implementação **existente** , execute **Validação do curso Foundry → Executar fluxo de trabalho** em `main`Escolha `hosted`, `prompt`ou `harness` e forneça o nome do agente correspondente. A verificação do prompt/harness confirma o runtime guardado, envia um prompt através do ponto final Responses associado ao agente, exige texto concluído e não vazio e limpa a respetiva conversa. A verificação do agente alojado utiliza os [casos de teste de fumo da Lição 4](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json). Nenhum dos trabalhos implementa um agente.

Configure a variável do repositório `FOUNDRY_PROJECT_ENDPOINT`e os segredos `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` e `AZURE_SUBSCRIPTION_ID` para uma identidade GitHub [federada através de OIDC](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) com **acesso de Foundry User** ao projeto de teste. As chamadas a modelos e ferramentas podem ter custos. Utilize [a Lição 3](./lesson-3-agent-evals/README.md) para a avaliação da qualidade; um teste de fumo bem-sucedido não é uma avaliação da qualidade.

## 🎒 Outros cursos

A nossa equipa produz outros cursos! Veja:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j para principiantes](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js para principiantes](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain para principiantes](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / Agentes
[![AZD para principiantes](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![IA de Edge para principiantes](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP para principiantes](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Agentes de IA para principiantes](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Série de IA generativa
[![IA generativa para principiantes](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![IA generativa (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![IA generativa (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![IA generativa (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### Aprendizagem fundamental
[![Aprendizagem automática para principiantes](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![Ciência de dados para principiantes](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![IA para principiantes](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![Cibersegurança para principiantes](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![Desenvolvimento Web para principiantes](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![IoT para principiantes](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![Desenvolvimento de XR para principiantes](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Série Copilot
[![Copilot para programação em par com IA](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot para C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Aventura Copilot](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Contribuir

Este projeto aceita contribuições e sugestões. A maioria das contribuições exige que aceite um
Contrato de Licença de Contribuidor (CLA) que declara que tem o direito de nos conceder, e que efetivamente nos concede,
os direitos de utilizar a sua contribuição. Para obter mais informações, visite <https://cla.opensource.microsoft.com>.

Quando submeter um pedido pull, um bot do CLA determinará automaticamente se precisa de fornecer
um CLA e assinalará o pedido pull em conformidade (por exemplo, com uma verificação de estado ou um comentário). Basta seguir as instruções
fornecidas pelo bot. Só terá de o fazer uma vez em todos os repositórios que utilizam o nosso CLA.

Este projeto adotou o [Código de Conduta de Código Aberto da Microsoft](https://opensource.microsoft.com/codeofconduct/).
Para obter mais informações, consulte as [Perguntas frequentes sobre o Código de Conduta](https://opensource.microsoft.com/codeofconduct/faq/) ou
contacte [opencode@microsoft.com](mailto:opencode@microsoft.com) se tiver outras perguntas ou comentários.

## Marcas registadas

Este projeto pode conter marcas registadas ou logótipos de projetos, produtos ou serviços. A utilização autorizada das marcas registadas ou dos logótipos da Microsoft
está sujeita às
[Diretrizes de Marca e Marcas Registadas da Microsoft](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
A utilização de marcas registadas ou logótipos da Microsoft em versões modificadas deste projeto não pode causar confusão nem sugerir o patrocínio da Microsoft.
Qualquer utilização de marcas registadas ou logótipos de terceiros está sujeita às políticas desses terceiros.

## Obter ajuda

Se ficar bloqueado ou tiver dúvidas sobre a criação de aplicações de IA, junte-se ao:

[Discord do Microsoft Foundry](https://discord.gg/Kuaw3ktsu6)

Se tiver comentários sobre o produto ou encontrar erros durante o desenvolvimento, visite:

[![Fórum de Programadores do Microsoft Foundry](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido utilizando o serviço de tradução automática [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, esteja ciente de que traduções automáticas podem conter erros ou imprecisões. O documento original na sua língua nativa deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas resultantes da utilização desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->
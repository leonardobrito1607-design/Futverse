# Futverse — Auditoria técnica da base de reconstrução
**Data da auditoria:** 26/12/2026  
**Branch:** `rebuild/second-major-native-mobile`  
**Base examinada:** arquivo exportado pelo workflow `export-rebuild-source.yml` (V16.1.1 + patches V16.1.2/V17/V18).

## Resultado executivo

A auditoria confirma que a versão Android atual ainda não é um jogo Android nativo. A Activity Java instancia uma `WebView`, carrega `assets/index.html` e injeta a ponte JavaScript `FutverseAndroid`. A interface e grande parte da lógica de apresentação continuam dentro de um HTML monolítico. A reconstrução nativa é, portanto, uma mudança arquitetural real, não um redesenho CSS.

**Decisão:** manter esta branch isolada; não substituir a versão estável; construir a aplicação Android nativa por módulos; migrar os recursos de forma incremental e verificável; preservar o formato de save atual até que um adaptador versionado e testado prove compatibilidade.

## Inventário observado

| Componente | Estado medido |
|---|---|
| Activity Android | Uma `MainActivity.java` (19.191 bytes), baseada em WebView |
| UI principal | `pwa/index.html` com 1.051.203 bytes; 6.868 linhas de scripts inline |
| Motor Living World | JavaScript puro em IIFE, 44.683 bytes |
| Assets Android | Cópias locais do HTML, motor JS, manifest e registry |
| Persistência atual | `localStorage`, chave legada `footballUniverse2027`; exportação/importação JSON via ponte Android |
| Identidade Android | `com.futverse.app`, orientação paisagem, modo imersivo |
| Save | Serialização contém `formatVersion`; preservar o formato e as migrações já existentes |
| Testes automatizados | 5 suites Node.js: core regression, data coverage, squad strength, living world e startup safety |

## Referências visuais recuperadas

As imagens da biblioteca do projeto foram localizadas e devem ser tratadas como especificações visuais, não como referências genéricas:

- **Menu Principal Futverse no Estádio:** composição cinematográfica em paisagem; estádio noturno; marca Futverse no alto à esquerda; três ações grandes e empilhadas à esquerda (JOGAR, CONFIGURAÇÕES, SOBRE); bola com trilhas verde-limão à direita; versão no canto superior direito; barra inferior de identidade.
- **Painel de Interface do Futverse** e **Interfaces do Futverse: Gestão e Glória no Futebol:** colagens com telas de abertura, menu, seleção de salvamento, perfil de clube, classificação, elenco/formação, perfil de jogador e notícias.
- **Colagem de Interfaces Futverse de Futebol:** painel de referência de telas múltiplas com linguagem consistente verde/preto, painéis arredondados, escudos e conteúdo de gerenciamento.

Regras visuais derivadas:
1. Paisagem fixa e composição desenhada para viewport landscape, sem layouts de site responsivo empilhados.
2. Menu de abertura com arte de estádio e ações claras, não uma página de conteúdo.
3. Navegação por fluxos e telas de jogo; cada tela tem uma hierarquia própria e contexto persistente.
4. Cartões, escudos, tabelas e informações devem manter escala e alinhamento consistentes.
5. Animações e feedback são parte da experiência, mas devem respeitar desempenho e acessibilidade.
6. Não usar imagens de referência como telas estáticas clicáveis; reconstruir componentes funcionais.

## Testes de linha de base executados localmente

| Teste | Resultado |
|---|---|
| `node --check living-world-engine.js` | PASS |
| `node tests/core-regression.test.cjs` | PASS |
| `node tests/squad-strength.test.cjs` | PASS |
| `node tests/startup-safety.test.cjs` | PASS |
| `node tests/living-world.test.js` | PASS — teste de 200 temporadas |
| `node scripts/generate-local-fallback-pngs.cjs` + `node tests/data-coverage-2027.test.cjs` | PASS — 1.645 clubes canônicos; 146 competições; 30 estaduais; 2027 Séries A–D totalizando 160 clubes distintos |

A suite de cobertura de dados falhou na primeira execução porque os PNGs fallback gerados não existiam no checkout exportado. Após executar o gerador de assets previsto pelo projeto, a suite passou. A geração reportou 443 artes fallback de clubes e 30 de estaduais; elas são fallback gráfico, não evidência de escudos oficiais verificados.

## Bloqueios e limites da linha de base

- A tentativa de executar o Gradle Wrapper localmente não conseguiu baixar Gradle porque o ambiente estava sem resolução de DNS/rede (`services.gradle.org`). Isso não é um erro de compilação do código; significa que o build Android ainda não foi validado neste ambiente.
- Não há código Kotlin/Compose na base examinada. A configuração Android contém apenas o plugin Android e a dependência AndroidX WebKit.
- A lógica de interface está fortemente concentrada no HTML único. A extração de domínio, navegação, persistência e dados precisa ser planejada antes de retirar a WebView.
- O motor Living World é apenas um dos módulos do simulador. O restante do motor de competições/partidas está embutido no HTML; não presumir que o arquivo Living World representa todo o motor.

## Plano técnico imediato

1. Congelar a base V17/V18 e preservar artefatos/saves de teste.
2. Mapear todas as estruturas de estado, funções de simulação, regras, migrações e rotas de interface que hoje estão no HTML.
3. Criar testes de contrato e fixtures sintéticas de save (nunca usar ou sobrescrever saves pessoais).
4. Estabelecer a linha de base de inicialização, navegação, simulação, memória, CPU e armazenamento.
5. Definir arquitetura Android nativa e dependências compatíveis, validando um protótipo mínimo em CI antes de migrar sistemas.
6. Migrar por domínio com adaptadores versionados e testes de equivalência; nenhuma remoção de legado sem cobertura.
7. Construir a UI nativa por telas, usando as referências visuais recuperadas e revisão visual por resolução.
8. Só depois realizar otimização, soak tests, validação física e pacote de release.

## Critérios para avançar de fase

- Nenhuma perda de funcionalidades essenciais nem dados de carreira.
- Testes antigos passam, novos testes de contrato passam e divergências são explicadas.
- Saves legados importam, salvam, reabrem e exportam sem perda.
- A UI final não usa WebView como camada de apresentação.
- Todas as telas principais são revisadas contra as imagens selecionadas.
- Build reproduzível e instalação/abertura testadas em emulador e dispositivo Android.
- Métricas de desempenho comparadas à linha de base antes de declarar ganho.

**Status:** auditoria da base concluída; reconstrução de código ainda não concluída. Nenhum APK da Segunda Grande Atualização deve ser distribuído nesta fase.

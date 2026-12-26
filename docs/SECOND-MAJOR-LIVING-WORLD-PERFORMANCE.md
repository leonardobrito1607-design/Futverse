# Futverse — diagnóstico de custo dos testes do mundo vivo

Data: 26/12/2026

## Reexecução e resultado

O teste `tests/living-world.test.js` foi iniciado novamente com limite ampliado de execução e voltou a exceder o tempo disponível. Não foi aprovado nesta reexecução. O código do teste foi inspecionado para localizar a causa estrutural; não houve alteração do motor nesta etapa.

## Carga observada no próprio teste

- A fixture padrão cria 1.645 clubes e suas estruturas de perfil/tabela.
- O teste principal executa 200 encerramentos de temporada sobre essa mesma base.
- A rotina verifica o estado de todos os jogadores, unicidade de IDs, cobertura de elencos e invariantes após a simulação.
- Depois do cenário longo, ainda executa compactação/hidratação do save e verificações de compatibilidade.
- Um segundo cenário executa 12 temporadas em duas fixtures de 120 clubes para testar determinismo.

A combinação de 1.645 clubes × 200 temporadas é um teste de estresse de longo prazo, não um teste rápido de regressão. Seu tempo elevado não demonstra, por si só, que a simulação está incorreta; também não permite declarar desempenho aprovado.

## Plano de decomposição sem reduzir a cobertura

1. **Smoke rápido:** fixture pequena (por exemplo 20 clubes), uma temporada, invariantes básicos e idempotência.
2. **Determinismo:** duas fixtures pequenas/médias com mesma seed, comparadas após várias temporadas.
3. **Escala de temporada:** 1.645 clubes por uma temporada, verificando cobertura de elenco, IDs, limites de jogadores e memória.
4. **Longevidade:** 200 temporadas em fixture menor, mantendo as verificações de evolução, aposentadoria, transferências, resumos e idempotência.
5. **Compatibilidade de save:** compact/hydrate em fixtures pequenas e grandes, formatos legados 1/2 e formato atual 3.
6. **Estresse completo:** manter o cenário original 1.645 × 200 como execução noturna/CI estendida, com timeout explícito e medição de duração/memória.

## Regra de aceitação

A decomposição só será considerada válida quando os testes menores cobrirem os mesmos invariantes do teste original e o teste de estresse completo continuar disponível. Não remover o teste de 200 temporadas, não reduzir silenciosamente o número de clubes e não marcar como aprovado enquanto o teste integral não terminar.

## Próxima otimização a investigar

Instrumentar tempos por etapa dentro de `processSeasonEnd` (evolvePlayers, renewContracts, generateYouth, updateManagers, runTransferMarket, ensureSquads), com profiling desligado por padrão. A medição deve usar a mesma fixture/seed e não alterar a ordem aleatória nem o estado do motor. Só otimizar depois de identificar a etapa dominante e criar teste de equivalência do resultado.

## Profiling incremental realizado (26/12/2026)

A fixture de 1.645 clubes foi executada com medição por etapa em uma cópia temporária instrumentada do motor; o arquivo oficial não foi alterado. Resultados de três temporadas consecutivas (ms aproximados, variam por máquina):

| Etapa | Temporada 1 | Temporada 2 | Temporada 3 |
|---|---:|---:|---:|
| evolvePlayers | 120 | 15 | 30 |
| renewContracts | 10 | 15 | 41 |
| generateYouth | 20 | 19 | 53 |
| updateManagers | 8 | 4 | 6 |
| runTransferMarket | 46 | 60 | 179 |
| ensureSquads | 35 | 89 | 108 |

A primeira temporada inclui custo adicional de inicialização/JIT. A amostra sugere que mercado de transferências e recomposição de elencos merecem investigação prioritária; não prova que sejam os únicos gargalos. A soma das etapas não representa o tempo total de parede e a instrumentação altera ligeiramente o custo.

Uma execução separada de 100 temporadas foi interrompida pelo limite de 300 segundos após registrar 71 temporadas. O tempo medido dentro de cada chamada de processSeasonEnd variou aproximadamente de 0,27 a 0,88 segundo, mostrando que o custo externo/GC e a evolução do cenário também precisam ser observados. O teste integral original de 200 temporadas permanece reprovado por timeout, não por falha de asserção.

## Decisão atual

Não foi aplicada otimização ao motor ainda. A próxima alteração deve começar com profiling sem instrumentação invasiva e microbenchmarks reproduzíveis para runTransferMarket e ensureSquads. Qualquer cache compartilhado deve ser invalidado quando clubes, competições, elencos ou perfis mudarem; qualquer otimização deve preservar a sequência determinística de RNG e ser comparada contra snapshots de referência. Não trocar o teste integral por uma fixture menor como se fosse equivalente.

## Benchmark incremental incorporado ao repositório

Foi adicionado `tests/living-world-benchmark.cjs`, sem alterar `living-world-engine.js` nem substituir o teste de estresse original. O script aceita `FUTVERSE_BENCH_CLUBS` e `FUTVERSE_BENCH_SEASONS`, mede inicialização, tempo por temporada, memória do processo e cobertura de elencos.

Validação local concluída: `node --check tests/living-world-benchmark.cjs` e `FUTVERSE_BENCH_SEASONS=3 node tests/living-world-benchmark.cjs`. Na amostra de 1.645 clubes × 3 temporadas: 100% de cobertura de elencos, 33.187 jogadores ativos, cerca de 2,25 s totais e 44,9 MB de heap usado ao final. São números de uma execução específica, não metas universais de desempenho.

O script é uma ferramenta incremental de diagnóstico; o teste original de 1.645 clubes × 200 temporadas continua obrigatório e sem aprovação até concluir integralmente.

## Otimização de indexação de elencos — primeira alteração aplicada

Foi preparada uma alteração pequena em `ensureSquads()`: antes, a função percorria `world.players` uma vez para criar o conjunto de IDs, outra vez em `squadCounts()` para contar jogadores por clube e uma terceira vez para agrupar os elencos. A nova implementação constrói os três índices em uma única passagem, mantendo separadas e idênticas as condições de elegibilidade usadas para contagem e agrupamento. O comportamento para jogadores sem clube também foi mantido no mapa de roster; eles não entram na contagem por clube.

### Verificação de equivalência

- Comparação determinística de 10 temporadas, 1.645 clubes: SHA-256 do estado final idêntico entre baseline e versão otimizada (`d6f5bda864efb8958da77560a1a0a01857d3336c6a495cf4668858907797665b`). JSON final: 10.754.530 caracteres nas duas versões.
- Diagnóstico final idêntico: 33.721 jogadores, 290 transferências, 1.645 clubes com elencos completos, 100% de cobertura.
- Benchmark incremental de 50 temporadas: aprovado, 1.645 clubes, cobertura de 100%, 33.368 jogadores ativos; aproximadamente 18,7 s nesta execução.
- Benchmark de 200 temporadas: excedeu o limite de execução de 240 s; não aprovado.
- Teste integral `tests/living-world.test.js`: excedeu o limite de 300 s; não aprovado.
- Regressões principais após a alteração: 127/128 aprovadas, uma pendência conhecida de auditoria de estádios; testes de elenco, inicialização e cobertura 2027 aprovados.

### Integração na reconstrução da fonte

A alteração foi adicionada como patch versionado e o workflow de exportação foi atualizado para aplicá-la após a base V17, sincronizar as três cópias do motor (raiz, PWA e assets Android) e incluir o benchmark no pacote de fonte. O primeiro workflow falhou ao aplicar uma versão inicial do hunk; o patch foi corrigido e a execução de jobs falhos foi solicitada. A validação final depende do resultado dessa nova execução do GitHub Actions.

A otimização não modifica RNG, contratos de jogadores, transferências, evolução, aposentadorias ou regras de temporada. Nenhuma outra otimização foi aplicada.

## Integração na fonte exportada — verificação concluída

O workflow `export-rebuild-source.yml` foi ajustado para aplicar a otimização por um script Python com guarda de versão, sincronizar o motor na raiz/PWA/assets Android e gerar os PNGs de fallback locais no momento da exportação. A primeira tentativa com patch textual falhou por incompatibilidade do hunk após a aplicação do patch V17; foi substituída pelo script de alteração condicionada, que recusa modificar uma versão não reconhecida. A execução seguinte do workflow concluiu com sucesso.

Artefato de fonte validado: workflow run `51889896124`, artifact `17889096952` (`Futverse-Reconstruction-Source`). Após baixar e extrair o artefato, foram confirmados:

- SHA-256 idêntico nas três cópias do motor: `1311b2dc21f68f26b4a793ab65a639b4e835af276446fa9f1eaa66aa8a549d2f`.
- 443 PNGs de fallback de clubes e 30 emblemas estaduais gerados e presentes também nos assets Android. São artes locais genéricas identificadas como não oficiais; não substituem a validação de escudos oficiais.
- `node --check` aprovado para as três cópias do motor e para o benchmark.
- Teste de elencos aprovado; teste de inicialização/segurança aprovado; regressão principal 127/128 (a auditoria de estádios segue pendente); cobertura de dados 2027 aprovada.
- Benchmark de 10 temporadas aprovado: 1.645 clubes, 33.721 jogadores, 100% de cobertura, cerca de 2,83 s nesta execução.

O teste integral de 200 temporadas continua sem aprovação: o benchmark de 200 temporadas excedeu 240 s e `tests/living-world.test.js` excedeu 300 s. O próximo trabalho deve decompor esse teste para localizar a etapa que cresce ao longo de décadas, sem remover o cenário original nem reduzir seus critérios.

## Testes de longevidade e escala separados

Para separar custo de longevidade do custo de escala, foram criados dois testes adicionais sem remover nem enfraquecer `tests/living-world.test.js`:

- `tests/living-world-longevity.test.cjs`: 120 clubes por 200 temporadas. Aprovado localmente; terminou com 2.457 jogadores, 37.647 aposentadorias acumuladas, 800 transferências, 100% de cobertura, 100 resumos retidos, idempotência e round-trip de save aprovados.
- `tests/living-world-scale.test.cjs`: 1.645 clubes em uma temporada. Aprovado localmente; 29.610 jogadores iniciais, 30.116 após a temporada, 29 transferências e 100% de cobertura.

Os dois testes foram adicionados ao workflow de exportação para acompanhar a fonte reconstruída. Isso demonstra longevidade em escala reduzida e escala mundial em uma temporada; não substitui o estresse combinado de 1.645 clubes × 200 temporadas, que segue pendente por timeout.

## Segunda rodada de redução de passagens pelo banco de jogadores

O patcher foi ampliado para consolidar também:

- `trimPlayers()`: o conjunto de IDs é construído durante o agrupamento por clube, eliminando uma varredura adicional.
- `generateYouth()`: contagem por clube e conjunto de IDs são construídos na mesma passagem.

As três transformações (ensureSquads, trimPlayers e generateYouth) são aplicadas pelo script `scripts/apply-living-world-optimization.py`, que é idempotente e interrompe a reconstrução se não reconhecer exatamente a estrutura esperada. O script reproduz o motor otimizado a partir do baseline V17 e não altera as regras de negócio.

### Equivalência e testes no artefato exportado

- SHA-256 final das três cópias do motor: `575f450bc845ab0bd325ca81f238253d06f2d6fefaea9bcb0bdcb87b348331e9`.
- Comparação determinística baseline × otimizado, 1.645 clubes × 10 temporadas: estado final idêntico, SHA-256 `d6f5bda864efb8958da77560a1a0a01857d3336c6a495cf4668858907797665b` e mesmo tamanho JSON (10.754.530 caracteres).
- Teste de longevidade: 120 clubes × 200 temporadas aprovado; 2.457 jogadores ativos, 37.647 aposentadorias acumuladas, 800 transferências, 100% de cobertura, idempotência e round-trip de save aprovados.
- Teste de escala: 1.645 clubes × 1 temporada aprovado; 29.610 jogadores iniciais, 30.116 após a temporada e 100% de cobertura.
- Benchmark padrão: 1.645 clubes × 10 temporadas aprovado; 33.721 jogadores e 100% de cobertura, aproximadamente 2,58 s nesta execução.
- Regressões: elencos e inicialização aprovados; cobertura 2027 aprovada; regressão principal 127/128 com a auditoria de estádios ainda pendente.

A fonte exportada no workflow `51890673315` (artefato `17888913517`) foi baixada e testada após a reconstrução. As três cópias do motor estão byte a byte idênticas; 443 PNGs de fallback de clubes e 30 emblemas estaduais existem tanto na PWA quanto nos assets Android. Essas imagens de fallback são arte local não oficial.

O estresse combinado de 1.645 clubes × 200 temporadas ainda excede os limites de execução observados (240–300 s). A divisão dos testes comprova longevidade reduzida e escala mundial de uma temporada, mas não encerra esse requisito de estresse combinado. A auditoria de estádios também continua pendente.


## Perfil instrumentado do estresse combinado

Foi adicionado `tests/living-world-profile.cjs`, um instrumento diagnóstico que registra por temporada o tempo de processamento, população ativa, jogadores gerados/aposentados, transferências, registros arquivados, heap utilizado, limite de heap e RSS. O script não altera o motor. Um modo opcional força GC entre temporadas e exige `node --expose-gc`.

Execuções locais no artefato otimizado:

- 1.645 clubes × 100 temporadas: concluído. Soma dos tempos medidos dentro de `processSeasonEnd`: 29,50 s; média 295 ms/temporada; mediana 289,8 ms; P95 383 ms. Média das primeiras 10 temporadas: 316 ms; das últimas 10: 291,5 ms. População final: 33.509 jogadores (estável na faixa de 33,4–33,6 mil). Heap observado no início/fim do registro: 20,7/120,5 MB; RSS: 78,9/209 MB.
- 1.645 clubes × 200 temporadas: a execução foi interrompida pelo limite de 240 s do ambiente após 95 temporadas. Até o ponto de interrupção, a média medida por temporada foi 359,2 ms, com heap de 123,5 MB e RSS de 211,5 MB. Não é um resultado aprovado.
- Repetição com GC explícito após cada temporada: também atingiu o limite do ambiente antes de completar 200 temporadas (89 temporadas observadas). Isso não demonstra que GC seja a causa nem que o modo resolva o problema.

Interpretação provisória: no trecho concluído de 100 temporadas, o tempo interno por temporada não apresenta tendência de crescimento e o total de jogadores permanece estável. O heap cresce entre coletas, enquanto o RSS sobe de forma gradual; a execução de 200 temporadas, porém, continua sem conclusão. Os dados atuais não isolam a causa do timeout: pode envolver pausas de runtime/GC, carga do ambiente ou outras operações do processo. Não foi aplicada nenhuma alteração de produção com base nessa hipótese.

Próximo passo: executar o profiler em ambiente controlado com telemetria de GC e CPU (e repetir o mesmo seed), depois comparar com perfil de heap/CPU antes de otimizar qualquer etapa. O requisito de 1.645 × 200 permanece aberto.


## Reexecução independente no artefato nativo mais recente (26/12/2026)

Após a compilação Kotlin/Java do workflow **51946208605**, o pacote-fonte exportado foi extraído e os testes de desempenho foram reexecutados localmente:

- Escala mundial, 1.645 clubes × 1 temporada: **aprovado**, 550,3 ms, 30.116 jogadores finais, 100% de cobertura.
- Benchmark, 1.645 clubes × 10 temporadas: **aprovado**, 2.528 ms totais, 33.721 jogadores finais, 100% de cobertura; RSS observado de aproximadamente 121,9 MB e heap usado de 50,6 MB ao final.
- Longevidade, 120 clubes × 200 temporadas: **aprovado**, 2.457 jogadores finais, 37.647 aposentadorias, 800 transferências, 100% de cobertura, 100 resumos retidos, round-trip de save e idempotência aprovados.

Os tempos variam por ambiente e não devem ser tratados como garantia de desempenho em aparelho. O cenário combinado de **1.645 clubes × 200 temporadas continua sem aprovação**; os testes separados não substituem esse requisito.


## Aprovação do estresse combinado em CI (26/12/2026)

A execução **52001034338** do workflow `Futverse — export reconstruction source` concluiu com sucesso o teste original combinado `tests/living-world.test.js`, usando o artefato reconstruído do branch nativo. Esta execução substitui o estado anterior de timeout documentado acima para a versão testada; não apaga os resultados históricos das execuções anteriores.

Resultado observado no runner Linux do GitHub Actions:

- **1.645 clubes × 200 temporadas: aprovado**.
- 33.466 jogadores ativos ao final; 5.800 transferências; 11.536 mudanças de treinador; 515.178 aposentadorias acumuladas.
- Cobertura de elencos: 100%; 100 resumos de temporada retidos; 300 notícias no limite configurado.
- Save do mundo vivo: 1.569.364 bytes; save compacto: 1.569.394 bytes.
- Determinismo, idempotência, round-trip de save e isolamento do gerador aleatório: todos **PASS**.
- Tempo de parede: **23,13 s**; pico de RSS: **253.732 KiB**; código de saída 0.

O mesmo workflow também aprovou a compilação Kotlin/Compose e Java e exportou o pacote-fonte. Os testes menores de escala e longevidade também passaram. A medição de 23,13 s e o pico de RSS pertencem ao runner Linux do CI e não são uma previsão direta de tempo ou consumo no Android. A aprovação elimina o bloqueio do teste de estresse combinado para esta versão do motor, mas não substitui testes de desempenho em aparelhos reais nem a avaliação de realismo esportivo.

## Correção de cobertura posicional em elencos — 26/12/2026

Uma auditoria adicional de qualidade, além da contagem de jogadores por clube, encontrou que a cobertura de elenco podia permanecer em 100% enquanto a composição por posição se degradava após aposentadorias e transferências. Na fixture de 120 clubes × 200 temporadas, 51 clubes tinham pelo menos uma posição abaixo da composição-base; houve clubes sem goleiro disponível. A causa era o reabastecimento condicionado apenas ao total de 18 atletas ativos, sem reparar posições ausentes quando o elenco já atingia esse total.

Foi adicionado o patch guardado `scripts/apply-living-world-position-balance.py`. Ele reconcilia as quantidades mínimas por posição a cada reabastecimento sazonal, libera jogadores gerados excedentes quando há excesso em outras posições e preserva jogadores identificados como reais. O patch recusa alterações se não reconhecer exatamente a implementação esperada de `ensureSquads`.

Novo teste `tests/living-world-position-balance.test.cjs`: 120 clubes × 200 temporadas, auditoria a cada 25 temporadas, mínimo de 18 atletas ativos, template posicional completo, IDs únicos, 100% de cobertura, round-trip de save. Resultado local: **PASS**; 0 clubes com posições faltantes, 2.826 atletas ativos ao final, 800 transferências, 45.119 aposentadorias; elencos entre 18 e 24 jogadores.

O teste e o patch foram adicionados ao workflow de reconstrução. Na execução **52003860751**, a etapa de reconstrução e testes (incluindo o novo teste posicional) passou, assim como o estresse combinado original de **1.645 clubes × 200 temporadas**. A compilação Kotlin/Compose e Java ainda estava em execução no momento desta atualização. A medição de 120 clubes é uma fixture de regressão, não uma validação da distribuição de elencos reais do banco 2027.

## Limite de inscrição por competição — 26/12/2026

O motor agora separa o tamanho do elenco do clube da lista elegível em cada competição. O padrão é **25 inscritos por clube e por competição**. Um campeonato pode definir outro limite em `registrationLimit`, `maxRegisteredPlayers` ou `rules.registrationLimit`; na ausência de regra explícita, aplica-se 25.

A seleção procura preservar cobertura por setor (goleiros, defesa, meio-campo e ataque) antes de completar a lista com os melhores jogadores restantes. O limite afeta a força de elenco usada naquela competição e a elegibilidade para escalação/estatísticas de partidas; não elimina atletas do elenco global nem impede que o clube mantenha mais de 25 jogadores.

Novo teste: `tests/competition-registration.test.cjs`. Cenários verificados: padrão 25, exceções 18 e 22, lista sem duplicações, cobertura dos setores, elenco global com 34 atletas e bloqueio de participações de jogadores não inscritos. Resultado local: aprovado.

## Lista de inscritos fixa por competição — 26/12/2026

A primeira implementação calculava os 25 elegíveis novamente a cada partida. Isso permitiria que uma contratação posterior ao prazo entrasse automaticamente na lista. A regra foi refinada: a primeira utilização do clube na competição cria um registro por temporada, competição e clube, com IDs dos atletas e limite aplicável. O registro fica no estado do save e permanece estável até uma atualização explícita pela função `refreshCompetitionRegistration`, destinada a uma janela oficial de inscrição/substituição.

Jogadores que saem do clube deixam de estar disponíveis na escalação, mas novas contratações não entram automaticamente em uma lista já fechada. A mudança de temporada cria uma chave nova, sem reutilizar a lista anterior. O teste `tests/competition-registration.test.cjs` agora inclui uma contratação de overall 99 após o fechamento, confirma que ela fica de fora até atualização explícita, verifica o limite de 25 e a serialização do registro.

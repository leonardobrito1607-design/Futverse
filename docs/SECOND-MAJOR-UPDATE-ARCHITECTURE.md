# Futverse — Segunda Grande Atualização
## Reconstrução integral do jogo mobile

**Branch:** `rebuild/second-major-native-mobile`  
**Escopo:** reconstrução completa de produto, arquitetura, sistemas, dados, simulação, interface e experiência Android. Não é uma atualização apenas visual.

## Visão e objetivo

Transformar o Futverse em um jogo mobile de gerenciamento de futebol com acabamento, desempenho, estabilidade e experiência comparáveis aos de um título comercial distribuído pela Google Play Store. O objetivo é que o jogador sinta que está usando um jogo Android de verdade, e não um site aberto dentro de um aplicativo.

A reconstrução deve rever tudo que compõe o jogo. Não presumir que a arquitetura atual ou o motor atual precisam ser mantidos intactos. Cada sistema será auditado e a decisão será preservar, otimizar, reescrever ou remover com base em qualidade, desempenho, utilidade e integridade dos dados.

## Diagnóstico atual

A versão Android existente desenha a interface principal por meio de uma WebView que carrega HTML. Isso explica parte da aparência de navegador e também cria limites de integração e otimização. A solução final não deve depender de uma página web para apresentar o jogo.

## Escopo da reconstrução

1. **Arquitetura e plataforma:** migrar para arquitetura Android nativa, com Kotlin e Jetpack Compose para interface; separar apresentação, domínio, simulação, persistência, rede/recursos e serviços de plataforma.
2. **Motor de simulação:** auditar e otimizar o motor inteiro. Reescrever módulos quando necessário, com testes de equivalência e regressão para preservar regras, resultados esperados e profundidade da simulação. Não manter JavaScript apenas por conveniência se ele se tornar gargalo; qualquer runtime legado é temporário e só pode permanecer se medições comprovarem que é adequado.
3. **Dados e mundo do futebol:** revisar esquema, normalização, carregamento, índices, memória, atualizações e consistência de clubes, jogadores, elencos, competições, calendários, regras e histórico. Remover duplicações, dados inúteis e metadados supérfluos sem empobrecer o universo jogável.
4. **Sistemas de jogo:** revisar carreira, temporada, partidas, calendário, competições, transferências, finanças, evolução, força dos elencos, estatísticas, notícias/eventos, configurações e demais sistemas existentes. Cada recurso deve ter propósito claro, desempenho medido e integração coerente.
5. **Interface e experiência:** construir navegação e telas nativas, com fluxo de jogo, painéis, hierarquia visual, transições, feedback, estados de carregamento/erro e componentes responsivos à paisagem. Seguir as referências visuais selecionadas, em vez de usar imagens apenas como inspiração vaga.
6. **Desempenho e recursos:** medir tempo de inicialização, tempo de troca de tela, duração da simulação, uso de CPU/RAM, armazenamento, tamanho do pacote, consumo de bateria e travamentos. Definir metas após estabelecer uma linha de base em aparelhos e emuladores representativos.
7. **Experiência Android:** orientação paisagem, modo imersivo, tratamento de ciclo de vida, pausa/retomada, áudio, vibração/feedback quando apropriado, permissões mínimas, acessibilidade, restauração após encerramento e comportamento offline conforme os recursos do jogo.
8. **Qualidade de produto:** ícone, splash screen, nome, versão, assinatura, política de privacidade se houver coleta de dados, página de loja, screenshots e requisitos de distribuição serão revisados antes de uma eventual publicação. Não afirmar que o jogo está publicado ou pronto para a Play Store sem cumprir os processos reais de conta, assinatura, políticas e testes do Google Play.

## Simplificação com critério

“Retirar informações desnecessárias” significa:
- remover duplicações, telas redundantes, indicadores sem utilidade, logs expostos ao jogador, controles confusos e conteúdo técnico que não pertence à experiência normal;
- consolidar informações relacionadas e mostrar detalhes avançados apenas quando necessários;
- reduzir processamento repetido, payloads, consultas, cópias em memória e assets duplicados;
- preservar dados históricos e ferramentas importantes para a simulação;
- não apagar funcionalidades importantes nem dados dos saves apenas para reduzir tamanho.

Toda remoção precisa de inventário, justificativa e teste de regressão.

## Preservação e migração

- Preservar o pacote Android `com.futverse.app`, salvo decisão técnica fundamentada.
- Inventariar formatos de carreira e salvamento antes de qualquer migração.
- Criar migrações versionadas, idempotentes, com backup e rollback.
- Testar importação, exportação e round-trip de cópias reais de saves.
- Nunca usar ou sobrescrever saves pessoais durante testes automatizados.
- Manter a versão atual intacta em sua branch; desenvolver a reconstrução isoladamente.
- Nenhuma decisão de arquitetura deve ser tratada como definitiva antes de protótipo, medição e revisão.

## Etapas de trabalho

1. Inventário completo do código, sistemas, dados, assets, dependências, dívida técnica e formatos de save.
2. Linha de base de desempenho e matriz de bugs/regressões.
3. Arquitetura-alvo, protótipos técnicos e decisão sobre reescrita ou migração de cada módulo.
4. Fundação nativa: navegação, tema, componentes, estado, persistência e serviços Android.
5. Migração dos sistemas e do motor, com testes de equivalência contínuos.
6. Migração e validação dos dados do mundo do futebol.
7. Implementação das telas seguindo as referências aprovadas.
8. Otimização e testes de carga, longa duração e consumo de recursos.
9. Testes de compatibilidade de saves, dispositivos, orientação, ciclo de vida e uso offline.
10. Candidata de release, auditoria final, documentação e pacote de distribuição.

## Portões obrigatórios de qualidade

- Build reproduzível, análise estática e dependências auditadas.
- Testes unitários, integração e regressão para todos os sistemas essenciais.
- Testes de equivalência do motor e simulações longas, incluindo múltiplas temporadas.
- Cobertura de dados e validação de integridade do universo de clubes/competições/jogadores.
- Testes de migração, backup, restauração e round-trip dos saves.
- Testes automatizados e manuais de navegação em todas as telas.
- Testes em múltiplas resoluções/densidades landscape e dispositivos de desempenho diferente.
- Perfil de CPU, memória, armazenamento, inicialização, simulação e bateria, com comparação à linha de base.
- Testes de estabilidade prolongada, retomada após interrupção e tratamento de falhas.
- Revisão visual tela a tela contra as referências selecionadas.
- Garantia de que a interface de jogo não é uma WebView disfarçada.
- APK/AAB, metadados, assinatura, checksum, diagnósticos e artefatos conferidos antes da entrega.

## Definição de pronto

O projeto só pode ser chamado de concluído quando todos os sistemas planejados estiverem inventariados e tratados, os portões de qualidade estiverem aprovados, não houver bugs críticos conhecidos, os saves de teste forem preservados e a experiência visual e de desempenho tiver sido validada. Compilar ou abrir o aplicativo não significa que a reconstrução terminou.

**Princípio central:** elevar o Futverse como produto completo. Qualidade, desempenho, profundidade e confiabilidade acima de rapidez ou de uma entrega apenas cosmética.


## Fundação inicial da interface nativa — validada em CI (26/12/2026)

Foi adicionada uma primeira camada de apresentação Jetpack Compose, sem substituir ainda a Activity/WebView que mantém o jogo legado acessível:

- NativeLauncherScreen.kt: tema escuro próprio, verde-lima, layout paisagem em duas áreas e ações de entrada/configurações/sobre por callbacks.
- NativeSaveSelectionScreen.kt: componente de seleção de carreiras com slots identificados, temporada, partidas, data de atualização e callbacks explícitos para abrir/criar/voltar.
- NativeSaveSlotUiModel: modelo de apresentação separado do armazenamento real; nenhum slot fictício é criado.
- FutverseNativeTheme: cores e tema centralizados.

A fundação é deliberadamente isolada. Não foi ligada à MainActivity nem ao armazenamento WebView; isso evita expor uma tela nova que ainda não consegue listar/importar/abrir as carreiras reais. A integração só deve ocorrer depois de implementar o repositório de saves, a descoberta de todos os slots, o backup bruto V19 e a navegação/estado da aplicação.

### Configuração e validação

- AGP 9.5.3 usa Kotlin integrado; o plugin org.jetbrains.kotlin.android foi removido após o compilador confirmar que ele entra em conflito com o suporte Kotlin integrado do AGP 9.
- Plugin do compilador Compose alinhado ao Kotlin 2.4.10.
- Compose BOM 2026.04.01 (linha estável Compose 1.11) e Activity Compose 1.13.0.
- compileSdk mantido em 36; a linha Compose 1.12 requer API 37, que não estava disponível no repositório SDK consultado, então a base foi fixada na linha 1.11/API 36 em vez de forçar uma atualização de plataforma não publicada.
- GitHub Actions executou :app:compileDebugKotlin e :app:compileDebugJavaWithJavac com sucesso. Não executou assembleDebug, não produziu APK e não publicou pacote instalável.
- Workflow 51895630557 concluído com sucesso; artefato de fonte 17891622564 baixado e inspecionado. As duas novas fontes Kotlin estavam presentes.
- O teste de contrato/importação V19, testes de elenco, inicialização e cobertura 2027 passaram no artefato baixado. As cópias do motor continuaram byte a byte idênticas e a cópia HTML/PWA ficou idêntica aos assets Android.

### Próximos passos obrigatórios

1. Implementar inventário e leitura não destrutiva dos saves WebView (save principal, slots, metadados e órfãos), com exportação/backup bruto.
2. Criar um repositório Android de saves com leitura, validação e operações transacionais; ainda não habilitar gravação/migração destrutiva.
3. Ligar a tela de seleção aos dados reais, incluindo recuperação e tratamento de slots inválidos.
4. Implementar navegação e estado da Activity nativa e validar ciclo de vida, orientação imersiva e retomada.
5. Migrar as telas de jogo por domínio, sem remover a Activity antiga até haver equivalência funcional e testes de saves.
6. Executar testes visuais em emuladores/dispositivos landscape e revisão tela a tela contra as referências selecionadas.

**Estado atual:** fundação Compose compila, mas ainda não é a interface ativa do jogo. A experiência Android completa, a migração de saves, a integração de navegação e os testes visuais continuam pendentes.


## Evolução da navegação nativa: launcher, carreiras, Configurações e Sobre (26/12/2026)

A integração descrita acima avançou além da fundação isolada. O workflow **51946208605** confirmou em CI a compilação Kotlin/Compose e Java Android da ponte com o inventário real de saves e da seleção de carreiras. Em seguida, foram adicionadas duas telas Compose:

- `NativeSettingsScreen`: apresenta orientação fixa, modo imersivo, armazenamento local e a política de preservação do formato legado. O conteúdo é informativo; não exibe controles que ainda não tenham comportamento real implementado.
- `NativeAboutScreen`: apresenta a identidade e o propósito do Futverse.
- `NativeShellHostView` passou a controlar os estados launcher, saves, settings e about. As ações Configurações e Sobre navegam dentro do Compose, sem abrir as telas HTML correspondentes.

O workflow **51948781776** concluiu com sucesso a reconstrução da fonte, os testes de contrato das telas, a compilação Kotlin/Compose e Java, e a exportação do pacote-fonte. O teste `tests/native-info-screens.test.cjs` valida que as rotas são nativas e que as informações de configuração correspondem ao comportamento da Activity.

O botão Voltar do Android foi integrado ao shell nativo: quando Configurações, Sobre ou seleção de carreiras estiverem abertos, retorna ao launcher; no launcher principal, a Activity mantém o comportamento normal. O workflow **51948870298** e a reconstrução subsequente **51949435057** compilaram Kotlin/Compose e Java com sucesso.

**Limites:** a tela principal de simulação, navegação de competições, calendário, clubes, elencos, finanças e demais domínios ainda permanecem no motor/WebView legado. O inventário de saves é somente leitura; backup nativo integral, repositório transacional e migração continuam pendentes. Não houve validação em aparelho físico nem geração de APK.


### Backup nativo e validação consolidada (26/12/2026)

A seleção de carreiras recebeu ação de backup individual para cada save válido. O texto JSON é lido da chave correspondente e entregue sem reserialização à ponte Android, que abre o seletor de documentos. O fluxo não altera o save de origem. A função recusa slots ausentes ou cujo envelope não seja válido.

- Workflow **51949435057**, commit `50ae7bd0fcc479ec73273ce864b5519dc182814a`: reconstrução, testes e compilação Kotlin/Compose + Java concluídos com sucesso; artefato-fonte **17912632172**, SHA-256 `5c0b07ea3c994e66651370c2e8c7e8036ad64300b10e2fc68e00e48629084931`.
- O artefato foi baixado e inspecionado. Passaram os testes de backup individual, Configurações/Sobre, navegação nativa, inventário e importação segura de saves.
- Reexecução da suíte de domínio: elenco, inicialização, cobertura 2027, escala mundial (1.645 clubes × 1 temporada) e longevidade (120 clubes × 200 temporadas) aprovados.
- Regressão geral: **127/128**, com a auditoria de estádios como pendência conhecida.

**Não confundir:** o artefato é código-fonte, não APK. A compilação atual não executa `assembleDebug`. O backup foi validado em teste de contrato/harness, mas a gravação no seletor de documentos e a reabertura do arquivo precisam ser testadas em aparelho Android. As telas internas de simulação continuam no WebView legado; não houve migração completa nem validação visual em dispositivo.

## Atualização da reconstrução nativa e validação do motor (26/12/2026)

A implementação avançou desde a etapa de launcher e seleção de carreira. O host Compose agora inclui:

- Painel principal da carreira com dados enviados pelo motor vivo via ponte JavaScript/Android.
- Seções nativas de competições, calendário, diretório de clubes e ranking de força.
- Detalhes nativos de competição e clube, com tabelas, grupos, resultados e registros existentes na carreira.
- Navegação de retorno das seções ao painel e de detalhes à seção de origem.
- Busca e limites de payloads para listas extensas, evitando enviar o diretório mundial inteiro à UI em uma única atualização.

Os testes de contrato verificam dados, rotas, busca, navegação e sincronização entre PWA e assets Android. O workflow 52001034338 aprovou reconstrução, testes de saves, teste combinado do mundo vivo, compilação Kotlin/Compose, compilação Java e exportação do pacote-fonte.

### Resultado de estresse combinado do motor

O teste original tests/living-world.test.js foi aprovado com 1.645 clubes × 200 temporadas em 23,13 s no runner Linux do GitHub Actions. Ao final: 33.466 jogadores ativos, 5.800 transferências, 11.536 mudanças de treinador, 515.178 aposentadorias, 100% de cobertura de elencos, 100 resumos retidos e 300 notícias. Determinismo, idempotência, round-trip de save e isolamento do RNG passaram. Pico de RSS no runner: 253.732 KiB; esse número não representa consumo medido em Android.

### Limites que continuam abertos

- A maior parte dos fluxos de gestão internos (elenco/formação, táticas, transferências, finanças, centro de partidas e estatísticas) ainda não foi migrada integralmente para Compose.
- Não houve teste em aparelho físico/emulador nem validação de SAF com arquivos reais.
- O build executou compilação Kotlin/Java, não assembleDebug; nenhum APK foi produzido.
- A regressão de domínio conhecida continua em 127/128 por pendência na auditoria de estádios (254 clubes sem estádio confirmado no cadastro). Não preencher com valores genéricos.

A conclusão da interface nativa exige migração dos fluxos restantes, testes de navegação/ciclo de vida em Android, revisão visual contra as referências do projeto e validação de saves em arquivos reais. A aprovação do motor não encerra esses portões.
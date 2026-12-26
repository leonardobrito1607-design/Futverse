# Futverse — auditoria da camada Android e critérios da reconstrução nativa

Data: 26/12/2026  
Base inspecionada: árvore recuperada de Futverse V16.1.1, incluindo camada V18 incorporada aos assets.

## Constatações verificadas

1. O ponto de entrada Android é `com.futverse.app.MainActivity`, em Java. A tela principal é um `WebView`; o código configura JavaScript, DOM storage, acesso a conteúdo local e uma ponte JavaScript chamada `FutverseAndroid`.
2. O `AndroidManifest.xml` fixa `screenOrientation="landscape"`. A Activity usa modo imersivo, mas configura cores da barra de status e navegação; ocultação efetiva precisa ser testada em aparelhos/versões Android e não pode ser inferida apenas por essas cores.
3. O módulo não contém dependências de Jetpack Compose nem código Kotlin. A dependência Android declarada é `androidx.webkit:webkit:1.15.0`. Portanto, esta base ainda não é a interface nativa Compose solicitada para a reconstrução.
4. A configuração usa Android Gradle Plugin `9.5.3`, `compileSdk = 36`, `minSdk = 23`, Java 17 e `targetSdk = 36`.
5. O diretório `android/gradle/wrapper` não está presente na fonte recuperada: há scripts `gradlew`/ `gradlew.bat`, mas não o wrapper JAR nem `gradle-wrapper.properties`. Assim, o wrapper distribuído não é autocontido e a compilação reproduzível não pode ser declarada pronta com esta árvore.
6. Os arquivos `pwa/index.html` e `android/app/src/main/assets/index.html` têm SHA-256 idêntico (`c57ea9314b75bf7428c0cf6ff9abd4dbf6b5b2fa30ce20eaad141eb65201cabc`). O mesmo ocorre com `living-world-engine.js` (`e3352337196d25328f3c1172462a535ebd07fc783aa890c8cf989193ed7f4d9f`). Isto confirma que o pacote Android atual incorpora a mesma aplicação web, não uma implementação de interface nativa independente.
7. O WebView permite carregamento de rede e imagens remotas (`blockNetworkLoads=false`, `blockNetworkImage=false`) e o manifesto declara permissão INTERNET. A experiência atual não deve ser descrita como totalmente offline sem inventário e teste de todas as dependências remotas.

## Consequências para o plano de reconstrução

- Não classificar a interface atual como nativa. O WebView é apenas o invólucro Android da aplicação PWA.
- Preservar a implementação atual como baseline funcional e referência comportamental até existir paridade testada na nova interface.
- Construir a interface Android em módulos Kotlin/Compose, mantendo o motor de simulação isolado em uma camada de domínio. Não duplicar regras de calendário, partidas, tabelas ou competições dentro dos composables.
- Definir interfaces explícitas para repositório de carreiras, importação/exportação, catálogo de clubes/competições, motor de simulação e eventos de navegação.
- Antes de substituir o WebView, implementar testes de contrato para o motor e para o formato de save V19; executar testes de equivalência sobre cenários fixos e seeds reproduzíveis.
- Preparar build reproduzível: wrapper Gradle completo, versões de plugins/dependências fixadas, SDK documentado e CI capaz de compilar e executar testes. Não criar APK de distribuição nesta fase.
- Fazer inventário de rede: fontes de escudos, fontes externas, áudio, fontes tipográficas e qualquer chamada remota; definir cache/fallback para funcionamento sem conexão.
- Validar tela cheia e orientação em versões Android distintas, inclusive barras de sistema, recortes, teclado, seletor de arquivos, ciclo de vida e restauração após encerramento do processo.

## Portões de qualidade antes de substituir a Activity atual

1. Build debug reproduzível em CI e instalação limpa em dispositivo/emulador.
2. Testes unitários do domínio e de serialização/migração de saves.
3. Testes de navegação, ciclo de vida, rotação bloqueada, modo imersivo e acessibilidade básica.
4. Teste offline após instalação, incluindo abertura, carregamento de assets e acesso aos saves.
5. Teste de desempenho com bases grandes e simulações de temporada, sem executar processamento pesado na thread principal.
6. Teste de regressão visual e funcional cobrindo launcher, seleção de carreira, tela inicial, competições, clube, elenco, partidas, estatísticas e configurações.

## Limites desta auditoria

A inspeção foi estática. Nenhuma migração para Compose foi implementada neste documento; nenhuma compilação Android ou teste em dispositivo foi concluído nesta etapa. As constatações acima descrevem a árvore-fonte recuperada, não uma validação de APK instalado.


## Atualização da reconstrução — 26/12/2026

- A fundação Jetpack Compose foi adicionada ao projeto reconstruído: launcher, seleção/inventário de carreiras, Configurações e Sobre são apresentados pelo host nativo.
- A seleção de carreira consulta o inventário legado em modo somente leitura; apenas registros válidos são oferecidos para abertura. Registros inválidos, metadados órfãos e chaves não classificadas são reportados para recuperação, sem descarte automático.
- A interface nativa oferece exportação de backup individual e completo e, após integração SAF, fluxo de prévia/confirmação/restauração com backup emergencial. O recurso continua bloqueado para uso real até teste físico.
- CI nº 103 (51958761079) e nº 104 (51961421663) concluíram com sucesso a reconstrução do projeto, testes de integração, compilação Kotlin/Compose, compilação Java e exportação do código-fonte. O CI 104 também verificou a prévia com data/tamanho e o tratamento de exceções no início da restauração.
- Limite atual: as telas internas da carreira e do simulador continuam no WebView. A presença de launcher e telas informativas Compose não equivale à migração nativa completa.
- Validação ainda pendente: instalação e navegação em aparelho/emulador, ciclo de vida, ocultação efetiva das barras do sistema, abertura/criação de carreira, SAF com arquivos reais, round-trip de backup/restauração, modo offline e perfil de desempenho.

## Estado atualizado da integração Android — 26/12/2026

A base agora contém uma integração Compose real, além do invólucro WebView original. O host nativo apresenta launcher, inventário/seleção de carreiras, Configurações, Sobre, painel principal da carreira, competições, calendário, diretório de clubes, ranking de força e telas de detalhes de clubes/competições. A ponte JavaScript fornece snapshots do estado do simulador; os composables não duplicam as regras do motor.

O workflow 52001034338 compilou Kotlin/Compose e Java com sucesso após aplicar as alterações guardadas à fonte V16.1.1 e exportou um artefato-fonte. Testes de contrato verificaram integração da ponte, rotas, dados, busca, limites de payload e retorno de navegação. Testes de inventário, backup, importação e restauração de saves passaram em harness automatizado.

O motor de mundo vivo também passou no estresse combinado de 1.645 clubes × 200 temporadas. Isso é uma validação do motor em runner Linux, não do desempenho em aparelho Android.

**Limites inalterados:** a migração de UI ainda é parcial; vários fluxos de gestão permanecem no WebView. Não houve assembleDebug, APK, instalação, emulador, aparelho físico, ciclo de vida real, SAF com arquivos reais ou teste offline integral. A interface não deve ser anunciada como totalmente nativa ou pronta para distribuição até esses portões serem aprovados.
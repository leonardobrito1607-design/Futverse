# Futverse — Segunda Grande Atualização
## Arquitetura proposta e critérios de aceitação

**Branch de trabalho:** `rebuild/second-major-native-mobile`  
**Base funcional:** V17.0.0 / pacote Android atual 1.6.x  
**Objetivo:** substituir a experiência visual baseada em página web por uma interface Android de jogo mobile, sem perder o simulador, os dados e os saves existentes.

## Diagnóstico confirmado

O aplicativo Android atual instancia uma `WebView` em tela cheia e carrega `assets/index.html`. O HTML contém o menu inicial, navegação, layout e todas as telas do simulador. A Activity Java trata inicialização, modo imersivo, seleção/importação/exportação de arquivos e uma pequena ponte Android.

Portanto, apesar de existir um APK Android, a interface principal ainda é renderizada como uma aplicação web. Ajustes adicionais de CSS não resolvem a diferença de experiência solicitada.

## Direção técnica

1. **Interface Android nativa:** reconstruir telas e componentes com Kotlin e Jetpack Compose. A interface visível não será uma página HTML dentro de uma WebView.
2. **Motor de simulação preservado inicialmente:** manter o motor JavaScript como camada de domínio isolada e não visual, executada por um runtime incorporado/oculto enquanto as APIs são migradas e estabilizadas. Nenhuma WebView será usada para desenhar a interface apresentada ao jogador.
3. **Ponte tipada:** definir contratos explícitos para leitura de estado, competições, clubes, calendário, força dos elencos e comandos de simulação. Evitar acoplamento a seletores HTML, cliques artificiais ou parsing de texto de telas.
4. **Compatibilidade de saves:** manter a chave legada `footballUniverse2027`, os slots `futverseCareerSlotV1_*`, metadados, backups JSON e formatos existentes. Migrações devem ser versionadas, idempotentes e testadas com cópias reais de saves.
5. **Android:** manter pacote `com.futverse.app`, orientação paisagem, modo imersivo e fluxo de backup/restauração. A interface deve respeitar recortes, proporções e diferentes resoluções landscape.
6. **Identidade visual:** base azul-marinho/verde-limão já aprovada, acabamento de jogo de gerenciamento de futebol, painéis densos mas legíveis, escudos nítidos, tipografia consistente, animações discretas e navegação de jogo — sem aparência de site.

## Ordem de reconstrução

- Fundação: tema, escalas, tipografia, componentes, navegação, estado global e acessibilidade.
- Entrada: splash, menu principal, configurações e central de carreiras/saves.
- Núcleo do jogo: painel da carreira, visão geral do clube, elenco e calendário.
- Mundo: países, competições nacionais/internacionais/intercontinentais, tabelas e páginas de competição.
- Gestão: clubes, força/evolução, transferências, estatísticas, temporada e integridade.
- Acabamento: áudio, transições, feedback, estados vazios, carregamento, erros recuperáveis e desempenho.

## Regras de preservação

- Não substituir nem simplificar a simulação para facilitar a interface.
- Não remover clubes, competições, jogadores, regras, calendários ou funcionalidades existentes sem decisão explícita.
- Não apagar nem sobrescrever saves do usuário durante testes.
- Não mudar a versão instalada em produção até haver uma compilação candidata aprovada.
- Trabalhar em branch isolada; a V18 e a base funcional permanecem intactas.

## Portões obrigatórios de qualidade

1. Compilação limpa e análise estática.
2. Testes unitários das APIs de domínio e dos comandos.
3. Testes de regressão do motor, temporadas, competições e força dos elencos.
4. Testes de importação, exportação, migração e round-trip de saves legados.
5. Testes de navegação e estado em todas as telas nativas.
6. Testes de resolução e densidade em pelo menos três perfis landscape.
7. Instalação, inicialização, navegação e uso prolongado em emulador Android.
8. Comparação visual tela a tela com as referências selecionadas.
9. Verificação de que não há WebView visível nem conteúdo HTML usado como interface.
10. APK final, metadados, checksum, diagnósticos e artefato conferidos antes da entrega.

**Definição de pronto:** todos os portões acima aprovados; nenhum erro crítico ou regressão conhecida; saves de teste preservados; e revisão visual das telas principais concluída. Compilar e abrir o APK, isoladamente, não é aprovação.

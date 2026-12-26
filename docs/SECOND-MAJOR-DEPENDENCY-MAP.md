# Futverse — mapa de dependências e plano de extração (auditoria da fonte recuperada)

Data da inspeção: 2026-12-26. Base: `Futverse-V16.1.1-Project` reconstruída pelo workflow `export-rebuild-source.yml`, com camada visual V18 copiada para os assets.

## 1. Integridade e composição da fonte

- O ZIP recuperado contém o projeto Android Gradle, `MainActivity.java`, `AndroidManifest.xml`, assets locais, PWA, motor `living-world-engine.js`, scripts e testes.
- `MainActivity.java` instancia `WebView`, habilita JavaScript/DOM storage e usa `WebViewAssetLoader`; portanto, a apresentação Android ainda é WebView, não Compose.
- `android/app/build.gradle.kts`: `androidx.webkit:webkit:1.15.0`; não há dependência Compose nem Kotlin no módulo.
- `AndroidManifest.xml`: orientação landscape, activity única, permissões INTERNET, tema e ícones próprios.
- A fonte contém `pwa/index.html` (~1,051,203 bytes) e 294 declarações de função (293 nomes únicos) no documento principal. `living-world-engine.js` tem 44,683 bytes, mas não representa sozinho todo o motor: calendário, partidas, copas, promoção/rebaixamento e UI permanecem no HTML.
- Persistência principal: `localStorage` com `STORAGE_KEY`, serialização via `serializeSave()`, leitura via `loadStoredData()`/`readData()`, hidratação/migração, exportação/importação JSON e ponte Android `FutverseAndroid.saveTextFile`.

## 2. Mapa de domínios observado no código

| Domínio | Funções/estruturas representativas | Destino proposto |
|---|---|---|
| Inicialização e navegação | `start`, `launchOrReload`, `launchInCurrentSession`, `navigate`, `showScreen`, `render`, `handleClick`, `handleChange`, `handleInput`, `handleSubmit` | `app/navigation`, Compose Navigation, ViewModels |
| Saves e migrações | `createDefaultState`, `serializeSave`, `persist`, `loadStoredData`, `readData`, `restoreSaveData`, `restoreSaveDataUnsafe`, `migrateClubRating`, `migrateLoadedClubIdentities`, `compactProfiles`, `hydrateProfiles`, `importSaveFile`, `downloadSave`, `syncCurrentSave` | `data/save`, `SaveRepository`, migrações versionadas e transacionais |
| Catálogo e identidade | `buildCompetitions`, `addClub`, `removeClub`, `clubCrest`, `logoForClub`, `clubIdentityAudit`, `canonicalClubNameForCompetition`, `migrateInternationalClubNames`, `countryForClub` | `domain/catalog`, `CatalogRepository`, identidade canônica |
| Elencos e força | `clubStrength`, `clubDisplayStrength`, `ratedClub`, `ratingBaseStrength`, `legacyBaseStrength`, `ensureClubProfile`, `ensureProfiles`, `estimateClubPotential`, `calculateStrengthDelta` | `domain/squad`, `domain/rating`, dados de jogador separados |
| Motor de partidas | `playMatch`, `cupMatch`, `cupTie`, `fifaSingleMatch`, `fifaSingleStage`, `poisson`, `updateClubForm`, `recordLeagueMatch` | `engine/match`, RNG injetável e testes determinísticos |
| Ligas e calendário | `makeRoundRobin`, `makeGreedyEdgeSchedule`, `simulateLeagueRound`, `simulateLeagueToEnd`, `standingsFor`, `syncGroupStandings`, `validateSchedule`, `auditStateSchedules` | `engine/league`, `domain/calendar` |
| Copas nacionais | `runDomesticCup`, `runCopaBrasil2027`, `runCarabaoCup`, `advanceDomesticCupRound`, `playDomesticCupStage`, `completeAllDomesticCups` | `engine/domestic-cups` |
| Competições internacionais | `runLibertadores`, `runSudamericana`, `runUEFACompetition`, `runFifaClubWorldCup`, `runFifaIntercontinentalCup`, `runAllInternationalCups`, `buildInternationalAccess` | `engine/international-cups`, regras versionadas |
| Promoção/rebaixamento | `moveBetweenDivisions`, `applyBrazilPromotions`, `applyEuropeanPromotions`, `applySaoPauloStatePromotions`, `applyAdditionalPromotions`, `finishSeason` | `engine/season`, transações de virada |
| Mundo vivo e governança | `updateClubEcosystem`, `updateClubGovernance`, `ensureClubGovernance`, `ensureClubEvolution`, `recordClubEvent`, `captureClubSeasonHistory` | `engine/world`, `domain/governance`, histórico append-only |
| Estatísticas e histórico | `stats`, `statisticsView`, `recordsView`, `pushHistory`, `mergeClubRecordBooks`, `mergeProfileHistory`, `capturePreviousCompetitionWinners` | `domain/statistics`, `domain/history` |
| Interface e apresentação | `homeView`, `clubsView`, `competitionsView`, `competitionHomeView`, `competitionDetailView`, `countryCompetitionsView`, `calendarView`, `saveView`, `strengthView`, `worldView`, `statisticsView` | Compose screens + componentes reutilizáveis |
| Mídia e áudio | `toggleBackgroundMusic`, `clubFallbackBadge`, `compCrest`, `probeImage`, `recoverMissingClubLogos`, `refreshLogoCatalog` | `presentation/assets`, `media/audio`, cache com política explícita |

## 3. Acoplamentos e riscos que impedem extração ingênua

1. O estado do jogo é mutável e compartilhado entre funções globais; a extração deve primeiro identificar leituras/escritas e efeitos colaterais, não apenas mover funções por nome.
2. `render()` e funções `*View` misturam regras de apresentação, leitura do estado e geração de HTML. A UI nativa precisa consumir modelos de tela puros, não HTML.
3. `playMatch`/simuladores alteram placares, tabelas, forma, histórico e possivelmente estado de competições. Precisam de contratos de entrada/saída e seeds reproduzíveis.
4. A virada de temporada toca em promoções, vagas internacionais, histórico, força, governança, jogadores e calendário. Deve ser uma transação com validação antes/depois.
5. Saves têm formato 19 e payload grande; não alterar nem remover a chave legada durante a migração. Backup bruto, importação isolada, validação, round-trip e rollback são obrigatórios.
6. `localStorage` e a ponte Android são dependências de plataforma; a camada de domínio não pode chamar APIs de WebView nem persistir diretamente.
7. Os fallbacks PNG não estão todos no ZIP de fonte; o gerador local produz 443 imagens de clubes e 30 estaduais. São artefatos genéricos de fallback, não comprovação de escudos oficiais.

## 4. Verificações executadas nesta inspeção

- `node --check living-world-engine.js`: aprovado.
- `tests/core-regression.test.cjs`: 127/128; a auditoria de estádios permanece explicitamente pendente. Smoke de simulação, 898 jogos de primeira rodada, 28 copas concluídas e virada real 2027→2028 foram reportados pelo teste.
- `tests/squad-strength.test.cjs`: aprovado; 11 titulares, 7 reservas, 7 não relacionados; round-trip de procedência e retenção de jogadores reais aprovados.
- `tests/startup-safety.test.cjs`: aprovado; armazenamento persistente, fallback de armazenamento bloqueado, sessão, carregador de assets, guarda de inicialização e recuperação do renderer.
- `scripts/generate-local-fallback-pngs.cjs`: gerou 443 imagens de clubes e 30 de estaduais.
- `tests/data-coverage-2027.test.cjs`: aprovado após gerar os fallbacks; 1.645 clubes canônicos, 146 competições, 30 estaduais e 160 clubes distintos nas Séries A–D de 2027.
- `tests/living-world.test.js`: excedeu 120 segundos nesta execução; não classificar como aprovado. Precisa ser dividido/perfilado antes de qualquer otimização.
- Nenhuma compilação Android foi considerada validada nesta etapa.

## 5. Sequência segura de reconstrução

1. Congelar e hashear a base V17/V18 recuperada; preservar cópia imutável e fixture de saves formato 19.
2. Criar testes de contrato do estado: criação, serialização, restauração, migração, importação/exportação e rollback.
3. Isolar interfaces de persistência e relógio/RNG sem alterar resultados da simulação.
4. Extrair primeiro funções puras e determinísticas (normalização, regras de zona, cálculo de força, calendário) para módulos testáveis.
5. Extrair motor de partidas e competições em fatias, comparando saídas antigas e novas com seeds fixas.
6. Extrair orquestração de temporada e mundo vivo, com invariantes de calendário, vagas, promoções, elenco e histórico.
7. Implementar apresentação nativa Compose em landscape, mantendo o motor desacoplado e fora da Main Thread.
8. Migrar saves somente após round-trip real e validação de compatibilidade; manter importador legado e rollback.
9. Executar testes unitários, integração, longa duração, performance, memória, rotação/retomada, acessibilidade e testes em dispositivo/emulador.
10. Só gerar o APK final depois da aprovação integral dos critérios de aceite.

## 6. Critérios para declarar uma fatia concluída

- Comportamento anterior preservado por testes de contrato ou mudança deliberada documentada.
- Nenhuma perda/corrupção de saves em backup → migração → salvar → fechar → reabrir → carregar → exportar.
- Nenhum acesso à rede necessário para iniciar ou continuar uma carreira offline.
- Simulação executada fora da Main Thread, com progresso/cancelamento e resultados determinísticos quando aplicável.
- Logs sem exceções não tratadas e sem regressões de desempenho/memória nos cenários de referência.
- UI corresponde às referências aprovadas, em landscape, sem aparência de página web.

**Status desta auditoria:** fonte recuperada e inspecionada; mapa de domínios e riscos elaborado. A implementação nativa ainda não foi iniciada. Nenhum APK novo foi produzido.

# Futverse — Mapa de domínios e migração
**Base:** V16.1.1 + patches funcionais V16.1.2/V17 e camada visual V18.  
**Objetivo:** orientar a extração do HTML monolítico para módulos Android nativos sem perda de regras.

## 1. Mapa funcional identificado

A leitura estática do HTML principal encontrou 294 declarações de funções (293 nomes distintos), além de 2 blocos de script inline e um motor Living World separado.

| Domínio | Funções / responsabilidades observadas | Destino arquitetural |
|---|---|---|
| Inicialização e navegação de carreira | `launchInCurrentSession`, `launchOrReload`, `showScreen`, `renderSaves`, `enterCareer`, `createCareer`, `menuHome`, `openMenu` | Android navigation + ViewModels |
| Slots e salvamentos | `allSlots`, `syncCurrentSave`, `makeSlotName`, `serializeSave`, `persist`, `restoreSaveData`, `loadStoredData`, `downloadSave`, `importSaveFile`, `resetAll` | SaveRepository + versioned migrations + backup/restore |
| Identidade e migração de clubes | `canonicalClubNameForCompetition`, `mapExactNamesDeep`, `mergeProfileHistory`, `mergeClubRecordBooks`, `remapRecordKeys`, `splitLegacyClubBook`, `migrateInternationalClubNames`, `migrateLoadedClubIdentities` | ClubIdentity domain + migration tests |
| Dados e competições | `buildCompetitions`, `createDefaultState`, `findClubLeague`, `getCompetitionFormat`, `competitionRules` | CatalogRepository + Competition domain |
| Classificações e calendário | `blankTable`, `makeRoundRobin`, `makeUSL30Schedule`, `makeMLS34Schedule`, `makeALeague26Schedule`, `makeCPL28Schedule`, `makeKLeague33Schedule`, `makeStateSchedule`, `validateTable`, `validateSchedule`, `makeGroups`, `standingsFor` | Fixture/Standings domain + deterministic fixtures |
| Partidas e ligas | `poisson`, `playMatch`, `updateClubForm`, `recordLeagueMatch`, `simulateLeagueRound`, `simulateAllNextRounds`, `simulateLeagueToEnd`, `simulateSeasonToEnd` | MatchEngine + LeagueSimulator |
| Copas nacionais e continentais | `runUEFACompetition`, `runLibertadores`, `runSudamericana`, `runDomesticKnockoutCup`, `runCarabaoCup`, `runCopaBrasil2027`, `runFifaIntercontinentalCup`, `runFifaClubWorldCup`, `runAllInternationalCups` | Competition engines separated by ruleset |
| Promoção, rebaixamento e virada de temporada | `simulateBrazilMiniLeague`, `simulateSerieCSecondStage`, `simulateSerieDAccess`, `simulateStateChampionships`, `simulateSinglePlayoff`, `simulateTwoLegPlayoff`, `moveBetweenDivisions`, `applyBrazilPromotions`, `applyEuropeanPromotions`, `applySaoPauloStatePromotions`, `finishSeason` | SeasonOrchestrator + Promotion/Relegation domain |
| Clubes, força e governança | `createClubProfile`, `ensureClubGovernance`, `estimateClubPotential`, `ensureClubEvolution`, `ensureProfiles`, `clubStrength`, `updateClubGovernance`, `updateClubEcosystem`, `clubDisplayStrength`, `strengthBand` | Club/Finance/Strength domain |
| Elencos e mundo vivo | `FutverseLivingWorld` em módulo JS separado: desenvolvimento, elenco, mercado, técnicos, aposentadoria, histórico e compactação binária de jogadores | PlayerDatabase + Squad + WorldSimulation; equivalência medida antes de reescrita |
| Escudos e identidade visual | `logoForClub`, `clubCrest`, `compCrest`, `refreshLogoCatalog`, `runLogoAudit`, `recoverMissingClubLogos` | AssetCatalog + local image pipeline; sem bloquear renderização |
| Estatísticas e histórico | `stats`, `recordsView`, `captureClubSeasonHistory`, `recordClubEvent`, `clubIdentityAudit` | Statistics/History read models |
| Apresentação atual | `homeView`, `competitionsView`, `countryDirectoryView`, `countryCompetitionsView`, `competitionDetailView`, `calendarView`, `clubsView`, `strengthView`, `saveView`, `integrityView`, `render` | Compose screens + reusable components |
| Interação atual | `navigate`, `doAction`, `handleClick`, `handleChange`, `handleInput`, `handleSubmit`, `toggleBackgroundMusic` | ViewModel intents + Android audio/settings |

## 2. Regras de extração

- A lista acima é mapa inicial, não prova de que cada função é independente. Antes de mover qualquer função, mapear dependências, variáveis globais, estado mutável, eventos e efeitos colaterais.
- A ordem de prioridade é: contrato de dados → testes de equivalência → extração → nova implementação → comparação → remoção do legado.
- Não reescrever toda a simulação em uma única etapa. Extrair por domínios com entradas/saídas explícitas e seeds determinísticas.
- Não mover assets de escudos para carregamento síncrono. Resolver imagens de forma assíncrona, com fallback local identificado e cache controlado.
- O motor Living World atual usa um gerador determinístico próprio, caches WeakMap e serialização binária de jogadores (27 bytes por registro). Qualquer substituição deve preservar determinismo, proveniência de jogadores reais, contagem, histórico e round-trip.
- A simulação de partidas/competições está majoritariamente no HTML, não no arquivo Living World. Os dois núcleos precisam de auditorias distintas.

## 3. Persistência e compatibilidade

A base usa `footballUniverse2027` como chave legada no armazenamento WebView e possui serialização JSON com `formatVersion`. A migração deve ser tratada como fluxo de produto:
1. detectar saves existentes;
2. criar backup imutável de teste;
3. importar em repositório temporário;
4. validar estrutura, clubes, competições, temporadas e jogadores;
5. executar save → close/reopen → load → export;
6. comparar os dados normalizados e produzir relatório de diferenças;
7. só então tornar a nova persistência a principal.

Nunca apagar a chave antiga automaticamente durante a primeira inicialização nativa. Manter rollback até uma versão posterior.

## 4. Primeiros critérios técnicos para protótipo

- Compose deve desenhar a tela; nenhum HTML/WebView deve estar na rota principal final.
- ViewModels devem emitir estados imutáveis e intents, não acessar Activity diretamente.
- Motor deve rodar fora da Main Thread; operações longas devem ser canceláveis e mostrar progresso.
- Banco de dados e saves precisam de transações e migrações; armazenamento local deve funcionar offline.
- Navegação e layout precisam de testes de estado e screenshots em paisagem.
- Métricas iniciais devem incluir cold start, tempo de troca de tela, simulação de uma rodada e de uma temporada, heap máximo, GC, armazenamento e tamanho do APK.

## 5. Próxima entrega interna

A próxima fase é o protótipo Android nativo mínimo (splash → menu → lista de carreiras → shell da carreira), com tema, navegação, persistência temporária e testes de UI. Não substituirá o app atual até que o caminho de save legado e os contratos de domínio estejam validados.

## Atualização do mapa de migração — 26/12/2026

### Domínios já conectados à UI Compose

- Launcher, inventário/seleção de carreiras, Configurações e Sobre.
- Painel principal da carreira com métricas e partidas recentes/próximas fornecidas pelo estado atual do simulador.
- Competições, calendário, diretório de clubes e ranking de força.
- Detalhes de competições (classificação de ligas, grupos e resultados registrados de copas) e clubes (estádio somente quando cadastrado, força, competições, títulos e eventos registrados).
- Busca, payloads limitados e navegação de retorno testados por contratos automatizados.

Essas telas são nativas, mas consomem snapshots do motor legado via ponte JavaScript/Android. A lógica de negócio continua no simulador; a migração de apresentação não equivale à extração do motor para Kotlin.

### Próximos domínios de maior risco

1. **Partidas e centro de jogo:** mapear o estado real da partida, eventos, resultado, calendário e efeitos em classificação antes de criar a tela Compose. Não duplicar a lógica de playMatch.
2. **Elenco e formação:** leitura de jogadores reais/gerados, posições, contratos, disponibilidade e formação; preservar a distinção entre titulares, reservas, emprestados e agentes livres.
3. **Transferências e contratos:** transações, orçamento, salários, empréstimos e atualização de elencos; operações precisam de validação e teste determinístico.
4. **Finanças e governança:** caixa, dívida, receitas, reputação, infraestrutura e efeitos sobre a força futura do clube.
5. **Estatísticas e histórico:** criar read models sobre registros existentes, sem recriar telas removidas de artilheiros/gols por clube como fluxo independente.
6. **Copas, promoção/rebaixamento e virada de temporada:** validar regras específicas e transições entre divisões antes de qualquer extração/refatoração.

### Portões de validação

- Cada tela nova deve consumir dados reais do estado atual e ter contrato de bridge testado.
- Ações devem chamar intents existentes do simulador; nenhum botão visual sem comportamento real.
- Operações pesadas não podem bloquear a Main Thread Android.
- Testar sincronização PWA/assets Android, retorno de navegação, busca e payload máximo.
- Testar em emulador/aparelho e conferir ciclo de vida, modo imersivo, SAF e saves antes de remover o fluxo legado.
- Não marcar migração completa enquanto qualquer fluxo essencial continuar dependendo da WebView.
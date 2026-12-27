# Futverse 1.0 Alpha — auditoria geral e prontidão de release

**Data da auditoria:** 27/12/2026  
**Branch desta auditoria:** `research/official-roster-sources-2027`  
**Versão pretendida:** Futverse — 1.0 Alpha  
**Estado:** pesquisa técnica avançada; **não é aprovação de release**.

## Resumo executivo

O projeto tem uma base de mundo grande e testes de regressão importantes. Esta frente de trabalho avançou a proveniência de dados de jogadores, a preservação de potencial, e a auditoria de identidades visuais. A interface Android ainda precisa passar no teste real de navegação e inspeção visual. As alterações desta branch permanecem separadas e não foram incorporadas à branch candidata ou à versão principal.

| Área | Estado | Evidência / critério |
|---|---|---|
| Universo de clubes e competições | **Parcial / aprovado na escala automatizada** | 1.645 clubes canônicos, 146 competições e 30 estaduais no inventário de auditoria. Stress-test 1.645 × 20 temporadas passou no CI candidato. Isso mede estabilidade/performance, não precisão real do futebol. |
| Elencos reais de jogadores | **Parcial / não pronto para importação** | 172 observações de páginas oficiais em cinco clubes; 163 listagens de primeiro time e 9 empréstimos para fora; 0 elencos 2027 completos com identidade jurídica/canônica validada; 0 importações no motor. |
| Comissão técnica | **Parcial** | Flamengo 2027: Joaquín Papa (treinador), Eduardo Barroca (coordenador técnico) e quatro membros da comissão sem cargo individual explicitado. Outros clubes ainda não pesquisados por completo. |
| Potencial dinâmico V3 | **Aprovado nos testes da branch de pesquisa** | Preserva potencial legado, atribui uma vez a novos jogadores, usa semente por carreira, grava marcador no formato compactado e restaura sem reroll. |
| Regras de inscrição 2027 | **Documentadas / não integradas ao gameplay** | Regras CBF Série A, Premier League, UEFA e CAF em JSON, com fonte e limitações. Lista A/B, BID, janelas, substituições e súmula ainda precisam ser aplicados na lógica de inscrição da carreira. |
| Escudos e emblemas | **Auditoria aprovada / catálogo não aprovado para release** | Auditoria offline mede as entradas e placeholders. URLs, correspondência visual, atualidade e direitos de redistribuição permanecem por verificar. Nenhum asset foi substituído. |
| Estádios | **Parcial** | Baseline registra 1.391 de 1.645 clubes com estádio nominal e 254 sem nome confirmado. |
| Interface Android | **Em validação / não aprovada** | Seis áreas foram implementadas na branch candidata, mas os últimos testes identificaram falha de Voltar; nova correção usa AndroidX Back dispatcher e aguarda teste em emulador + captura visual. |
| Saves e privacidade | **Sem alteração de dados de usuário** | Nenhum save real, token, segredo ou variável privada foi lido ou enviado. Testes usam fixtures e uma carreira descartável em emulador. |
| APK final 1.0 Alpha | **Não aprovado / não disponível** | APKs experimentais de CI não satisfazem ainda o critério de navegação e visualização completo. |

## 1. Elencos e identidade dos jogadores

### Cobertura atualmente pesquisada

O registro de fontes contém 33 fontes oficiais/primárias, com URL, temporada, data de consulta, categoria de dado, nível de completude e limitações. Entre as fontes, estão clubes, ligas, federações, confederações e regulamentos.

O snapshot de observações de primeiro time contém 172 registros:
- Atlético Mineiro: 32.
- Bahia: 29.
- São Paulo: 38.
- Palmeiras: 34 observações (25 na seção profissional e 9 na seção separada de empréstimos).
- Mirassol: 39.

O grupo tem 163 observações de primeiro time e 9 jogadores oficialmente listados como emprestados para outros clubes. Empréstimos não são tratados como jogadores disponíveis no clube de origem.

**O que esses números não significam:** não representam 172 jogadores com nome civil, data de nascimento, nacionalidade, contrato, clube de origem e ID de entidade já confirmados. Os snapshots deixam campos ausentes como `null`, não usam nome de exibição como identidade única e ainda não foram importados ao motor.

### Gate de importação

`scripts/validate-roster-snapshot-import.cjs` compara cada observação com a fonte e bloqueia a importação até que:
1. o clube tenha ID canônico reconciliado;
2. o jogador tenha ID canônico e identidade completa confirmada;
3. a fonte seja primária e corresponda à URL registrada;
4. o registro esteja marcado como verificado e aprovado explicitamente.

No snapshot atual, o resultado esperado e validado pelo CI é: **172 observações, 0 elegíveis para importação automática, 172 bloqueadas por identidade/IDs pendentes e 0 erros de proveniência**. Essa é uma proteção contra duplicatas e transferências mal atribuídas, não uma falha a ser contornada.

### Próxima fase de cobertura

A prioridade prática é terminar os 20 participantes da Série A 2027, cruzando páginas de plantel com anúncios oficiais de contratação/saída e fontes da CBF/BID. Em seguida, expandir por Série B/C/D, estaduais e ligas estrangeiras. A cobertura global de 1.645 clubes só pode ser declarada concluída depois de um status por clube: completo, parcial, sem fonte atual ou pendente.

## 2. Técnicos e comissões técnicas

A evidência oficial do Flamengo em 27/12/2026 confirma Joaquín Papa como treinador e Eduardo Barroca como coordenador técnico. Quatro membros da comissão técnica são nomeados no anúncio, mas seus cargos individuais não são especificados; por isso, os cargos permanecem nulos.

O Fichário Histórico do São Paulo foi cadastrado, mas está em quarentena para reconciliação atual, pois na consulta de 27/12 indicava atualização até 31/12/2026 (data futura). Não será usado para concluir que um ex-jogador ainda está no elenco.

## 3. Potencial dinâmico e motor de simulação

A migração Dynamic Potential V3 foi adaptada à arquitetura do V16. A versão-base gerava potencial dentro das rotinas de criação e não tinha o mesmo ponto de extensão de uma função global V2/V3. A migração:
- conserva exatamente os potenciais já salvos em carreiras antigas, inclusive saves sem campo de versão;
- marca jogadores já existentes como preservados;
- inicia novos mundos em V3;
- marca jogadores criados nas rotinas de elenco/base e atribui apenas uma vez a jogadores novos sem marcador;
- deriva as sementes de jogadores e técnicos a partir da carreira, reduzindo a repetição de universos;
- persiste o marcador e a versão no formato compactado e no restore.

O CI da branch de pesquisa passou pelos testes de preservação de legado, diversidade entre carreiras, compactação/restauração e longevidade de 120 clubes por 200 temporadas. O stress-test do candidato de UI passou 1.645 clubes por 20 temporadas.

Esses testes não comprovam por si só a precisão de atributos, ratings ou resultados em comparação a futebol real. Qualquer calibração esportiva deve continuar baseada em dados públicos verificáveis, não em ajuste arbitrário.

## 4. Inscrições e regulamentos de competição

O JSON de regras já separa o padrão de 25 inscritos das regras específicas. Para a Série A CBF 2027, documenta 50 inscritos em Lista A (30, sem restrição etária) e Lista B (20 Sub-23, nascidos a partir de 2004); janelas, BID, limites de substituição e regra de dois clubes também estão registrados.

O limite de estrangeiros é tratado separadamente como limite de atletas na súmula por partida, não como teto da lista de inscritos.

**Pendência de gameplay:** a configuração e a proveniência estão documentadas, mas a lógica que inscreve/retira atletas, valida Lista A/B, BID, prazo de inscrição, elegibilidade após atuar por um clube e súmula por jogo ainda precisa ser integrada e testada na carreira. Não confundir o registro JSON com a regra já aplicada pelo jogo.

## 5. Escudos e emblemas

A auditoria offline da reconstrução pública V16.1.2/V17, sem downloads remotos:
- 1.645 nomes no inventário visual; 1.643 entradas após normalização, devido a dois grupos de aliases;
- 1.202 clubes com URL/backup configurado e 443 que dependem de fallback local;
- 1.064 URLs primárias configuradas em 36 hosts; 956 apontam ao mesmo host de assets;
- 23 times B/U23/reservas compartilham distintivo do clube-pai;
- 443 PNGs de fallback de clubes e 30 de estaduais são placeholders não oficiais;
- os 443 PNGs de clubes reduzem a 297 hashes únicos, 86 grupos de duplicatas e 146 arquivos extras repetidos;
- 146 competições, 99 mapeamentos externos e superfícies de fallback para as 146;
- 30 estaduais, apenas 6 com imagem configurada e 24 sem imagem confirmada.

O catálogo de escudos ainda usa nomes/aliases, não um ID canônico de clube com país/associação. As URLs configuradas não tiveram a imagem baixada, o match visual não foi revisado e direitos/licenças de redistribuição não foram confirmados. **Nenhum escudo foi substituído ou apagado** nesta auditoria. Os fallbacks locais podem continuar como placeholders, mas não devem ser rotulados como oficiais.

## 6. Estádios e infraestrutura

O baseline registra 1.391 clubes de 1.645 com estádio nominal, deixando 254 sem nome confirmado. É necessário priorizar essas lacunas com fontes oficiais de clubes/estádios e não inferir capacidade, propriedade ou reforma sem prova.

## 7. Interface Android

A migração nativa é híbrida: Compose para launcher, seleção de carreiras e painéis migrados, com o motor de simulação legado ainda executando no WebView. A tela da carreira contém seis áreas e tema navy/verde-lima, mas a aprovação visual depende de capturas reais do emulador e da navegação funcional.

O histórico de CI encontrou:
- launcher e seleção de carreiras com renderização e toque JOGAR;
- abertura do painel nativo de carreira por uma carreira descartável;
- falha recorrente no retorno por botão Voltar;
- novo patch substitui o método legado `onBackPressed()` pelo `OnBackPressedDispatcher` AndroidX e exige log de registro + retorno ao launcher no teste.

Enquanto essa execução não concluir, a interface não recebe aprovação final. Mesmo após aprovação do Voltar, é necessário revisar visualmente os seis cartões, proporções, conteúdo vivo, atalho da última competição e continuidade de navegação.

## 8. Saves, privacidade e integridade

Nenhum save pessoal, chave, token, conta ou variável privada foi lido, copiado ou enviado. As alterações de potencial foram testadas com fixtures sintéticas; a verificação Android usa uma carreira descartável em emulador limpo. A branch de pesquisa é separada da candidata; a PR permanece em rascunho e sem merge.

## Critério de liberação do APK

O APK final só pode ser preparado após:
1. o teste Android instalar/abrir, criar carreira descartável, mostrar a tela com seis cartões e retornar ao launcher;
2. a captura real do painel ser inspecionada e aprovada;
3. a integração da migração V3 e regras de competição na branch candidata estar revisada;
4. a proveniência dos elencos importados estar completa para as entidades marcadas como reais;
5. regressões de save/load e compatibilidade permanecerem aprovadas.

**Estado atual: desenvolvimento avançado, mas release 1.0 Alpha ainda não aprovado.**

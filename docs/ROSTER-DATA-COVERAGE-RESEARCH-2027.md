# Pesquisa de fontes de elencos e regras de inscrição — Futverse

**Data de referência:** 27/12/2026.  
**Escopo:** futebol masculino profissional de clubes, com extensão futura para seleções e futebol feminino.

Este diretório registra fontes públicas oficiais e as limitações do que cada fonte prova. Ele não é, por si só, uma base de dados de jogadores. Nenhum clube deve ser marcado como "elenco real completo" até existir uma captura de elenco por clube, uma data de vigência e proveniência por jogador.

## Regras de qualidade

1. Prioridade: clube → federação/associação nacional → liga oficial → competição oficial → imprensa esportiva reputada como fonte secundária.
2. Um elenco do site de uma liga pode conter inscritos, atletas que atuaram, atletas de base ou um snapshot; o seu âmbito deve ser guardado.
3. Uma lista A/B de uma competição não é o elenco contratual completo do clube.
4. Jogador emprestado deve manter clube de destino, clube de origem e estado de empréstimo em campos separados quando a fonte confirmar esses dados.
5. Nome, posição, nacionalidade, data de nascimento e treinador não publicados pela fonte permanecem nulos; não preencher por palpite.
6. Jogadores reais e sintéticos precisam de proveniência e identificação distintas.
7. Atributos e potencial de jogo são valores modelados, não fatos oficiais. Armazenar versão do modelo e fonte de observações separadamente.
8. Cada registro de elenco precisa de URL, data de consulta, temporada, data de corte e status de verificação.

## Fontes primárias confirmadas nesta primeira pesquisa

| Organização | Fonte / cobertura | Como usar | Limitação importante |
|---|---|---|---|
| CBF | Atletas registrados no Brasileirão Série A 2026 | Conferir atletas e clube atual dentro do escopo da competição | Não equivale ao elenco completo e não é elenco 2027. |
| CBF | Regras do Brasileirão Série A 2027 | Inscrição máxima de 50: Lista A 30 e Lista B 20 Sub-23 nascidos a partir de 2004; até oito substituições na Lista A | Regra exclusiva da Série A 2027; não aplicar automaticamente às Séries B/C/D ou estaduais. |
| Premier League | Listas de elenco 2026/27 | Lista de elenco principal até 25, máximo 17 não formados localmente e relação U21 separada | Snapshot pós-janela de verão 2026; confirmar movimentações posteriores. |
| Bundesliga | Diretório oficial de jogadores | Jogadores agrupados por clube e posição | Apenas clubes da Bundesliga; verificar empréstimos e janela de inverno. |
| LALIGA | Plantillas oficiais por clube | Exemplo inspecionado inclui posição, nacionalidade, nascimento, número e comissão técnica | O modelo de uma página de clube não prova dados de outros clubes; consultar cada clube. |
| Lega Serie A | Diretório oficial de estatísticas de jogadores | Confirmar atletas que aparecem em estatísticas oficiais da competição | Jogadores sem participação podem não aparecer; não tratar como elenco completo. |
| UEFA | Regulamento UCL 2026/27, Art. 31 | Lista A até 25, Lista B sem teto numérico, critérios de formação local e elegibilidade | Regra de uma competição UEFA, não limite doméstico. |
| MLS | Perfis oficiais de elenco 2026 | Distingue senior, supplemental, off-roster homegrown, emprestados e lesionados | Snapshot explícito de 15/09/2026; alterações posteriores ausentes. |
| AFC | Lista de clubes licenciados 2026/27 | Validar elegibilidade/identidade de clubes em competições AFC | Lista de clubes, não de jogadores. |
| CAF | Regras de inscrição interclubes 2026/27 | Até 40 inscritos; quatro substituições na última janela sob condição | Regra de competição CAF, não de liga doméstica. |
| CONMEBOL | Lista de equipes Libertadores 2026 | Confirmar participantes e países | Não é lista de jogadores. |

## Janela de atualização brasileira

Na data deste levantamento (27/12/2026), a CBF informou que a primeira janela de inscrição da Série A 2027 será de 04/01/2027 a 02/03/2027; haverá segunda janela de 19/07/2027 a 10/09/2027 e uma exceção doméstica de 03/03/2027 a 02/04/2027 para atletas que comprovem participação em estadual. Portanto, um elenco consultado em dezembro de 2026 é uma fotografia pré-janela, não a lista definitiva de inscritos de 2027.

## Prioridade prática para a ingestão

1. Brasil: páginas oficiais dos clubes + CBF por competição; armazenar elenco divulgado e inscrição da competição como coleções separadas.
2. Inglaterra: Premier League club squad lists + club squad pages for later updates.
3. Alemanha: Bundesliga official player directory + official club profiles.
4. Espanha: LALIGA plantillas por clube.
5. Itália: Lega Serie A official directories/match sheets + club first-team pages.
6. UEFA competitions: use official registration rules and lists only as competition eligibility.
7. MLS: use club roster profiles with their snapshot date and roster designations.
8. AFC/CAF/CONMEBOL: official club-participant registries first, then each club and national association for player rosters.

## Estado de cobertura

O inventário técnico já identificado no repositório conta 1.645 clubes canônicos, mas a pesquisa de elencos anteriormente registrada contém somente um levantamento inicial do Santos, sem clube com elenco 2027 declarado totalmente concluído. Esta pesquisa de fontes aumenta a cobertura de fontes/regulamentos, não o número de clubes com elencos já importados. Não declarar cobertura mundial concluída sem relatório por clube.


## Verificação adicional por clube: Brasil (27/12/2026)

- **Santos / CBF Série A 2026:** a página oficial do clube na competição publica nome completo, apelido e campo “Clube Atual”. Ela mostra que o clube de inscrição na competição pode diferir do clube atual. Exemplo de leitura: Tiquinho aparece vinculado à lista do Santos, mas com Botafogo em “Clube Atual”; Zé Rafael aparece com FC Alverca; JP Chermont aparece com Sharjah. Portanto, os campos `registeredClub` e `currentClub` não podem ser fundidos. A lista é de registro competitivo de 2026, não elenco 2027.
- **Palmeiras / elenco profissional:** a página oficial separa os atletas do elenco profissional de uma seção “Outros jogadores” que discrimina empréstimos, clube de destino e data final do vínculo. Esse formato é uma fonte primária útil para identificar empréstimos, mas precisa ser reconsultado após cada janela.
- **Santos / página CBF Série A 2027:** a página específica do clube já existe, mas na consulta de 27/12/2026 ainda não exibia linhas de atletas. A CBF anunciou a primeira janela de inscrição da Série A de 2027 entre 04/01/2027 e 02/03/2027; portanto, não é correto preencher a Lista A/B 2027 com os inscritos de 2026.

Essas fontes refinam o método e a proveniência, mas não aumentam o número de clubes com elenco 2027 totalmente validado. O contador de elencos concluídos permanece em zero até a conferência individual de todas as fontes e vínculos.

 
## Complemento de fontes oficiais e emblemas

- **Liga Portugal 2026/27:** a página oficial de plantel do Sporting CP mostra época, identificação do clube e jogadores separados em guarda-redes, defesas, médios e avançados. É uma boa fonte pública para iniciar a ingestão de clubes portugueses, mas cada clube deve ser pesquisado individualmente e o status contratual/empréstimos precisa de reconciliação.
- **CBF Série A 2027 — participantes:** a página oficial da competição lista os 20 clubes participantes. É fonte de identidade/participação, não de jogadores nem de escudos. O vínculo a cada clube no Futverse deve usar ID canônico.
- **Palmeiras — identidade visual:** a página oficial “Símbolos” descreve o brasão institucional atual e bandeira. O arquivo “Escudos” guarda versões históricas e distintivos de camisa, incluindo variantes anteriores. Portanto, a auditoria deve separar `current_institutional_crest`, `current_shirt_badge`, `historical_crest` e `competition_logo`; uma variante antiga não pode substituir o símbolo atual por aproximação.
- **Direitos de uso:** publicação por um clube ou liga não representa automaticamente licença para redistribuição em um jogo. O manifesto de assets deverá guardar fonte, checksum, contexto de uso, licença/termos verificados e estado de autorização. Até existir confirmação, registrar a referência e não incorporar o arquivo binário ao pacote.
- **Regra CBF 2027 adicionada à estrutura:** máximo de oito estrangeiros na súmula em 2027, sete em 2028, seis em 2029 e cinco em 2030; um atleta que tenha atuado por um clube pode atuar por apenas mais um na mesma competição. A Lista A aceita até oito substituições; a Lista B não tem limite de substituições. Datas das janelas também foram registradas no objeto de regras.

A cobertura permanece parcial: a adição de fontes oficiais e regras não importa automaticamente elencos, comissão técnica ou assets. O contador de clubes com elencos 2027 plenamente validados permanece em zero até a pesquisa por clube.


## Auditoria reproduzível dos escudos e emblemas (27/12/2026)

A auditoria foi executada sobre o pacote público de origem, carregando as APIs internas do PWA em Node, sem iniciar a carreira e sem realizar requisições de rede. O relatório por entidade é gerado por `scripts/audit-crest-assets.cjs`; seu teste de contrato é `tests/crest-asset-audit.test.cjs`.

### Resultados medidos no código e nos assets

| Métrica | Resultado | Interpretação |
|---|---:|---|
| Nomes de clubes no inventário visual | 1.645 | Nomes usados pelo catálogo de escudos, não prova de 1.645 emblemas oficiais verificados. |
| Entradas no diretório normalizado | 1.643 | Dois pares de aliases colidem após normalização: Colo Colo/Colo-Colo e CRAC/Crac. |
| Mapeamentos de escudos por nome | 380 | O lookup é orientado por nome e alias, não por ID canônico estável. |
| Clubes com imagem externa ou backup configurado | 1.202 | Presença de configuração, não prova de URL ativa, correspondência visual, atualidade ou licença. |
| Clubes sem imagem externa/backup configurado | 443 | Usam fallback local gerado. |
| URLs primárias retornadas pelo runtime | 1.064 | 36 domínios; 956 URLs apontam para assets.football-logos.cc. |
| Escudos compartilhados com clube-pai | 23 | Times B/U23/reservas usam o escudo institucional do clube principal. |
| Fallbacks PNG de clubes | 443 | Registro marca `official: false`; são placeholders locais originais do Futverse. |
| Fallbacks PNG estaduais | 30 | Também são placeholders locais, não logos oficiais. |
| Hashes SHA-256 únicos entre 473 fallbacks | 327 | Inclui 297 hashes únicos dos 443 PNGs de clubes e 30 hashes únicos dos estaduais. |
| Duplicatas dos fallbacks de clubes | 86 grupos / 146 arquivos extras | São repetições exatas por SHA-256; não foram apagadas porque o catálogo ainda referencia arquivos individuais. |
| Competições | 146 | 99 fontes externas configuradas e 146 superfícies de fallback disponíveis; isso não prova que todos os fallbacks sejam emblemas oficiais. |
| Campeonatos estaduais | 30 | Seis fontes de imagem estão configuradas no registro, mas 24 continuam sem imagem confirmada. |

### Pontos que exigem correção

1. **Identidade por nome:** o mapa de escudos usa nomes normalizados/aliases. O caminho certo é migrar para IDs canônicos com país/associação, mantendo os aliases explicitamente. Não substituir o nome por um ID inventado sem antes reconciliar a entidade.
2. **Placeholders:** os 443 PNGs de clube e 30 PNGs de estaduais são arte local não oficial. Eles podem continuar como fallback visual, mas devem ser identificados como placeholders e não contar para a meta de escudos oficiais.
3. **Direitos e licença:** a presença de uma imagem externa não significa licença de redistribuição. Nenhuma imagem remota foi baixada ou incorporada nesta auditoria.
4. **Correspondência visual:** as URLs foram lidas do catálogo, mas nenhuma imagem remota foi baixada nem comparada por visão. O status correto continua “configurada, não verificada”.
5. **Aliases e clubes-pai:** os dois pares de nomes que colidem após normalização precisam de IDs e revisão de equivalência. Os 23 casos de escudo de clube-pai devem continuar declarados como relação institucional, não como emblema exclusivo de uma equipe B/U23.

O relatório completo inclui a lista dos 1.645 nomes, 146 competições, 30 estaduais, URLs primárias, hosts, arquivos locais, dimensões, hashes e agrupamentos de duplicatas. Ele não contém saves, dados pessoais, tokens ou segredos. O job de CI produz um artefato de auditoria a partir do pacote público e não faz downloads de fontes remotas.


## Identidade e participação brasileira em 2027 — atualização oficial de 27/12/2026

A CBF publica a relação oficial dos 20 participantes da Série A 2027. O Futverse deve usar a lista de participação como fonte de verdade para a competição, mas não deduzir dela elencos, jogadores ou escudos. Nomes oficiais e UF estão em `data/rosters/competition-participants-2027.json`; cada registro mantém `canonicalClubId:null` até ser reconciliado com segurança ao ID interno do clube.

**Participantes:** Athletico Paranaense (PR), Atlético Mineiro (MG), Bahia (BA), Corinthians (SP), Coritiba SAF (PR), Cruzeiro (MG), Flamengo (RJ), Fluminense (RJ), Fortaleza SAF (CE), Grêmio (RS), Juventude (RS), Mirassol (SP), Novorizontino (SP), Palmeiras (SP), Red Bull Bragantino (SP), Santos FC (SP), São Paulo (SP), Vasco da Gama SAF (RJ), Vila Nova (GO) e Vitória (BA). Fonte primária: página oficial de times da CBF e anúncio do Conselho Técnico.

A CBF também publicou:
- Relação dos **128 clubes classificados para a Copa do Brasil 2027**, agrupados por federação e fase de entrada; a própria CBF informa que a participação está sujeita a confirmação e demais requisitos.
- **Ranking Nacional de Clubes 2027**, com 246 clubes masculinos, pontos e posição; o ranking usa os resultados dos cinco anos anteriores em Série A/B/C/D e Copa do Brasil. É uma referência de desempenho histórico/nacional, não força atual pura nem prova de elenco profissional ativo.

A correção da CBF de 18/12/2026 esclarece que Lista A é 30 atletas sem restrição de idade e Lista B é 20 atletas Sub-23 (nascidos a partir de 2004). O PDF REC inicial contém redação anterior; o comunicado posterior explicitamente corrige a informação divulgada junto ao REC. A regra de estrangeiros (8 em 2027, caindo até 5 em 2030) aplica-se aos atletas relacionados na súmula por jogo, não ao teto das listas de inscrição. Um atleta que atuou por um clube só pode atuar por mais um clube na mesma Série A. As listas A e B têm regras distintas de substituição; transferência de um atleta entre as listas A/B não conta como substituição.

Essas fontes ampliam a base de identidade e regulamentos, mas a pesquisa de jogadores por clube ainda deve ser feita individualmente e com data de corte. O RNC e a lista da Copa do Brasil não substituem essa etapa.


## Páginas oficiais de plantel por clube — 27/12/2026

A pesquisa da primeira fase encontrou páginas oficiais de plantel para estes participantes da Série A 2027: Atlético Mineiro, Bahia, Palmeiras, Fortaleza, Vila Nova, São Paulo, Grêmio, Mirassol, Fluminense e Juventude. Elas foram cadastradas individualmente em `data/rosters/sources-2027.json`, com escopo, campos disponíveis e limitações. A fonte do Vitória é um presskit oficial de 2026, tratado como snapshot datado, não como elenco 2027 vivo.

**Diferenças de qualidade observadas:** Atlético, Bahia, Fortaleza, Grêmio e Mirassol publicam grupos de posição; Palmeiras e Mirassol também publicam números de camisa; São Paulo e Fluminense expõem nomes e números, sem posição para todos; Vila Nova publica a categoria profissional separada de base e feminino; Juventude mistura seções masculinas e femininas, exigindo filtro explícito; Fortaleza inclui históricos de carreira nos perfis, que não podem ser interpretados como clube atual.

Isso fornece 10 caminhos de pesquisa oficial por clube, mas não significa que 10 elencos completos tenham sido importados ao motor. Ainda é preciso extrair a página inteira, confirmar a data de corte, reconciliar nomes com IDs internos, identificar empréstimos/saídas e aplicar o conjunto ao elenco do jogo com proveniência por atleta. Nenhum jogador será marcado como 2027 confirmado apenas por aparecer em uma página dinâmica no dia da consulta.


## Primeiros snapshots de elencos oficiais capturados — 27/12/2026

Foi criada uma coleção de observações em `data/rosters/snapshots/2026-27/cbf-serie-a-preseason-official-page-snapshots.json`, a partir de páginas oficiais consultadas em 27/12/2026:

- Atlético Mineiro: 32 registros de nomes, posição e número, conforme a página do elenco.
- Bahia: 29 registros de nomes, posição e número, conforme a página masculina.
- São Paulo: 38 registros de nomes e número de camisa, sem posição exposta na lista principal.

Em seguida, o snapshot foi ampliado para **172 observações em cinco páginas oficiais**: Atlético Mineiro (32), Bahia (29), São Paulo (38), Palmeiras (34 — 25 na seção de futebol profissional e nove em “Outros jogadores” identificados como emprestados) e Mirassol (39). No Palmeiras, os nove emprestados são mantidos com clube de origem, destino e data de fim de empréstimo em campos distintos, e não são tratados como disponíveis no elenco principal. O conjunto mantém `clubCanonicalId` e `playerCanonicalId` nulos, data de nascimento/nacionalidade nulas e `importStatus=not_imported_pending_canonical_identity`. Portanto, são observações de pesquisa guardadas no repositório, ainda não importadas à simulação.


## Técnico e comissão técnica — primeira confirmação oficial 2027

O Flamengo publicou em 27/12/2026 que Joaquín Papa é o novo técnico da equipe profissional e que quatro profissionais da comissão técnica chegaram ao Rio para iniciar os trabalhos presenciais: Ignacio Risso, Adrián Magallanes, Ignacio Barboza e Juan Giuffra. A publicação identifica Eduardo Barroca como coordenador técnico, não como treinador principal. O artigo não informa a função específica de cada um dos quatro membros; por isso, a captura fica com `role:null` para esses profissionais, sem inventar cargo. Fonte: https://www.flamengo.com.br/noticias/futebol/joaquin-papa-e-comissao-tecnica-chegam-ao-rio-para-seguir-com-trabalhos-no-flamengo (publicada 27/12/2026).

A notícia oficial de 12/12/2026 afirma que o Flamengo iniciará o Carioca 2027 com o elenco profissional nos três primeiros jogos. Ela confirma o tipo de elenco previsto, mas não lista os jogadores. Fonte: https://www.flamengo.com.br/noticias/institucional/flamengo-fara-os-tres-primeiros-jogos-do-carioca-2027-em-belem-manaus-e-cariacica-com-elenco-profissional.

### Quarentena de fonte: fichário histórico do São Paulo
A página oficial do Fichário Masculino descreve a história de todos os atletas que já atuaram pelo time principal; pode auxiliar em identidade histórica quando a data for validada. Entretanto, na consulta de 27/12/2026, o rodapé indicava atualização até 31/12/2026, que ainda era uma data futura. Ela foi cadastrada com `confidence=primary_but_date_anomaly` e está em quarentena para qualquer resolução de elenco atual. Os campos históricos “Contratado” e “Posterior” são passagens de carreira, não confirmação do clube atual.


## Trava de importação para elencos — 27/12/2026

Foi adicionada a ferramenta `scripts/validate-roster-snapshot-import.cjs` com o teste `tests/roster-snapshot-import-gate.test.cjs`. A ferramenta cruza cada observação com o registro de fontes, valida a URL e a data da fonte, detecta registros sem ID e calcula se há elegibilidade para a importação ao motor. Ela não importa jogadores automaticamente, não faz requisições de rede, não acessa localStorage ou saves e não mistura jogadores apenas por nome de exibição.

No snapshot atual de 172 observações, o gate bloqueia as 172 importações porque os IDs canônicos de clube/jogador e os nomes completos ainda não estão reconciliados. Isso é intencional: mantém os registros pesquisados no repositório sem criar atletas duplicados ou associar um jogador ao clube errado. O relatório também registra a comissão técnica Flamengo de 2027 separadamente.


As páginas oficiais acrescentadas nesta rodada foram:
- Palmeiras — futebol profissional e lista separada de outros jogadores/emprestados: https://palmeiras.com.br/elenco/ (25 profissionais e nove emprestados observados na consulta).
- Mirassol — elenco com grupos de posição e números disponíveis: https://mirassolfc.com.br/blogs/elenco (39 observações; algumas posições ou números não publicados permanecem nulos).

As contagens representam o conteúdo das páginas no dia da consulta, não a lista final de inscritos na Série A 2027. A cobertura permanece limitada a cinco clubes com observações individuais, não a cinco elencos contratuais totalmente validados.

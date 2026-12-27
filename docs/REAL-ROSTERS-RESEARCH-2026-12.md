# Pesquisa de elencos reais — Futverse
## Registro inicial: Santos FC
**Data de consulta:** 26/12/2026  
**Clube:** Santos Futebol Clube (Brasil)  
**Status:** levantamento inicial conferido; **não marcar como concluído** até conciliar lista oficial do clube, registros federativos e movimentações de janeiro de 2027.

### Critério aplicado
Foi usada a página dinâmica de elenco do ge, consultada em 26/12/2026, como fotografia mais recente disponível nesta pesquisa. A lista é cruzada com a página da CBF referente ao Santos no Campeonato Brasileiro de 2026 e com a notícia de 25/12/2026 sobre a manutenção da base do elenco para 2027. Jogadores emprestados devem permanecer no clube que os relaciona no elenco de destino, com clube de origem e natureza do vínculo anotados quando confirmados. Inscrições em competição, isoladamente, não provam que o atleta segue no elenco atual.

### Jogadores relacionados na página de elenco consultada
- **Goleiros (5):** Diógenes; João Paulo; Gabriel Brazão; João Pedro; Rodrigo Falcão.
- **Zagueiros (4):** Lucas Veríssimo; Luan Peres; João Ananias; João Alencar.
- **Laterais (6):** Igor Vinícius; Rodinei; Davizinho; Escobar; Rafael Gonzaga; Vini Lira.
- **Meias (15):** João Schmidt; Arthur Melo; Gabriel Bontempo; Neymar; Philippe Coutinho; Willian Arão; Thaciano; Álvaro Barreal; Christian Oliva; Miguelito; Benjamín Rollheiser; Gustavo Henrique; Samuel Pierri; Coulibaly; Pepê Fermino.
- **Atacantes (9):** Everton; Gabriel (Gabigol); Gustavo Caballero; Rony; Fernando Pradella; Mateus Xavier; Moisés; Nadson; Pedro Assis.

**Total listado na página consultada: 39 jogadores.** Esta é uma contagem da página de elenco no momento da consulta, não uma afirmação de que todos estejam inscritos, disponíveis ou contratualmente garantidos para a temporada 2027.

### Comissão técnica
- **Treinador listado:** Cuca.
- A notícia de 25/12/2026 informa que Cuca deve iniciar 2027 com a base titular mantida. A situação de Philippe Coutinho ainda era descrita como acordo para permanecer, com anúncio oficial pendente; a situação de Gabriel/Gabigol também era apontada como incerta. Portanto, ambos exigem nova validação antes de fechar o elenco de 2027.

### Pendências de validação
1. Confirmar cada vínculo contratual e eventuais empréstimos na data de corte da base do Futverse.
2. Separar atletas do elenco profissional, jovens integrados e jogadores apenas registrados/inscritos em competição.
3. Confirmar a comissão técnica completa (auxiliares, preparadores e demais membros) somente se houver divulgação confiável.
4. Atualizar a fotografia do elenco após anúncios oficiais e movimentações da janela de 2027.
5. Completar dados individuais (nome completo, data de nascimento/idade na data de corte, nacionalidade, pé, posição e atributos) apenas com fonte adequada.

### Fontes
- ge — página dinâmica “Santos: elenco, jogadores e comissão técnica”, consultada em 26/12/2026: https://ge.globo.com/sp/santos-e-regiao/futebol/times/santos/elenco/
- CBF — Santos FC, elenco/atletas vinculados à competição Campeonato Brasileiro Série A 2026: https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/serie-a/2026/20008
- ge — “Santos consegue manter base titular para 2027 em meio às dificuldades no mercado”, 25/12/2026: https://ge.globo.com/sp/santos-e-regiao/futebol/times/santos/noticia/2026/12/25/santos-consegue-manter-base-titular-para-2027-em-meio-as-dificuldades-no-mercado.ghtml
- ge — lista de inscritos do Santos na Sul-Americana após alterações de setembro de 2026 (usar apenas como evidência histórica/auxiliar, não como elenco atual): https://ge.globo.com/google/amp/sp/santos-e-regiao/futebol/times/santos/noticia/2026/09/05/santos-inscreve-arthur-rodinei-e-lima-na-copa-sul-americana.ghtml

---
**Controle global:** 1 clube com levantamento inicial registrado nesta série de pesquisa; 0 clubes declarados com elenco 2027 totalmente concluído. Os demais clubes permanecem pendentes de pesquisa individual.


### Conferência oficial adicional — 27/12/2026
A página da CBF para o Santos na Série A 2026 apresenta nome completo, apelido e “Clube Atual”. Essa coluna demonstra que a lista de inscrição de um campeonato não representa necessariamente o elenco atual do clube que inscreveu originalmente o atleta. Para importação, guardar separadamente o clube que registrou o jogador na competição e o clube atual mostrado pela fonte. Alguns exemplos da tabela consultada indicavam jogadores associados à lista do Santos, mas com Botafogo, FC Alverca ou Sharjah como clube atual. Fonte: https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/serie-a/2026/20008.

A página oficial do Palmeiras separa o elenco profissional de “Outros jogadores”, com empréstimos, destinos e prazos de retorno. Essa separação deve ser mantida no Futverse: contrato com o clube de origem não significa disponibilidade no elenco esportivo atual. Fonte: https://palmeiras.com.br/elenco/.

A página CBF de Santos para a Série A 2027 ainda não apresentava linhas de atletas na consulta de 27/12/2026. O levantamento anterior do Santos continua como fotografia inicial/para conciliação, não como elenco 2027 fechado. Fonte: https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/serie-a/2027/20008.


## Auditoria estrutural de escudos e potencial — 27/12/2026

A inspeção do pacote de origem encontrou 1.645 nomes no catálogo visual, mas somente 1.643 entradas no diretório normalizado porque os pares Colo Colo/Colo-Colo e CRAC/Crac são fundidos pelo nome normalizado. O catálogo de imagem tem 380 mapeamentos por nome, 1.202 clubes com URL externa ou backup configurado e 443 sem fonte externa, que recebem placeholders locais não oficiais. Há 23 times B/U23/reservas com badge de clube-pai. Entre as 146 competições, 99 têm fonte externa e 146 têm fallback visual; entre 30 estaduais, 24 continuam sem imagem confirmada.

Os 443 PNGs de fallback de clubes são todos marcados `official:false`: 297 hashes SHA-256 únicos, 86 grupos de duplicatas e 146 arquivos extras repetidos. Os 30 PNGs estaduais têm 30 hashes únicos. Nenhum arquivo foi substituído ou apagado nesta auditoria. O manifesto e o teste verificável foram adicionados como `scripts/audit-crest-assets.cjs` e `tests/crest-asset-audit.test.cjs`.

### Potencial dinâmico V3 — correção de preservação

Foi identificada uma falha de migração: mundos antigos sem `potentialVersion` podiam ser tratados como novos e receber um novo potencial nos jogadores já existentes. A correção proposta marca os valores existentes como preservados, migra o mundo para V3 sem reroll e reserva a atribuição dinâmica para novos mundos (V3 desde a criação) e novos jogadores ainda sem marcador. A atribuição de jogadores de reposição também ocorre antes de concluir o processamento da temporada, para que a chamada idempotente do mesmo ano não altere o save depois.

Os testes locais com o motor público reconstruído passaram: potencial dinâmico V3 com round-trip e sem reroll, longevidade de 120 clubes por 200 temporadas, cobertura de escala de 1.645 clubes e inscrição padrão/customizada. O teste de longevidade agora usa o teto V3 de 99. Essas são simulações sintéticas/de regressão, não validação de elencos reais nem prova de precisão dos atributos esportivos.


## Estado atualizado de cobertura — 27/12/2026
O snapshot de observações contém 172 registros de cinco clubes: Atlético Mineiro 32, Bahia 29, São Paulo 38, Palmeiras 34 (25 no profissional e nove empréstimos separados) e Mirassol 39. Os registros são snapshots oficiais de página, não uma confirmação contratual ou inscrição final de 2027. Não há ainda nenhum clube declarado com elenco 2027 integralmente completo, e 0 de 172 observações estão liberadas para importação ao motor devido a IDs canônicos pendentes.

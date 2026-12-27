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

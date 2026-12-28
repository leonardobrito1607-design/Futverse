# Pesquisa de elencos reais — Futverse

## Estado consolidado da pesquisa (28/12/2026)

A pesquisa avançou além do levantamento inicial do Santos. O repositório contém agora **172 observações de jogadores em cinco clubes brasileiros**, registradas em fotografias de páginas oficiais consultadas em 27/12/2026.

| Clube | Observações | Fonte oficial |
|---|---:|---|
| Atlético-MG | 32 | https://atletico.com.br/futebol/masculino/elenco/ |
| Bahia | 29 | https://esporteclubebahia.com.br/elenco/masculino/ |
| São Paulo | 38 | https://www.saopaulofc.net/esporte/futebol-masculino-profissional/ |
| Palmeiras | 34 | https://palmeiras.com.br/elenco/ |
| Mirassol | 39 | https://mirassolfc.com.br/blogs/elenco |

**Composição das observações:** 163 registros na seção de elenco profissional e 9 atletas identificados separadamente como emprestados/cedidos pelo Palmeiras. Os 9 registros de empréstimo não devem ser tratados como jogadores disponíveis no elenco do clube de origem. Em cada caso, destino, origem e prazo precisam permanecer em campos separados.

### Situação da integração

| Verificação | Resultado |
|---|---:|
| Clubes com observações oficiais registradas | 5 |
| Observações de jogadores | 172 |
| Identidades completas de jogadores confirmadas | 0 |
| IDs canônicos de clubes resolvidos no snapshot | 0 |
| IDs canônicos de jogadores resolvidos | 0 |
| Registros aprovados/importados no motor | 0 |

Os 172 registros continuam corretamente bloqueados para importação automática. As páginas observadas publicam nomes e, conforme o clube, posição e/ou número; isso não basta para resolver com segurança a identidade completa de homônimos, o vínculo contratual, a elegibilidade ou o ID canônico. O gate de importação exige ID canônico de clube e jogador, identidade completa, fonte primária e aprovação explícita. **Não remover esse bloqueio para aumentar artificialmente a cobertura.**

### Fontes e proveniência

- O registro de fontes em `data/rosters/sources-2027.json` contém 33 referências institucionais/competitivas e fontes específicas de clubes. Nem todas são fontes de elenco completo: regulamentos, listas de participantes e inscrições de competição têm escopos próprios e não podem ser confundidos com plantéis profissionais.
- O snapshot estruturado está em `data/rosters/snapshots/2026-27/cbf-serie-a-preseason-official-page-snapshots.json`.
- A validação de importação está em `scripts/validate-roster-snapshot-import.cjs` e no teste `tests/official-roster-snapshot.test.cjs`.
- A fotografia de comissão técnica disponível está em `data/rosters/coaching-staff-snapshots/2027/preseason-official-announcements.json`: há um registro de anúncio do Flamengo, não uma cobertura completa de comissões técnicas.

## Registro histórico: Santos FC (26/12/2026)

Este levantamento foi feito inicialmente com a página dinâmica de elenco do ge, cruzada com a página da CBF referente ao Santos no Campeonato Brasileiro de 2026 e com notícia de 25/12/2026 sobre a manutenção da base do elenco para 2027. É uma fotografia histórica auxiliar e **não substitui uma nova conferência na página oficial do Santos**.

### Jogadores relacionados na página consultada
- **Goleiros (5):** Diógenes; João Paulo; Gabriel Brazão; João Pedro; Rodrigo Falcão.
- **Zagueiros (4):** Lucas Veríssimo; Luan Peres; João Ananias; João Alencar.
- **Laterais (6):** Igor Vinícius; Rodinei; Davizinho; Escobar; Rafael Gonzaga; Vini Lira.
- **Meias (15):** João Schmidt; Arthur Melo; Gabriel Bontempo; Neymar; Philippe Coutinho; Willian Arão; Thaciano; Álvaro Barreal; Christian Oliva; Miguelito; Benjamín Rollheiser; Gustavo Henrique; Samuel Pierri; Coulibaly; Pepê Fermino.
- **Atacantes (9):** Everton; Gabriel (Gabigol); Gustavo Caballero; Rony; Fernando Pradella; Mateus Xavier; Moisés; Nadson; Pedro Assis.

**Total listado na página consultada: 39 jogadores.** A lista não prova que todos estejam inscritos, disponíveis ou contratualmente garantidos para 2027.

### Comissão técnica e pendências específicas
- **Treinador listado na consulta:** Cuca.
- A notícia de 25/12/2026 descrevia a permanência da base titular, mas indicava pendências envolvendo Philippe Coutinho e Gabriel/Gabigol. Esses nomes exigem nova confirmação em fonte oficial antes de qualquer importação.
- Reconfirmar o elenco do Santos diretamente no clube, os vínculos e empréstimos, a comissão técnica, e os dados individuais somente quando houver fonte adequada.

### Fontes históricas do Santos
- ge — elenco do Santos, consultado em 26/12/2026: https://ge.globo.com/sp/santos-e-regiao/futebol/times/santos/elenco/
- CBF — Santos FC, registros da Série A 2026: https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/serie-a/2026/20008
- ge — notícia de 25/12/2026 sobre a base do elenco para 2027: https://ge.globo.com/sp/santos-e-regiao/futebol/times/santos/noticia/2026/12/25/santos-consegue-manter-base-titular-para-2027-em-meio-as-dificuldades-no-mercado.ghtml
- ge — lista de inscritos na Sul-Americana após alterações de setembro de 2026 (somente evidência histórica auxiliar): https://ge.globo.com/google/amp/sp/santos-e-regiao/futebol/times/santos/noticia/2026/09/05/santos-inscreve-arthur-rodinei-e-lima-na-copa-sul-americana.ghtml

---

## Critério permanente de qualidade

1. Priorizar páginas oficiais de clubes; usar federações/ligas para cruzamento de registros e regras; imprensa confiável como fonte secundária identificada.
2. Registrar data da consulta, temporada, escopo da lista, URL e confiança por observação.
3. Separar elenco profissional divulgado, jovens integrados, emprestados, inscritos por competição e atletas efetivamente disponíveis.
4. Não inferir contrato, empréstimo, nacionalidade, data de nascimento, pé dominante, posição ou comissão técnica sem fonte.
5. Não transformar atributos, potencial ou notas do jogo em fatos oficiais. Valores modelados precisam de proveniência própria.
6. Aplicar limites de inscrição por competição e regulamento específico; não usar 25 como teto universal do elenco.
7. Importar somente após resolução de IDs canônicos, identidade e aprovação no gate automatizado.

**Controle global desta série:** 5 clubes com observações de páginas oficiais estruturadas (172 registros); nenhum dos 172 foi aprovado para importação no motor. A cobertura mundial dos 1.645 clubes canônicos permanece incompleta e não deve ser apresentada como concluída.

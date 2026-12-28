# Competição: listas de inscrição — implementação 2027

## Estado desta entrega

Implementação realizada na branch `release/futverse-1.0-alpha-candidate`. Os arquivos foram atualizados no repositório, mas a execução automatizada correspondente ainda não foi confirmada nesta entrega. Portanto, o código está **implementado, aguardando validação CI**, e não deve ser marcado como concluído.

## Arquivos alterados

- `scripts/apply-competition-registration.py`: patch aplicado durante a reconstrução do projeto.
- `tests/competition-registration.test.cjs`: regressões para listas separadas, elegibilidade e migração de saves.

## Comportamento implementado

1. O limite padrão continua em 25 quando a competição não declara regra específica.
2. A configuração da competição pode declarar `registrationLists`.
3. A Série A do Brasil 2027 declara:
   - Lista A: máximo de 30.
   - Lista B: máximo de 20.
   - Lista B: nascimento a partir de 2004.
4. A seleção da Lista A e da Lista B é feita separadamente.
5. A Lista B só recebe jogadores que atendam ao ano mínimo de nascimento, usando ano explícito, data de nascimento ou idade como fallback.
6. Os IDs e a atribuição de cada jogador à lista são persistidos em `state.competitionRegistrations`, por temporada, competição e clube.
7. Contratações posteriores não entram automaticamente em uma lista já registrada; a atualização exige chamada explícita a `refreshCompetitionRegistration`.
8. Saves que já tenham uma lista antiga sem atribuições explícitas são migrados quando a inscrição é consultada novamente.
9. O elenco completo do clube permanece separado da lista inscrita.

## Testes adicionados/ajustados

O teste de inscrição verifica:

- Padrão de 25 jogadores.
- Limites personalizados de 18 e 22.
- Limite agregado de 50 na Série A.
- Lista A limitada a 30.
- Lista B limitada a 20.
- Critério de nascimento da Lista B.
- Ausência de duplicidade entre listas.
- Migração de registros antigos sem atribuição de lista.
- Bloqueio de contratação tardia até atualização explícita.
- Apenas titulares inscritos recebem estatísticas de participação.
- O elenco completo não é reduzido pelo limite de inscrição.
- Persistência dos registros após serialização.

## Integração

O workflow `.github/workflows/export-rebuild-source.yml` aplica o script durante a reconstrução e executa `tests/competition-registration.test.cjs`.

## Limitações que continuam abertas

Esta entrega **não** implementa ainda todas as regras do regulamento da CBF. Precisam de trabalho e testes separados:

- Janelas de inscrição e datas de corte.
- Limite de substituições da Lista A.
- Regras de reclassificação entre Lista A e Lista B.
- Elegibilidade por participação em estadual na janela excepcional.
- Publicação da BID e disponibilidade a partir do dia seguinte.
- Limite de clubes que um atleta pode representar na competição.
- Limite de estrangeiros na súmula, que não deve ser confundido com limite de inscrição.
- Regras de substituição em cada competição da UEFA e de outras confederações.

O cálculo de idade como fallback não substitui uma data de nascimento verificada em uma importação oficial. Para dados reais, priorizar data/ano de nascimento confirmado e registrar incerteza.

## Revisão solicitada ao Claude

1. Revisar a seleção da Lista A e da Lista B, especialmente a prioridade de qualidade e as quotas posicionais.
2. Verificar se o ano mínimo da Lista B está corretamente interpretado para a temporada 2027.
3. Revisar a migração de saves antigos e os casos de jogador transferido, aposentado ou removido após a inscrição.
4. Executar o workflow de reconstrução e confirmar os testes.
5. Identificar se a persistência de `listAssignments` é compatível com todos os formatos de save suportados.
6. Não ampliar o escopo para janelas, BID ou substituições sem pesquisa e implementação independentes.

## Commits desta alteração

- `748970776e5f89c2337363a1291f613a1b55db17`
- `a496980ff84e87ff38bc5832b28c2811d60aa273`
- `87a63a0b111508c996d1de58ad39663e2624f48b`
- `1c4010f9b7570a2829b243982c9c1122a8ec9fda`
- `cb33c299473e11eb1fdca53c36429e3520b74c3d`
- `c6daa31e16039da7dbea15c163fb5b97549d62bc`

Nenhum merge foi realizado. O PR permanece em draft.

# Futverse — benchmark reproduzível do mundo vivo

Script adicionado: `tests/living-world-benchmark.cjs`.

Execução padrão: `node tests/living-world-benchmark.cjs` (1.645 clubes, 10 temporadas).  
Configuração: `FUTVERSE_BENCH_CLUBS` e `FUTVERSE_BENCH_SEASONS`.

Validação local:
- `node --check tests/living-world-benchmark.cjs`: aprovado.
- `FUTVERSE_BENCH_SEASONS=3 node tests/living-world-benchmark.cjs`: aprovado.
- 1.645 clubes, 3 temporadas, 100% de cobertura dos elencos; 33.187 jogadores ativos ao final.
- Tempo total medido: aproximadamente 2,25 s neste ambiente; uso de heap ao final: aproximadamente 44,9 MB.

O benchmark não altera o motor nem substitui `tests/living-world.test.js`. É uma ferramenta de medição incremental; o cenário integral de 200 temporadas continua sendo critério de estresse obrigatório e ainda não foi aprovado.

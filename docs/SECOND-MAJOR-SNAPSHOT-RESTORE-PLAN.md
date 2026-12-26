# Futverse — plano de restauração segura do snapshot local

Data: 26/12/2026  
Escopo: próxima etapa da Segunda Grande Atualização. Este documento registra os critérios e o estado parcial da implementação; a restauração ainda não está disponível no fluxo do usuário.

## Decisão de produto

A pesquisa detalhada de jogadores e técnicos fica fora do caminho crítico desta atualização. Pode continuar como pesquisa auxiliar, mas não deve bloquear arquitetura, migração nativa, proteção de carreiras, desempenho ou estabilidade.

A restauração de snapshot não deve ser habilitada no fluxo normal até concluir a integração com Android Storage Access Framework e os testes em dispositivo. O núcleo transacional e sua API de shell já foram implementados e passaram pelos testes automatizados isolados; a interface nativa de seleção de arquivo, o backup externo via SAF e a validação física no aparelho ainda estão pendentes.

## Exceção de preservação autorizada pelo usuário

O usuário autorizou que os dados/carreiras identificados como **Sevilla** e **Diego** possam ser descartados caso estejam corrompidos ou impeçam a reconstrução. Essa exceção é restrita a esses itens; não autoriza apagar outros saves, chaves desconhecidas ou metadados íntegros. Não descartar automaticamente: primeiro identificar com segurança o item e registrar a razão da exclusão.

## Contrato do snapshot atual

O formato exportado é:

- `schema = "futverse-storage-snapshot"`
- `version = 1`
- `createdAt` textual
- `entries`: lista de objetos `{ key, value }`, preservando os valores originais como strings.

A exportação deve continuar somente leitura e falhar de forma fechada. Não transformar o conteúdo de saves em objetos e serializá-los novamente: isso poderia alterar espaços, ordenação ou detalhes do JSON original.

## Requisitos obrigatórios antes de qualquer restauração

1. **Validar antes de tocar no armazenamento:** JSON parseável; schema e versão reconhecidos; lista de entradas presente; chaves não vazias e únicas; todos os valores strings; limites explícitos de tamanho e quantidade; rejeitar entradas duplicadas ou malformadas.
2. **Backup externo prévio:** exigir que o usuário conclua a exportação do snapshot atual por Android Storage Access Framework e confirme o arquivo. O callback de criação do documento precisa confirmar sucesso antes de habilitar a restauração.
3. **Plano de substituição integral:** a restauração representa exatamente o conjunto de chaves do snapshot. Chaves atuais ausentes no snapshot só podem ser removidas depois que todas as entradas recebidas forem gravadas e relidas com igualdade exata.
4. **Rollback:** capturar todas as chaves/valores atuais antes da primeira escrita. Se qualquer gravação, leitura de verificação ou remoção falhar, restaurar o conjunto anterior e remover as chaves adicionadas pelo processo. Se o rollback também falhar, bloquear novas gravações automáticas e preservar os dois arquivos brutos para recuperação.
5. **Verificação pós-commit:** reler todas as chaves restauradas, conferir igualdade exata, executar inventário somente leitura, validar os envelopes de save conhecidos e confirmar que a carreira ativa aponta para um slot válido.
6. **Separação de confirmação:** nunca iniciar restauração automaticamente ao selecionar um arquivo. Exibir resumo da quantidade de chaves e carreiras reconhecidas, pedir confirmação explícita e informar que a operação substitui o armazenamento local completo.
7. **Compatibilidade:** não converter automaticamente saves V19 nem descartar chaves desconhecidas. Preservar chaves não classificadas e metadados órfãos, tal como exportados.
8. **Sem teste destrutivo no save real:** todos os testes iniciais usam armazenamento isolado e fixtures. Teste em dispositivo começa com uma instalação/carreira descartável e backup externo previamente reaberto.

## Matriz de testes necessária

- Snapshot válido com carreira principal, slots nomeados, metadados e chave desconhecida.
- JSON inválido, schema desconhecido, versão desconhecida, lista ausente/vazia, chave duplicada, chave vazia e valor não textual.
- Limites de tamanho/quantidade e tentativa de snapshot truncado.
- Falha ao ler o armazenamento atual antes da operação: abortar sem mutação.
- Falha em cada ponto de escrita, releitura e remoção: rollback exato.
- Falha parcial do rollback: bloqueio de persistência e preservação dos arquivos de recuperação.
- Snapshot com save V19 válido, save corrompido e metadados órfãos: não apagar nem “corrigir” silenciosamente.
- Round-trip exportar → restaurar em armazenamento isolado → exportar novamente e comparar conjunto de chaves/valores.
- No Android: salvar arquivo via seletor, fechar, reabrir o arquivo, validar bytes, restaurar em instalação descartável, fechar/reabrir app e confirmar inventário.

## Critério para considerar concluído

A tarefa só pode ser marcada como concluída quando os testes automatizados cobrirem todos os cenários de falha e o round-trip físico no Android passar. Compilar Kotlin/Java ou abrir o launcher no emulador não comprova a restauração de saves.

## Sequência de engenharia após a implementação do núcleo

1. Inspecionar o `MainActivity` efetivamente reconstruído e a ponte JavaScript já existente antes de alterar o fluxo de documentos; não presumir que a Activity tenha APIs de ciclo de vida ou contratos ainda não confirmados.
2. Integrar `ACTION_OPEN_DOCUMENT` com leitura limitada em fluxo (até 64 MiB), cancelamento seguro e fechamento garantido do stream; não transportar snapshots grandes em literais de `evaluateJavascript`. **Implementado no patcher nativo; CI nº 103 em validação.**
3. Exibir prévia nativa após validação JS/pura, com contagens de chaves, carreiras reconhecidas, metadados, chaves desconhecidas e aviso de substituição integral. **Implementada a prévia e a confirmação nativa, incluindo data de criação e tamanho do arquivo; CI nº 104 aprovado. A validação visual e funcional no aparelho ainda precisa ser feita.**
4. Na confirmação, criar o arquivo emergencial com `ACTION_CREATE_DOCUMENT`, gravar e fechar o stream, confirmar o sucesso real da gravação e só então chamar a restauração transacional. Cancelamento ou falha do seletor aborta sem mutação. **Fluxo implementado no patcher; requer compilação CI e teste SAF físico.**
5. Após a restauração, executar inventário somente leitura e validar a carreira ativa; testar round-trip em armazenamento descartável e em dispositivo antes de habilitar o recurso ao usuário. **Atualização do inventário após sucesso está conectada; round-trip e aparelho continuam pendentes.**
6. Migrar as telas internas da carreira para Compose por domínio, mantendo o motor legado isolado até equivalência funcional.
7. Resolver a auditoria de 254 estádios ausentes com fontes específicas, sem atribuições genéricas.
8. Repetir perfil de longevidade e stress de 1.645 clubes × 200 temporadas; resultado anterior não passou por timeout e continua pendente.

## Estado atualizado em 26/12/2026

- Backup individual e snapshot completo: implementados e validados por contrato/CI.
- Validador puro de snapshot: implementado, incluindo schema/versão, duplicidade, tipos e limites.
- Núcleo transacional de restauração: implementado e integrado à API `FutverseShell`; exige confirmação explícita e callback de backup externo bem-sucedido, substitui o conjunto de chaves e verifica igualdade após a gravação. A captura do estado atual agora limita quantidade de chaves, tamanho individual de chave/valor e bytes agregados antes de iniciar a mutação.
- Testes isolados do núcleo: aprovados para confirmação ausente, arquivo inválido, backup externo recusado, sucesso, falhas de escrita/leitura/limpeza, rollback e falha crítica do rollback. Foram acrescentados casos de armazenamento atual acima dos limites, confirmando abortar antes de limpar ou gravar.
- Teste de integração do shell: aprovado; regressão de exportação existente também foi ajustada para coexistir com o módulo de restauração.
- CI da reconstrução, execução nº 102 (run `51956962497`, commit `7e67a10c139a0e3c3eb205adc032cc82ee5e87c5`): concluído com sucesso. Os testes de reconstrução/integração, compilação Kotlin Compose, compilação Java, exportação do arquivo-fonte e upload do artefato terminaram sem falha. Isso comprova compilação do código reconstruído, não execução física no aparelho nem disponibilidade do fluxo de restauração.
- Integração Android SAF de restauração: patcher nativo adicionado ao branch. O fluxo abre `ACTION_OPEN_DOCUMENT`, lê o arquivo em fluxo com limite de 64 MiB e UTF-8 estrito, mostra prévia/contagens e confirmação nativas, exige salvar `futverse-emergency-before-restore.json` via `ACTION_CREATE_DOCUMENT`, e só então invoca a restauração transacional já protegida por confirmação, backup externo, verificação e rollback. O JSON grande fica retido no lado nativo e é recuperado pela ponte JS, evitando inseri-lo como literal em `evaluateJavascript`. Cancelamento/falha do backup emergencial aborta antes de mutar o armazenamento. O CI nº 103 (run `51958761079`) concluiu com sucesso: testes da integração SAF, compilação Kotlin/Compose, compilação Java e exportação do código-fonte. O CI nº 104 (run `51961421663`, commit `3b92cbd7f891db9efc961fe09d9367a7a850d98e`) também concluiu com sucesso após acrescentar à prévia a data `createdAt` e o tamanho `rawBytes`, além de envolver a inicialização da restauração em tratamento de exceções síncronas e assíncronas. Os testes nativos adicionais e a compilação Kotlin/Compose/Java passaram. Isso ainda não substitui a validação física em Android.
- Escrita física e reabertura de backup no Android: pendentes.
- Interface Compose do launcher, seleção de carreira, Configurações e Sobre: integrada e compilada; telas internas do jogo continuam no WebView.
- Auditoria de estádios: 1.391/1.645 com estádio identificado; 254 pendentes.
- Regressão geral: 127/128, com a auditoria de estádios como falha conhecida.
- APK de distribuição da Segunda Grande Atualização: não produzido nem autorizado nesta etapa.

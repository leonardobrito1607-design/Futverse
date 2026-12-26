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

## Sequência de engenharia após esta especificação

1. Validar fisicamente exportação individual e snapshot completo via seletor Android.
2. Implementar parser/validador puro e testes negativos, sem acesso ao armazenamento real.
3. Implementar restauração transacional isolada com rollback verificável.
4. Conectar o fluxo nativo somente depois de passar os testes anteriores.
5. Migrar as telas internas da carreira para Compose por domínio, mantendo o motor legado isolado até equivalência funcional.
6. Resolver a auditoria de 254 estádios ausentes com fontes específicas, sem atribuições genéricas.
7. Repetir perfil de longevidade e stress de 1.645 clubes × 200 temporadas; resultado anterior não passou por timeout e continua pendente.

## Estado atualizado em 26/12/2026

- Backup individual e snapshot completo: implementados e validados por contrato/CI.
- Validador puro de snapshot: implementado, incluindo schema/versão, duplicidade, tipos e limites.
- Núcleo transacional de restauração: implementado e integrado à API `FutverseShell`; exige confirmação explícita e callback de backup externo bem-sucedido, substitui o conjunto de chaves e verifica igualdade após a gravação. A captura do estado atual agora limita quantidade de chaves, tamanho individual de chave/valor e bytes agregados antes de iniciar a mutação.
- Testes isolados do núcleo: aprovados para confirmação ausente, arquivo inválido, backup externo recusado, sucesso, falhas de escrita/leitura/limpeza, rollback e falha crítica do rollback. Foram acrescentados casos de armazenamento atual acima dos limites, confirmando abortar antes de limpar ou gravar.
- Teste de integração do shell: aprovado; regressão de exportação existente também foi ajustada para coexistir com o módulo de restauração.
- Restauração ainda não disponível ao usuário: falta conectar seletor de arquivo Android, gravação externa SAF e o fluxo de confirmação na interface nativa. O shell agora ativa um bloqueio global de escrita após `ROLLBACK_FAILED` e um bloqueio temporário durante toda a operação assíncrona de restauração, inclusive enquanto aguarda o backup externo; chamadas simultâneas de restauração são recusadas e o bloqueio temporário é liberado em `finally`. A rotina principal de persistência consulta ambos os bloqueios antes de gravar. A proteção aguarda validação no CI e, depois, em aparelho Android.
- Escrita física e reabertura de backup no Android: pendentes.
- Interface Compose do launcher, seleção de carreira, Configurações e Sobre: integrada e compilada; telas internas do jogo continuam no WebView.
- Auditoria de estádios: 1.391/1.645 com estádio identificado; 254 pendentes.
- Regressão geral: 127/128, com a auditoria de estádios como falha conhecida.
- APK de distribuição da Segunda Grande Atualização: não produzido nem autorizado nesta etapa.

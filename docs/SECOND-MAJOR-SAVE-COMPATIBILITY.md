# Futverse — contrato de compatibilidade dos saves (formato 19)

## Constatações diretas na fonte recuperada

- Chave principal do simulador: `footballUniverse2027`, salvo se `FutverseShell.getStorageKey()` fornecer outra.
- `FORMAT_VERSION = 19`.
- Envelope persistido por `serializeSave()`: `{ formatVersion, state, competitions, savedAt }`.
- `state.history` é compactado para no máximo 20.000 entradas e recebe `historyFormat = 2`.
- `state.profiles` é compactado e recebe `profilesFormat = 1`.
- `livingWorld` pode ser compactado por `FutverseLivingWorld.compact()`.
- A persistência atual usa `localStorage.setItem(STORAGE_KEY, JSON.stringify(serializeSave()))`; depois chama `FutverseShell.syncCurrentSave(state)`.
- O shell mantém metadados/slots separados, com identificador principal `principal`, prefixo de slots e chave legada. Não basta migrar apenas o objeto principal: é necessário inventariar todas as chaves e metadados do shell.
- `restoreSaveData(data)` é transacional apenas em memória: preserva referências de estado/competições/cache/mensagem/storageAvailable e restaura essas referências se `restoreSaveDataUnsafe` lançar erro.
- `loadStoredData()` protege o texto bruto em `recoverySaveRaw` e ativa `preserveExistingSave` se a restauração falhar; não deve ser contornado por uma migração nativa automática.
- `importSaveFile()` lê JSON, chama `restoreSaveData`, limpa o estado de recuperação e persiste após sucesso.
- `downloadSave()` exporta o texto bruto de recuperação quando existe; caso contrário exporta a serialização atual. No Android chama a ponte `FutverseAndroid.saveTextFile`.

## Invariantes obrigatórios da migração

1. Nunca apagar ou sobrescrever `footballUniverse2027` na primeira inicialização da versão nativa.
2. Enumerar e preservar chaves de saves, metadados de slots, save principal e saves nomeados.
3. Fazer backup byte-a-byte do JSON original antes de qualquer parse/migração.
4. Fazer parse em staging isolado; validar envelope, versão, temporada, competições e estruturas essenciais antes de gravar.
5. Manter o formato 19 como formato de entrada legado explícito; nova versão de formato deve ser versionada e possuir migração reversível/testável.
6. Gravar a nova representação em armazenamento temporário, reler e validar checksum/contagens; somente então marcar migração como concluída.
7. Testar fluxo completo: backup → importar → migrar → salvar → encerrar processo → reabrir → carregar → exportar → comparar invariantes.
8. Se qualquer passo falhar, iniciar em modo de recuperação e manter o original intacto; não oferecer reset destrutivo como correção automática.
9. Preservar conteúdo desconhecido/extra do objeto quando possível, para evitar apagar campos de versões futuras.
10. Não depender de rede, nem executar migração pesada na thread principal.

## Testes de contrato que precisam existir antes da migração nativa

- Fixture sem slots adicionais e fixture com múltiplos slots.
- Fixture com histórico compactado e perfis compactados.
- Fixture com `livingWorld` presente/ausente.
- Fixture com campos desconhecidos, clubes homônimos e aliases canônicos.
- JSON truncado/corrompido: o original deve continuar exportável e não ser sobrescrito.
- Falha de armazenamento/sem espaço: a versão anterior deve continuar intacta.
- Round-trip normal e round-trip após virada de temporada.
- Comparação semântica: temporada, partidas, competições, equipes, tabelas, fixtures, grupos, histórico, perfis, registros, promoções, acessos internacionais e mundo vivo.

## Estado desta etapa

Contrato e riscos identificados por leitura da implementação V17.0.0/V18.0.0 recuperada. Ainda não foi alterado o formato de save nem iniciada a migração.
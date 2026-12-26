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

## Auditoria complementar do fluxo real (26/12/2026)

Leitura direta dos blocos FutverseShell (linhas aproximadas 770–890), serializeSave/restoreSaveData (6748–6814) e inicialização (7610+):

- O shell define chaves para save principal, prefixo de slots, metadados, seleção ativa e marcador de entrada. A chave de dados ativa é escolhida por FutverseShell.getStorageKey().
- allSlots() descobre saves válidos lendo o save principal e cada chave que começa com o prefixo de slots; metadados sem JSON de save válido não aparecem como carreira carregável.
- createCareer() grava primeiro metadados de slot e depois recarrega para inicializar o simulador. Isso cria uma janela de falha: se o processo for encerrado antes da primeira persistência do simulador, o metadado fica órfão. Uma migração deve tolerar e relatar metadados órfãos sem os apagar automaticamente.
- delete-save remove somente a chave de dados daquele slot e a entrada correspondente em metadados. O slot principal também é removível pela interface; a migração nativa não deve presumir que footballUniverse2027 sempre existe.
- resetAll() remove apenas a chave de dados ativa, não todos os slots nem os metadados globais. O comportamento atual é de reinicialização da carreira ativa, não de limpeza total da biblioteca.
- restoreSaveData() faz rollback das referências em memória em caso de exceção, mas não é uma transação de armazenamento. importSaveFile() chama persist() após a restauração, porém não verifica o retorno booleano de persist(): a importação pode resolver mesmo se a gravação falhar. A nova camada de armazenamento deve tornar o resultado da gravação explícito e manter o arquivo importado recuperável.
- loadStoredData() chama persist() depois de carregar com sucesso; portanto o formato carregado pode ser reserializado imediatamente. A cópia original deve ser preservada antes dessa etapa durante a migração nativa.
- A restauração não rejeita explicitamente formatVersion maior que 19. Como os campos são reconstruídos por lista explícita, campos futuros desconhecidos podem ser descartados. A migração deve bloquear versão futura desconhecida ou preservar o payload bruto integral para exportação; não deve interpretar silenciosamente como formato suportado.
- restoreSaveDataUnsafe() reconstrói competições a partir do catálogo instalado, aplica equipes e grupos salvos quando a competição correspondente existe e reexecuta initCompetition() em ligas. Isso pode reconstruir calendários/tabelas; comparar apenas o JSON exportado antes/depois não é critério suficiente. A validação precisa comparar invariantes de temporada e competição e identificar reconstruções.

## Decisões de engenharia derivadas

1. O armazenamento nativo deve ser implementado como adaptador isolado, sem alterar inicialmente o contrato JSON V19.
2. A primeira entrega de compatibilidade será somente leitura + backup/exportação + relatório de validação; nenhuma migração destrutiva automática.
3. A importação só poderá confirmar sucesso depois de gravar, reler e validar o save no destino.
4. Slots, metadados e save ativo são uma unidade lógica; snapshots devem capturar todas as chaves relacionadas, inclusive metadados órfãos.
5. Versões futuras (formatVersion > 19) devem entrar em modo de recuperação e continuar exportáveis até existir migrador específico.
6. Os testes de falha devem simular gravação negada, quota excedida, JSON truncado, slot órfão, chave ativa ausente e formato futuro.

## Evidência e limites

Esta auditoria é estática: foi feita por leitura da implementação recuperada, sem alterar o código de persistência. Os cenários acima são riscos observados no fluxo ou casos de falha deduzidos diretamente dele; ainda não são correções implementadas. Nenhum teste Android de migração foi executado nesta etapa.


## Correção de importação e fronteira de persistência (26/12/2026)

A auditoria identificou que importSaveFile() resolvia a Promise mesmo quando persist() retornava false. Isso permitia apresentar uma importação como concluída sem confirmar a gravação no armazenamento.

A implementação reconstruída agora:

1. Lê e mantém o texto JSON bruto recebido.
2. Captura referências do estado e das competições atuais antes da restauração.
3. Valida/restaura o conteúdo em memória.
4. Só resolve a importação depois que a gravação principal retorna sucesso.
5. Se a gravação falhar, restaura as referências anteriores, mantém o JSON importado em recoverySaveRaw, ativa preserveExistingSave e rejeita a operação com mensagem explícita.
6. Se o JSON for inválido ou a leitura falhar, rejeita sem alterar a carreira atual.

A função persist() também separa a confirmação do dado principal da sincronização de metadados do slot. Falha ao gravar o JSON retorna false; falha posterior ao sincronizar metadados é registrada, mas não é reportada como falha do commit do save já gravado.

### Validação

- tests/save-import-safety.test.cjs: verifica o contrato V19 e executa o corpo real de importSaveFile() em harness isolado.
- Cenários executáveis aprovados: importação com gravação bem-sucedida; falha de gravação com rollback das referências anteriores e preservação do JSON; JSON inválido; erro de leitura.
- Patcher scripts/apply-save-import-safety.py: aplicado a uma cópia limpa da fonte e executado novamente; segunda execução identificou as duas alterações já aplicadas, confirmando idempotência.
- Workflow de exportação 51894273314, artefato 17890737251: concluído com sucesso após corrigir o patcher para manter ambas as substituições no mesmo buffer.
- Artefato baixado e verificado: teste de contrato, sintaxe das três cópias do motor, elenco, inicialização, cobertura 2027, escala (1.645 clubes × 1 temporada) e longevidade (120 clubes × 200 temporadas) aprovados. Regressão geral: 127/128, com auditoria de estádios ainda pendente.

**Limite:** os cenários de importação usam harness de teste isolado, não um dispositivo Android com saves reais. A integração nativa de armazenamento e a migração de WebView para Compose ainda não foram implementadas. O formato V19 e as chaves legadas continuam sem migração destrutiva.


### Revalidação no artefato completo da fundação Compose

O artefato mais recente, workflow 51895630557 / artifact 17891622564, foi baixado após a compilação Kotlin/Compose. Nele foram repetidos:

- save import safety: contrato V19 e quatro cenários executáveis aprovados;
- squad-strength, startup-safety e data coverage 2027: aprovados;
- core regression: 127/128, única pendência conhecida Auditoria de estádios;
- escala mundial: 1.645 clubes × 1 temporada, 100% de cobertura;
- longevidade: 120 clubes × 200 temporadas, save round-trip e idempotência aprovados;
- benchmark: 1.645 clubes × 10 temporadas aprovado (2,8 s nesta execução).

A compilação Compose também passou no mesmo workflow. Isso confirma que o endurecimento do importador e a nova camada de apresentação coexistem no mesmo pacote-fonte. Não equivale a teste de migração em aparelho nem a integração do Compose com os saves reais.


## Inventário legado somente leitura (26/12/2026)

Foi acrescentado ao objeto `window.FutverseShell` o método `inspectStorageReadOnly()`, destinado à futura ponte nativa. O método enumera as chaves sem gravar, corrigir ou remover qualquer valor e devolve um contrato versionado (`schemaVersion: 1`) com:

- identificador e chave de armazenamento de cada save legado/principal;
- estado de validação superficial: `valid`, `invalid_json`, `invalid_shape` ou `empty`;
- nome, temporada, partidas, data, tamanho em caracteres e indicação de carreira ativa;
- entradas de metadados sem save correspondente, preservadas como órfãs;
- resumo de saves válidos/inválidos e disponibilidade do armazenamento.

O parser Kotlin `LegacySaveInventory` valida o marcador de somente leitura e a versão do contrato antes de criar os modelos. O inventário não inclui o payload JSON bruto: a extração de backup será uma operação separada, explícita e limitada ao save escolhido, para evitar cópias grandes e acidentais.

### Teste automatizado do contrato

`tests/legacy-save-inventory.test.cjs` executa a função real extraída do HTML em um ambiente Node isolado com armazenamento simulado. Os cenários confirmam identificação de dois saves válidos, JSON inválido, slot ativo, metadados órfãos e igualdade byte a byte do conjunto de chaves/valores antes e depois da leitura.

**Limite desta fatia:** o método JS e o modelo Kotlin estão implementados; a ponte `evaluateJavascript`, a apresentação do inventário no Compose e qualquer migração/gravação nativa ainda não estão conectadas. A WebView continua sendo a interface ativa. A validação CI da primeira fatia foi concluída com sucesso no workflow 51944155511 (artefato 17910436814): o teste de inventário passou e a compilação Kotlin/Compose foi aprovada. A ponte de leitura também foi adicionada ao MainActivity por meio de `inspectLegacySaves(...)` e do `LegacySaveInventoryGateway`, e a compilação Kotlin/Java passou no workflow 51944347637 (artefato 17909799525). O teste ampliado para chaves não classificadas e o parser atualizado estão em uma execução CI posterior.


## Revalidação da integração nativa de launcher e carreiras (26/12/2026)

Workflow GitHub Actions **51946208605** (`587498e76b9b288ecfc61cf0103a2fe5e0852d03`) concluído com sucesso:

- Reconstrução da fonte e aplicação dos patchers guardados: aprovada.
- Testes de importação/recuperação V19: aprovados.
- Inventário somente leitura: aprovado; confirma que a enumeração não altera nenhuma chave ou valor do armazenamento.
- Mapper da seleção nativa: aprovado; somente saves válidos são selecionáveis e avisos de recuperação são apresentados.
- Integração do launcher Compose e ponte de ações de carreira: aprovada por contrato estático.
- Compilação Kotlin/Compose e Java Android: aprovada.
- Exportação do pacote-fonte: aprovada; artefato **17911251930**, SHA-256 informado pelo GitHub Actions: `00aa10f1a489dfd90f2acc999a5c030fcbae7757d820503bf81ba30a2263e4c7`.

Reexecução local dos testes do artefato exportado confirmou: importação segura, inventário, mapper, integração do shell, elenco, inicialização, cobertura de dados 2027 e regressão geral. A regressão permanece em **127/128**, com a auditoria de estádios como única pendência identificada.

**Limites ainda vigentes:** o artefato contém código-fonte, não APK; o workflow compila Kotlin e Java, mas não executa `assembleDebug`. A integração nativa cobre launcher e seleção de carreira, enquanto o motor e as telas internas continuam no WebView. Não houve teste em aparelho Android nem round-trip com saves reais de usuário. Portanto, esta etapa comprova compilação e contratos de integração, não conclusão da migração nativa ou prontidão de lançamento.


## Backup individual nativo por carreira — compilado e testado (26/12/2026)

A seleção nativa de carreiras agora oferece a ação **BACKUP** para cada slot válido. A implementação:

1. Resolve a chave de armazenamento a partir do ID do slot (save principal ou slot nomeado).
2. Lê o texto JSON original sem reserializar, regravar ou alterar metadados.
3. Confirma que o conteúdo corresponde a um envelope legível antes de disponibilizá-lo como backup de carreira válida.
4. Entrega o texto original à ponte Android existente, que abre o seletor de documentos e grava o arquivo UTF-8 JSON.
5. Usa um nome de arquivo derivado do ID, sanitizado para caracteres seguros.

O teste `tests/native-save-export.test.cjs` executa a função real isoladamente e confirma preservação byte-a-byte do texto JSON (incluindo espaços), recusa de save ausente/corrompido e ligação da ação Compose à ponte de exportação. A suíte também confirma que o inventário de leitura permanece sem mutações.

**Validação integrada:** workflow **51949183804**, commit `acf82582d53ecf108e2fd06dd2ede05635f83022`, artefato de fonte **17912174332** (SHA-256 `0890d09d7ad9f8ab0792933d80de07dbae2b6da5bf0eb143cc333539ea13f08d`). A compilação Kotlin/Compose e Java terminou com sucesso; os testes de backup nativo, telas Configurações/Sobre, shell nativo, inventário de saves e importação segura passaram. O artefato foi baixado e os mesmos contratos foram reexecutados localmente com sucesso.

**Limite:** este backup cobre os slots válidos apresentados na lista. A recuperação/exportação de payloads inválidos ou metadados órfãos exige um fluxo de recuperação separado; eles continuam preservados, não são apagados. A gravação física via seletor de documentos ainda precisa de teste em aparelho Android. O fluxo de importação/migração nativa e round-trip em dispositivo permanecem pendentes.


### Revalidação no pacote-fonte consolidado 17912632172

O workflow **51949435057** reconstruiu a fonte limpa, aplicou os patchers em ordem e compilou Kotlin/Compose e Java com sucesso. O artefato baixado foi submetido novamente aos testes de backup individual, navegação nativa, inventário somente leitura e importação segura; todos passaram. A seleção vazia agora informa corretamente que saves inválidos e metadados órfãos foram preservados, sem prometer uma ação de importação nativa ainda inexistente.

O teste de exportação confirma que o texto JSON do save válido é entregue idêntico ao original, incluindo espaços, sem gravar de volta no armazenamento. A ponte Android usa o seletor de documentos para a gravação UTF-8. A etapa de escrita física e leitura posterior do arquivo ainda não foi exercitada em dispositivo.



## Snapshot completo do armazenamento local — compilado e validado por contrato (26/12/2026)

Além do backup individual, a tela nativa de seleção de carreiras agora oferece **BACKUP COMPLETO**. A API `FutverseShell.exportStorageSnapshot()` cria um envelope `futverse-storage-snapshot` versão 1 com todas as entradas de `localStorage` como pares de chave/valor textual, incluindo saves válidos, JSON inválido, metadados, slots órfãos e chaves não classificadas. Os valores originais são mantidos como strings; a operação não grava, renomeia nem remove dados.

O snapshot falha de forma fechada: se o armazenamento estiver indisponível, qualquer leitura falhar ou algum valor não for string, retorna `null` em vez de produzir um backup parcial. A ação nativa encaminha o envelope JSON para a ponte Android de criação de documento com o nome `futverse-storage-backup.json`. O backup individual por carreira continua disponível separadamente.

### Validação integrada mais recente

Workflow **51950058910**, commit `c8d5e2eafb87ecda39bd121b085ce4176f997a17`, artefato-fonte **17912878000**, SHA-256 do artefato informado pelo GitHub Actions: `c82f2657993778b0face035e29e7056e18ae3ea654bc82c492541c4c270901e8`.

- Reconstrução da fonte e patchers: sucesso.
- Compilação Kotlin/Compose e Java Android: sucesso.
- Testes locais repetidos no artefato baixado: backup individual e snapshot completo; telas nativas Configurações/Sobre; integração do shell; mapper/inventário de saves; importação segura — todos aprovados.
- Testes adicionais: força de elenco, segurança de inicialização, cobertura de dados 2027, escala mundial (1.645 clubes × 1 temporada, 100% de cobertura) e longevidade (120 clubes × 200 temporadas, round-trip e idempotência) — aprovados.
- Regressão geral: **127/128**, com a auditoria de estádios ainda pendente. Smoke da simulação, 898 jogos na primeira rodada, 28 copas concluídas e virada real de temporada 2027→2028 passaram.

**Limites:** a compilação do workflow não gera APK e não substitui teste em aparelho. O seletor Android ainda precisa ser exercitado fisicamente para confirmar gravação, reabertura e integridade do arquivo. Ainda não existe fluxo nativo de restauração/importação do snapshot. O motor e as telas internas da carreira continuam dependentes do WebView; a migração integral para Compose não está concluída. A regressão de estádios e o stress de 1.645 clubes por 200 temporadas também continuam pendentes.


### Detalhamento da pendência de estádios após reexecução local

A auditoria foi instrumentada temporariamente no harness local para expor a lista completa, sem alterar a fonte do jogo. O resultado real é **1.391 de 1.645 clubes com estádio cadastrado (84,6%)**, deixando **254 clubes sem identificação nominal**. Portanto, a falha não é um único clube isolado: a suíte tem uma única categoria de teste pendente, mas essa categoria representa uma lacuna relevante de dados, concentrada sobretudo em divisões inferiores e ligas de vários países.

A lista nominal foi extraída do conjunto de clubes efetivamente carregado nas competições; nenhum estádio genérico foi atribuído para forçar aprovação. A correção deve ser feita por pesquisa e confirmação clube a clube, mantendo a distinção entre estádio principal, estádio temporário/mando alternativo e centro de treinamento. Até essa validação, o teste permanece legitimamente pendente.

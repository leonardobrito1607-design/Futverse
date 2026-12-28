# Futverse — matriz de conclusão e critérios de saída

**Atualizado:** 28/12/2026  
**Branch de trabalho:** `release/futverse-1.0-alpha-candidate`  
**Estado:** trabalho em andamento; não é declaração de release.

Este documento transforma as pendências conhecidas em critérios verificáveis. Nenhuma frente pode ser marcada como concluída apenas por existir código, documentação, um teste estático ou uma compilação isolada.

## Regras de proteção

1. Preservar a branch estável, o PR de pesquisa e todas as carreiras existentes. Não fazer merge, reset, force-push ou migração destrutiva sem autorização explícita.
2. Não usar saves pessoais em testes, benchmarks, serviços externos ou fixtures. Testes de persistência usam saves sintéticos e cópias descartáveis.
3. Não substituir escudos, emblemas, fontes, áudio ou outros assets sem confirmar origem, correspondência visual, formato real, integridade, licença/termos de uso e atribuição.
4. Não importar jogador sem identidade resolvida, clube canônico, vínculo/condição documentados e fonte verificável.
5. Não declarar Android nativo enquanto telas principais dependerem do WebView; não declarar offline sem teste offline real.
6. Separar resultado estático, teste automatizado, build, emulador, dispositivo físico e validação de usuários.
7. Toda mudança de motor precisa de seed reproduzível, testes de regressão, cenários de equilíbrio e comparação antes/depois.
8. Nenhum item será chamado de perfeito. Será chamado de aprovado somente quando cumprir critérios objetivos e não houver defeito conhecido bloqueador.

## Portões de saída

### A. Integridade do projeto e saves — BLOQUEADOR
- [ ] Inventariar todos os formatos de save suportados e migrações históricas.
- [ ] Testar importação, exportação, restauração, rollback e round-trip com fixtures sintéticas.
- [ ] Verificar preservação de saves órfãos, inválidos e versões antigas; nunca descartá-los silenciosamente.
- [ ] Validar backup antes de qualquer operação destrutiva e recuperação após falha/interrupção.
- [ ] Testar carreiras grandes e migrações repetidas sem alteração indevida de dados.
- [ ] Confirmar que os testes e diagnósticos não leem dados pessoais.

### B. Android e interface — BLOQUEADOR
- [ ] Mapear cada rota/tela ainda renderizada no WebView.
- [ ] Migrar telas e fluxos para arquitetura nativa Kotlin/Jetpack Compose sem duplicar regras do domínio.
- [ ] Implementar navegação, estados vazios/erro/carregamento, acessibilidade, teclado e ciclo de vida.
- [ ] Confirmar paisagem fixa, modo imersivo e barras do sistema em versões Android suportadas.
- [ ] Testar toque, voltar, retomada após encerramento do processo e rotação física.
- [ ] Corrigir wrapper Gradle e fixar dependências para build reproduzível.
- [ ] Fazer build debug/release, instalar e testar em emulador e aparelho físico.
- [ ] Validar desempenho, memória, armazenamento, inicialização, animações e estabilidade com dados grandes.
- [ ] Testar instalação limpa, atualização sobre versão anterior e funcionamento offline.

### C. Escudos de clubes e identidade visual — BLOQUEADOR
- [ ] Resolver nomes ambíguos para IDs canônicos; tratar aliases e colisões explicitamente.
- [ ] Investigar os 443 fallbacks de clubes; cada clube deve ter asset correto ou fallback honesto, sem falsa identidade.
- [ ] Resolver os 23 escudos compartilhados por clubes diferentes, exceto quando a identidade realmente for a mesma.
- [ ] Deduplicar arquivos somente após confirmar referência e integridade; não apagar assets usados.
- [ ] Conferir visualmente escudo, clube, país, versão atual, transparência, dimensões e formato real.
- [ ] Calcular SHA-256 do arquivo baixado e registrar fonte, data e licença/termos.
- [ ] Não tratar URL terminada em .png como prova de PNG nem de autenticidade.
- [ ] Testar exibição em lista, perfil, classificação, pesquisa, cache e modo offline.

### D. Emblemas de campeonatos estaduais — BLOQUEADOR
- [ ] Revisar os 30 registros estaduais e suas divisões/temporadas.
- [ ] Manter emblema da competição separado do logo institucional da federação e da marca de patrocinador.
- [ ] Obter arquivos diretamente das federações/organizadores ou confirmar autorização de uso.
- [ ] Inspecionar arquivos reais (inclusive pacotes ZIP/PDF/WebP/JPEG); registrar formato interno, dimensões, transparência e SHA-256.
- [ ] Confirmar correspondência visual e temporada 2027 antes de promover um candidato.
- [ ] Não reutilizar A1 nas divisões A2/A3/A4 sem evidência oficial.
- [ ] Garantir fallback distinto e identificável quando o emblema oficial não estiver disponível.

### E. Base de clubes, competições e elencos — BLOQUEADOR
- [ ] Validar os 1.645 clubes canônicos, aliases, países, divisões e vínculos.
- [ ] Verificar as 146 competições e os 30 estaduais, incluindo participantes, formato, calendário e acesso/rebaixamento.
- [ ] Conferir clubes participantes e pirâmides nacionais contra fontes de federações.
- [ ] Pesquisar elencos e comissões técnicas com data, fonte e escopo por clube.
- [ ] Resolver IDs de jogador e clube, homônimos, empréstimos, origem/destino, jovens integrados e status profissional.
- [ ] Separar elenco divulgado, inscritos, emprestados e atletas disponíveis.
- [ ] Aplicar limites oficiais de inscrição por competição; 25 é padrão apenas quando o regulamento disser isso.
- [ ] Nunca preencher lacunas com jogadores, técnicos ou atributos inventados apresentados como fatos.
- [ ] Não declarar cobertura global completa enquanto clubes sem fonte confiável permanecerem.

### F. Regras e motor de simulação — BLOQUEADOR
- [ ] Validar regras de cada competição, calendário, janelas, inscrição, substituições, desempates, acessos e rebaixamentos.
- [ ] Calibrar força, profundidade, finanças, gestão, infraestrutura, calendário, desgaste e contexto competitivo com evidência.
- [ ] Validar resultados e distribuição de força em temporadas curtas e longas com seeds reproduzíveis.
- [ ] Verificar progressão, regressão, potencial dinâmico, envelhecimento, aposentadoria e formação de atletas.
- [ ] Evitar dominância artificial persistente e inflação generalizada de atributos sem impedir dinastias plausíveis.
- [ ] Testar transferências, técnicos, crises, receitas, dívidas e sustentabilidade de clubes.
- [ ] Garantir determinismo quando seed e estado inicial forem iguais.
- [ ] Fazer benchmarks de escala com todos os clubes sem confundir teste sintético com validação de futebol real.

### G. Conteúdo, áudio e experiência — BLOQUEADOR
- [ ] Revisar textos, nomes, bandeiras, abreviações, estatísticas e traduções.
- [ ] Confirmar áudio, música, volume, transições e controles; sem falhas silenciosas.
- [ ] Revisar telas contra referências visuais do projeto em resoluções e densidades diferentes.
- [ ] Garantir estados sem rede, sem imagem, sem carreira e sem dados.
- [ ] Eliminar elementos duplicados, rotas mortas, botões sem ação e informações contraditórias.

### H. Release e manutenção — BLOQUEADOR
- [ ] CI integral verde em commit exato de release.
- [ ] Relatório de testes, matriz de dispositivos, changelog, versão e compatibilidade de saves.
- [ ] APK/AAB assinado e verificável; checksum e instruções de instalação.
- [ ] Testes de atualização, rollback e recuperação.
- [ ] Revisão final de privacidade, permissões, rede e licenças de assets.
- [ ] PR revisado e aprovado explicitamente; não mesclar automaticamente.

## Estado factual em 28/12/2026

| Área | Evidência atual | O que ainda impede aprovação |
|---|---|---|
| Validação do registro estadual | Workflow 52320621430 passou | Nenhum dos 30 emblemas foi visualmente validado; nenhum arquivo real tem SHA-256/licença confirmados |
| Observações de elencos | 172 observações em cinco clubes | 0 registros aprovados para importação; IDs canônicos e identidades incompletos |
| Validação dos snapshots | Workflow 52320537739 passou | Valida estrutura/gates, não completude mundial de elencos |
| Auditoria de escudos | 443 fallbacks e duplicidades identificados na auditoria da fonte | Assets corretos ainda não foram obtidos e verificados em bytes |
| Android | Há host Compose e telas nativas parciais; workflows anteriores compilaram código | Telas internas ainda dependem do WebView; dispositivo físico, offline, ciclo de vida e release não aprovados |
| Saves | Há testes automatizados de segurança e migração | Round-trip real de arquivos e recuperação em aparelho ainda pendentes |
| Simulação | Há testes de potencial e longevidade sintética | Calibração abrangente e equivalência com regras/dados reais ainda pendentes |
| Distribuição | PR #1 segue draft/aberto | Não é release; nenhuma autorização de merge foi dada |

## Sequência de execução

1. Congelar e identificar a fonte exata e a versão do save; confirmar o estado do branch e dos artefatos.
2. Fechar inventário e integridade de saves antes de qualquer migração.
3. Resolver identidade visual dos clubes e estaduais com arquivos verificáveis.
4. Completar dados canônicos e regras competitivas com proveniência.
5. Validar motor de simulação com benchmarks reproduzíveis e cenários realistas.
6. Migrar o restante da interface e fluxos Android, mantendo paridade funcional.
7. Executar testes completos, dispositivo físico, offline, desempenho e atualização.
8. Preparar release somente depois que todos os portões bloqueadores estiverem aprovados.

**Regra final:** pendência não desaparece por ser documentada. Cada checkbox exige evidência vinculada a commit, teste, fonte ou inspeção de arquivo.
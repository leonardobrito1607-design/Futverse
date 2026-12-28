# Auditoria-base dos emblemas dos campeonatos estaduais — Futverse

**Data do levantamento:** 28/12/2026  
**Origem:** auditoria estática do código-fonte reconstruído V16.1.1, em `pwa/index.html` e `pwa/local-fallback-art-registry.json`.  
**Finalidade:** inventariar os 30 registros estaduais e impedir que escudos de federações, artes promocionais, imagens históricas ou placeholders sejam tratados como emblemas oficiais da competição.

## Resultado do inventário

- 30 registros de competições estaduais.
- 6 registros tinham uma imagem externa configurada no código.
- 24 registros não tinham imagem PNG isolada confirmada.
- Os PNGs locais de fallback são placeholders gerados e **não** são emblemas oficiais.
- A presença de uma URL não comprova que a imagem ainda esteja atual, corresponda à competição correta ou possa ser redistribuída.
- Este inventário é uma fotografia do código-fonte recuperado; não equivale a uma validação visual ou jurídica dos arquivos e não altera os assets do jogo.

## Inventário por competição

| ID | Competição | Situação encontrada no código | Referência registrada |
|---|---|---|---|
| `state_sp` | Campeonato Paulista Série A1 | PNG configurado; registro aponta uso restrito/titularidade FPF. Não redistribuir sem autorização. | [Arquivo Paulistão SIL](https://pt.wikipedia.org/wiki/Ficheiro:Paulist%C3%A3o_Sil.png) |
| `state_rj` | Campeonato Carioca | Identidade localizada em PDF; sem PNG isolado confirmado. | [PDF FFERJ](https://static.fferj.com.br/media/upload/downloads/54a56cfca05644dda8a691822b53a2c5.pdf) |
| `state_mg` | Campeonato Mineiro Módulo I | PNG de 2025 configurado; não identificar como marca 2027. | [PNG Mineiro 2025](https://upload.wikimedia.org/wikipedia/pt/0/0d/Mineiro_2025_logo.png) |
| `state_rs` | Campeonato Gaúcho / Gauchão Sicredi 2027 | Portal oficial de marcas oferece pacote ZIP de Gauchão; REC 2027 confirma a marca na capa. Arquivo interno do ZIP ainda não inspecionado. | [Marcas FGF](https://www.fgf.com.br/marcas/) · [REC Gauchão 2027](https://public.fgf.com.br/drive/f/bfa237a23e118cb0e27e67b789c1668952cd65f2a08aa3946ab400846dccb726/Gaucha-o-2027---Regulamento-Especi-fico-REC-.pdf) · [Naming Sicredi](https://fgf.com.br/noticia/fgf-e-sicredi-firmam-parceria-e-o-gauch-o-2027-passa-a-se-chamar-gauch-o-sicredi) |
| `state_pr` | Campeonato Paranaense | REC oficial 2027 mostra a capa da competição com o brasão institucional da FPF; ainda não há emblema autônomo separado confirmado. Não usar o brasão da federação automaticamente como emblema do torneio. | [REC Paranaense 2027](https://federacaopr.sfo3.digitaloceanspaces.com/wp-content/uploads/2026/11/24204044/REC_Paranaense_2027-1.pdf) · [Documentos FPF](https://federacaopr.com.br/competicoes/documentos/) |
| `state_sc` | Campeonato Catarinense Série A | Identidade encontrada em JPEG; sem PNG confirmado. | [FCF](https://fcf.com.br/) |
| `state_ba` | Campeonato Baiano | Marca 2027 referenciada em material PDF/campanha; sem PNG isolado confirmado. | [FBF](https://fbf.org.br/noticias/detalhe/13183) |
| `state_go` | Campeonato Goiano | Artes oficiais encontradas, mas sem logo PNG isolado verificado. | [FGF](https://www.fgf.esp.br/) |
| `state_ce` | Campeonato Cearense | PNG encontrado com marca comercial de patrocinador; não usar como emblema independente. | [FCF-CE](https://www.futebolcearense.com.br/2023/campeonatos.asp) |
| `state_pe` | Campeonato Pernambucano | Logo localizado em protocolo PDF; sem PNG isolado confirmado. | [FPF-PE](https://www.fpf-pe.com.br/) |
| `state_pa` | Campeonato Paraense | Referências de identidades anteriores em JPG; sem PNG atual confirmado. | [FPF-PA](https://www.fpfpara.com.br/) |
| `state_al` | Campeonato Alagoano | PNG 2027 configurado; registro aponta CC BY-SA 4.0, sujeito à conferência dos termos e atribuição. | [Arquivo Alagoano 2027](https://commons.wikimedia.org/wiki/File:Alagoano2027.png) |
| `state_mt` | Campeonato Mato-Grossense | PNG oficial isolado não confirmado. Não confundir com o Sul-Mato-Grossense. | [FMF-MT](https://fmfmt.com.br/) |
| `state_am` | Campeonato Amazonense | Identidades vistas em anos anteriores, sem PNG atual confirmado. | [FAF-AM](https://www.fafamazonas.com.br/) |
| `state_se` | Campeonato Sergipano | PNG isolado oficial não confirmado. | [FSF](https://fsf-se.com.br/) |
| `state_pb` | Campeonato Paraibano | PNG da identidade 2027 configurado; registro Commons aponta texto geométrico em domínio público, mas alerta para direitos de marca. | [Arquivo Paraibano 2027](https://commons.wikimedia.org/wiki/File:Logo_do_Campeonato_Paraibano_(2027-).png) |
| `state_ma` | Campeonato Maranhense | PNG isolado da competição não confirmado. | [FMF-MA](https://www.futebolmaranhense.com.br/) |
| `state_rn` | Campeonato Potiguar | Marca encontrada em regulamento PDF; sem PNG isolado confirmado. | [FNF](https://fnf.org.br/) |
| `state_df` | Campeonato Brasiliense | Imagem de 2027 localizada em JPEG; sem PNG confirmado. | [FFDF](https://www.ffdf.com.br/pt/competicoes/jogos.php?q=1889) |
| `state_pi` | Campeonato Piauiense | Capas/anúncios e escudo federativo não equivalem a logo PNG da competição. | [FFP-PI](https://ffp-pi.com.br/) |
| `state_es` | Campeonato Capixaba | PNG configurado, datado de 2025; não identificar como marca 2027. | [Arquivo Capixabão](https://commons.wikimedia.org/wiki/File:Logotipo_Capixab%C3%A3o.png) |
| `state_ac` | Campeonato Acreano | PNG oficial isolado não confirmado no inventário. | A pesquisar em fonte primária da federação |
| `state_to` | Campeonato Tocantinense | Asset oficial localizado em WebP; não é PNG. | [FTF](https://ftf.org.br/) |
| `state_ro` | Campeonato Rondoniense | PNG oficial isolado não confirmado. | [Federação Rondoniense](https://federacaorondoniense.com.br/) |
| `state_rr` | Campeonato Roraimense | Referência disponível é logo da federação, não da competição. | [Futebol Roraimense](https://www.futebolroraimense.com.br/) |
| `state_ms` | Campeonato Sul-Mato-Grossense | PNG 2026 configurado; não identificar como marca 2027. | [Arquivo Série A 2026](https://commons.wikimedia.org/wiki/File:Logomarca_S%C3%A9rie_A_2026.png) |
| `state_ap` | Campeonato Amapaense | Referência disponível é logo federativo, não emblema confirmado da competição. | [FAF-AP](https://fafamapa.com.br/) |
| `state_sp2` | Campeonato Paulista Série A2 2027 | PNG separado da competição não confirmado. Não reutilizar automaticamente o logo da A1. | [FPF](https://futebolpaulista.com.br/) |
| `state_sp3` | Campeonato Paulista Série A3 2027 | PNG separado da competição não confirmado. | [FPF](https://futebolpaulista.com.br/) |
| `state_sp4` | Campeonato Paulista Série A4 2027 | PNG separado da competição não confirmado. | [FPF](https://futebolpaulista.com.br/) |

## Regras de validação antes de incorporar qualquer emblema

1. Identificar a competição exata, a divisão e a temporada; não inferir a identidade a partir do logo da federação.
2. Priorizar página, regulamento, kit de imprensa ou arquivo publicado pela federação organizadora.
3. Registrar separadamente `federationLogo` e `competitionEmblem`.
4. Conferir visualmente o arquivo baixado, formato real, transparência, dimensões, resolução e checksum SHA-256.
5. Registrar URL de origem, data de consulta, temporada representada, autoria e licença/termos de uso.
6. Se a marca existir somente em PDF, ZIP, WebP ou JPEG, registrar esse fato sem renomear/converter silenciosamente e declarar o resultado como PNG oficial.
7. Se houver patrocínio incorporado, marca histórica ou imagem de temporada anterior, manter o item pendente até confirmar que é a identidade correta.
8. Não substituir placeholders, não excluir arquivos e não alterar saves durante a fase de pesquisa.
9. Não contar uma imagem como oficial apenas porque carrega com sucesso ou aparece numa página pública.

## Próxima etapa técnica

Criar um registro versionado por competição com os campos: `competitionId`, `competitionName`, `state`, `division`, `season`, `federation`, `federationLogo`, `competitionEmblem`, `sourceUrl`, `accessedAt`, `verificationStatus`, `licenseStatus`, `sha256` e `notes`. O validador deve bloquear a promoção de qualquer fallback genérico ou asset sem correspondência visual/licença confirmadas.

**Status:** inventário-base documentado; nenhuma imagem foi substituída, baixada ou incorporada por este documento.


## Atualização de fontes primárias — 28/12/2026

### Rio Grande do Sul — Gauchão 2027

A FGF mantém uma Central de Marcas oficial que declara disponibilizar logotipos das competições e orienta a preservação das características originais. O portal lista o item **Gauchão** com pacote ZIP para download. O regulamento específico oficial de 2027 também exibe a marca Gauchão na capa e identifica a edição da competição. A FGF anunciou que, em 2027, o naming comercial passa a ser **Gauchão Sicredi**.

- Central oficial de marcas: https://www.fgf.com.br/marcas/
- Pacote listado no portal: https://www.fgf.com.br/marcas/download?arquivo=GAUCHAO-2027-LOGO-VETOR-E-PNG.zip
- REC oficial 2027: https://public.fgf.com.br/drive/f/bfa237a23e118cb0e27e67b789c1668952cd65f2a08aa3946ab400846dccb726/Gaucha-o-2027---Regulamento-Especi-fico-REC-.pdf
- Naming rights 2027: https://fgf.com.br/noticia/fgf-e-sicredi-firmam-parceria-e-o-gauch-o-2027-passa-a-se-chamar-gauch-o-sicredi

**Estado no registro:** fonte primária e pacote oficial identificados; ZIP não inspecionado; arquivo interno, dimensões, transparência, checksum e termos de redistribuição ainda pendentes. Não marcar como PNG verificado nem incorporar antes da inspeção.

### Paraná — Paranaense 2027

O REC oficial da Federação Paranaense de Futebol confirma a temporada 2027 e apresenta a capa com o título PARANAENSE 2027 e o brasão institucional da FPF. Isso comprova a identidade gráfica do documento oficial da temporada, mas **não comprova a existência de um emblema autônomo da competição**. O escudo institucional da federação permanece separado do emblema do campeonato.

- REC oficial: https://federacaopr.sfo3.digitaloceanspaces.com/wp-content/uploads/2026/11/24204044/REC_Paranaense_2027-1.pdf
- Central oficial de documentos: https://federacaopr.com.br/competicoes/documentos/

**Estado no registro:** evidência oficial 2027 adicionada; emblema isolado continua não confirmado; não substituir o fallback por escudo da FPF.

**Limite da atualização:** as fontes oficiais acima melhoram a proveniência dos registros RS e PR. Nenhum arquivo binário foi baixado ou inspecionado nesta etapa; por isso, não há SHA-256, dimensões, transparência ou licença aprovados.

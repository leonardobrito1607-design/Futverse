#!/usr/bin/env python3
"""Make package metadata and release documentation truthful and internally consistent."""
from pathlib import Path
import sys

root = Path(sys.argv[1])

def replace_once(path: Path, old: str, new: str, label: str):
    source = path.read_text(encoding="utf-8")
    if new in source:
        return
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected one exact anchor in {path}, found {count}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")

(root / "VERSION.txt").write_text(
    "Futverse engine/data lineage V17.0.0\n"
    "Android applicationId com.futverse.app\n"
    "Android versionName 1.0 Alpha\n"
    "Android versionCode 10\n"
    "Save format 19 (legacy readers preserved)\n"
    "Living World storage format 3 (reads formats 1 and 2)\n",
    encoding="utf-8"
)

# Preserve the pre-existing technical documentation as a historical reference
# before replacing current release instructions. Never overwrite an existing archive.
history = root / "docs" / "historical"
history.mkdir(parents=True, exist_ok=True)
for source_name, archive_name in [
    ("README.md", "README-V16.1.1-HISTORICAL.md"),
    ("LEIA-ME-PTBR.txt", "LEIA-ME-V16.1.1-HISTORICAL.txt"),
]:
    source_path = root / source_name
    archive_path = history / archive_name
    if not archive_path.exists():
        original = source_path.read_text(encoding="utf-8")
        archive_path.write_text(
            "HISTORICAL REFERENCE — NOT CURRENT RELEASE INSTRUCTIONS. "
            "Some version and coverage statements below were superseded by the current README.\n\n"
            + original,
            encoding="utf-8"
        )

readme = """# Futverse V17.0.0 — candidato Android

**Identidade do pacote:** com.futverse.app · 1.0 Alpha · versionCode 10  
**Versão do motor/conteúdo:** V17.0.0 · **Formato de carreira:** 19

O Futverse é um simulador de gestão de futebol. Esta distribuição usa um host Android com telas em Jetpack Compose e conserva parte dos fluxos de jogo no WebView/PWA. O launcher, a seleção de carreiras, as telas informativas e partes do painel são nativos; a migração integral das telas internas para Compose ainda não está concluída. O funcionamento totalmente offline também não foi certificado.

## Arquitetura e preservação

- O motor de simulação continua concentrado no living-world-engine.js; a interface não deve duplicar regras de competições, calendário ou simulação.
- A orientação Android é paisagem e o host usa modo imersivo. A aparência das barras de sistema deve ser conferida nos aparelhos Android suportados.
- O formato geral de carreira é 19 e preserva leitores legados do formato 18. O Living World usa storage format 3 e lê formatos 1 e 2.
- Chaves legadas: footballUniverse2027 e slots futverseCareerSlotV1_*.
- Faça backup JSON dentro do aplicativo antes de atualizar ou reinstalar. APKs debug gerados em execuções diferentes podem ter certificados distintos e não permitir atualização direta por cima.

## Cobertura de dados auditada

| Área | Estado verificado |
|---|---:|
| Inventário nominal de clubes | 1.645 nomes |
| Entradas normalizadas após aliases | 1.643 (2 grupos de aliases) |
| Competições no catálogo | 146 |
| Competições estaduais | 30 |
| Clubes distintos nas Séries A–D do Brasil 2027 | 160 |
| Configurações de logo/backup | 1.202 |
| URLs primárias de logo configuradas | 1.064 em 36 hosts (bytes, atualidade e licença ainda não validados integralmente) |
| Fallbacks locais de clubes | 443 placeholders |
| Clubes/equipes que compartilham escudo de clube-mãe | 23 |
| Emblemas estaduais com PNG isolado configurado | 6 de 30; os outros 24 não têm PNG isolado confirmado |
| Estádios com nome identificado | 1.391 de 1.645 |
| Estádios sem confirmação nominal | 254 |

**Elencos reais:** a pesquisa registrada contém 172 observações de atletas em páginas de cinco clubes (incluindo nove atletas listados como emprestados). O gate de identidade/proveniência ainda não aprovou nenhum desses registros para importação automática. Portanto, não há cobertura global de elencos reais verificada. Os elencos jogáveis do motor continuam sendo gerados proceduralmente e não devem ser confundidos com os plantéis atuais publicados pelos clubes.

**Identidades:** o inventário de 1.645 nomes não equivale a 1.645 IDs canônicos já reconciliados. O tratamento de aliases e a conferência visual de distintivos continuam necessários. Nenhum escudo deve ser promovido como oficial apenas porque há uma URL ou um arquivo com extensão .png.

## Inscrições e regras

- O limite de 25 jogadores é apenas o padrão para competições sem configuração específica.
- A configuração de referência do Brasileirão Série A 2027 prevê 50 vagas, sendo Lista A com até 30 e Lista B com até 20 atletas nascidos a partir de 2004. A elegibilidade da Lista B usa ano de nascimento, não o ano em que o registro do atleta foi criado no mundo simulado.
- As listas são persistidas por temporada, competição e clube. Uma saída não promove automaticamente outro atleta para uma lista bloqueada; a lista é recalculada na próxima temporada. Regras completas de janela, BID, substituições e limites por súmula ainda exigem validação por competição.

## Simulação e validação

Os testes sintéticos de escala/longevidade verificam determinismo, idempotência, persistência e comportamento do motor em mundos grandes. Eles não provam que os dados de todos os países ou todas as regras reais foram completamente pesquisados. A validação final deve distinguir teste automatizado, compilação, emulador e aparelho físico.

## Compilação Android

O fluxo reproduzível desta branch está em .github/workflows/export-rebuild-source.yml. Ele reconstrói a fonte do pacote, aplica correções guardadas, roda regressões e benchmarks, compila o host Android, gera APK debug e executa smoke test no emulador.

- JDK 17.
- Android SDK Platform 36 / Build Tools 36.0.0.
- Saída Gradle: android/app/build/outputs/apk/debug/app-debug.apk.
- O APK debug não é um pacote de produção assinado para distribuição na Play Store.

## Política de segurança dos saves

Testes automatizados usam somente dados sintéticos e cópias descartáveis. Saves pessoais não são necessários para CI. Antes de instalar um APK com assinatura diferente, exporte um backup pelo aplicativo e mantenha o arquivo em local seguro. Não desinstale a versão atual antes de confirmar que o backup pode ser lido e restaurado.
"""
(root / "README.md").write_text(readme, encoding="utf-8")

leia = """FUTVERSE V17.0.0 — LEIA-ME

PACOTE ANDROID
- applicationId: com.futverse.app
- versionName: 1.0 Alpha
- versionCode: 10
- Motor/conteúdo: V17.0.0
- Save geral: formato 19 (leitor legado do formato 18)
- Living World: storage format 3 (leitores dos formatos 1 e 2)

ARQUITETURA
O host Android mistura telas Jetpack Compose com fluxos internos que ainda usam WebView/PWA. Launcher, seleção de carreiras, telas informativas e parte do painel são nativos; a migração de todas as telas internas não foi concluída. O funcionamento integral offline ainda não foi certificado.

COBERTURA E LIMITAÇÕES CONHECIDAS
- Inventário: 1.645 nomes de clubes; 1.643 entradas normalizadas após dois grupos de aliases. Isso não significa que todos os IDs canônicos estejam conciliados.
- 146 competições, incluindo 30 estaduais; 160 clubes distintos nas Séries A–D do Brasil 2027.
- 1.202 configurações de logo/backup e 1.064 URLs primárias em 36 hosts; validação byte a byte, correspondência visual, atualidade e licença ainda pendentes.
- 443 fallbacks de clubes são placeholders; 23 equipes compartilham o distintivo do clube-mãe.
- Emblemas estaduais: 6 PNGs isolados configurados; 24 ainda sem PNG isolado confirmado.
- Estádios: 1.391 nomes identificados e 254 pendentes.
- Pesquisa de atletas: 172 observações em cinco clubes; nenhuma aprovada para importação automática pelo gate de identidade/proveniência. Os elencos simulados continuam sendo gerados proceduralmente e não são plantéis reais atualizados.

INSCRIÇÕES
- 25 jogadores é apenas o padrão quando o regulamento da competição não define outro limite.
- Brasileirão Série A 2027: configuração de 50 vagas (Lista A até 30; Lista B até 20, para jogadores nascidos a partir de 2004).
- A Lista B utiliza o ano de nascimento derivado dos campos corretos do jogador. O ano de criação do registro não é o nascimento.
- A inscrição fica bloqueada por temporada/competição/clube; transferências não preenchem vagas automaticamente em listas já fechadas. A próxima temporada gera nova lista.
- Janelas, BID, substituições e limites por súmula continuam exigindo validação específica de cada competição.

COMPILAÇÃO
O workflow reproduzível da branch é .github/workflows/export-rebuild-source.yml. Usa JDK 17 e Android SDK Platform 36 / Build Tools 36.0.0. A saída debug é android/app/build/outputs/apk/debug/app-debug.apk. APK debug não equivale a pacote de produção assinado.

PRESERVAÇÃO
- Exporte backup JSON no aplicativo antes de atualizar/reinstalar.
- APKs debug de execuções diferentes podem ter assinaturas diferentes.
- Não desinstale a versão já instalada antes de confirmar que o backup foi exportado e pode ser restaurado.
- Os testes automatizados utilizam somente saves sintéticos; nenhum save pessoal é necessário para CI.
"""
(root / "LEIA-ME-PTBR.txt").write_text(leia, encoding="utf-8")

html = root / "pwa" / "index.html"
source = html.read_text(encoding="utf-8")
source = source.replace("FUTVERSE APP 1.5.0", "FUTVERSE PACKAGE 1.0 ALPHA")
source = source.replace("APP 1.5.0</div>", "APP 1.0 ALPHA</div>")
source = source.replace("appVersion:'1.5.0'", "appVersion:'1.0 Alpha'")
if "APP 1.5.0</div>" in source or "appVersion:'1.5.0'" in source:
    raise SystemExit("Visible/diagnostic package version was not fully synchronized")
html.write_text(source, encoding="utf-8")

replace_once(root / "pwa" / "manifest.webmanifest", '"version": "1.5.0"',
             '"version": "1.0.0-alpha"', "PWA manifest version")
native_manifest = root / "android" / "app" / "src" / "main" / "assets" / "manifest.webmanifest"
if native_manifest.is_file():
    replace_once(native_manifest, '"version": "1.5.0"',
                 '"version": "1.0.0-alpha"', "Android embedded PWA manifest version")
replace_once(root / "tests" / "core-regression.test.cjs",
             "assert.equal(api.getInterfaceDiagnostics().appVersion,'1.5.0');",
             "assert.equal(api.getInterfaceDiagnostics().appVersion,'1.0 Alpha');",
             "core regression appVersion expectation")
service_worker = root / "pwa" / "service-worker.js"
service_source = service_worker.read_text(encoding="utf-8")
import re
cache_match = re.search(r"futverse-pwa-v([0-9]+)", service_source)
if not cache_match:
    raise SystemExit("PWA service-worker cache name is missing or malformed")
current_cache = int(cache_match.group(1))
target_cache = max(current_cache, 14)
if target_cache != current_cache:
    service_source = service_source[:cache_match.start(1)] + str(target_cache) + service_source[cache_match.end(1):]
    service_worker.write_text(service_source, encoding="utf-8")

print("Release metadata synchronized: engine V17.0.0, Android package 1.0 Alpha/code 10, save format 19.")

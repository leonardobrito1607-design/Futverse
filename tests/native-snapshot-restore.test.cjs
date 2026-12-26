const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(process.argv[2] || '.');
const read = p => fs.readFileSync(path.join(root, p), 'utf8');
const activity = read('android/app/src/main/java/com/futverse/app/MainActivity.java');
const host = read('android/app/src/main/java/com/futverse/app/presentation/NativeShellHostView.kt');
const screen = read('android/app/src/main/java/com/futverse/app/presentation/NativeSaveSelectionScreen.kt');
const restore = read('scripts/futverse-snapshot-restore.js');
const checks = [
  ['native restore entry point', /onRestoreSnapshot\(\) \{ chooseSnapshotToRestore\(\); \}/.test(activity)],
  ['Android Open Document picker', /Intent\.ACTION_OPEN_DOCUMENT/.test(activity) && /REQUEST_RESTORE_JSON/.test(activity)],
  ['64 MiB bounded stream read', /MAX_RESTORE_BYTES = 64 \* 1024 \* 1024/.test(activity) && /total>MAX_RESTORE_BYTES/.test(activity)],
  ['strict UTF-8 decoding', /onMalformedInput\(java\.nio\.charset\.CodingErrorAction\.REPORT\)/.test(activity)],
  ['preview uses the pure snapshot validator', /previewStorageSnapshot\(window\.FutverseAndroid\.getPendingRestoreSnapshot\(\)\)/.test(activity)],
  ['preview counts read from summary object', /optJSONObject\("summary"\)/.test(activity)],
  ['preview shows snapshot timestamp and byte size', /CreatedAt|createdAt/.test(activity) && /rawBytes/.test(activity) && /Tamanho:/.test(activity)],
  ['explicit native confirmation', /setPositiveButton\("CONTINUAR"/.test(activity) && /setNegativeButton\("CANCELAR"/.test(activity)],
  ['emergency backup is requested before restore', /saveTextFile\('futverse-emergency-before-restore\.json'/.test(activity)],
  ['restore waits for emergency backup completion', /if \(emergencyBackup\)[\s\S]*?executePendingSnapshotRestore\(\)/.test(activity)],
  ['restore uses guarded transactional API', /restoreStorageSnapshot\(window\.FutverseAndroid\.getPendingRestoreSnapshot\(\),async\(\)=>true,true\)/.test(activity)],
  ['restore catches synchronous startup errors', /try\{var s=window\.FutverseShell/.test(activity) && /Falha ao iniciar a restauração/.test(activity)],
  ['cancelled or failed emergency backup aborts restore', /Backup emergencial cancelado\. Nenhum dado foi restaurado/.test(activity) && /Restauração cancelada/.test(activity)],
  ['large payload not embedded in evaluateJavascript literal', !/evaluateJavascript\([^;]{0,1000}\+\s*org\.json\.JSONObject\.quote\(pendingRestoreContents/.test(activity)],
  ['JS bridge reports completion', /onSnapshotRestoreCompleted\(boolean success, String message\)/.test(activity)],
  ['native shell exposes restore action', /fun onRestoreSnapshot\(\)/.test(host) && /onRestoreSnapshot = actions::onRestoreSnapshot/.test(host)],
  ['native save screen exposes restore button', /onRestoreSnapshot: \(\) -> Unit/.test(screen) && /RESTAURAR BACKUP/.test(screen)],
  ['core refuses restore without explicit confirmation', /confirmed!==true/.test(restore)],
  ['core requires successful external backup', /if\(!backupOk\)/.test(restore)],
  ['core verifies post-write state and rolls back', /equalStorage\(storage,checked\.snapshot\.entries\)/.test(restore) && /equalStorage\(storage,previous\)/.test(restore)],
];
let failed = 0;
for (const [name, ok] of checks) {
  console.log(`${ok ? 'PASS' : 'FAIL'} ${name}`);
  if (!ok) failed++;
}
console.log(`${checks.length - failed}/${checks.length} native snapshot restore integration checks passed.`);
if (failed) process.exit(1);

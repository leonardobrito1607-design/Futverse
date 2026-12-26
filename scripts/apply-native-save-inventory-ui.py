#!/usr/bin/env python3
"""Add a native read-only save inventory mapper and recovery warning surface."""
from pathlib import Path
import sys
project = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
screen = project / "android/app/src/main/java/com/futverse/app/presentation/NativeSaveSelectionScreen.kt"
source = screen.read_text(encoding="utf-8")
old_model = "    val isPrincipal: Boolean\n)"
new_model = "    val isPrincipal: Boolean,\n    val isActive: Boolean = false\n)"
if new_model not in source:
    if source.count(old_model) != 1: raise SystemExit("Unrecognized NativeSaveSlotUiModel declaration.")
    source = source.replace(old_model, new_model)
old_signature = "    onCreateCareer: () -> Unit,\n    onBack: () -> Unit\n)"
new_signature = "    onCreateCareer: () -> Unit,\n    onBack: () -> Unit,\n    recoveryWarning: String? = null\n)"
if new_signature not in source:
    if source.count(old_signature) != 1: raise SystemExit("Unrecognized NativeSaveSelectionScreen signature.")
    source = source.replace(old_signature, new_signature)
warning_anchor = "        Spacer(Modifier.height(18.dp))\n        LazyColumn("
warning_ui = """        Spacer(Modifier.height(18.dp))
        if (!recoveryWarning.isNullOrBlank()) {
            Card(
                Modifier.fillMaxWidth().border(1.dp, Color(0xFF80612C), RoundedCornerShape(12.dp)),
                shape = RoundedCornerShape(12.dp),
                colors = CardDefaults.cardColors(containerColor = Color(0xFF302713))
            ) {
                Text(
                    recoveryWarning,
                    Modifier.padding(horizontal = 16.dp, vertical = 12.dp),
                    color = Color(0xFFFFD98A), fontSize = 11.sp, fontWeight = FontWeight.Medium
                )
            }
            Spacer(Modifier.height(10.dp))
        }
        LazyColumn("""
if warning_ui not in source:
    if source.count(warning_anchor) != 1: raise SystemExit("Unrecognized save-selection warning insertion point.")
    source = source.replace(warning_anchor, warning_ui)
source = source.replace(
    "Nenhuma carreira encontrada. A lista será conectada ao repositório de saves.",
    "Nenhuma carreira válida encontrada. Você pode criar uma nova carreira. Saves inválidos e órfãos foram preservados para recuperação."
)
source = source.replace(
    "Nenhuma carreira válida encontrada. Você pode criar uma nova carreira ou recuperar um save existente.",
    "Nenhuma carreira válida encontrada. Você pode criar uma nova carreira. Saves inválidos e órfãos foram preservados para recuperação."
)
source = source.replace(
    'val kind = if (save.isPrincipal) "SAVE PRINCIPAL" else "CARREIRA"',
    'val kind = (if (save.isPrincipal) "SAVE PRINCIPAL" else "CARREIRA") + if (save.isActive) " • ATIVA" else ""'
)
screen.write_text(source, encoding="utf-8")
mapper = project / "android/app/src/main/java/com/futverse/app/presentation/NativeSaveInventoryMapper.kt"
mapper_source = r'''package com.futverse.app.presentation

import com.futverse.app.data.LegacySaveInventory

data class NativeSaveInventoryUiState(
    val saves: List<NativeSaveSlotUiModel>,
    val activeSaveId: String?,
    val recoveryWarning: String?
)

/** Converts only validated legacy slots into selectable UI rows; damaged/orphaned data is never discarded. */
fun LegacySaveInventory.toNativeSaveInventoryUiState(): NativeSaveInventoryUiState {
    val valid = records.filter { it.status == "valid" }
    val warnings = buildList {
        if (!storageAvailable) add("O armazenamento está indisponível; não é possível confirmar novas gravações.")
        if (invalidCount > 0) add(invalidCount.toString() + " registro(s) de save precisam de recuperação.")
        if (metadataOnlyIds.isNotEmpty()) add(metadataOnlyIds.size.toString() + " metadado(s) sem save correspondente foram preservados.")
        if (unclassifiedKeys.isNotEmpty()) add(unclassifiedKeys.size.toString() + " chave(s) locais não classificadas foram preservadas para auditoria.")
    }
    val saves = valid.map { record ->
        NativeSaveSlotUiModel(
            id = record.id,
            name = record.name,
            season = record.season ?: 2027,
            matches = record.matches,
            updatedLabel = if (record.savedAt.isBlank()) "Data da gravação não informada" else "Última atividade: " + record.savedAt,
            isPrincipal = record.isPrincipal,
            isActive = record.isActive
        )
    }
    return NativeSaveInventoryUiState(
        saves = saves,
        activeSaveId = this.activeId.takeIf { id -> valid.any { it.id == id } },
        recoveryWarning = warnings.joinToString(" ").takeIf { it.isNotBlank() }
    )
}
'''
if mapper.exists():
    if mapper.read_text(encoding="utf-8") != mapper_source: raise SystemExit("Refusing to overwrite a different NativeSaveInventoryMapper.kt")
else:
    mapper.write_text(mapper_source, encoding="utf-8")
print("Native save inventory mapper and recovery warning surface installed.")

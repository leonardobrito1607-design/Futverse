'use strict';

/**
 * Pure, side-effect-free validation for Futverse complete-storage snapshots.
 * This module deliberately does not access localStorage or mutate application state.
 */
const DEFAULT_LIMITS = Object.freeze({
  maxBytes: 64 * 1024 * 1024,
  maxEntries: 50000,
  maxKeyLength: 1024,
  maxValueLength: 16 * 1024 * 1024
});

function utf8Length(value) {
  if (typeof TextEncoder !== 'undefined') return new TextEncoder().encode(value).length;
  return Buffer.byteLength(value, 'utf8');
}

function validateStorageSnapshot(raw, overrides = {}) {
  const limits = { ...DEFAULT_LIMITS, ...overrides };
  const fail = (code, message) => ({ ok: false, code, message });
  if (typeof raw !== 'string') return fail('NOT_TEXT', 'O arquivo precisa ser texto JSON.');
  if (utf8Length(raw) > limits.maxBytes) return fail('TOO_LARGE', 'O backup excede o limite de tamanho permitido.');
  let snapshot;
  try { snapshot = JSON.parse(raw); }
  catch (_) { return fail('INVALID_JSON', 'O arquivo não contém JSON válido.'); }
  if (!snapshot || typeof snapshot !== 'object' || Array.isArray(snapshot))
    return fail('INVALID_ENVELOPE', 'O envelope do backup é inválido.');
  if (snapshot.schema !== 'futverse-storage-snapshot')
    return fail('UNKNOWN_SCHEMA', 'Este arquivo não é um backup completo do Futverse.');
  if (snapshot.version !== 1)
    return fail('UNKNOWN_VERSION', 'A versão deste backup não é compatível.');
  if (typeof snapshot.createdAt !== 'string' || !snapshot.createdAt.trim())
    return fail('INVALID_DATE', 'A data de criação do backup está ausente ou inválida.');
  if (!Array.isArray(snapshot.entries))
    return fail('INVALID_ENTRIES', 'A lista de dados do backup está ausente.');
  if (snapshot.entries.length > limits.maxEntries)
    return fail('TOO_MANY_ENTRIES', 'O backup contém mais registros do que o permitido.');

  const seen = new Set();
  let totalValueBytes = 0;
  const entries = [];
  for (let i = 0; i < snapshot.entries.length; i++) {
    const item = snapshot.entries[i];
    if (!item || typeof item !== 'object' || Array.isArray(item))
      return fail('INVALID_ENTRY', 'Registro inválido na posição ' + i + '.');
    if (typeof item.key !== 'string' || !item.key.trim() || item.key.length > limits.maxKeyLength)
      return fail('INVALID_KEY', 'Chave vazia ou fora do limite na posição ' + i + '.');
    if (seen.has(item.key))
      return fail('DUPLICATE_KEY', 'O backup contém uma chave duplicada: ' + item.key);
    if (typeof item.value !== 'string')
      return fail('INVALID_VALUE', 'Valor não textual na chave ' + item.key + '.');
    if (item.value.length > limits.maxValueLength)
      return fail('VALUE_TOO_LARGE', 'O valor da chave ' + item.key + ' excede o limite.');
    totalValueBytes += utf8Length(item.value);
    if (totalValueBytes > limits.maxBytes)
      return fail('TOTAL_VALUES_TOO_LARGE', 'Os dados do backup excedem o limite permitido.');
    seen.add(item.key);
    entries.push({ key: item.key, value: item.value });
  }

  return {
    ok: true,
    snapshot: {
      schema: snapshot.schema,
      version: snapshot.version,
      createdAt: snapshot.createdAt,
      entries
    },
    summary: { entryCount: entries.length, totalValueBytes }
  };
}

module.exports = { validateStorageSnapshot, DEFAULT_LIMITS };

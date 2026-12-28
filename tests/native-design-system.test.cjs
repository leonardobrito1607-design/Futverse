const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const root = process.argv[2];
assert.ok(root, 'reconstructed Android project root is required');
const file = path.join(root, 'android/app/src/main/java/com/futverse/app/presentation/NativeDesignSystem.kt');
const source = fs.readFileSync(file, 'utf8');
for (const token of [
  'object FutverseDesign', 'background = Color(', 'surface = Color(', 'accent = Color(',
  'textPrimary = Color(', 'positive = Color(', 'warning = Color(', 'negative = Color(',
  'pageHorizontal', 'pageTitleSize', 'touchTargetMin', 'FutversePageSurface',
  'FutverseSectionHeading', 'FutversePanel', 'FutverseStatusTag', 'FutverseMetric',
  'FutversePrimaryButton'
]) assert.ok(source.includes(token), 'missing design-system contract: ' + token);
assert.match(source, /heightIn\(min = FutverseDesign\.touchTargetMin\)/);
assert.match(source, /maxLines = 1/);
assert.match(source, /TextOverflow\.Ellipsis/);
console.log('Native design-system semantic tokens and reusable component contracts passed.');

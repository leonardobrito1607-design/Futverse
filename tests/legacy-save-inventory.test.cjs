const fs=require('fs'),vm=require('vm'),assert=require('assert');
const html=fs.readFileSync(process.argv[2],'utf8');
const match=html.match(/  function inspectStorageReadOnly\(\)\{[\s\S]*?\n  \}\n(?=  function syncCurrentSave)/);
assert(match,'read-only inventory function must exist');
const storage=new Map([
 ['footballUniverse2027',JSON.stringify({state:{season:2030,matches:123},savedAt:'2030-01-02'})],
 ['futverseCareerSlotV1_alpha',JSON.stringify({state:{season:2029,matches:45},savedAt:'2029-02-03'})],
 ['futverseCareerSlotV1_broken','{not-json'],
 ['futverseCareerSlotsMetaV1',JSON.stringify({principal:{name:'Principal'},alpha:{name:'Alpha'},orphan:{name:'Órfã'}})],
 ['futverseActiveCareerSlotV1','alpha'],['unrelated.preference','keep-me']
]);
const before=JSON.stringify([...storage.entries()]);
const context={LEGACY_KEY:'footballUniverse2027',SLOT_PREFIX:'futverseCareerSlotV1_',META_KEY:'futverseCareerSlotsMetaV1',ACTIVE_KEY:'futverseActiveCareerSlotV1',ENTER_KEY:'futverseEnterCareerV1',storageUsable:true,
 safeKeys:()=>[...storage.keys()],safeGet:key=>storage.has(key)?storage.get(key):null,
 readMeta:()=>JSON.parse(storage.get('futverseCareerSlotsMetaV1')),activeId:()=>storage.get('futverseActiveCareerSlotV1')};
vm.createContext(context);vm.runInContext(match[0]+';this.inspect=inspectStorageReadOnly;',context);
const result=context.inspect();
assert.strictEqual(result.readOnly,true);assert.strictEqual(result.summary.valid,2);
assert.strictEqual(result.summary.invalid,1);assert.strictEqual(result.summary.metadataOnly,1);
assert.strictEqual(result.unclassifiedKeys.find(x=>x.key==='unrelated.preference').characters,7);
assert.strictEqual(result.records.find(x=>x.id==='broken').status,'invalid_json');
assert.strictEqual(result.records.find(x=>x.id==='alpha').isActive,true);
assert.strictEqual(result.records.find(x=>x.id==='principal').season,2030);
assert.strictEqual(JSON.stringify([...storage.entries()]),before,'inventory must not mutate storage');
console.log('PASS: read-only inventory, valid/invalid saves, active slot, orphan metadata.');

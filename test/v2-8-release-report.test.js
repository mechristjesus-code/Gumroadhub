const test=require('node:test');const assert=require('node:assert/strict');const fs=require('node:fs');
const html=fs.readFileSync('v2-3-dashboard.html','utf8'),ui=fs.readFileSync('v2-8-release-report.js','utf8');
test('dashboard loads release report after checklist',()=>{assert.ok(html.indexOf('v2-7-release-readiness.js')<html.indexOf('v2-8-release-report.js'));assert.ok(html.includes('Creator Hub v2.8'))});
test('report reads operations data and does not save or advance production',()=>{assert.ok(ui.includes('CreatorHub23.load()'));assert.ok(ui.includes('CreatorHub23.save')===false);assert.ok(ui.includes('CreatorHub23.stage')===false)});
test('report identifies missing checks and owner review readiness',()=>{assert.ok(ui.includes('missing'));assert.ok(ui.includes('Ready for owner review'));assert.ok(ui.includes('not approval or publication'))});
test('CSV export quotes cells and mitigates spreadsheet formulas',()=>{assert.ok(ui.includes("replace(/\"/g,'\"\"')"));assert.ok(ui.includes("if(/^[=+\\-@\\t\\r]/.test(s))"));assert.ok(ui.includes('gumroad-hub-release-readiness.csv'))});
test('JSON and CSV exports are local with no network calls',()=>{assert.ok(ui.includes('gumroad-hub-release-readiness.json'));assert.ok(ui.includes('URL.createObjectURL'));assert.doesNotMatch(ui,/fetch\s*\(|XMLHttpRequest|WebSocket/)});

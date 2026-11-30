const test=require('node:test');const assert=require('node:assert/strict');const fs=require('node:fs');
const html=fs.readFileSync('v2-3-dashboard.html','utf8'),ui=fs.readFileSync('v2-8-release-report.js','utf8');
test('dashboard loads release report after checklist',()=>{assert.ok(html.indexOf('v2-7-release-readiness.js')<html.indexOf('v2-8-release-report.js'));assert.match(html,/<h1>Creator Hub v2\\.8<\\/h1>/)});
test('report calculates checklist completion without changing production state',()=>{assert.match(ui,/CreatorHub23\\.load\\(\\)/);assert.match(ui,/checks\.filter/);assert.doesNotMatch(ui,/CreatorHub23\\.save\\(/);assert.doesNotMatch(ui,/CreatorHub23\\.stage\\(/)});
test('report identifies missing checks and owner review readiness',()=>{assert.match(ui,/missing/);assert.match(ui,/Ready for owner review/);assert.match(ui,/not approval or publication/)});
test('CSV export escapes cells and mitigates spreadsheet formulas',()=>{assert.match(ui,/replace\(/);assert.match(ui,/^[=+\\-@\\t\\r]/m);assert.match(ui,/gumroad-hub-release-readiness\.csv/)});
test('JSON and CSV exports are generated locally without network calls',()=>{assert.match(ui,/gumroad-hub-release-readiness\.json/);assert.match(ui,/URL\.createObjectURL/);assert.doesNotMatch(ui,/fetch\\s*\\(|XMLHttpRequest|WebSocket/)});

const test=require('node:test');const assert=require('node:assert/strict');const fs=require('node:fs');
const html=fs.readFileSync('v2-3-dashboard.html','utf8'),ui=fs.readFileSync('v2-7-release-readiness.js','utf8'),ops=fs.readFileSync('v2-3-operations.js','utf8');
test('dashboard loads the release checklist after existing dashboard modules',()=>{assert.ok(html.indexOf('v2-6-listing-studio.js')<html.indexOf('v2-7-release-readiness.js'));assert.ok(html.includes('v2-7-release-readiness.js'))});
test('checklist covers editorial and product QA gates',()=>{for(const word of ['manuscript','metadata','cover','format','links','rights','pricing'])assert.match(ui,new RegExp(word))});
test('checklist persists in the existing operations record',()=>{assert.match(ui,/state\.releaseChecks=state\.releaseChecks\|\|\{\}/);assert.match(ui,/CreatorHub23\.save\(state\)/);assert.match(ops,/function validate\(x\)/)});
test('checking items does not advance production or approve or publish',()=>{assert.doesNotMatch(ui,/CreatorHub23\.stage\(/);assert.doesNotMatch(ui,/CreatorHub23\.approval\(/);assert.match(ui,/does not approve or publish/)});
test('checklist does not call external services',()=>{assert.doesNotMatch(ui,/fetch\s*\(|XMLHttpRequest|WebSocket|https?:\/\//)});
test('checklist escapes user-entered product title before rendering',()=>{assert.match(ui,/esc\(item\.title\)/);assert.match(ui,/esc\(item\.id\)/)});

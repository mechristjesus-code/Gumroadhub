const test=require('node:test');const assert=require('node:assert/strict');const fs=require('node:fs');
const html=fs.readFileSync('v2-3-dashboard.html','utf8'),ui=fs.readFileSync('v2-6-listing-studio.js','utf8');
test('dashboard loads listing studio after existing modules',()=>{assert.ok(html.indexOf('v2-5-secure-backup-ui.js')<html.indexOf('v2-6-listing-studio.js'));assert.ok(html.includes('Creator Hub v2.'));assert.ok(html.includes('v2-6-listing-studio.js'))});
test('listing generator requires core factual inputs',()=>{assert.ok(ui.includes("if(!title||!audience||!problem||!outcomes)"))});
test('AI prompt explicitly forbids invented claims and publishing',()=>{assert.ok(ui.includes('Do not invent claims, testimonials, statistics, credentials, guarantees'));assert.ok(ui.includes('Draft only; do not publish'))});
test('studio does not make network or provider API calls',()=>{assert.doesNotMatch(ui,/fetch\s*\(|XMLHttpRequest|WebSocket|https?:\/\//)});
test('copy controls have manual fallback',()=>{assert.ok(ui.includes('Clipboard unavailable; select and copy the draft manually'));assert.ok(ui.includes('Clipboard unavailable; select and copy the prompt manually'))});

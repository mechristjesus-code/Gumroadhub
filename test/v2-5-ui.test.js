const test=require('node:test');const assert=require('node:assert/strict');const fs=require('node:fs');
const html=fs.readFileSync('v2-3-dashboard.html','utf8');const ui=fs.readFileSync('v2-5-secure-backup-ui.js','utf8');
test('operations dashboard loads encryption module before encrypted UI',()=>{assert.ok(html.indexOf("v2-4-secure-backup.js")<html.indexOf("v2-5-secure-backup-ui.js"));assert.ok(html.includes("v2-5-secure-backup-ui.js"))});
test('secure UI exports current operations without mutating them',()=>{assert.match(ui,/CreatorHub23\.load\(\)/);assert.match(ui,/encryptText\(JSON\.stringify\(data\),pass\)/);assert.doesNotMatch(ui,/CreatorHub23\.save\(data\)/)});
test('restore validates decrypted data and requires explicit confirmation',()=>{assert.match(ui,/decryptText\(envelope,pass\)/);assert.match(ui,/CreatorHub23\.validate\(data\)/);assert.match(ui,/confirm\(/);assert.match(ui,/CreatorHub23\.save\(data\)/)});
test('passphrase is cleared after both operations',()=>{assert.equal((ui.match(/finally\{clear\(\)/g)||[]).length,2);assert.match(ui,/autocomplete="new-password"/)});
test('restore rejects oversized files before parsing',()=>{assert.match(ui,/25\*1024\*1024/);assert.match(ui,/Existing records were not changed/)});

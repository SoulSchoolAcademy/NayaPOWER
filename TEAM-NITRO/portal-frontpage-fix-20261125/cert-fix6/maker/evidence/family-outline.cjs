const fs = require('fs');
let h = fs.readFileSync('/home/hatch/workspace/user/files/NayaNET_Element_Family__3.html', 'utf8');
h = h.replace(/data:[^"' ]+/g, '[DATA]');
h = h.replace(/<script[\s\S]*?<\/script>/g, '');
h = h.replace(/<style[\s\S]*?<\/style>/g, '');
const txt = h.replace(/<[^>]+>/g, '\n');
const lines = txt.split('\n').map(l => l.trim()).filter(Boolean);
console.log(lines.slice(0, 160).join('\n'));
console.log('TOTAL LINES:', lines.length);

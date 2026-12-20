// Rebuilds src/app.js from src/app.jsx. Only needed after editing src/app.jsx;
// running Travel OS needs no build step.
// Setup once:  cd tools && npm install @babel/standalone@7
// Run:         node tools/build.js
const fs = require('fs');
const path = require('path');
let Babel;
try { Babel = require('@babel/standalone'); }
catch (e) { console.error('Missing @babel/standalone. Run: cd tools && npm install @babel/standalone@7'); process.exit(1); }
const root = path.join(__dirname, '..');
const src = fs.readFileSync(path.join(root, 'src', 'app.jsx'), 'utf8');
const out = Babel.transform(src, { presets: [['react', { runtime: 'classic' }]], sourceType: 'script', compact: false, retainLines: false }).code;
fs.writeFileSync(path.join(root, 'src', 'app.js'), '/* Travel OS app: compiled from src/app.jsx (JSX -> React.createElement). Edit the source, then rebuild. */\n' + out + '\n');
console.log('src/app.js written,', out.length, 'characters');

const fs=require('fs');const Babel=require('/home/claude/vend/node_modules/@babel/standalone/babel.min.js');
const src=fs.readFileSync('/home/claude/travel-os/src/app.jsx','utf8');
const out=Babel.transform(src,{presets:[['react',{runtime:'classic'}]],sourceType:'script',compact:false,retainLines:false}).code;
fs.writeFileSync('/home/claude/travel-os/app.js','/* Travel OS app: compiled from src/app.jsx (JSX -> React.createElement). Edit the source, then rebuild. */\n'+out+'\n');
console.log('app.js',out.length);

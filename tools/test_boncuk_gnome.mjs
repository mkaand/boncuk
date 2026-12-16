import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const root=process.argv[2];
const data=JSON.parse(fs.readFileSync(path.join(root,'frames.json'),'utf8'));
const {Engine}=await import(pathToFileURL(path.join(root,'engine.js')));
const e=new Engine(data,()=>0.5);
assert.equal(Object.keys(data.states).length,8);
assert.equal(Object.keys(data.animations).length,9);
let count=0;
for(const animation of Object.values(data.animations)) for(const f of animation.frames){
    assert(fs.existsSync(path.join(root,f.file)));count++;
}
assert.equal(count,86);
e.select('Walk');
let steps=0;
for(let i=0;i<24;i++)e.advance(30,()=>steps++);
assert.equal(steps,24);assert.equal(e.frame().index,0);
e.direction=-1;assert.equal(e.frame().clip,'walk-left');
e.select('Sleep');for(let i=0;i<15;i++)e.advance(30,()=>{throw Error('unexpected stride');});
assert.equal(e.frame().index,1);
e.setMode('Demo');const seen=new Set();
for(let i=0;i<3000;i++){seen.add(e.state);e.advance(30,()=>{});}
assert.equal(seen.size,8);
assert.throws(()=>e.advance(-1,()=>{}));
console.log('PASS: GNOME package inventory, gait, sleep and eight-state demo; not shell execution');

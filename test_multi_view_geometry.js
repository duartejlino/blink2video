// Test pure panorama geometry directly from the shipped browser source.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const source = fs.readFileSync("serve_app.js", "utf8");
const start = source.indexOf("function multiViewGeometry(");
const end = source.indexOf("\nfunction multiViewDraw(", start);
assert.ok(start >= 0 && end > start);
const geometry = vm.runInNewContext(source.slice(start, end) + "\n;multiViewGeometry");
const plain = x => JSON.parse(JSON.stringify(x));
assert.deepEqual(plain(geometry(16/9,16/9,{overlap:0,offset:0,scale:100})),
  {lw:960,rh:540,rw:960,overlap:0,dy:0,rx:960,width:1920,height:540});
const blend = geometry(16/9,16/9,{overlap:25,offset:0,scale:100});
assert.equal(blend.overlap,240);
assert.equal(blend.rx,720);
assert.equal(blend.width,1680);
const shift = geometry(16/9,16/9,{overlap:10,offset:10,scale:100});
assert.equal(shift.dy,54);
const scaled = geometry(16/9,16/9,{overlap:10,offset:0,scale:125});
assert.equal(scaled.rh,675);
assert.equal(scaled.rw,1200);
assert.equal(scaled.dy,-67);
assert.equal(scaled.width,2064);
const mixed = geometry(4/3,16/9,{overlap:60,offset:-25,scale:75});
assert.ok(mixed.overlap < mixed.lw && mixed.overlap < mixed.rw);
assert.ok(mixed.width > mixed.lw && mixed.width > mixed.rw);
console.log("Multi Live panorama geometry tests passed");

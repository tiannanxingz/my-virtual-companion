const assert = require('node:assert/strict');
const html = require('node:fs').readFileSync(__dirname+'/StarlightGPT.html','utf8');
require('node:vm').runInNewContext(html.split('<script>')[1].split('</script>')[0]+`
shiftForm(); assert.equal(dragon,false)
play(2);play(0);assert.equal(stars,4)
shiftForm();play(1);assert.equal(foe,91);assert.equal(xp[3],1)
assert.equal(stars,0);end();assert.equal(hp,37);assert.equal(dragon,false)
assert.equal(value(0),8);assert.equal(earned,false)
start();play(0);play(3);end();play(0);end();play(0);assert.equal(value(0),12)
start();assert.equal(value(0),6)
`,{assert,document:{getElementById:()=>({})}});
console.log('Prototype OK')

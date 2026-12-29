const assert = require('node:assert/strict');
const html = require('node:fs').readFileSync(__dirname+'/StarlightGPT.html','utf8');
require('node:vm').runInNewContext(html.split('<script>')[1].split('</script>')[0]+`
let flipped=false; const btn={classList:{toggle(){return flipped=!flipped}},setAttribute(){},nextElementSibling:{}};
assert.equal(cardBack(false).includes("halo"),false);assert.ok(cardBack(true).includes("halo"));
for(let i=0;i<4;i++){
 const battle=renderCard(i,i), gallery=renderCard(i)
 assert.ok(battle.includes('play('));assert.ok(!/flip|dblclick|星翼卡背/.test(battle))
 assert.ok(gallery.includes('ondblclick'));assert.ok(!gallery.includes('play('))
}
flip(btn);assert.ok(flipped);flip(btn);assert.ok(!flipped);assert.equal(energy,3);assert.equal(hand.length,5)
shiftForm(); assert.equal(dragon,false)
play(2);play(0);assert.equal(stars,4)
shiftForm();play(1);assert.equal(foe,91);assert.equal(xp[3],1)
assert.equal(stars,0);end();assert.equal(hp,37);assert.equal(dragon,false)
assert.equal(value(0),8);assert.equal(earned,false)
start();play(0);play(3);end();play(0);end();play(0);assert.equal(value(0),12)
start();assert.equal(value(0),6)
`,{assert,document:{getElementById:()=>({})}});
console.log('Prototype OK')
const events=[]
require('node:vm').runInNewContext(html.split('<script>')[1].split('</script>')[0]+`
cue=k=>events.push(k)
play(2);play(0);shiftForm();end()
xp[0]=2;play(0);foe=1;play(2)
start();hp=1;end()
`,{events,document:{getElementById:()=>({})}})
assert.deepEqual(events,['form','hurt','learn','win','lose'])

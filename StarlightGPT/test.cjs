const assert = require('node:assert/strict');
const html = require('node:fs').readFileSync(__dirname+'/StarlightGPT.html','utf8');
require('node:vm').runInNewContext(html.split('<script>')[1].split('</script>')[0]+`
for(let trial=0;trial<100;trial++){
 start();hp=1000;foe=10000
 const check=()=>assert.equal([...hand,...pile,...discard].sort().join(),starter.join())
 for(let round=0;round<10;round++){
  check();assert.equal(hand.length,5);assert.equal(pile.length,round%2?0:5)
  for(let k=0;k<3;k++){play(0);check()}
  assert.equal(hand.length,2);end()
 }
}
start()
let flipped=false; const btn={classList:{toggle(){return flipped=!flipped}},setAttribute(){},nextElementSibling:{}};
assert.equal(cardBack(false).includes("halo"),false);assert.ok(cardBack(true).includes("halo"));
for(let i=0;i<4;i++){
 const battle=renderCard(i,i), gallery=renderCard(i)
 assert.ok(battle.includes('play('));assert.ok(!/flip|dblclick|星翼卡背/.test(battle))
 assert.ok(gallery.includes('ondblclick'));assert.ok(!gallery.includes('play('))
}
flip(btn);assert.ok(flipped);flip(btn);assert.ok(!flipped);assert.equal(energy,3);assert.equal(hand.length,5)
hand=[0,1,2,3,0];pile=[0,0,1,1,1];shiftForm(); assert.equal(dragon,false)
play(2);play(0);assert.equal(stars,4)
shiftForm();play(1);assert.equal(foe,91);assert.equal(xp[3],1)
assert.equal(stars,0);end();assert.equal(hp,67);assert.equal(dragon,false)
assert.equal(value(0),8);assert.equal(earned,false)
start();hand=[0,0,0,0,1];play(0);play(0);play(0);end();assert.equal(value(0),12)
start();assert.equal(value(0),6)
`,{assert,document:{getElementById:()=>({})}});
console.log('Prototype OK')
const events=[]
require('node:vm').runInNewContext(html.split('<script>')[1].split('</script>')[0]+`
cue=k=>events.push(k)
hand=[0,1,2,3,0];pile=[1,1,1,0,0]
play(2);play(0);shiftForm();end()
xp[0]=2;play(0);foe=1;play(0)
start();hp=1;end()
`,{events,document:{getElementById:()=>({})}})
assert.deepEqual(events,['form','hurt','learn','win','lose'])
const elements={kind:{value:'卡牌'},query:{value:''},plus:{checked:false},catalog:{},count:{}}
require('node:vm').runInNewContext(html.split('<script>')[1].split('</script>')[0]+`
assert.equal(library.length,100)
assert.equal(new Set(library.map(r=>r[1])).size,100)
for(const r of library.filter(r=>r[0]==='卡牌')){
 assert.notEqual(r[2],r[5]);assert.ok(!r[5].includes('{'))
}
browse();assert.equal(el('count').textContent,'85 项')
el('query').value='星爪';el('plus').checked=true;browse()
assert.ok(el('catalog').innerHTML.includes('造成9伤害'))
el('query').value='';el('kind').value='遗物';browse()
assert.equal(el('count').textContent,'12 项')
el('kind').value='药水';browse();assert.equal(el('count').textContent,'3 项')
`,{assert,document:{getElementById:key=>elements[key]||{}}})
console.log('Full collection OK')
require('node:vm').runInNewContext(html.split('<script>')[1].split('</script>')[0]+`
for(let code=0;code<170;code++){
 deck=Array(10).fill(code);start()
 const e=estimate(code)
 play(0)
 assert.equal(energy,3-e.cost)
 assert.equal(foe,115-e.damage)
 assert.equal(block,e.guard)
 assert.equal(hand.length+discard.length+pile.length,10)
 const before=snapshot()
 end();restore(before);assert.equal(snapshot(),before)
 assert.throws(()=>restore('{}'));assert.equal(snapshot(),before)
}
deck=Array(10).fill(10);start();stars=4;xp[10]=2;play(0)
assert.equal(foe,91);assert.equal(xp[10],3)
deck=Array(10).fill(20);start();play(0)
assert.equal(hand.length,6)
`,{assert,document:{getElementById:()=>({})}})
console.log('170 variants and save/restore OK')
require('node:vm').runInNewContext(html.split('<script>')[1].split('</script>')[0]+`
start();relics=['Fang','Talon','Compass','Atlas']
assert.equal(estimate(10).damage,16);assert.equal(estimate(10).stars,1);assert.equal(estimate(10).cards,1)
last=0;assert.equal(estimate(10).damage,10);assert.equal(estimate(10).cards,0)
start();relics=['Scale','Prism','Lens']
assert.equal(estimate(2).guard,8);assert.equal(estimate(8).guard,9)
start();relics=['Archive','Quill','Mantle','Crown'];stars=4;xp[0]=3
assert.equal(estimate(0).damage,36);assert.equal(estimate(0).guard,10)
play(0);assert.equal(dragon,true);end();assert.equal(dragon,false)
start();drink(1);assert.equal(hand.length,7);assert.equal(block,6)
const save=snapshot();drink(1);assert.equal(snapshot(),save);drink(2);drink(0)
assert.equal(block,30);assert.equal(hand.length,10);assert.equal(stock.length,0)
restore(save);assert.equal(stock.length,2);assert.equal(relics.length,4)
assert.throws(()=>restore(save.replace('"stock":[0,2]','"stock":[0,0]')))
assert.equal(snapshot(),save)
assert.ok(rules.every(([cost,d,b,g,n,h,c,s])=>cost>0||(!n&&(s!=='draw'||c==='first'))))
`,{assert,document:{getElementById:()=>({})}})
console.log('Relics, potions, form expiry, zero-cost draws OK')

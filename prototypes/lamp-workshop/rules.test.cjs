const fs=require('fs'),assert=require('assert');
// 用法：node rules.test.cjs　直接抽出 index.html 裡的規則核心來測
let src=fs.readFileSync(__dirname+'/index.html','utf8').match(/<script id="core">([\s\S]*?)<\/script>/)[1];
const {CFG,Core,SITES,STOPS}=new Function(src+';return {CFG,Core,SITES,STOPS}')();
const T=(n,f)=>{try{const r=f();console.log('PASS',n,r??'')}catch(e){console.log('FAIL',n,e.stack.split('\n').slice(0,4).join('\n'));process.exitCode=1}};
const R=s=>[s.res.scrap,s.res.parts,s.res.supply].join('/');
const must=(s,...a)=>{const r=Core.act(s,...a);assert(r.ok,a.join()+': '+r.err);return r};
const pump=()=>{const s=Core.fresh();must(s,'dismantle');must(s,'toggle','recycler');Core.resolve(s);must(s,'toggle','bench');Core.resolve(s);Core.resolve(s);assert.equal(R(s),'0/4/0');must(s,'sortie','pump','frame','good');return s};
const chosen=r=>{const s=pump();must(s,'route',r);assert.equal(R(s),'0/0/0');must(s,'hub');return s};
for(const [r,a,b] of [['strip','18/12/0','120/80/0'],['share','2/8/7','120/80/60']]){
 T(r+' 7輪',()=>{const s=chosen(r);for(let i=0;i<7;i++)Core.resolve(s);assert.equal(R(s),a);return R(s)});
 T(r+' 離線8h',()=>{const s=chosen(r);s.speed=10;const x=Core.away(s,8*3600);assert.equal(R(s),b);assert.equal(x.rounds,960);assert.equal(s.hub,2);return R(s)});
 T(r+' 離線20h封頂',()=>{const s=chosen(r);assert.equal(Core.away(s,20*3600).rounds,960)});
}
function bot(r,first,out='good',teams=false){const s=Core.fresh();let n=0,acts=0,hist=[];const ks=['frame','hauler'];
 while(!s.contracts){assert(n<400,'卡住 '+JSON.stringify(Core.goal(s))+R(s)+JSON.stringify(s.queue));
  let g=Core.goal(s);for(let i=0;g.do&&i<12;i++){let d=g.do.slice();if(d[0]==='route')d[1]=r;if(d[0]==='survey'&&s.hub===2)d[1]=first;if(d[0]==='sortie'&&n%2==0)d[3]=out;
   const res=Core.act(s,...d);if(!res.ok)break;acts++;if(d[0]==='hub')hist.push(n);g=Core.goal(s)}
  if(teams&&s.teams.length){s.teams.forEach((t,i)=>{if(!t.job&&t.type==='work'&&!s.teams.some(x=>x.job==='shop'))Core.act(s,'job',i,'shop')});if(s.built.barracks&&!s.teams.some(t=>t.type==='guard')){Core.act(s,'enlist',2);}
   s.teams.forEach((t,i)=>{if(t.type==='guard'&&!t.job)Core.act(s,'job',i,'green')})}
  const b={...s.res},p=Core.resolve(s);n++;for(const k in b){assert.equal(s.res[k],b[k]+p.inc[k]-p.out[k],'帳目');assert(s.res[k]>=0&&s.res[k]<=Core.caps(s)[k],'範圍')}
  assert.deepEqual(Core.normalize(JSON.parse(JSON.stringify(s))).res,s.res);}
 return `${n}輪=${n*.5}分 階段@${hist} 合約${s.lastContract.rounds}輪 機損${s.stats.lost}`}
for(const r of ['strip','share'])for(const f of ['garage','green'])for(const o of ['good','hurt','lost'])for(const t of [false,true])T(['全程',r,f,o,t?'排班':'不排班'].join(' '),()=>bot(r,f,o,t));
T('首站補給只送一次、撤退不送',()=>{const s=chosen('strip');must(s,'survey','green');must(s,'survey','garage');must(s,'sortie','green','frame','retreat');assert.equal(s.res.supply,0);assert(!s.sites.green.cleared);must(s,'sortie','green','frame','good');assert.equal(s.res.supply,4);must(s,'sortie','garage','frame','good');assert.equal(s.res.supply,4);assert(Core.act(s,'sortie','green','frame','good').err)});
T('全損→臨時機',()=>{const s=chosen('strip');s.res.scrap=30;must(s,'survey','green');must(s,'survey','garage');must(s,'sortie','green','frame','lost');assert(Core.act(s,'temp').err);must(s,'sortie','garage','hauler','lost');must(s,'temp');assert.equal(s.res.scrap,18);for(let i=0;i<4;i++)Core.resolve(s);assert.equal(s.mechs.temp,'ready');assert(Core.act(s,'temp').err);s.res.parts=20;must(s,'repair','frame');assert.equal(s.res.parts,8);for(let i=0;i<6;i++)Core.resolve(s);assert.equal(s.mechs.frame,'ready')});
const late=()=>{const s=chosen('strip');s.hub=4;s.built.dorm=s.built.post=s.built.barracks=true;for(const k in s.sites)s.sites[k]={survey:true,cleared:true,station:true};s.trucks=['garage','green','yard'];s.teams=[0,1,2].map(id=>({id,type:'work',job:null}));return s};
T('斷糧：直轄回到合作、撤班',()=>{const s=late();s.trucks=['garage',null,null];must(s,'enlist',0);must(s,'job',0,'garage');s.res.supply=8;let p=Core.resolve(s);assert.equal(p.ship[0].n,4);assert.equal(s.res.supply,7);p=Core.resolve(s);assert.equal(p.ship[0].n,4);p=Core.resolve(s);assert.equal(s.res.supply,6);assert.equal(p.ship[0].n,2);assert.equal(p.teams[0].st,'hungry');s.reserve=0;p=Core.resolve(s);assert.equal(p.ship[0].n,4)});
T('順序分配與無工作不耗補',()=>{const s=late();s.trucks=[null,null,null];s.on.bench=s.on.recycler=false;s.res={scrap:8,parts:0,supply:7};must(s,'job',0,'shop');must(s,'job',1,'hangar');assert(Core.act(s,'job',2,'shop').err);let p=Core.resolve(s);assert.equal(R(s),'4/2/6');assert.equal(p.teams[1].st,'idle');s.res.supply=9;s.bay={m:'frame',kind:'rebuild',left:6,total:6};must(s,'order',1,-1);p=Core.resolve(s);assert.equal(s.bay.left,4);assert.equal(R(s),'0/4/7')});
T('滿倉：零件不白扣、車貨收到滿',()=>{const s=late();s.trucks=['garage','green','yard'];s.res={scrap:119,parts:79,supply:59};s.on={bench:true,recycler:true};const p=Core.resolve(s);assert.equal(R(s),'120/80/60');assert.equal(p.mach.bench.why,'full');assert.equal(p.out.scrap,0)});
T('施工：未開工不扣、取消免費、2輪、下輪生效',()=>{const s=chosen('strip');s.on={bench:false,recycler:false};s.res={scrap:11,parts:18,supply:0};must(s,'build','water');assert.equal(R(s),'11/18/0');must(s,'cancel',0);assert.equal(R(s),'11/18/0');s.res.scrap=12;must(s,'build','water');assert.equal(R(s),'0/8/0');assert(Core.act(s,'cancel',0).err);Core.resolve(s);Core.resolve(s);assert.equal(s.res.supply,0);Core.resolve(s);assert.equal(s.res.supply,1)});
T('補建後兩路線相同',()=>{const a=chosen('strip'),b=chosen('share');a.pump.water=true;b.pump.power=true;for(const s of [a,b]){assert.equal(Core.powerCap(s),4);assert(Core.hasWater(s))}for(let i=0;i<9;i++){Core.resolve(a);Core.resolve(b)}assert.equal(R(a),R(b))});
T('合約下輪起、缺貨點名、離線續交',()=>{const s=late();s.hub=5;s.res={scrap:0,parts:40,supply:30};must(s,'contract');let p=Core.resolve(s);assert.equal(p.contract,null);must(s,'truck',1,null);p=Core.resolve(s);assert.equal(p.contract.gap.lines[0].k,'green');must(s,'truck',1,'green');const x=Core.away(s,3600);assert.equal(x.sent,3);assert.equal(s.contracts,1);assert.equal(s.contract,null)});
T('直轄雙倍、同站一班、加蓋',()=>{const s=late();s.res={scrap:50,parts:0,supply:30};must(s,'enlist',0);must(s,'enlist',1);must(s,'job',0,'yard');assert(Core.act(s,'job',1,'yard').err);must(s,'job',1,'green');Object.assign(s.up,{recycler:true,bench:true,store:true});assert.deepEqual(Core.caps(s),{scrap:180,parts:120,supply:90});const p=Core.resolve(s);assert.equal(R(s),(50-4+8+8)+'/'+(3+2)+'/'+(30-2+4))});
T('零頭保留、重複補算不重領',()=>{const s=chosen('strip');Core.away(s,45);assert.equal(s.round,4);assert.equal(s.t,15);Core.away(s,0);Core.away(s,14);assert.equal(s.round,4);Core.away(s,1);assert.equal(s.round,5)});
T('壞存檔擋下',()=>{for(const x of [null,{},{v:2},[]])assert.throws(()=>Core.normalize(x));const s=late();s.teams[0].job='<img>';s.res.scrap=1e9;s.trucks=['garage','garage','x'];const n=Core.normalize(s);assert.equal(n.res.scrap,120);assert.deepEqual(n.trucks,['garage',null,null]);assert.equal(n.teams[0].job,null)});

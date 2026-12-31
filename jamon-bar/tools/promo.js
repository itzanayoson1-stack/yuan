// node promo.js [gif]  Rebuilds cover.png and banner.png from the game. With "gif", also writes frames to <temp>/frames:
// ffmpeg -framerate 16 -i <temp>/frames/%03d.png -vf "split[a][b];[a]palettegen=max_colors=128[p];[b][p]paletteuse=dither=bayer:bayer_scale=4" ../itch/cover.gif
const fs=require('fs'),path=require('path'),tmp=require('os').tmpdir();fs.mkdirSync(tmp+'/frames',{recursive:true});
fs.writeFileSync(tmp+'/promo.html',fs.readFileSync(path.resolve(__dirname,'../index.html'),'utf8').replace('window.jamon={G,S,','window.jamon={ev:c=>eval(c),G,S,'));
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
const setup=async(w,h,d)=>{const p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:d,locale:'en'});p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file://'+tmp+'/promo.html');await p.waitForTimeout(900);
await p.evaluate(()=>{document.getElementById('ui').style.display='none';jamon.ev(`suspend();
hamLayer=layer(-9,-262,430,441,5,()=>ham());meshScale=5;{const q=document.createElement('canvas');q.width=245*5;q.height=222*5;meshCanvas=q.getContext('2d')}
window.scene=(tr,bone,z,ox,oy,draw,mm)=>{G.kind='day';G.order={k:'thin',t:.4,lo:.29,hi:.51,need:22,n:3,got:0,ph:1,amp:1.5,bones:[{x:bone}],who:PEOPLE[0],say:0};record=[];mode='cutting';
cut=newCut(300,30,0);cut.travel=tr;cut.progress=tr/1.48;cut.pos=cut.progress;cut.vel=60;cut.speed=60;cut.mm=mm||.5;cut.mean=cut.mm;cut.weight=1;cut.profile=Array(200).fill(cut.mm);cut.marker=contour(tr);
ctx.setTransform(1,0,0,1,0,0);ctx.fillStyle='#1b0a06';ctx.fillRect(0,0,canvas.width,canvas.height);const k=canvas.width/W*z;ctx.setTransform(k,0,0,k,ox*canvas.width/W,oy*canvas.width/W);ctx.lineJoin=ctx.lineCap='round';
ctx.save();ctx.translate(-80,-40);ctx.scale(1.25,1.25);backdrop();rect(-400,-400,1400,1600,glow(230,300,330,"#ffb54a66","#ff8a2a22","#ff8a2a00"));ctx.restore();drawCutScene(1.3);
const u=canvas.width/W;ctx.setTransform(u,0,0,u,0,0);draw&&draw()};
window.title=(x,y,size,rot,al)=>{g.save();g.translate(x,y);g.rotate(rot||0);const s='¡Finísimo!';text(s,0,size*.07,size,'#2a0805',SERIF,400,al||'center','#2a0805',size*.26);text(s,0,size*.045,size,'#b3261a',SERIF,400,al||'center','#b3261a',size*.1);text(s,0,0,size,vert(-size/2,size/2,'#fffdf0','#ffe9a8','#ffbf4a'),SERIF,400,al||'center');g.restore()};
window.line2=(s,x,y,size,c,al)=>text(s,x,y,size,c||'#fff3d6',SERIF,400,al||'center','#2a0805',size*.3)`)});return p};
const out=path.resolve(__dirname,'../itch')+'/';
const V=(tr)=>`(()=>{scene(${tr},104,2.05,-62,-318,()=>{let q=g.createLinearGradient(0,0,0,190);q.addColorStop(0,'#160503f2');q.addColorStop(.6,'#16050399');q.addColorStop(1,'#16050300');rect(0,0,630,190,q);title(315,72,96,-.035);q=g.createLinearGradient(0,410,0,500);q.addColorStop(0,'#16050300');q.addColorStop(1,'#160503f0');rect(0,400,630,100,q);line2('Mind the bone.',315,462,40)},.3)})()`;
await Promise.all([(async()=>{const p1=await setup(630,500,1);await p1.evaluate(c=>jamon.ev(c),V(72));await p1.screenshot({path:out+'cover.png'});
if(process.argv[2])for(let i=0;i<30;i++){const t=i<24?3+i*3.7:88;await p1.evaluate(c=>jamon.ev(c),V(t));await p1.screenshot({path:`${tmp}/frames/${String(i).padStart(3,'0')}.png`})}})(),
(async()=>{const p=await setup(960,400,1);await p.evaluate(()=>jamon.ev(`scene(72,104,2,330,-330,()=>{let q=g.createLinearGradient(0,0,620,0);q.addColorStop(0,'#160503f5');q.addColorStop(.55,'#160503b0');q.addColorStop(1,'#16050300');rect(0,0,620,400,q);title(46,135,82,0,'left');line2('Slice it thin.',52,230,34,'#fff3d6','left');line2('Mind the bone.',52,280,34,'#ffcf6b','left')},.3)`));await p.screenshot({path:out+'banner.png'})})()]);await b.close()})()

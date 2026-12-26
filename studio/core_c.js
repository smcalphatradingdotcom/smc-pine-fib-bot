// ================= run =================
let acc=0;CUT.forEach(c=>{c.t0=acc;acc+=c[1]});const DUR=acc;let FL=0;const live={};
LN=await (await fetch(EP+'/lines.json')).json();SAY=CUT.flatMap(c=>(c[2]||[]).map(([id,t,o])=>({id,t:c.t0+t,...o})));
window.DUR=DUR;window.INFO={dur:DUR,cuts:CUT.map(c=>[c[0],+c.t0.toFixed(3),c[1]]),say:SAY.map(s=>[s.id,+s.t.toFixed(3),LN[s.id]&&LN[s.id].d,LN[s.id]&&LN[s.id].who])};
window.draw=(time)=>{NOW=time;let i=CUT.findIndex(c=>time<c.t0+c[1]-1e-6);if(i<0)i=CUT.length-1;const c=CUT[i],t=time-c.t0,n=c[0];const o=live[n]||(live[n]=S[n]());
 SH=0;FL=0;ZB=0;SL=0;INV=0;o.up(t,c[1]);shakeCam(time);rp.scene=o.s;comp.render();
 X.setTransform(1,0,0,1,0,0);X.globalAlpha=1;X.filter='contrast(1.10) saturate(1.16)';X.drawImage(R.domElement,0,0);X.filter='none';if(ZB>0){X.save();for(let z=1;z<=6;z++){const m=1+z*.028*ZB;X.globalAlpha=.34*cl(ZB*1.6)/Math.sqrt(z);X.drawImage(R.domElement,(1-m)*C.width/2,(1-m)*C.height*.45,C.width*m,C.height*m)}X.restore()}
 X.setTransform(Q,0,0,Q,0,0);
 if(SL>0){const g=rng(Math.floor(time*24)+7);X.fillStyle='#fff';for(let z=0;z<46;z++){const a=g()*6.28,r0=620+g()*420,w=.004+g()*.011;X.globalAlpha=SL*(.35+g()*.5);X.beginPath();X.moveTo(W/2+cos(a)*r0,H*.44+sin(a)*r0*1.25);X.lineTo(W/2+cos(a-w)*2200,H*.44+sin(a-w)*2200);X.lineTo(W/2+cos(a+w)*2200,H*.44+sin(a+w)*2200);X.fill()}X.globalAlpha=1}
 if(INV){X.globalCompositeOperation='difference';X.fillStyle='#fff';X.fillRect(0,0,W,H);X.globalCompositeOperation='source-over'}
 const g=X.createRadialGradient(W/2,H/2,H*.32,W/2,H/2,H*.64);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,'rgba(0,0,10,.5)');X.fillStyle=g;X.fillRect(0,0,W,H);
 if(FL>0){X.fillStyle=`rgba(235,248,255,${cl(FL)})`;X.fillRect(0,0,W,H)}
 TX[n]&&TX[n](t,c[1]);subs();
 const f=time<.12?1-time/.12:time>DUR-.3?1-(DUR-time)/.3:0;if(f>0){X.fillStyle=`rgba(0,0,0,${cl(f)})`;X.fillRect(0,0,W,H)}};
window.grab=(t,q=.93)=>{draw(t);return C.toDataURL('image/jpeg',q).slice(23)};
if(typeof cover==='function')window.cover=cover;
await PIC.decode();await Promise.all([...MODELS.map(load),...['Tammudu','Bowl'].map(f=>document.fonts.load('800 40px '+f,'aతె')),document.fonts.load('400 40px Bowl'),document.fonts.load('700 40px Barlow')]);
window.READY=1;

// ---------- type
function T(str,y,size,font,fill,o={}){X.save();X.translate(W/2+(o.x||0),y);X.rotate(o.rot||0);const k=o.k??1;X.scale(k,k);X.globalAlpha=o.a??1;X.font=`${o.w||800} ${size}px ${font}`;X.textAlign='center';X.textBaseline='middle';X.lineJoin='round';const mw=o.max||960,w=X.measureText(str).width;if(w>mw)X.scale(mw/w,mw/w);
 X.shadowColor='rgba(0,0,0,.55)';X.shadowBlur=26;X.lineWidth=o.lw??size*.16;X.strokeStyle=o.st||'#0a1030';X.strokeText(str,0,0);X.shadowBlur=0;X.fillStyle=fill;X.fillText(str,0,0);X.restore()}
const TE='Tammudu',pop=(t,a,b)=>t<a||t>b?null:{k:mix(1.7,1,out((t-a)/.18))*(1+.012*(t-a)),a:cl((t-a)/.08)*cl((b-t)/.12)};
const cap=(s,t,a,b,o={})=>{const p=pop(t,a,b);p&&T(s,o.y||1440,o.size||112,TE,o.c||'#fff',{...p,...o})};
const nm=(s,sub,f,c,st,t,size=150)=>{const p=pop(t,.12,9);if(!p)return;T(s,1400,size,f,c,{...p,w:400,st,rot:-.045});sub&&T(sub,1530,70,TE,'#fff',{...p,w:700,st:'#0a1030'})};

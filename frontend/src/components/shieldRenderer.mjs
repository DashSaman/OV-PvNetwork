// A small perspective renderer for the login crest. Coordinates are in model
// space. The shield has a convex front, a beveled metal rim and a recessed lock.
const tau = Math.PI * 2;
const gold = ['#7c3d0c', '#ce7b18', '#ffbd47', '#ffdf91', '#fff6db'];
const outline = [[0,-129],[34,-111],[75,-97],[118,-89],[116,-46],[111,-5],
  [101,36],[83,73],[57,105],[29,132],[0,153]];
const edge = [...outline, ...outline.slice(1,-1).reverse().map(([x,y]) => [-x,y])];
const profile = (scale, z) => edge.map(([x,y]) => [x * scale,y * scale,z]);
const ring = (a, r, z = 0) => {
  const x = r * Math.cos(a), y = r * .285 * Math.sin(a);
  return [x * .948 + y * .318, 24 - x * .318 + y * .948, r * .94 * Math.sin(a) + z];
};
const key = (s, depth) => {
  const points = [];
  for (let i=0; i<=48; i++) {
    const a=2.06 + (tau - .98) * i/48;
    points.push([s * 31 * Math.cos(a), s * (31 * Math.sin(a)-19), depth]);
  }
  return [...points,[24*s,63*s,depth],[-24*s,63*s,depth]];
};

export function mountShield(canvas, host) {
  const ctx=canvas.getContext('2d');
  if (!ctx || !window.ResizeObserver) return;
  const scrollParent=host.closest('main');
  let frame=0, yaw=-.13, pitch=.045, pending=false;
  const draw=() => {
    frame=0;
    const size=Math.round(Math.min(850, host.clientWidth * Math.min(1.75, window.devicePixelRatio || 1)));
    if (!size) return;
    if (canvas.width!==size) canvas.width=canvas.height=size;
    ctx.setTransform(size/480,0,0,size/480,0,0);
    ctx.clearRect(0,0,480,480);
    const cy=Math.cos(yaw), sy=Math.sin(yaw), cx=Math.cos(pitch), sx=Math.sin(pitch);
    function project([x,y,z]) {
      const dz=z*cy-x*sy;
      const ratio=960/(960-dz*cx-y*sx);
      return [240+(x*cy+z*sy)*ratio,229+(y*cx-dz*sx)*ratio];
    }
    function gradient(x1,y1,x2,y2,colors) {
      const g=ctx.createLinearGradient(x1,y1,x2,y2);
      colors.forEach((v,i)=>g.addColorStop(i/(colors.length-1),v));
      return g;
    }
    function paint(points,fill,stroke,width=1,closed=true) {
      ctx.beginPath();
      points.forEach((p,i)=>{
        const [x,y]=project(p);
        if (!i) ctx.moveTo(x,y); else ctx.lineTo(x,y);
      });
      if (closed) ctx.closePath();
      if (fill) {ctx.fillStyle=fill;ctx.fill();}
      if (stroke) {ctx.strokeStyle=stroke;ctx.lineWidth=width;ctx.stroke();}
    }
    function bevel(outside,inside,base) {
      outside.forEach((a,i)=>{
        const j=(i+1)%outside.length;
        const b=outside[j];
        const angle=Math.atan2(b[1]-a[1],b[0]-a[0]);
        const light=.5+.3*Math.cos(angle+.65+yaw*2)+.2*Math.cos(angle*4+pitch*4-yaw*3);
        const shade=gold[Math.max(0,Math.min(4,Math.round(light*4)+base))];
        paint([a,b,inside[j],inside[i]],shade,shade,.6);
      });
    }
    const shift=yaw*110+pitch*56;
    const metal=gradient(125+shift,120,350+shift,330,['#9a570c','#ffc75e','#fff3bf','#d38b22','#7e4209','#efaa36','#fff6cd','#b16916']);
    const wire=gradient(15,210,455,278,['#8b4e14','#ffcf69','#fff7cd','#dc8f22','#a96118','#fff0ad']);
    const arc=(front)=>{
      for (const [radius,weight] of [[191,2.1],[183,.65],[202,.55]]) {
        const points=Array.from({length:89},(_,i)=>ring((front?0:Math.PI)+Math.PI*i/88,radius));
        paint(points,null,wire,weight,false);
      }
    };
    ctx.lineJoin='round';
    arc(false);
    const back=profile(1,-14), rim=profile(1,10), inset=profile(.92,18), face=profile(.885,12);
    paint(back,'#6f3b10',metal,2);
    bevel(back,rim,-2);
    paint(rim,metal,'#ffecaa',1);
    bevel(rim,profile(.977,16),0);
    bevel(inset,face,-1);
    paint(face,gradient(140+shift,90,305+shift,375,['#76522a','#2a221c','#181613','#221a11','#513619']),'#805421',1);
    // Each face meets at the raised central ridge. Reflections follow yaw.
    const facet=[face[0],[0,0,33],face[10],...face.slice(11)];
    paint(facet,gradient(185+shift,105,227+shift,336,['#fff0c51f','#e3ad5810','#150f0855']));
    for (const [s,z,opacity] of [[.84,16,.6],[.812,17,.22]]) {
      ctx.globalAlpha=opacity;paint(profile(s,z),null,metal,1);ctx.globalAlpha=1;
    }
    paint([[0,-103,17],[0,-60,28]],null,'#ffdc923d',1,false);
    paint([[0,79,27],[0,123,17]],null,'#ffdc923d',1,false);
    const outer=key(1,32),inner=key(.81,35);
    paint(outer,metal,'#ffdf95',1.2);
    bevel(outer,inner,0);
    paint(inner,'#080708','#592c08',2);
    for(const n of [-1,0,1]) {
      const points=Array.from({length:10},(_,i)=>{
        const a=i*tau/10-Math.PI/2,r=(i%2?.46:1)*(n?12:17);
        return [n*46+Math.cos(a)*r,-162+Math.abs(n)*18+Math.sin(a)*r,5];
      });
      paint(points,gradient(215+n*46,50,239+n*46,87,['#fcaf38','#fff4bd','#c37719']),'#ffd98b',.65);
    }
    arc(true);
    for (const a of [.58,2.63,3.54,5.62]) {
      const [x,y]=project(ring(a,191));
      const glow=ctx.createRadialGradient(x,y,0,x,y,14);
      glow.addColorStop(0,'#fffada');glow.addColorStop(.21,'#ffd57b');glow.addColorStop(1,'#ff970000');
      ctx.fillStyle=glow;ctx.fillRect(x-14,y-14,28,28);
    }
    canvas.hidden=false;
  };
  const schedule=()=>{if (!frame) frame=requestAnimationFrame(draw);};
  const move=e=>{
    if (e.pointerType==='touch') return;
    const b=host.getBoundingClientRect();
    yaw=(e.clientX-b.left)/b.width*.48-.24;
    pitch=.19-(e.clientY-b.top)/b.height*.38;
    pending=true;
    schedule();
  };
  const reset=()=>{
    if (!pending) return;
    pending=false;yaw=-.13;pitch=.045;schedule();
  };
  const scroll=()=>{
    if (!scrollParent.scrollHeight || pending) return;
    pitch=.045+Math.min(.18,scrollParent.scrollTop/1500);
    schedule();
  };
  const observer=new ResizeObserver(schedule);
  observer.observe(host);
  host.addEventListener('pointermove',move,{passive:true});
  host.addEventListener('pointerleave',reset);
  scrollParent.addEventListener('scroll',scroll,{passive:true});
  schedule();
  return ()=>{
    observer.disconnect();
    cancelAnimationFrame(frame);
    host.removeEventListener('pointermove',move);
    host.removeEventListener('pointerleave',reset);
    scrollParent.removeEventListener('scroll',scroll);
  };
}

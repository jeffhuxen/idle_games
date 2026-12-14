// Timberline. Use separate layers for static and moving artwork when available.
function drawMine(ctx, t) {
  drawMineStatic(ctx)
  drawMineMotion(ctx, t)
}

function drawMineStatic(ctx) {
  renderMine(ctx, 0, false)
}

function drawMineMotion(ctx, t) {
  renderMine(ctx, t, true)
}

function renderMine(ctx, t, moving) {
  const ink = '#21243b', shadow = '#432939', oak = '#874039', cedar = '#bd623c',
    pine = '#df8b4e', sun = '#ffcb75', cream = '#fff1b2', iron = '#46516a',
    steel = '#8291a0', silver = '#d0d6c2', moss = '#447246', lime = '#a7c853';
  let seed = 392;
  const rand = n => (seed = seed * 16807 % 2147483647) % n;
  function box(x, y, w, h, color) {
    ctx.fillStyle = color;
    ctx.fillRect(Math.round(x), Math.round(y), w, h);
  }
  function line(x, y, endX, endY, color, size = 1) {
    const n = Math.max(Math.abs(endX-x), Math.abs(endY-y), 1);
    for (let i = 0; i <= n; i++)
      box(x+(endX-x)*i/n, y+(endY-y)*i/n, size, size, color);
  }
  function disk(x, y, r, color) {
    for (let j = -r; j <= r; j++) {
      const w = Math.floor(Math.sqrt(r*r+r*.6-j*j));
      box(x-w, y+j, w*2+1, 1, color);
    }
  }
  function polygon(color, ...coords) {
    const ys = coords.filter((_, i) => i%2);
    for(let y = Math.min(...ys); y < Math.max(...ys); y++) {
      const cuts = [];
      for(let i = 0; i < coords.length; i += 2) {
        const j = (i+2)%coords.length, a = coords[i+1], b = coords[j+1];
        if ((a <= y) !== (b <= y))
          cuts.push(Math.round(coords[i]+(coords[j]-coords[i])*(y-a)/(b-a)));
      }
      cuts.sort((a,b) => a-b);
      for(let i = 0; i < cuts.length; i += 2)
        box(cuts[i], y, cuts[i+1]-cuts[i], 1, color);
    }
  }

  function fir(x, y, h, far = false) {
    const colors = far ? ['#23465a','#285d61','#367771','#509278'] :
      ['#1d384c','#1f5451','#287258','#4c9557','#81b856'];
    box(x-1, y-h+5, 3, h-5, shadow);
    box(x-1, y-9, 1, 9, cedar);
    for(let i = 4; i >= 0; i--) {
      const w = Math.floor(h*(.11+i*.033));
      const top = y-h+Math.round(h*.146*i), bottom = top+Math.round(h*.31);
      for (const s of [-1,1]) {
        for(let j = 0; j <= w; j++) {
          const a = j/w;
          const edge = Math.round(top + a**.91*(bottom-top) - rand(3));
          const len = Math.max(1, Math.round((1-a)*h*.25)+2+rand(3));
          box(x+j*s, edge, 1, len, colors[0]);
          if(len > 2) box(x+j*s, edge, 1, Math.round(len*.74), colors[s<0?2:1]);
          if(len > 4 && (s<0 || rand(4)===1)) box(x+j*s, edge, 1, rand(3)+1, colors[3]);
          if(!far && s<0 && !rand(3)) box(x+j*s, edge-1, 1, 2, colors[4]);
        }
      }
    }
  }
  function bush(x, y, r) {
    for(let i = 0; i < 7; i++) {
      const a = x-r+rand(2*r), b = y-rand(r);
      disk(a,b,r,'#244847');
      disk(a-1,b-2,r-1,moss);
      disk(a-2,b-3,r-2,'#75a23e');
      box(a-3,b-r-1,3,1,lime);
    }
  }
  function bluff() {
    polygon('#354058',0,133, 28,137, 51,147, 76,155, 82,174, 91,187, 95,218, 0,218);
    // Each ledge has a broken sunlit rim and a cooler, fractured vertical face.
    const strata = [
      ['#46516a','#626a7a','#899099','#bbb39e'],
      ['#51576b','#777281','#a8938c','#d0ba99'],
      ['#40465e','#5f5c70','#877c82','#aca095']
    ];
    for(let row = 0; row < 5; row++) {
      let x = -rand(15);
      while(x < 64+row*6) {
        const w = 10+rand(13), h = 15+rand(11);
        const y = 132+row*15+Math.round((x+9)*.29)+rand(6);
        const p = strata[rand(3)];
        polygon('#32384f',x-3,y+9,x+4,y-2,x+w-3,y-2,x+w+3,y+4,x+w+5,y+h,x,y+h);
        polygon(p[0],x-2,y+9,x+5,y-1,x+w-4,y-1,x+w+2,y+5,x+w+3,y+h-3,x+2,y+h);
        polygon(p[1],x-2,y+9,x+5,y-1,x+w-4,y-1,x+w-8,y+11,x+1,y+h-4);
        polygon(p[2],x-2,y+8,x+5,y-1,x+w-4,y-1,x+w,y+3,x+7,y+4);
        line(x+4,y,x+rand(w-7)+5,y-1,p[3]);
        line(x+3,y+7,x+1,y+14,p[2]);
        line(x+w-5,y+5,x+w-7,y+10,p[0]);
        for(let j = 0; j < 5; j++)
          box(x+rand(w),y+rand(h-6)+3,1+rand(3),1,p[rand(3)]);
        if(!row || rand(5)===1) {
          for(let j = 0; j < w; j++) {
            const top = y-3+Math.round(Math.abs(j-w*.44)*.36)-rand(3);
            box(x+j,top,1,rand(5)+3,moss);
            box(x+j,top,1,2,'#7ba63e');
            if(rand(4)) box(x+j,top,1,1,lime);
          }
        }
        x += w;
      }
    }
  }

  function beam(x, y, w, h) {
    box(x,y,w,h,ink);
    box(x+1,y+1,w-2,h-2,oak);
    if(h>w) {
      box(x+1,y+1,2,h-2,cedar);
      box(x+1,y+2,1,h-6,pine);
      for (let j = y+5; j < y+h-3; j+=6) box(x+3,j,1,rand(4)+1,shadow);
    } else {
      box(x+1,y+1,w-2,2,cedar);
      box(x+1,y+1,w-3,1,pine);
      for(let j = x+2; j < x+w-3; j+=4) box(j,y+3,rand(4)+1,1,shadow);
    }
  }
  function lamp(x,y) {
    box(x-2,y-1,5,7,ink);
    box(x,y-3,1,3,iron);
    box(x-3,y,7,1,pine);
    box(x-1,y+1,3,4,'#ff942d');
    box(x-1,y+1,2,3,'#ffffac');
  }
  function entrance() {
    polygon(ink,13,215,13,177,23,165,59,165,70,177,70,215);
    polygon('#14182a',20,215,20,182,29,174,54,174,63,182,63,215);
    for(let i=0;i<3;i++) {
      const a = 19+i*5, b = 62-i*5, y = 173+i*5;
      for (const x of [a,b]) {
        box(x,y,2,212-y,i ? shadow : oak);
        line(x,y+12,x+(x>41?-7:7),y+4,shadow,2);
      }
      box(a,y,b-a,3,shadow);
    }
    polygon('#5d3940',15,216,35,207,49,207,72,216);
    for (const x of [13,62]) {
      beam(x,173,7,42);
      for(const y of [179,204]) {
        box(x-1,y,9,4,ink);
        box(x,y,7,3,iron);
        box(x,y,7,1,steel);
        box(x+3,y+1,1,1,silver);
      }
      box(x-2,210,11,5,iron);
      box(x-2,210,11,1,steel);
      box(x-1,211,3,3,steel);
      lamp(x+3,187);
    }
    for(const s of [-1,1]) {
      const x = 40+s*21;
      line(x,188,x-s*13,175,ink,4);
      line(x,186,x-s*12,174,oak,3);
      line(x,186,x-s*12,174,pine);
    }
    beam(9,168,64,8);
    beam(11,164,60,5);
    for(const x of [14,65]) {
      box(x,165,4,10,iron);
      box(x,165,1,9,steel);
      box(x+2,167,1,1,silver);
      box(x+2,172,1,1,silver);
    }
    // Crossed picks, raised above the lintel.
    disk(41,168,11,ink);
    disk(41,168,10,sun);
    disk(41,168,9,oak);
    disk(41,169,8,shadow);
    for(const s of [-1,1]) {
      line(41+4*s,164,41-5*s,173,pine,2);
      line(41+4*s,164,41-5*s,173,sun);
      line(41+s,162,41+6*s,167,silver,2);
      line(41+s,162,41+6*s,167,cream);
      box(41+6*s,167,1,3,steel);
      box(41+s-1,162,3,1,cream);
    }
    // Loaded tipper cart in front of the mine.
    for(let i=0;i<18;i++) {
      const x=47+rand(19), y=201+Math.round(Math.abs(x-56)/3)-rand(4);
      disk(x,y,2,ink);
      box(x-1,y-2,2,1,steel);
    }
    for(const x of [50,62]) {
      disk(x,212,3,ink);
      disk(x,212,2,iron);
      box(x-1,211,2,2,steel);
    }
    polygon(ink,43,201,70,201,66,211,47,211);
    polygon(iron,45,202,68,202,65,209,48,209);
    box(43,201,27,1,steel);
    box(46,203,20,1,steel);
    for(const x of [49,55,62]) box(x,204,2,5,ink);
    box(55,204,1,5,steel);
  }
  function tower() {
    for(const [a,b] of [[132,151],[152,172],[173,194],[195,214]]) {
      line(85,a,108,b,shadow,3);
      line(85,a,108,b,cedar);
      line(108,a,85,b,shadow,3);
      line(108,a,85,b,pine);
      beam(82,b-3,32,5);
    }
    for(const x of [83,107]) beam(x,132,6,83);
    beam(79,145,38,6);
    for(let y=157;y<210;y+=4) box(95,y,6,1,pine);
    for(const x of [94,101]) box(x,155,1,56,shadow);
    beam(82,128,32,5);
    box(80,127,36,2,shadow);
    box(80,126,36,1,sun);
    line(0,96,99,131,ink);
    line(0,98,99,133,iron);
    line(104,132,136,155,ink);
    disk(97,139,10,ink);
    disk(97,139,9,cedar);
    disk(97,139,8,shadow);
    disk(97,139,7,iron);
  }
  function windowPane(x, y) {
    box(x-1,y-1,10,12,shadow);
    box(x,y,8,10,ink);
    box(x+1,y+1,6,8,'#ffab48');
    box(x+1,y+2,5,6,'#fff199');
    box(x+1,y+7,6,2,pine);
    box(x+3,y,1,10,shadow);
    box(x,y+4,8,1,shadow);
    box(x-2,y+10,12,1,sun);
    box(x-2,y+11,12,1,oak);
  }
  function chimney(x, y) {
    box(x,y,9,29,ink);
    box(x+1,y+2,7,26,oak);
    box(x+1,y+2,3,26,cedar);
    for(let i=3;i<28;i+=3) box(x+1+rand(2),y+i,4,1,pine);
    box(x-1,y,11,4,shadow);
    box(x-1,y,11,1,iron);
    box(x,y+1,6,2,cedar);
  }
  function cottage(x,y,w,h) {
    const end=x+w, peak=x+15, eaves=y+15;
    box(x,eaves,w,h,shadow);
    box(x+1,eaves,28,h-1,'#f2ca87');
    box(x+30,eaves,w-31,h-2,cedar);
    for(let j=0;j<h-4;j+=4) {
      box(x+30,eaves+j,w-31,1,oak);
      box(x+1,eaves+j,28,1,'#dca16c');
    }
    for(const a of [x,x+28,end-3]) {
      box(a,eaves,3,h,shadow);
      box(a,eaves,1,h,oak);
    }
    box(x,eaves+1,w,4,oak);
    box(x,eaves+4,28,1,'#c58356');
    box(x+30,eaves+2,w-30,3,shadow);
    for(let i=x+34;i<end-8;i+=12) windowPane(i,eaves+7);
    windowPane(x+5,eaves+7);
    windowPane(x+17,eaves+7);
    if(h>30) {
      beam(x-1,eaves+20,w+2,5);
      box(x+8,eaves+25,15,h-25,shadow);
      box(x+10,eaves+26,11,h-27,ink);
      lamp(x+25,eaves+28);
      windowPane(x+34,eaves+27);
    }
    polygon(shadow,x-5,eaves+3,peak-1,y-3,end-14,y-3,end+6,eaves+2,x-5,eaves+3);
    polygon('#ffdda0',x,eaves+1,peak,y,peak+15,eaves+1);
    for(let j=0;j<15;j+=3) {
      const a=peak+j, b=end-14+j;
      box(a,y+j,b-a+3,3,'#b4372e');
      box(a,y+j,b-a+1,2,'#e6572d');
      for(let i=a+rand(5);i<b;i+=5) {
        box(i,y+j,3,1,'#ff8b41');
        box(i+2,y+j+2,2,1,oak);
      }
    }
    box(peak-1,y-2,w-27,2,'#ff9750');
    box(peak,y-2,w-28,1,sun);
    box(x-4,eaves,w+9,2,shadow);
    line(x-4,eaves,peak-1,y-2,shadow,3);
    line(peak,y-2,x+32,eaves,shadow,3);
    line(x-4,eaves,peak-1,y-2,sun);
    line(peak+1,y-2,x+33,eaves,pine);
    box(peak-3,y+7,7,8,shadow);
    for(let j=0;j<3;j++) box(peak-2,y+8+j*2,5,1,cedar);
    box(x,eaves+h-3,w,3,iron);
    for(let i=x;i<end-4;i+=5) box(i,eaves+h-3,4,1,steel);
  }
  function crate(x,y) {
    box(x,y,12,11,shadow);
    box(x+1,y+1,10,9,oak);
    for(let i=1;i<11;i+=3) box(x+i,y+1,2,8,cedar);
    box(x+1,y+1,10,1,sun);
    box(x+1,y+9,10,1,pine);
    box(x+1,y+2,1,7,pine);
    line(x+2,y+8,x+9,y+2,pine);
  }
  function paint() {
    for(let x=6;x<218;x+=7+rand(6)) fir(x,201,24+rand(28),true);
    fir(14,147,54);
    fir(34,161,49);
    fir(53,158,35);
    fir(77,185,46);
    fir(120,181,48);
    fir(166,195,61);
    fir(202,209,48);
    fir(216,213,35);
    fir(225,217,20);
    tower();
    bluff();
    box(0,208,215,14,'#795245');
    polygon('#cb8d57',0,212,206,212,219,221,0,221);
    for(let i=0;i<160;i++)
      box(rand(210),213+rand(7),rand(4)+1,1,[sun,pine,oak,cedar][rand(4)]);
    entrance();
    chimney(148,133);
    cottage(110,154,60,45);
    chimney(186,156);
    cottage(163,173,42,27);
    for(const x of [2,7,79,106,203,211,220]) bush(x,213,5);
    for(const x of [83,95,177]) crate(x,205);
    crate(90,194);
    for(let x=0;x<232;x++) {
      const h = rand(3)+(x>209?2:0);
      box(x,220-h,1,h+2,moss);
      box(x,220-h,1,1+rand(2),lime);
      if(x>213 && rand(2)) box(x,215-rand(3),1,1,sun);
    }
  }
  function smoke(x,y,t) {
    for(let i=0;i<5;i++) {
      const d = ((t*.25+i*.2)%1);
      const a = x+d*d*19+Math.sin(d*15+t*Math.PI/4)*1.7;
      const b = y-3-d*30;
      const r = Math.round(2+d*5);
      ctx.globalAlpha = .76*(1-d);
      disk(a,b,r,'#e7d9cf');
      disk(a-1,b-2,r,'#fff3df');
    }
    ctx.globalAlpha = 1;
  }
  ctx.save();
  if (!moving) {
    paint();
  } else {
    for(let i = 0; i<8; i++) {
      const angle = t*Math.PI/8+i*Math.PI/4;
      line(97,139,Math.round(97+7*Math.cos(angle)),Math.round(139+7*Math.sin(angle)),pine);
    }
    disk(97,139,3,shadow);
    disk(97,139,2,sun);
    disk(97,139,1,iron);
    smoke(152,133,t);
    smoke(190,156,t+2);
  }
  ctx.restore();
}

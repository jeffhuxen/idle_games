// The harbor is painted back to front in the same pixel grid as the railway.
function drawPort(g,t,golden=false) {
  // Bake an exact eight-second cycle.
  const phase = Math.PI / 4;
  const ink = '#21243b', iron = '#303751', navy = '#405273', steel = '#637fa0';
  const ivory = '#fff7d5', cloud = '#e5e6cc', cool = '#9eb8be', sea = '#59b5c9';
  const brick = '#973836', red = '#da4530', coral = '#ff7650';
  const rust = '#934428', orange = '#cc6b2d', gold = '#f7ac34', sun = '#ffdf74';
  const timber = '#774234', oak = '#b96b37', pine = '#e8a254';
  const colors = [
    [brick, red, coral],
    ['#285776', '#357e9b', '#6ecbd6'],
    [rust, gold, sun],
    ['#305566','#3d9186','#77c0a0']
  ];

  // Inclusive endpoints for lines, integer coordinates throughout.
  function rect(c,x,y,w,h) {
    g.fillStyle = c;
    g.fillRect(x,y,w,h);
  }
  function box(c,x,y,w,h,edge=ink) {
    rect(edge,x,y,w,h);
    rect(c,x+1,y+1,w-2,h-2);
  }
  function line(c,x,y,u,v) {
    const steps = Math.max(Math.abs(u-x),Math.abs(v-y),1);
    g.fillStyle = c;
    for(let i=0;i<=steps;i++)
      g.fillRect(x+Math.round((u-x)*i/steps), y+Math.round((v-y)*i/steps),1,1);
  }
  function flag(x,y,t) {
    for(let i=0;i<12;i++) {
      const dy = Math.round(Math.sin(i*.61-t*phase*6));
      rect(brick,x+i,y+dy,1,5);
      rect(i<5?red:coral,x+i,y+dy,1,4);
      if(i<7) rect(ivory,x+i,y+dy+1,1,1);
    }
  }
  function container(x,y,w,h,n) {
    const [dark,body,light] = colors[n];
    box(dark,x,y,w,h);
    rect(body,x+1,y+1,w-5,h-3);
    rect(light,x+1,y+1,w-2,1);
    for(let i=3;i<w-5;i+=3) {
      rect(dark,x+i,y+3,1,h-6);
      rect(light,x+i+1,y+3,1,h-6);
    }
    rect(ink,x+w-5,y+2,1,h-3);
    rect(body,x+w-3,y+3,1,h-5);
    rect(cloud,x+w-9,y+3,3,2);
  }
  function crate(x,y,n) {
    box(timber,x,y,n,n);
    rect(oak,x+2,y+2,n-4,n-4);
    rect(pine,x+1,y+1,n-2,2);
    rect(pine,x+1,y+2,2,n-3);
    line(timber,x+3,y+4,x+n-4,y+n-3);
    line(pine,x+3,y+3,x+n-4,y+n-4);
    line(timber,x+3,y+n-3,x+n-4,y+4);
    line(pine,x+3,y+n-4,x+n-4,y+3);
    rect(pine,x+n-3,y+3,1,n-4);
    rect(pine,x+2,y+n-3,n-4,1);
    rect(ivory,x+1,y+1,2,1);
  }

  function lighthouse(t) {
    // Limestone tower with two broad bands of vermilion paint.
    for(let y=139;y<=184;y++) {
      const r=7+Math.floor((y-138)/8);
      const band=y>=148 && y<157 || y>=168 && y<178;
      rect(iron,608-r,y,2*r+1,1);
      rect(band?brick:cool,609-r,y,2*r-1,1);
      rect(band?red:cloud,609-r,y,r+3,1);
      rect(band?coral:ivory,609-r,y,r-3,1);
    }
    for(const y of [143,160,176]) {
      box(iron,605,y,4,6,cool);
      rect(sea,606,y+1,1,2);
      rect(ivory,605,y+5,4,1);
    }
    rect(cool,599,159,3,1);
    rect(cloud,615,166,2,1);
    rect(red,616,171,2,1);
    rect(ivory,611,146,3,1);
    rect(iron,607,116,2,9);
    rect(brick,606,115,4,3);
    rect(coral,606,115,2,2);
    for(let i=0;i<6;i++) {
      rect(ink,606-i,119+i,5+i*2,1);
      rect(brick,607-i,119+i,3+i*2,1);
      rect(red,607-i,119+i,2+i,1);
    }
    rect(ink,599,125,19,2);
    box(gold,601,126,15,10);
    rect(orange,611,127,4,8);
    rect(sun,603,128,8,6);
    rect(ivory,605+Math.round(2*Math.sin(t*phase*3)),127,3,7);
    for(const x of [602,606,611,614]) rect(iron,x,127,1,9);
    rect(iron,596,132,25,1);
    for(let i=0;i<=6;i++) rect(iron,596+i*4,133,1,4);
    box(steel,595,136,27,3);
    rect(iron,599,139,19,2);
    rect(navy,601,141,15,1);

    // Keeper's cottage and a low rocky breakwater.
    box(cool,619,166,25,19,iron);
    rect(ivory,621,166,13,16);
    for(let i=0;i<9;i++) {
      rect(iron,626-i,157+i,16+i,1);
      rect(i<6?red:brick,627-i,157+i,15+i,1);
      rect(coral,627-i,157+i,3,1);
    }
    rect(iron,615,166,25,2);
    box(iron,625,171,5,7,brick);
    rect(sea,626,172,3,2);
    box(iron,635,171,5,7,brick);
    for(const [x,y] of [[583,180],[588,176],[594,179],[616,179],[630,180],[636,177]]) {
      rect('#28605a',x,y+2,9,8);
      rect('#428556',x+2,y,6,6);
      rect('#96bc56',x+2,y,4,2);
    }
    for(let i=0;i<10;i++) {
      const x=576+i*7, y=184-(i*11%7);
      rect(navy,x,y+3,11,187-y);
      rect(steel,x+2,y,7,7);
      rect(cool,x+2,y,4,2);
      rect(iron,x+6,y+6,3,3);
      rect(cloud,x-2,y+9,6,1);
    }
  }

  function ship(t) {
    // Paired steam puffs from the funnel.
    g.save();
    for(let i=0;i<6;i++) {
      const f=(t*.25+i/6)%1;
      const x=488-Math.round(31*f*f+6*f), y=137-Math.round(26*f);
      const r=2+Math.floor(6*f);
      g.globalAlpha=(1-f)*.72;
      rect('#e3ddd1',x-r,y-r+2,2*r,r+2);
      rect(ivory,x-r+2,y-r,2*r-3,r+2);
    }
    g.restore();
    g.save();
    g.translate(0,Math.round(.75*Math.sin(t*phase*2)));
    // Rigging and bow mast.
    line(navy,411,178,430,151);
    line(navy,430,153,470,160);
    line(navy,430,154,448,178);
    rect(iron,429,148,2,33);
    rect(ink,426,155,8,1);
    rect(gold,429,147,2,2);
    flag(431,149,t);
    // Bridge, radio mast and funnel.
    box(golden?rust:brick,482,138,14,24);
    rect(golden?gold:red,483,142,8,15);
    rect(golden?sun:coral,483,142,2,14);
    rect(iron,481,138,16,5);
    rect(steel,483,139,9,1);
    rect(ivory,483,147,12,3);
    rect(cool,491,147,4,3);
    rect(iron,469,137,2,18);
    rect(iron,464,143,13,1);
    rect(iron,467,139,7,1);
    rect(iron,462,146,2,8);
    rect(iron,476,145,2,7);
    rect(gold,469,136,2,2);
    box(golden?gold:cool,464,154,32,29);
    rect(ivory,465,155,20,25);
    for(const y of [152,162,172]) {
      const width = y===152?24:39;
      box(golden?gold:cool,459,y,width,9);
      rect(ivory,460,y+1,19,7);
      rect(golden?sun:steel,458,y-2,width+2,2);
      rect(iron,457,y-1,width+4,1);
      for(let i=0;i<(y===152?4:7);i++) {
        rect(iron,462+5*i,y+2,3,4);
        rect(sea,462+5*i,y+2,3,1);
      }
      rect(navy,459+width-4,y+1,2,6);
    }
    container(421,170,20,12,2);
    container(439,170,21,12,golden?2:0);
    container(440,161,18,10,golden?2:1);
    container(496,169,20,12,golden?2:1);
    container(515,169,15,12,golden?2:0);

    // The bow flares out above the waterline.
    for(let y=179;y<=201;y++) {
      const x=403+Math.max(0,Math.floor((y-181)*.58));
      const end=532-Math.max(0,Math.floor((y-190)*.8));
      rect(ink,x,y,end-x,1);
      rect(golden?(y<195?gold:rust):(y<195?iron:brick),x+1,y,end-x-2,1);
      rect(golden?(y<195?sun:orange):(y<195?navy:red),x+1,y,22-Math.floor((y-179)*.27),1);
    }
    rect(ink,403,176,19,4);
    rect(ivory,404,177,17,2);
    rect(ivory,421,180,110,2);
    rect(golden?sun:steel,423,182,106,1);
    rect(golden?orange:red,414,195,111,2);
    rect(golden?gold:coral,414,195,16,1);
    rect(iron,416,201,103,1);
    for(let x=433;x<523;x+=9) {
      rect(ink,x,185,4,4);
      rect(x%2 ? sun : cool,x+1,186,2,2);
    }
    rect(cool,415,182,6,2);
    rect(cool,417,180,2,10);
    rect(cool,414,188,8,2);
    rect(cool,413,186,2,2);
    rect(cool,421,186,2,2);
    if(golden) {
      rect(sun,428,192,98,1);
      for(let i=0;i<9;i++) {
        const x=411+i*13, y=168+(i*7)%27;
        const r=Math.round(1+2*Math.sin(t*phase*3+i*5));
        if(r>0) {
          rect(ivory,x-r,y,2*r+1,1);
          rect(ivory,x,y-r,1,2*r+1);
        }
      }
    }
    for(let i=0;i<7;i++){
      const x=413+i*13+Math.round(Math.sin(t*phase*3+i)*3);
      rect(i%2?cloud:sea,x,202+i%3,8+i,1);
    }
    g.restore();
  }

  // A lattice boom with alternating diagonal braces.
  function boom() {
    for(let x=505;x<=558;x++){
      const y=126+Math.round((x-505)*.58);
      rect(ink,x,y,1,3);
      rect(ink,x,y+9,1,3);
      rect(sun,x,y+1,1,1);
      rect(orange,x,y+10,1,1);
    }
    for(let i=0;i<7;i++) {
      const x=505+i*7, y=126+Math.round(i*7*.58);
      const a=i%2?9:2, b=i%2?6:13;
      line(rust,x,y+a,x+7,y+b);
      line(gold,x+1,y+a,x+8,y+b);
    }
    box(orange,503,125,9,10);
    rect(gold,504,126,7,4);
    box(iron,505,127,5,5,rust);
    rect(sun,507,129,1,1);
  }
  function crane(t) {
    const lift=Math.round(4*Math.sin(t*phase));
    line(iron,508,126,558,119);
    line(iron,528,141,558,119);
    line(iron,561,118,577,165);
    line(iron,562,118,569,162);
    // Suspended cargo with a two-part pulley.
    rect(iron,506,130,1,13+lift);
    rect(iron,509,130,1,13+lift);
    box(gold,505,141+lift,6,6);
    line(ink,507,146+lift,500,151+lift);
    line(ink,508,146+lift,516,151+lift);
    crate(500,150+lift,16);
    rect(iron,503,150+lift,1,16);
    rect(iron,512,150+lift,1,16);

    // Portal frame sits on steel wheels.
    for(let y=181;y<=213;y++){
      const d=Math.floor((y-181)/4);
      for(const x of [543-d,562+d]) {
        rect(ink,x,y,8,1);
        rect(orange,x+1,y,6,1);
        rect(gold,x+1,y,3,1);
      }
    }
    for(const x of [532,567]){
      box(navy,x,208,14,8);
      rect(gold,x+1,209,12,2);
      for(let i=0;i<3;i++)rect(ink,x+2+4*i,212,3,3);
    }
    box(orange,540,184,34,6);
    rect(gold,541,185,31,2);
    for(let i=0;i<7;i++)line(ink,542+i*4,188,544+i*4,185);

    // A-frame, machinery and glazed operator cab.
    for(let y=119;y<=166;y++) {
      const d=Math.floor((y-119)/6);
      rect(ink,557-d,y,5,1);
      rect(gold,558-d,y,2,1);
      rect(ink,559+d,y,5,1);
      rect(orange,560+d,y,2,1);
    }
    box(gold,556,117,9,7);
    rect(sun,557,118,6,1);
    rect(ink,559,119,3,3);
    rect(ink,560,113,2,4);
    rect(coral,560,112,2,2);
    boom();
    box(orange,543,161,33,20);
    rect(gold,544,162,22,17);
    rect(sun,544,162,22,2);
    box(steel,570,162,11,18);
    rect(navy,575,163,5,16);
    for(let y=166;y<178;y+=3)rect(rust,560,y,7,1);
    box(gold,540,156,18,23);
    rect(sun,541,157,15,2);
    box(iron,541,159,15,12,rust);
    for(const x of [542,547,552]){
      rect(sea,x,160,3,8);
      rect(cool,x,160,3,2);
      rect(navy,x,166,3,3);
    }
    rect(ink,538,155,21,2);
    rect(sun,539,155,18,1);
    rect(orange,541,175,15,2);
    box(iron,535,179,47,6);
    rect(gold,536,180,44,1);
    for(let x=538;x<=580;x+=7)rect(steel,x,182,2,1);
  }

  function quay(t) {
    rect(ink,442,215,198,7);
    rect(pine,443,216,197,2);
    rect(timber,443,218,197,2);
    for(let x=445;x<640;x+=11)rect(oak,x,216,2,3);
    container(586,186,32,15,1);
    container(617,186,28,15,2);
    container(606,171,31,15,0);
    container(579,200,32,16,0);
    container(610,200,31,16,3);
    crate(569,202,14);
    crate(558,204,12);
    crate(472,199,17);
    crate(488,199,17);
    crate(481,186,14);
    crate(465,204,12);
    for(const x of [449,526,598,634]){
      box(iron,x,207,8,10);
      rect(ink,x-1,207,10,3);
      rect(steel,x,207,7,1);
      rect(steel,x+1,210,2,4);
      rect(gold,x+1,213,6,2);
    }
    line(timber,429,190,440,205);
    line(timber,440,205,452,210);

    // A dockhand on patrol between the cargo and the bollard.
    const walk=Math.sin(t*phase*2);
    const x=515+Math.round(walk*7);
    const step=Math.round(Math.sin(t*phase*13));
    rect(iron,x-2,211,2,4);
    rect(iron,x+1+step,211,2,4);
    box(red,x-3,205,7,7);
    rect(ivory,x-2,208,5,1);
    box('#efa96a',x-3,200,7,6);
    rect(iron,x+(Math.cos(t*phase*2)>0?2:-2),202,1,2);
    rect(rust,x-4,200,9,2);
    rect(gold,x-3,198,7,3);
    rect(sun,x-2,198,3,1);
  }

  g.save();
  lighthouse(t);
  ship(t);
  crane(t);
  quay(t);
  g.restore();
}

// All measurements are in world pixels. Origin is the top left of the engine.
// A second draw call at the wrap seam must produce exactly the same sprite.
function drawTrain(ctx, frontX, railY, time, load, speed) {
  const ink = '#181a31', iron = '#323550', steel = '#586581', silver = '#99b1c9',
    white = '#fff7db', wine = '#85243a', red = '#da3431', flame = '#ff5539',
    rose = '#ff9871', bronze = '#b65b29', gold = '#ffb637', light = '#fff18c';

  ctx.save();
  ctx.translate(Math.round(frontX) - 61, Math.round(railY) - 39);
  const distance = 48 * time;
  const angle = distance / 6;
  const rect = (x, y, w, h, color) => {
    ctx.fillStyle = color;
    ctx.fillRect(x, y, w, h);
  };
  const dot = (x, y, color) => rect(x, y, 1, 1, color);
  function disc(x, y, radius, color) {
    for (let i = -radius; i <= radius; i++) {
      const dx = Math.floor(Math.sqrt((radius + 0.3) ** 2 - i * i));
      rect(x - dx, y + i, dx * 2 + 1, 1, color);
    }
  }
  function wheel(x) {
    disc(x, 35, 3, ink);
    disc(x, 35, 2, steel);
    disc(x, 35, 1, iron);
    dot(x, 35, white);
    dot(x + Math.round(2*Math.cos(distance/3)), 35 + Math.round(2*Math.sin(distance/3)), silver);
  }
  function driver(x) {
    disc(x, 32, 6, ink);
    disc(x, 32, 5, red);
    disc(x, 32, 4, ink);
    rect(x - 2, 27, 5, 1, rose);
    rect(x - 2, 38, 5, 1, steel);
    for (let i = 0; i < 8; i++) {
      const a = angle + i * Math.PI / 4;
      for (let r = 2; r <= 5; r++) {
        dot(x + Math.round(Math.cos(a)*r), 32 + Math.round(Math.sin(a)*r), flame);
      }
    }
    disc(x, 32, 2, wine);
    disc(x, 32, 1, gold);
    dot(x, 31, light);
  }

  // Each hopper fills individually, with a different silhouette of jagged ore.
  function ore(x, index, fraction) {
    if (fraction <= 0) return;
    const y = 16 - Math.ceil(7*fraction);
    for (let i = 0; i < 7; i++) {
      const variation = (i * 3 + index * 2) % 4;
      const a = x + 4 + i*4;
      const b = y + Math.abs(i - 3) + variation;
      if (b >= 18) continue;
      rect(a, b, 4, 18-b, ink);
      rect(a-1, b+1, 6, 18-b, ink);
      rect(a, b+1, 4, 3, iron);
      rect(a+1, b+1, 2, 1, variation ? silver : light);
      rect(a+2, b+2, 2, 1, variation ? steel : bronze);
    }
    for (let i = 0; i < 6; i++) {
      const a = x + 6 + i*4;
      const b = y + 3 + Math.abs(i - 3) + ((index+i) % 2);
      if (b >= 18) continue;
      rect(a-1, b, 5, 3, ink);
      rect(a, b+1, 3, 2, steel);
      rect(a, b+1, 2, 1, (i + index) % 2 ? gold : silver);
    }
  }

  for (let i = 0; i < 3; i++) {
    const x = -37 * (i+1);
    rect(x + 32, 30, 7, 3, ink);
    rect(x + 32, 30, 6, 1, steel);
    rect(x + 3, 30, 27, 4, ink);
    wheel(x + 6);
    wheel(x + 26);
    rect(x+1, 17, 31, 6, ink);
    ore(x, i, Math.min(1, load*3-i));
    rect(x, 18, 33, 4, ink);
    rect(x+1, 19, 31, 1, silver);
    rect(x+1, 20, 31, 1, steel);
    rect(x+1, 21, 31, 11, ink);
    for (let row = 0; row < 3; row++) {
      rect(x+2, 21+row*3, 29, 2, ['#ec9a45','#dd7636','#b6542b'][row]);
      rect(x+2, 23+row*3, 29, 1, '#773338');
    }
    for (const j of [3, 15, 27]) {
      rect(x+j, 19, 3, 12, iron);
      rect(x+j+1, 19, 2, 11, steel);
      dot(x+j+1, 20, white);
      dot(x+j+1, 28, silver);
    }
    rect(x+2, 30, 29, 1, steel);
    rect(x+11, 33, 11, 1, steel);
  }

  // Running board, firebox and pilot.
  rect(1, 22, 57, 6, ink);
  rect(1, 27, 54, 6, ink);
  rect(2, 23, 55, 1, gold);
  rect(2, 24, 55, 1, red);
  rect(2, 25, 55, 1, wine);
  wheel(46);
  wheel(54);
  for (let i = 0; i < 5; i++) {
    rect(55 + i, 27 + i*2, 3, 3, ink);
    rect(56 + i, 27 + i*2, 1, 2, flame);
  }
  rect(57, 36, 5, 2, ink);
  rect(58, 36, 3, 1, red);

  // Cab and roof.
  rect(2, 5, 19, 18, ink);
  rect(3, 7, 17, 15, red);
  rect(4, 7, 15, 13, flame);
  rect(3, 7, 17, 1, wine);
  rect(1, 3, 21, 4, ink);
  rect(0, 5, 23, 2, ink);
  rect(3, 2, 17, 2, ink);
  rect(3, 3, 17, 1, steel);
  rect(1, 5, 21, 1, red);
  rect(2, 5, 19, 1, flame);
  rect(4, 5, 5, 1, rose);
  rect(5, 8, 13, 11, wine);
  rect(6, 8, 11, 10, gold);
  rect(7, 9, 9, 8, ink);
  rect(8, 10, 8, 7, iron);
  rect(6, 17, 11, 1, light);
  rect(5, 20, 13, 1, gold);

  // Engineer.
  rect(9, 14, 4, 3, '#4581a0');
  rect(10, 12, 5, 3, '#ef8952');
  rect(11, 12, 4, 2, '#ffdb95');
  dot(13, 12, ink);
  dot(14, 14, iron);
  rect(9, 10, 5, 2, '#6198b5');
  rect(10, 10, 3, 1, silver);
  rect(9, 11, 6, 1, ink);
  rect(10, 15, 4, 1, red);
  rect(13, 16, 2, 2, '#ffdb95');

  // Bell, steam dome, flared stack.
  rect(24, 8, 5, 6, ink);
  rect(23, 10, 7, 4, ink);
  rect(25, 9, 3, 2, gold);
  rect(24, 11, 5, 1, gold);
  dot(26, 9, light);
  rect(32, 7, 7, 6, ink);
  rect(33, 6, 5, 2, ink);
  rect(33, 8, 5, 4, red);
  rect(34, 7, 3, 1, rose);
  rect(36, 8, 2, 4, flame);
  rect(33, 10, 5, 1, gold);
  rect(45, 4, 7, 10, ink);
  rect(46, 5, 5, 7, iron);
  rect(49, 5, 1, 7, steel);
  rect(46, 10, 5, 1, gold);
  rect(44, 3, 9, 4, ink);
  rect(43, 0, 11, 5, ink);
  rect(44, 1, 9, 2, iron);
  rect(44, 2, 9, 1, steel);
  rect(44, 4, 9, 1, gold);
  rect(49, 4, 3, 1, light);

  // Rounded boiler and bands.
  rect(21, 12, 31, 11, ink);
  rect(21, 14, 33, 8, ink);
  rect(21, 13, 30, 8, iron);
  rect(21, 14, 30, 2, steel);
  rect(21, 17, 30, 1, steel);
  rect(21, 20, 30, 1, wine);
  rect(21, 21, 31, 1, red);
  for (const x of [23, 38, 47]) {
    rect(x-1, 13, 4, 9, ink);
    rect(x, 13, 2, 9, bronze);
    rect(x, 13, 2, 6, gold);
    rect(x, 14, 2, 2, light);
  }
  rect(28, 15, 7, 5, ink);
  rect(29, 16, 5, 3, gold);
  rect(30, 17, 3, 1, red);
  dot(32, 16, light);
  rect(51, 14, 2, 6, steel);
  rect(52, 15, 1, 6, iron);
  rect(53, 12, 5, 7, ink);
  rect(54, 13, 2, 5, bronze);
  rect(55, 13, 2, 5, gold);
  rect(56, 14, 2, 3, light);
  rect(56, 14, 1, 2, white);
  rect(54, 21, 2, 1, flame);

  // Piston drives the coupling rod from a horizontal slider.
  for (const x of [8, 21, 34]) driver(x);
  rect(43, 27, 10, 5, ink);
  rect(44, 28, 8, 3, steel);
  rect(44, 28, 8, 1, silver);
  rect(45, 28, 1, 3, gold);
  rect(50, 28, 1, 3, gold);
  const u = Math.round(Math.cos(angle)*3);
  const v = Math.round(Math.sin(angle)*3);
  const rodY = 32 + v;
  for (let i = 0; i <= 12; i++) {
    const y = Math.round(rodY + (29 - rodY) * i / 12);
    rect(34 + u + i, y-1, 1, 3, iron);
    dot(34 + u + i, y, silver);
  }
  rect(8 + u, rodY-1, 27, 3, iron);
  rect(8 + u, rodY, 27, 1, silver);
  for (const x of [8, 21, 34]) {
    rect(x + u - 1, rodY - 1, 3, 3, steel);
    dot(x + u, rodY, white);
  }

  ctx.restore();
}

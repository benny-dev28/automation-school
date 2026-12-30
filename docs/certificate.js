// Draws a certificate, and turns it into a PDF. Nothing here talks to the internet.
export const W = 2000, H = 1414;             // A4 on its side
const INK = '#1b1d3a', SOFT = '#565a78', PAPER = '#fffdf4', SUN = '#ffd23f', COLOR = { py: '#2347c5', ai: '#cf3420' };
const head = (weight, size) => `${weight} ${size}px Lexend, "Trebuchet MS", sans-serif`;
const body = (size, weight = 400) => `${weight} ${size}px "Atkinson Hyperlegible", Verdana, sans-serif`;
const hand = size => `400 ${size}px "Patrick Hand", "Comic Sans MS", cursive`;

function chevrons(g, x, y, s, colors) {      // the Python book's cover
  g.lineWidth = s * .3; g.lineCap = g.lineJoin = 'round';
  colors.forEach((c, i) => { const at = x + i * s * .95; g.strokeStyle = c; g.beginPath(); g.moveTo(at, y - s / 2); g.lineTo(at + s / 2, y); g.lineTo(at, y + s / 2); g.stroke(); });
}
function spark(g, x, y, r, fill, line) {     // the AI book's cover
  g.beginPath(); g.moveTo(x, y - r);
  for (const [cx, cy, ex, ey] of [[.12, -.12, 1, 0], [.12, .12, 0, 1], [-.12, .12, -1, 0], [-.12, -.12, 0, -1]]) g.quadraticCurveTo(x + cx * r, y + cy * r, x + ex * r, y + ey * r);
  g.closePath(); g.fillStyle = fill; g.fill();
  if (line) { g.strokeStyle = line; g.lineWidth = r * .1; g.lineJoin = 'round'; g.stroke(); }
}

// f: { course: 'py' or 'ai', title, name, lessons, projects, date, number, check }
export async function draw(canvas, f) {
  await Promise.all([[head(700, 60), 'A'], [head(600, 60), 'A'], [body(40), 'A'], [body(40, 700), 'A'], [hand(100), f.name || 'A']].map(([font, text]) => document.fonts.load(font, text))).catch(() => {});
  canvas.width = W; canvas.height = H;
  const g = canvas.getContext('2d'), color = COLOR[f.course], left = 310;
  const write = (text, x, y, font, fill = INK) => { g.font = font; g.fillStyle = fill; g.fillText(text, x, y); };
  g.fillStyle = PAPER; g.fillRect(0, 0, W, H);
  // the spine of the exercise book
  g.fillStyle = color; g.fillRect(0, 0, 190, H);
  g.fillStyle = '#00000038'; g.fillRect(0, 0, 58, H);
  g.fillStyle = '#ffffff55'; g.fillRect(58, 0, 4, H);

  write('Automation School', left, 175, head(600, 46), color);
  write('Certificate of completion', left, 315, head(700, 106));
  write('This certifies that', left, 440, body(42), SOFT);
  let size = 150;
  do { g.font = hand(size); size -= 4; } while (g.measureText(f.name).width > 1440 && size > 50);
  g.fillStyle = INK; g.fillText(f.name, left, 610);
  g.fillStyle = '#b9c6ea'; g.fillRect(left, 645, 1470, 5);
  write('has finished every lesson and project of the course', left, 740, body(42), SOFT);
  write(f.title, left, 850, head(600, 82), color);
  write(`${f.lessons} lessons and ${f.projects} practical projects`, left, 925, body(42));

  write('Date', left, 1105, body(34), SOFT);
  write(f.date, left, 1158, body(44, 700));
  write('Certificate number', left + 480, 1105, body(34), SOFT);
  write(f.number, left + 480, 1158, body(44, 700));
  if (f.check) write(`Check it at ${f.check}`, left, 1285, body(32), SOFT);

  // the seal
  const x = 1680, y = 1060, r = 150;
  g.fillStyle = color;
  for (const side of [-1, 1]) { g.beginPath(); g.moveTo(x + side * 20, y + 60); g.lineTo(x + side * 120, y + 60); g.lineTo(x + side * 145, y + 290); g.lineTo(x + side * 85, y + 250); g.lineTo(x + side * 35, y + 300); g.closePath(); g.fill(); }
  g.fillStyle = SUN; g.beginPath();
  for (let i = 0; i <= 144; i++) { const a = i / 144 * Math.PI * 2, d = r + 9 * Math.cos(a * 18); g.lineTo(x + d * Math.cos(a), y + d * Math.sin(a)); }
  g.fill();
  g.strokeStyle = INK; g.lineWidth = 5; g.beginPath(); g.arc(x, y, r - 26, 0, Math.PI * 2); g.stroke();
  if (f.course === 'py') chevrons(g, x - 74, y, 62, [INK, INK + 'a0', INK + '55']); else spark(g, x, y, 92, '#fff', INK);
}

export async function pdf(canvas, title) {   // one A4 page that holds the picture
  const jpeg = new Uint8Array(await (await new Promise(ok => canvas.toBlob(ok, 'image/jpeg', .94))).arrayBuffer());
  const text = new TextEncoder(), parts = [], at = [];
  let length = 0;
  const add = x => { const bytes = typeof x === 'string' ? text.encode(x) : x; parts.push(bytes); length += bytes.length; };
  const object = (n, dict, stream) => { at[n] = length; add(`${n} 0 obj\n${dict}\n`); if (stream) { add('stream\n'); add(stream); add('\nendstream\n'); } add('endobj\n'); };
  const hex = '<FEFF' + [...title].flatMap(c => c.length > 1 ? [c.charCodeAt(0), c.charCodeAt(1)] : [c.charCodeAt(0)]).map(n => n.toString(16).padStart(4, '0')).join('').toUpperCase() + '>';
  const show = text.encode('q 841.89 0 0 595.28 0 0 cm /Page Do Q');
  add('%PDF-1.4\n');
  object(1, '<< /Type /Catalog /Pages 2 0 R >>');
  object(2, '<< /Type /Pages /Kids [3 0 R] /Count 1 >>');
  object(3, '<< /Type /Page /Parent 2 0 R /MediaBox [0 0 841.89 595.28] /Resources << /XObject << /Page 4 0 R >> >> /Contents 5 0 R >>');
  object(4, `<< /Type /XObject /Subtype /Image /Width ${canvas.width} /Height ${canvas.height} /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length ${jpeg.length} >>`, jpeg);
  object(5, `<< /Length ${show.length} >>`, show);
  object(6, `<< /Title ${hex} >>`);
  const xref = length;
  add(`xref\n0 7\n0000000000 65535 f \n${[1, 2, 3, 4, 5, 6].map(n => String(at[n]).padStart(10, '0') + ' 00000 n \n').join('')}trailer\n<< /Size 7 /Root 1 0 R /Info 6 0 R >>\nstartxref\n${xref}\n%%EOF\n`);
  return new Blob(parts, { type: 'application/pdf' });
}

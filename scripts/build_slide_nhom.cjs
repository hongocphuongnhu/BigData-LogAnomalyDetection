// Dung bo slide chung cua nhom (doc/Slide_Nhom.pptx) tu ba file noi dung trong doc/:
// slide-phan-nhu.json, slide-phan-dinh.json (slide tung phan) va slide-nhom.json (bia, tong ket, thu tu).
// Chi dung slide, khong dung lai bao cao Word nhu build_{nhu,dinh}_documents.cjs.
//   node scripts/build_slide_nhom.cjs
const fs = require('fs');
const path = require('path');
const os = require('os');
const tools = path.resolve(__dirname, '../data/raw/tools/node_modules');
// html2pptx.js nam ngoai repo va require('playwright') theo ten: them thu muc tools vao NODE_PATH.
process.env.NODE_PATH = [tools, process.env.NODE_PATH].filter(Boolean).join(path.delimiter);
require('module').Module._initPaths();
const pptxgen = require(path.join(tools, 'pptxgenjs'));
const { chromium } = require(path.join(tools, 'playwright'));
const sharp = require(path.join(tools, 'sharp'));
const root = path.resolve(__dirname, '..');
const output = path.join(root, 'doc');
const slidesDir = path.join(root, 'data/raw/setup/slides-html-nhom');
fs.mkdirSync(slidesDir, { recursive: true });

const OWNERS = { nhu: 'NHƯ', dinh: 'ĐỊNH', nhom: 'NHÓM' };
const readJson = name => JSON.parse(fs.readFileSync(path.join(output, name), 'utf8'));
const escapeHtml = value => value.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

function loadSlides() {
  const group = readJson('slide-nhom.json');
  const pools = { nhu: readJson('slide-phan-nhu.json'), dinh: readJson('slide-phan-dinh.json'), nhom: group.slides };
  const slides = group.order.map(ref => {
    const [owner, id] = ref.split(':');
    const item = (pools[owner] || []).find(slide => slide.id === id);
    if (!item) throw new Error(`Khong tim thay slide ${ref}`);
    return { ...item, owner };
  });
  // Bao slide bi bo quen: moi slide trong hai phan phai co mat trong thu tu cua nhom.
  for (const owner of ['nhu', 'dinh']) {
    for (const item of pools[owner]) {
      if (!group.order.includes(`${owner}:${item.id}`)) throw new Error(`Slide ${owner}:${item.id} chua nam trong order`);
    }
  }
  return { title: group.title, slides };
}

const BASE_CSS = `*{box-sizing:border-box}body{width:720pt;height:405pt;margin:0;display:flex;font-family:Arial;background:#F5F7FA;color:#17324D}
  .page{width:100%;height:100%;padding:30pt 36pt;position:relative;border-top:8pt solid #277884}
  .eyebrow{font-size:10pt;color:#277884;letter-spacing:1pt;margin:0 0 12pt}
  .footer{position:absolute;left:36pt;bottom:15pt;width:300pt;margin:0;font-size:9pt;color:#566779}`;

function slideHtml(item, index, total) {
  if (item.layout === 'cover') {
    return `<!doctype html><html lang="vi"><meta charset="utf-8"><style>${BASE_CSS}
      .page{display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}
      .logo{width:70pt;height:70pt;margin-bottom:14pt}h1{font-size:30pt;line-height:1.18;margin:0 0 22pt;max-width:620pt}
      .line{font-size:16pt;margin:0 0 7pt}</style><body><div class="page"><div id="logo" class="placeholder logo"></div>
      <p class="eyebrow">${escapeHtml(item.eyebrow)}</p><h1>${escapeHtml(item.title)}</h1>
      ${item.bullets.map(text => `<p class="line">${escapeHtml(text)}</p>`).join('')}</div></body></html>`;
  }
  // stack: chu o tren, hinh rong o duoi chiem phan con lai (cho hinh ti le ngang lon nhu bieu do theo gio).
  const stack = item.layout === 'stack';
  const side = item.image || item.table;
  const wide = item.table && !item.bullets.length;
  const textWidth = stack ? 648 : !side ? 640 : item.table ? 280 : 300;
  const fontSize = stack ? 15 : !side ? 23 : item.table || item.bullets.length > 4 ? 15 : 17;
  const boxStyle = stack ? 'flex:1;min-height:0;width:648pt' : `height:235pt;width:${wide ? 648 : item.table ? 340 : 320}pt`;
  const sideBox = item.table ? `<div id="table" class="placeholder" style="${boxStyle}"></div>`
    : item.image ? `<div id="evidence" class="placeholder" style="${boxStyle}"></div>` : '';
  const text = wide ? '' : `<div style="width:${textWidth}pt"><ul>${item.bullets.map(t => `<li>${escapeHtml(t)}</li>`).join('')}</ul></div>`;
  return `<!doctype html><html lang="vi"><meta charset="utf-8"><style>${BASE_CSS}
    .page{display:flex;flex-direction:column;padding-bottom:40pt}
    h1{font-size:29pt;line-height:1.14;margin:0 0 ${stack ? 14 : 22}pt;max-width:640pt}
    .body{display:flex;gap:${stack ? 8 : 16}pt;flex:1;min-height:0;${stack ? 'flex-direction:column' : ''}}
    ul{padding-left:18pt;margin:0}li{font-size:${fontSize}pt;line-height:1.28;margin-bottom:${stack ? 5 : side ? 10 : 16}pt}
    </style><body><div class="page"><p class="eyebrow">${escapeHtml(item.eyebrow)}</p><h1>${escapeHtml(item.title)}</h1>
    <div class="body">${text}${sideBox}</div>
    <p class="footer">PHẦN ${OWNERS[item.owner]}, ${index + 1}/${total}</p></div></body></html>`;
}

async function addImage(slide, box, imagePath) {
  const info = await sharp(imagePath).metadata();
  const ratio = Math.min(box.w / info.width, box.h / info.height);
  const w = info.width * ratio, h = info.height * ratio;
  slide.addImage({ path: imagePath, x: box.x + (box.w - w) / 2, y: box.y + (box.h - h) / 2, w, h });
}

function addTable(slide, box, table) {
  // Bang ve bang pptxgenjs vi html2pptx khong ho tro <table>; chieu cao dong chia deu trong placeholder.
  const rowCount = table.rows.length + 1;
  const rowH = Math.min(0.42, box.h / rowCount);
  const fontSize = rowCount > 7 ? 11 : box.w > 6 ? 15 : 13;
  const cell = (value, extra = {}) => {
    const { text, ...span } = typeof value === 'string' ? { text: value } : value;
    return { text, options: { fontFace: 'Arial', fontSize, color: '17324D', valign: 'middle', ...span, ...extra } };
  };
  const rows = [table.header.map(text => cell(text, { bold: true, color: 'FFFFFF', fill: { color: '277884' } })),
    ...table.rows.map((row, r) => row.map(text => cell(text, { fill: { color: r % 2 ? 'FFFFFF' : 'E8EEF4' } })))];
  // widths trong JSON la ti le cot; khong co thi chia deu.
  const weights = table.widths || table.header.map(() => 1);
  const sum = weights.reduce((a, b) => a + b, 0);
  slide.addTable(rows, { x: box.x, y: box.y, w: box.w, colW: weights.map(wt => box.w * wt / sum), rowH,
    border: { type: 'solid', pt: 0.5, color: 'C9D3DD' }, margin: 0.05, autoPage: false });
}

async function main() {
  const helper = process.env.HTML2PPTX_PATH || path.join(os.homedir(), '.Agents/skills/ak-document-skills/ak-pptx/scripts/html2pptx.js');
  // Helper mac dinh Chromium; Windows tren may nay da co Chrome, khong can tai browser thu hai.
  const originalLaunch = chromium.launch.bind(chromium);
  chromium.launch = options => originalLaunch({ ...options, channel: process.platform === 'win32' ? 'chrome' : options?.channel,
    env: { ...process.env, ...options?.env } });
  const html2pptx = require(helper);
  const { title, slides } = loadSlides();
  const pptx = new pptxgen();
  pptx.layout = 'LAYOUT_16x9'; pptx.author = 'Nguyễn Xuân Định, Hồ Ngọc Phương Như'; pptx.title = title; pptx.lang = 'vi-VN';
  for (const [index, item] of slides.entries()) {
    const file = path.join(slidesDir, `slide-${String(index + 1).padStart(2, '0')}.html`);
    fs.writeFileSync(file, slideHtml(item, index, slides.length));
    const { slide, placeholders } = await html2pptx(file, pptx, { tmpDir: path.join(root, 'data/raw/setup') });
    const box = id => placeholders.find(p => p.id === id);
    if (item.layout === 'cover') await addImage(slide, box('logo'), path.join(output, 'images/logo_huit.png'));
    if (item.image) await addImage(slide, box('evidence'), path.join(output, item.image));
    if (item.table) addTable(slide, box('table'), item.table);
    slide.addNotes(item.notes);
  }
  await pptx.writeFile({ fileName: path.join(output, 'Slide_Nhom.pptx') });
  console.log(`SLIDE BUILD OK: ${slides.length} slide`);
}

main().catch(error => { console.error(error); process.exitCode = 1; });

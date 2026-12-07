// Ve hinh kien truc tong the bang SVG roi chup bang Playwright: doc/images/kien_truc_<ngay>.png.
//   node scripts/draw_architecture.cjs
// Chu trong hinh theo quy tac van phong cua bao cao: chi dau phay, dau cham; mui ten la duong noi SVG,
// khong dung ky tu mui ten.
const path = require('path');
const { chromium } = require('../data/raw/tools/node_modules/playwright');

const root = path.resolve(__dirname, '..');
const day = new Date().toISOString().slice(0, 10);
const W = 1020;
const H = 660;

// [x, y, w, h, tieu de, dong phu, kieu]
const BOXES = {
  nasa: [20, 64, 180, 64, 'Log NASA', 'tháng 7 năm 1995'],
  gen: [20, 150, 180, 64, 'Bộ sinh log', 'có nhãn tấn công'],
  live: [20, 562, 180, 64, 'Bộ phát log', 'thời gian thực'],
  bronze: [270, 80, 160, 70, 'Bronze', 'log thô', 'store'],
  silver: [270, 240, 160, 70, 'Silver', 'Parquet đã làm sạch', 'store'],
  gold: [270, 395, 160, 100, 'Gold', 'đặc trưng, điểm,', 'store', 'cảnh báo, thống kê'],
  clean: [520, 128, 210, 58, 'Làm sạch', 'cách ly dòng lỗi'],
  feat: [520, 222, 210, 58, 'Trích đặc trưng', 'cửa sổ 5 phút'],
  sql: [520, 298, 210, 58, 'Thống kê lỗi', 'Spark SQL'],
  model: [520, 380, 210, 58, 'KMeans và CBLOF', 'điểm và ngưỡng'],
  export: [520, 462, 210, 58, 'Xuất dữ liệu', 'sang Elasticsearch'],
  stream: [520, 565, 210, 58, 'Structured Streaming', 'cửa sổ trượt 1 phút'],
  es: [805, 300, 190, 70, 'Elasticsearch', 'log, đặc trưng, cảnh báo', 'store'],
  kibana: [805, 420, 190, 80, 'Kibana', 'dashboard và', null, 'luật cảnh báo'],
  console: [805, 550, 190, 70, 'Trang giám sát', 'mô phỏng và kiểm tra'],
};

const GROUPS = [
  [10, 36, 200, 600, 'Nguồn log'],
  [250, 36, 200, 480, 'HDFS'],
  [500, 36, 260, 600, 'Spark'],
  [790, 270, 220, 366, 'Phục vụ và trực quan'],
];

// Duong noi: danh sach diem, net dut cho luong nap model.
const LINKS = [
  [[200, 96], [270, 105]],
  [[200, 182], [270, 128]],
  [[430, 108], [520, 148]],
  [[520, 170], [430, 262]],
  [[430, 272], [520, 244]],
  [[430, 290], [520, 318]],
  [[520, 262], [430, 412]],
  [[520, 338], [430, 428]],
  [[430, 444], [520, 398]],
  [[520, 420], [430, 460]],
  [[430, 478], [520, 490]],
  [[730, 491], [805, 352]],
  [[200, 594], [520, 594]],
  [[730, 594], [805, 362]],
  [[900, 370], [900, 420]],
  [[995, 342], [1004, 342], [1004, 585], [995, 585]],
  [[730, 409], [746, 409], [746, 582], [730, 582], 'dash'],
];

function box([x, y, w, h, title, sub, kind, sub2]) {
  const fill = kind === 'store' ? '#eef2f7' : '#ffffff';
  const lines = [sub, sub2].filter(Boolean);
  const top = y + h / 2 - (lines.length * 20) / 2 + 5;
  const text = [`<text x="${x + w / 2}" y="${top}" class="t">${title}</text>`,
    ...lines.map((line, i) => `<text x="${x + w / 2}" y="${top + 22 + i * 20}" class="s">${line}</text>`)];
  return `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="6" fill="${fill}" stroke="#1f2937" stroke-width="1.6"/>${text.join('')}`;
}

function svg() {
  const groups = GROUPS.map(([x, y, w, h, label]) =>
    `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="10" fill="none" stroke="#6b7280" stroke-width="1.4" stroke-dasharray="6 4"/>` +
    `<text x="${x + 12}" y="${y - 8}" class="g">${label}</text>`).join('');
  const links = LINKS.map(link => {
    const dash = link[link.length - 1] === 'dash';
    const points = (dash ? link.slice(0, -1) : link).map(p => p.join(',')).join(' ');
    return `<polyline points="${points}" fill="none" stroke="#374151" stroke-width="1.8" marker-end="url(#head)"${dash ? ' stroke-dasharray="5 4"' : ''}/>`;
  }).join('');
  const note = '<text x="740" y="546" class="n" text-anchor="end">nạp model</text>';
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
  <defs><marker id="head" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto">
    <polygon points="0 0, 10 4, 0 8" fill="#374151"/></marker></defs>
  <style>
    .t { font: bold 19px Arial, sans-serif; text-anchor: middle; fill: #111827; }
    .s { font: 16px Arial, sans-serif; text-anchor: middle; fill: #1f2937; }
    .g { font: bold 18px Arial, sans-serif; fill: #374151; }
    .n { font: italic 15px Arial, sans-serif; fill: #374151; }
  </style>
  <rect width="${W}" height="${H}" fill="#ffffff"/>
  ${groups}${links}${Object.values(BOXES).map(box).join('')}${note}
</svg>`;
}

(async () => {
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  try {
    // deviceScaleFactor 2: anh rong 2000 px, chu van net khi Word thu nho vua kho A4.
    const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 2 });
    await page.setContent(`<html><body style="margin:0">${svg()}</body></html>`);
    const file = path.join(root, 'doc', 'images', `kien_truc_${day}.png`);
    await page.locator('svg').screenshot({ path: file });
    console.log(`OK ${path.relative(root, file)}`);
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });

// Chup anh giao dien HDFS, Spark, Kibana cho bao cao (can stack Docker dang chay).
//   node scripts/capture_report_images.cjs            # chup ca 4 anh
//   node scripts/capture_report_images.cjs kibana     # chi chup anh co ten chua "kibana"
// Anh luu vao doc/images/<ten>_<ngay>.png; ngay lay theo gio may de biet anh chup luc nao.
const path = require('path');
const { chromium } = require('../data/raw/tools/node_modules/playwright');

const root = path.resolve(__dirname, '..');
const day = new Date().toISOString().slice(0, 10);
const wait = ms => new Promise(resolve => setTimeout(resolve, ms));

// waitText: chu phai xuat hien truoc khi chup, tranh anh trang hoac anh dang tai.
const SHOTS = [
  { name: 'hdfs_lake', url: 'http://localhost:9870/explorer.html#/lake', waitText: 'gold', viewport: [1400, 820] },
  { name: 'hdfs_gold', url: 'http://localhost:9870/explorer.html#/lake/gold', waitText: 'alerts_nasa', viewport: [1400, 1000] },
  { name: 'spark_apps', url: 'http://localhost:8080', waitText: 'Completed Applications', viewport: [1400, 1100] },
  // Kibana cuon trong khung rieng nen fullPage khong du: dat viewport cao de thay ca dashboard.
  { name: 'kibana_tong_quan_log', url: 'http://localhost:5601/app/dashboards#/view/nhu-log-overview', waitText: 'Tổng quan log',
    viewport: [1600, 1500], settle: 15000 },
  // Trang giam sat: can chay truoc `python -m console.server` (127.0.0.1:8765).
  { name: 'console_tong_quan', url: 'http://127.0.0.1:8765/#ha-tang', waitText: 'Cụm Spark', viewport: [1440, 900], settle: 8000 },
  { name: 'console_canh_bao', url: 'http://127.0.0.1:8765/#canh-bao', waitText: 'Lô mô phỏng', click: 'Lô mô phỏng',
    viewport: [1440, 1100], settle: 8000 },
];

(async () => {
  const only = process.argv[2];
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  try {
    for (const shot of SHOTS.filter(s => !only || s.name.includes(only))) {
      const [width, height] = shot.viewport;
      const page = await browser.newPage({ viewport: { width, height } });
      await page.goto(shot.url, { waitUntil: 'networkidle', timeout: 120000 });
      await page.getByText(shot.waitText).first().waitFor({ timeout: 120000 });
      // Dong popup neu co (Kibana: Dismiss, tour huong dan).
      for (const label of ['Dismiss', 'Close tour', 'Skip']) {
        const button = page.getByRole('button', { name: label, exact: true });
        if (await button.count()) await button.first().click().catch(() => {});
      }
      // Chon tab truoc khi chup, vi du tab canh bao lo mo phong cua trang giam sat.
      if (shot.click) await page.getByRole('tab', { name: new RegExp(shot.click) }).click();
      await wait(shot.settle || 3000);
      const file = path.join(root, 'doc', 'images', `${shot.name}_${day}.png`);
      await page.screenshot({ path: file });
      console.log(`OK ${path.relative(root, file)}`);
      await page.close();
    }
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });

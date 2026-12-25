// Builds the project presentation (Turkish and English) with pptxgenjs.
// Usage: NODE_PATH=<dir with node_modules> node presentation/build_deck.js [tr|en]
"use strict";
const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");

const ROOT = path.resolve(__dirname, "..");
const LANG = process.argv[2] || "tr";
const FIG = (name) => path.join(ROOT, "results", "figures", LANG, name);
const K = JSON.parse(fs.readFileSync(path.join(ROOT, "results", "tables", "key_numbers.json"), "utf8"));
const APPLY_THEME = process.env.APPLY_THEME_JS;

const THEME = {
  name: "LTAC Fog",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "13233A", lt1: "FFFFFF", dk2: "2B3E5A", lt2: "E6EBEF",
    accent1: "F2C200", accent2: "1F77B4", accent3: "C8323F", accent4: "1F9D5B",
    accent5: "E2762B", accent6: "7F8C9A", hlink: "1F77B4", folHlink: "2B3E5A",
  },
};
const HEX = THEME.colors;

// ------------------------------------------------------------------ text (TR / EN)
const tr = LANG === "tr";
const num = (x, d) => (tr ? x.toFixed(d).replace(".", ",") : x.toFixed(d));
const pct = (x, d) => (tr ? `%${num(x, d)}` : `${x.toFixed(d)}%`);
const T = {
  title: tr ? "Esenboğa'da Sis ve Düşük Görüşün Açıklanabilir Makine Öğrenmesiyle Kısa Vadeli Tahmini"
            : "Explainable Machine-Learning Nowcasting of Fog and Low Visibility at Esenboğa",
  sub: tr ? "Açıklanabilir bir erken uyarı sistemi" : "An explainable early-warning system",
  who: tr ? "Ata Sakik (25290085)\nYMH453 Makine Öğrenmesi, Ankara Üniversitesi Yazılım Mühendisliği, 2026"
          : "Ata Sakik (25290085)\nYMH453 Machine Learning, Ankara University Software Engineering, 2026",
  footer: tr ? "YMH453 Makine Öğrenmesi, Ankara Üniversitesi" : "YMH453 Machine Learning, Ankara University",
};

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";            // 13.33 x 7.5 in
pres.author = "Ata Sakik";
pres.company = tr ? "Ankara Üniversitesi" : "Ankara University";
pres.title = T.title;
pres.subject = "YMH453 term project";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;

// ------------------------------------------------------------------ layouts
const sign = (x, y) => [
  { rect: { x, y, w: 1.05, h: 0.46, fill: { color: "000000" }, line: { color: HEX.accent1, width: 1.5 } } },
  { text: { text: "LTAC", options: { x, y, w: 1.05, h: 0.46, align: "center", valign: "middle",
    fontFace: "Calibri", bold: true, fontSize: 18, color: HEX.accent1, margin: 0 } } },
];
pres.defineSlideMaster({
  title: "TITLE_DARK",
  background: { color: HEX.dk1 },
  objects: [
    ...sign(0.7, 0.6),
    { placeholder: { options: { name: "title", type: "title", x: 0.7, y: 1.55, w: 6.9, h: 2.7,
      fontFace: "Cambria", fontSize: 36, bold: true, color: C.background1, valign: "top", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.7, y: 4.45, w: 6.9, h: 0.6,
      fontFace: "Calibri", fontSize: 20, color: C.accent1, align: "left", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: HEX.lt1 },
  margin: [0.5, 0.6, 0.6, 0.6],
  objects: [
    ...sign(11.65, 0.42),
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 10.8, h: 0.75,
      fontFace: "Cambria", fontSize: 30, bold: true, color: C.text1, valign: "middle", align: "left", margin: 0 }, text: "" } },
    { text: { text: T.footer, options: { x: 0.6, y: 7.05, w: 7, h: 0.3, fontSize: 10, color: HEX.accent6, margin: 0 } } },
  ],
  slideNumber: { x: 12.2, y: 7.0, w: 0.5, h: 0.35, fontSize: 10, color: HEX.accent6, align: "right" },
});
pres.defineSlideMaster({
  title: "CLOSING_DARK",
  background: { color: HEX.dk1 },
  objects: [
    ...sign(11.65, 0.42),
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 10.8, h: 0.75,
      fontFace: "Cambria", fontSize: 30, bold: true, color: C.background1, valign: "middle", align: "left", margin: 0 }, text: "" } },
  ],
  slideNumber: { x: 12.2, y: 7.0, w: 0.5, h: 0.35, fontSize: 10, color: HEX.accent6, align: "right" },
});

// ------------------------------------------------------------------ helpers
let section = "";
function slide(master, title, notes) {
  const s = pres.addSlide({ masterName: master, sectionTitle: section });
  s.addText(title, { placeholder: "title" });
  if (notes) s.addNotes(notes);
  return s;
}
function newSection(name) { section = name; pres.addSection({ title: name }); }
function stat(s, x, y, w, big, label, opts = {}) {
  s.addText(big, { x, y, w, h: 0.85, fontFace: "Cambria", fontSize: opts.size || 40, bold: true,
    color: opts.color || C.text1, margin: 0, isTextBox: true, objectName: "stat-" + label.slice(0, 12) });
  s.addText(label, { x, y: y + 0.85, w, h: opts.lh || 0.6, fontSize: 14, color: C.text2, margin: 0,
    valign: "top", isTextBox: true });
}
function bullets(s, items, x, y, w, h, size = 16) {
  s.addText(items.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < items.length - 1 } })),
    { x, y, w, h, fontSize: size, color: C.text1, valign: "top", paraSpaceAfter: 8, margin: 0.05, isTextBox: true });
}
function card(s, x, y, w, h, fill) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: fill || HEX.lt2 },
    line: { color: fill || HEX.lt2 } });
}
// alternative text of every figure (pptxgenjs would otherwise store the local file path)
const ALT = {
  "app_screenshot.png": ["Web tabanlı erken uyarı uygulamasının ekran görüntüsü", "Screenshot of the web-based early-warning application"],
  "architecture.png": ["Veri akışı ve sistem mimarisi", "Data flow and system architecture"],
  "benchmark.png": ["On üç modelin PR-AUC, CSI ve SEDI karşılaştırması", "PR-AUC, CSI and SEDI of the thirteen models"],
  "case_study.png": ["17–18 Aralık 2022 olayında gözlenen görüş ve sis olasılıkları", "Observed visibility and fog probabilities, 17–18 December 2022"],
  "climatology.png": ["Esenboğa'nın sis iklimi, 2005–2026", "Fog climate of Esenboğa, 2005–2026"],
  "live_season.png": ["Gerçek zamanlı kayıt: gözlenen görüş, düşük görüş olayları ve sis olasılıkları", "Real-time record: observed visibility, low-visibility episodes and fog probabilities"],
  "rvr_confusion.png": ["ILS kategorisi tahminlerinin karışıklık matrisleri", "Confusion matrices of the ILS-category forecasts"],
  "shap_dependence.png": ["SHAP bağımlılık grafikleri", "SHAP dependence plots"],
  "shap_groups.png": ["Öngörü süresine göre öznitelik gruplarının SHAP payları", "SHAP shares of the feature groups by lead time"],
  "shap_waterfall.png": ["Tek bir tahminin SHAP açıklaması", "SHAP explanation of a single forecast"],
};
const alt = (file) => (ALT[file] ? ALT[file][tr ? 0 : 1] : file.replace(/\.png$/, ""));
function image(s, file, x, y, w, h) {       // largest size that fits the box undistorted, top-left aligned
  const png = fs.readFileSync(FIG(file)), ratio = png.readUInt32BE(16) / png.readUInt32BE(20);
  const width = Math.min(w, h * ratio);
  s.addImage({ path: FIG(file), x, y, w: width, h: width / ratio, altText: alt(file) });
}
const chartText = { catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", legendFontFace: "+mn-lt",
  dataLabelFontFace: "+mn-lt", catAxisLabelFontSize: 12, valAxisLabelFontSize: 11, legendFontSize: 12,
  dataLabelFontSize: 11, catAxisLabelColor: HEX.dk2, valAxisLabelColor: HEX.accent6, dataLabelColor: HEX.dk1 };

// =========================================================================== slides
newSection(tr ? "Giriş" : "Introduction");
{
  const s = pres.addSlide({ masterName: "TITLE_DARK", sectionTitle: section });
  s.addText(T.title, { placeholder: "title" });
  s.addText(T.sub, { placeholder: "body" });
  s.addText(T.who, { x: 0.7, y: 5.75, w: 7.2, h: 0.9, fontSize: 14, color: HEX.lt2, margin: 0, isTextBox: true });
  // approach lights fading into fog (the visual motif of the web application) and the app itself
  for (let i = 0; i < 5; i++) {
    s.addShape(pres.shapes.OVAL, { x: 0.75 + i * 0.5, y: 5.15, w: 0.26, h: 0.26,
      fill: { color: HEX.accent1, transparency: i * 18 }, line: { color: HEX.accent1, transparency: i * 18 },
      objectName: "approach-light-" + i });
  }
  s.addImage({ path: FIG("app_screenshot.png"), x: 8.1, y: 1.0, w: 4.6, h: 4.47, objectName: "app-preview",
    altText: alt("app_screenshot.png") });
  s.addNotes(tr
    ? "Merhaba, ben Ata Sakik. Bu projede Esenboğa Havalimanı'nda sis ve düşük görüşü 1, 3 ve 6 saat önceden tahmin ettim. Konuyu havacılığa ilgim olduğu için seçtim. Önce sorunu ve daha önce yapılan çalışmaları, sonra veriyi, yöntemi ve sonuçları anlatacağım. Son bölümde canlı çalışan uygulama var."
    : "Hello, I am Ata Sakik. In this project I forecast fog and low visibility at Esenboğa Airport 1, 3 and 6 hours ahead. I chose the topic because I am interested in aviation. I will start with the problem and the earlier studies, then go through the data, the method and the results. The last part is about the application, which runs live.");
}
{
  const s = slide("CONTENT", tr ? "Sis, Esenboğa'nın kış sorunu" : "Fog is a winter problem at Esenboğa",
    tr ? `Esenboğa'da sis bir kış olayı. Sislerin yüzde ${num(K.share_oct_feb, 1)}'sı ekim ile şubat arasında görülüyor. Kullandığım veride 2011–2020 için ${num(K.fog_hours_2011_2020, 1)} saat sis çıktı. Koyuncu ve arkadaşları aynı dönem için 802 saat vermiş, yani veri yayımlanmış sonuçla uyuşuyor. Sis gözlemlerinin yarısından fazlasında pist görüş mesafesi 350 metre ya da altında, bu da CAT III sınırı demek. Sağdaki haritada koyu yerler sisin kış sabahlarında toplandığını gösteriyor.`
       : `Fog at Esenboğa is a winter phenomenon. ${K.share_oct_feb}% of it occurs between October and February. In my data there are ${K.fog_hours_2011_2020} hours of fog in 2011–2020. Koyuncu et al. give 802 hours for the same period, so the data agree with the published result. In more than half of the fog observations the runway visual range is 350 meters or less, which is the CAT III limit. The dark area in the map on the right shows that fog gathers on winter mornings.`);
  stat(s, 0.6, 1.35, 3.6, pct(K.share_oct_feb, 1),
    tr ? "ekim–şubat arasında görülen sislerin payı" : "of fog occurs in October–February");
  stat(s, 4.75, 1.35, 3.6, tr ? `${num(K.fog_hours_2011_2020, 1)} sa` : `${K.fog_hours_2011_2020.toFixed(1)} h`,
    tr ? "2011–2020 sis süresi (Koyuncu vd.: 802 sa)" : "of fog in 2011–2020 (Koyuncu et al.: 802 h)");
  stat(s, 8.9, 1.35, 3.8, pct(K.fog_rvr_le350_pct, 1),
    tr ? "sis gözlemlerinde RVR 350 m ya da altında" : "of fog observations with RVR of 350 m or less", { color: C.accent3 });
  image(s, "climatology.png", 0.6, 3.25, 12.1, 3.4);
}
{
  const s = slide("CONTENT", tr ? "Daha önce neler yapıldı?" : "What has been done before?",
    tr ? "Esenboğa'nın sis klimatolojisi iyi biliniyor; Çamalan ve arkadaşları 2010'da havalimanı için tahmin modeli kurulmasını önermiş. Makine öğrenmesini deneyen üç çalışma buldum: Akbayır'ın yüksek lisans ve doktora tezleri ile Oğuz ve Pekin'in yapay sinir ağı. Üçünde de tahminin kaç saat sonrasına ait olduğu yazmıyor, kalıcılıkla ya da resmî tahminle karşılaştırma da yok. Kalıcılık, havanın değişmeyeceğini varsaymak demek. Yurt dışında bizim problemimize en yakın çalışmalar Viyana'da yapılmış. TREND ile karşılaştırma yapan tek makine öğrenmesi çalışmasını Slovakya'da buldum, o da yalnızca 30 dakika için."
       : "The fog climatology of Esenboğa is well known, and in 2010 Çamalan et al. recommended building a forecasting model for the airport. I found three studies that tried machine learning: the master's and doctoral theses of Akbayır, and the neural network of Oğuz and Pekin. None of them says how many hours ahead the forecast is made, and none compares it with persistence or the official forecast. Persistence means assuming that the weather will not change. Abroad, the studies closest to our problem were done in Vienna. The only machine learning study I found that compares with the TREND is from Slovakia, and only for 30 minutes ahead.");
  const H = (t) => ({ text: t, options: { bold: true, color: HEX.lt1, fill: { color: HEX.dk1 } } });
  const gap = { fill: { color: "FFF4CC" } }, own = { bold: true, fill: { color: "DCEAF5" } };
  const rows = tr
    ? [["Çamalan 2010, Koyuncu 2022, Tek 2024", "Esenboğa'nın sis klimatolojisi, CAT evreleri", "–", "–", {}],
       ["Akbayır (2017)", "67 havalimanı, BayesNet ve dört sınıflandırıcı", "belirtilmemiş", "yok", gap],
       ["Oğuz ve Pekin (2019)", "Esenboğa, yapay sinir ağı", "belirtilmemiş", "yok", gap],
       ["Akbayır (2025)", "Türkiye'deki tüm havalimanları, altı model", "belirtilmemiş", "yok", gap],
       ["Hansen (2007)", "190 Kanada havalimanı, analog tahmin", "0–24 sa", "kalıcılık, TAF", {}],
       ["Kneringer (2019), Dietz (2019)", "Viyana, düşük görüş kategorileri", "0,5 sa – 14 gün", "kalıcılık, tahminciler", {}],
       ["Bartok vd. (2022)", "Poprad-Tatry, rasat ve kamera", "0,5 sa", "klimatoloji, TREND", {}],
       ["Cerda Castillo (2025)", "11 havalimanı, XGBoost", "2, 3, 6 sa", "TAF", {}],
       ["Bu çalışma", "Esenboğa, 21,8 yıl, 13 model", "1, 3, 6 sa", "kalıcılık, kural, TREND, TAF", own]]
    : [["Çamalan 2010, Koyuncu 2022, Tek 2024", "fog climatology of Esenboğa, CAT phases", "–", "–", {}],
       ["Akbayır (2017)", "67 airports, BayesNet and four classifiers", "not stated", "none", gap],
       ["Oğuz and Pekin (2019)", "Esenboğa, neural network", "not stated", "none", gap],
       ["Akbayır (2025)", "all airports in Türkiye, six models", "not stated", "none", gap],
       ["Hansen (2007)", "190 Canadian airports, analog forecast", "0–24 h", "persistence, TAF", {}],
       ["Kneringer (2019), Dietz (2019)", "Vienna, low-visibility categories", "0.5 h – 14 days", "persistence, forecasters", {}],
       ["Bartok et al. (2022)", "Poprad-Tatry, reports and cameras", "0.5 h", "climatology, TREND", {}],
       ["Cerda Castillo (2025)", "11 airports, XGBoost", "2, 3, 6 h", "TAF", {}],
       ["This study", "Esenboğa, 21.8 years, 13 models", "1, 3, 6 h", "persistence, rule, TREND, TAF", own]];
  s.addTable([[H(tr ? "Çalışma" : "Study"), H(tr ? "Ne yapıldı" : "What was done"), H(tr ? "Öngörü süresi" : "Lead time"), H(tr ? "Karşılaştırma" : "Compared with")],
              ...rows.map((r) => r.slice(0, 4).map((c) => ({ text: c, options: { ...r[4], ...(r[4].fill ? { fill: { ...r[4].fill } } : {}) } })))],
    { x: 0.6, y: 1.3, w: 12.1, colW: [3.6, 4.0, 1.55, 2.95], fontSize: 14, color: HEX.dk1, border: { type: "solid", color: "D3DBE2", pt: 0.75 },
      rowH: 0.45, valign: "middle", margin: [0.03, 0.08, 0.03, 0.08], autoPage: false });
  s.addText(tr ? "Esenboğa için kurulan üç modelde öngörü süresi de karşılaştırma tahmini de yok." : "The three models built for Esenboğa have neither a lead time nor a reference forecast.",
    { x: 0.6, y: 6.15, w: 12.1, h: 0.5, fontFace: "Cambria", fontSize: 20, bold: true, color: C.accent3, margin: 0, valign: "middle", isTextBox: true });
}
{
  const s = slide("CONTENT", tr ? "Çalışmanın özgün yönleri" : "What is original in this study",
    tr ? "Taradığım kaynaklara göre çalışmanın özgün yönleri bunlar. Bence en önemlileri birinci ve üçüncü madde: öngörü süresi baştan belli ve sonuçlar, tahmincinin o anda geçerli olan kendi tahminiyle karşılaştırılıyor. Her maddenin karşılık geldiği kaynaklar makalenin giriş bölümünde yazıyor."
       : "Judging by the sources I searched, these are the original points of the study. I think the first and the third matter most: the lead time is stated from the start, and the results are compared with the forecaster's own forecast valid at that moment. The introduction of the paper gives the sources behind each point.");
  const items = tr
    ? [["Belirli öngörü süreleri", "Esenboğa'da makine öğrenmesiyle ilk kez 1, 3 ve 6 saat, hep kalıcılıkla birlikte"],
       ["21,8 yıllık açık veri seti", "385 018 rasat; arşivde sonradan üretilmiş kayıtlar ayıklandı"],
       ["Resmî tahminle karşılaştırma", "aynı anda geçerli olan TREND ve TAF ile"],
       ["13 model, aynı koşullar", "aynı veri, bölümleme ve eşik kuralı; farklar anlamlılık testiyle sınandı"],
       ["ILS kategorisi ve geçiş anları", "kategori önceden tahmin edildi, sisin başlangıcı ve dağılması ayrıca ölçüldü"],
       ["Süreye göre açıklama", "SHAP ile modelin 1, 3 ve 6 saatte neye baktığı izlendi"],
       ["Gerçek zamanlı çalışma", "29 Ekim 2026'dan beri yarım saatte bir tahmin; kaçırılan olaylar da raporda"]]
    : [["Stated lead times", "machine learning at Esenboğa for the first time at 1, 3 and 6 h, always next to persistence"],
       ["A public data set of 21.8 years", "385 018 reports; records reconstructed later were removed"],
       ["Comparison with the official forecast", "with the TREND and TAF valid at the same time"],
       ["13 models under the same conditions", "same data, split and threshold rule; differences tested for significance"],
       ["ILS category and transitions", "the category is forecast, onset and clearing of fog are measured separately"],
       ["Explanation by lead time", "SHAP shows what the model looks at 1, 3 and 6 h ahead"],
       ["Real-time operation", "a forecast every half hour since 29 October 2026; missed episodes are reported too"]];
  items.forEach(([h, d], i) => {
    const x = i < 4 ? 0.6 : 6.85, y = 1.4 + (i % 4) * 1.35;
    s.addShape(pres.shapes.OVAL, { x, y: y + 0.12, w: 0.6, h: 0.6, fill: { color: HEX.accent1 }, line: { color: HEX.accent1 }, objectName: "badge-" + (i + 1) });
    s.addText(String(i + 1), { x, y: y + 0.12, w: 0.6, h: 0.6, align: "center", valign: "middle", fontSize: 18, bold: true, color: C.text1, margin: 0, isTextBox: true });
    s.addText([{ text: h, options: { bold: true, fontSize: 18, breakLine: true } }, { text: d, options: { fontSize: 14, color: HEX.dk2 } }],
      { x: x + 0.8, y, w: 5.0, h: 1.05, valign: "top", margin: 0, color: C.text1, isTextBox: true });
  });
  card(s, 6.85, 5.5, 5.85, 0.95, HEX.lt2);
  s.addText(tr ? "Taranan kaynaklara göre. Her maddenin dayandığı çalışmalar makalenin I. ve II. bölümlerinde." : "Judging by the sources searched. The studies behind each point are in Sections I and II of the paper.",
    { x: 7.05, y: 5.5, w: 5.45, h: 0.95, fontSize: 14, color: C.text2, margin: 0, valign: "middle", isTextBox: true });
}

newSection(tr ? "Veri ve yöntem" : "Data and method");
{
  const s = slide("CONTENT", tr ? "Veri: 21,8 yıllık METAR ve SPECI" : "Data: 21.8 years of METAR and SPECI",
    tr ? "Rasatların çoğu Iowa Environmental Mesonet arşivinden geliyor. Arşivin eski yıllarında özgün olmayan kayıtlar var. Bunlar başka bir veri tabanından sonradan üretilmiş ve içlerinde RVR ile TREND yok. Bu kayıtlar atıldı, boşluklar Ogimet'teki özgün metinlerle dolduruldu. Sonuçta 385 bin rasat kaldı ve yarım saatlik dilimlerin yüzde 99,7'sinde gözlem var. Buradaki en önemli sayı yüzde 1: dilimlerin yalnızca yüzde 1'i sisli, yani veri çok dengesiz."
       : "Most reports come from the Iowa Environmental Mesonet archive. In its older years there are records that are not original. They were produced later from another database and contain no RVR or TREND. These were removed and the gaps were filled with the original texts from Ogimet. About 385 thousand reports remain, and 99.7% of the half-hour slots have an observation. The most important number here is 1%: only 1% of the slots have fog, so the data are very imbalanced.");
  const st = tr ? [["385 018", "METAR/SPECI rasadı (kalite kontrolü sonrası)"], ["%99,7", "gözlem bulunan yarım saatlik dilim"],
                   ["537", "sis olayı, yarısı en çok 2 saat"], ["%1,02", "sisli dilim (görüş < 1000 m)"],
                   ["%99,9", "görüş < 1500 m iken RVR bildirilmesi"], ["109 / 47", "çıkarılan rasat / silinen tekil değer"]]
                : [["385 018", "METAR/SPECI reports after quality control"], ["99.7%", "of half-hour slots with an observation"],
                   ["537", "fog episodes, half of them 2 h at most"], ["1.02%", "of slots with fog (visibility < 1000 m)"],
                   ["99.9%", "RVR reported when visibility < 1500 m"], ["109 / 47", "reports removed / single values deleted"]];
  st.forEach(([b, l], i) => {
    const x = 0.6 + (i % 3) * 4.15, y = 1.45 + Math.floor(i / 3) * 1.85;
    card(s, x, y, 3.85, 1.6, HEX.lt2);
    stat(s, x + 0.25, y + 0.12, 3.4, b, l, { size: 34, lh: 0.55 });
  });
  s.addText(tr ? "Kaynaklar: Iowa Environmental Mesonet (özgün METAR'lar), Ogimet (2005–2012 boşlukları), NOAA Aviation Weather Center (canlı veri ve son 30 günün TAF'ları). RVR ve TREND içermeyen, sonradan üretilmiş kayıtlar kullanılmadı."
                : "Sources: Iowa Environmental Mesonet (original METARs), Ogimet (gaps in 2005–2012), NOAA Aviation Weather Center (live data and the TAFs of the last 30 days). Records produced later, without RVR and TREND, were not used.",
    { x: 0.6, y: 5.35, w: 12.1, h: 0.9, fontSize: 14, color: C.text2, margin: 0, valign: "top", isTextBox: true });
}
{
  const s = slide("CONTENT", tr ? "Yöntem: rasattan tahmine" : "Method: from report to forecast",
    tr ? "Şema soldan sağa okunuyor: arşivler, çözücü ve kalite kontrolü, yarım saatlik ızgara ile 77 öznitelik, modeller ve doğrulama. Alttaki yeşil kutu web uygulaması. Uygulama aynı kodu kullandığı için canlı tahminle çevrimdışı tahmin aynı çıkıyor; 240 karşılaştırmada fark sıfırdı."
       : "Read the diagram from left to right: archives, decoder and quality control, the half-hourly grid with 77 features, models and verification. The green box below is the web application. It uses the same code, so live and offline forecasts are the same; the difference was zero in 240 comparisons.");
  image(s, "architecture.png", 0.6, 1.95, 12.1, 3.6);
}
{
  const s = slide("CONTENT", tr ? "Neyi, hangi bilgiyle tahmin ediyoruz?" : "What do we forecast, and from what?",
    tr ? "İki hedef var. Birincisi sis, yani görüşün 1000 metrenin altına inmesi. İkincisi pist görüş mesafesine göre ILS kategorisi. Sınırlar 550 ve 350 metre; Çamalan ve arkadaşları da Esenboğa için aynı sınırları kullanmış. Modellere 77 öznitelik veriliyor: o anki durum, hava olayları, son saatlerdeki değişim, önceki saatlerin ve günlerin belleği, bir de Güneş ile takvim. Güneş'in birkaç saat sonra nerede olacağı şimdiden bilindiği için onu kullanmak sızıntı sayılmaz."
       : "There are two targets. The first is fog, a visibility below 1000 meters. The second is the ILS category given by the runway visual range. The limits are 550 and 350 meters; Çamalan et al. used the same ones for Esenboğa. The models get 77 features: the current state, the present weather, the change over the last hours, a memory of the previous hours and days, and the sun and calendar. Where the sun will be in a few hours is already known, so using it is not leakage.");
  s.addText(tr ? "Tahmin edilenler (1, 3 ve 6 saat sonrası)" : "Targets (1, 3 and 6 h ahead)",
    { x: 0.6, y: 1.35, w: 5.6, h: 0.45, fontFace: "Cambria", fontSize: 20, bold: true, color: C.text1, margin: 0, isTextBox: true });
  const cats = [[tr ? "Sis: hâkim görüş < 1000 m" : "Fog: prevailing visibility < 1000 m", HEX.dk2],
                [tr ? "CAT I ya da daha iyi: RVR ≥ 550 m" : "CAT I or better: RVR ≥ 550 m", HEX.accent4],
                [tr ? "CAT II: 350 m ≤ RVR < 550 m" : "CAT II: 350 m ≤ RVR < 550 m", HEX.accent5],
                [tr ? "CAT III: RVR < 350 m" : "CAT III: RVR < 350 m", HEX.accent3]];
  cats.forEach(([t, col], i) => {
    const y = 2.0 + i * 0.85;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y, w: 5.6, h: 0.65, rectRadius: 0.08, fill: { color: col }, line: { color: col } });
    s.addText(t, { x: 0.8, y, w: 5.3, h: 0.65, fontSize: 17, bold: true, color: C.background1, valign: "middle", margin: 0, isTextBox: true });
  });
  s.addText(tr ? "Sınırlar: Çamalan vd. (2010) ve ICAO Doc 9365." : "Limits: Çamalan et al. (2010) and ICAO Doc 9365.",
    { x: 0.6, y: 5.5, w: 5.6, h: 0.4, fontSize: 12, color: C.text2, margin: 0, isTextBox: true });
  const groups = tr ? [["Anlık durum", "21", "görüş, RVR, sıcaklık, çiy noktası farkı, nem, rüzgâr"],
                       ["Hava olayları", "11", "sis, pus, çisenti, yağmur, kar"],
                       ["Eğilimler", "19", "son 1, 3 ve 6 saatteki değişim"],
                       ["Bellek", "13", "son 12 saatteki soğuma, son sisten beri geçen süre"],
                       ["Güneş ve takvim", "13", "Güneş yüksekliği, gün doğumuna kalan süre"]]
                    : [["Current state", "21", "visibility, RVR, temperature, dew-point depression, humidity, wind"],
                       ["Present weather", "11", "fog, mist, drizzle, rain, snow"],
                       ["Tendencies", "19", "change over the last 1, 3 and 6 h"],
                       ["Memory", "13", "cooling over the last 12 h, hours since the last fog"],
                       ["Sun and calendar", "13", "solar elevation, time to sunrise"]];
  const hdr = (t) => ({ text: t, options: { bold: true, color: HEX.lt1, fill: { color: HEX.dk1 } } });
  s.addTable([[hdr(tr ? "Grup" : "Group"), hdr("n"), hdr(tr ? "Örnekler" : "Examples")],
              ...groups.map((g) => g.map((c) => ({ text: c })))],
    { x: 6.7, y: 1.4, w: 6.0, colW: [1.7, 0.5, 3.8], fontSize: 14, color: HEX.dk1, border: { type: "solid", color: "D3DBE2", pt: 0.75 },
      fill: { color: "FFFFFF" }, rowH: 0.62, valign: "middle", margin: 0.06, autoPage: false });
}
{
  const s = slide("CONTENT", tr ? "Modeller ve doğrulama" : "Models and validation",
    tr ? "Veri zamana göre bölündü. Rastgele bölünseydi aynı sisin bir yarım saati eğitime, bir sonraki teste düşer ve sonuç olduğundan iyi görünürdü. Altı aileden on üç model aynı veri ve aynı kurallarla eğitildi. Dengesizlik için SMOTE ve sınıf ağırlığı denendi. Olasılıkları bozdukları için veri olduğu gibi bırakıldı, modeller eğitimden sonra kalibre edildi. Test sezonları hiçbir ayar seçiminde kullanılmadı."
       : "The data were split in time. With a random split, one half hour of a fog would go to training and the next one to testing, and the result would look better than it is. Thirteen models from six families were trained with the same data and the same rules. SMOTE and class weights were tried against the imbalance. They distorted the probabilities, so the data were left as they are and the models were calibrated after training. The test seasons were not used to choose any setting.");
  const segs = [[tr ? "Eğitim" : "Training", "2005–2019", 14.5, HEX.dk2], [tr ? "Doğrulama" : "Validation", "2019–2022", 3, HEX.accent2],
                [tr ? "Test" : "Test", "2022–2026", 4, HEX.accent4], [tr ? "Canlı" : "Live", "2026", 1.7, HEX.accent1]];
  let x = 0.6;
  const total = segs.reduce((a, g) => a + g[2], 0), W = 12.1;
  segs.forEach(([n, p, yrs, col]) => {
    const w = (yrs / total) * W;
    s.addShape(pres.shapes.RECTANGLE, { x, y: 1.5, w, h: 0.75, fill: { color: col }, line: { color: "FFFFFF", width: 1 } });
    s.addText([{ text: n, options: { bold: true, breakLine: true } }, { text: p, options: { fontSize: 12 } }],
      { x: x + 0.1, y: 1.5, w: w - 0.12, h: 0.75, fontSize: 15, color: col === HEX.accent1 ? HEX.dk1 : HEX.lt1,
        valign: "middle", margin: 0, isTextBox: true });
    x += w;
  });
  const cols = tr ? [["13 model, 6 aile", ["Doğrusal ve analog: LR, k-NN", "Ağaçlar: RF, XGBoost, LightGBM, CatBoost", "Okunabilir model: EBM", "Sinir ağları: MLP, GRU, LSTM, TCN, Transformer", "Topluluk: açgözlü seçim"]],
                     ["Dengesizlik ve kalibrasyon", ["Dilimlerin yalnızca %1'i sisli", "SMOTE ve sınıf ağırlığı olasılıkları bozdu", "Seçenekler: kalibrasyonsuz, Platt, izotonik", "Uyarı eşiği: doğrulamada en yüksek CSI"]],
                     ["Sızıntıya karşı", ["Öznitelikler yalnızca t anına kadarki rasatlardan", "Hedef, t+h anındaki ayrı bir rasat", "İki otomatik sızıntı testi", "Test sezonları ayar seçiminde kullanılmadı"]]]
                  : [["13 models, 6 families", ["Linear and analog: LR, k-NN", "Trees: RF, XGBoost, LightGBM, CatBoost", "Readable model: EBM", "Neural: MLP, GRU, LSTM, TCN, Transformer", "Ensemble: greedy selection"]],
                     ["Imbalance and calibration", ["Only 1% of the slots have fog", "SMOTE and class weights distorted the probabilities", "Options: none, Platt, isotonic", "Warning threshold: highest CSI in validation"]],
                     ["Against leakage", ["Features only from reports up to t", "Target is a separate report at t+h", "Two automatic leakage tests", "Test seasons not used to choose settings"]]];
  cols.forEach(([h, items], i) => {
    const cx = 0.6 + i * 4.15;
    card(s, cx, 2.7, 3.85, 3.95, HEX.lt2);
    s.addText(h, { x: cx + 0.2, y: 2.85, w: 3.5, h: 0.5, fontFace: "Cambria", fontSize: 19, bold: true, color: C.text1, margin: 0, isTextBox: true });
    bullets(s, items, cx + 0.2, 3.45, 3.5, 3.0, 15);
  });
}

newSection(tr ? "Bulgular" : "Results");
{
  const s = slide("CONTENT", tr ? "Modeller kalıcılığı geçiyor" : "The models beat persistence",
    tr ? "Başlıca ölçüt kritik başarı indeksi, kısaca CSI. Sissiz geçen kolay saatleri hesaba katmıyor. Dört test sezonunda en iyi CSI 1, 3 ve 6 saat için 0,73, 0,47 ve 0,34. Kalıcılıkta aynı değerler 0,65, 0,32 ve 0,13. LightGBM'in kalıcılığa göre kazancı yüzde 12, 45 ve 130, yani süre uzadıkça artıyor. On üç modelin on ikisi üç sürede de kalıcılıktan anlamlı biçimde iyi, tek istisna 1 saatlik analog tahmin. 6 saatlik tahminin sınırını da söylemek gerekir: topluluğun bu süredeki uyarılarının yarısından biraz fazlası boşa çıkıyor."
       : "The main score is the critical success index, CSI. It ignores the easy hours without fog. Over four test seasons the best CSI is 0.73, 0.47 and 0.34 at 1, 3 and 6 hours. For persistence it is 0.65, 0.32 and 0.13. LightGBM gains 12, 45 and 130 percent over persistence, so the gain grows with the lead time. Twelve of the thirteen models are significantly better than persistence at all three lead times, the only exception being the analog forecast at 1 hour. The 6-hour forecast has its limits too: slightly more than half of the ensemble's warnings at this lead time are false.");
  s.addChart(pres.charts.BAR, [
    { name: tr ? "En iyi model" : "Best model", labels: ["1 h", "3 h", "6 h"].map((l) => (tr ? l.replace("h", "sa") : l)), values: [0.729, 0.472, 0.341] },
    { name: tr ? "Kalıcılık" : "Persistence", labels: ["1 h", "3 h", "6 h"].map((l) => (tr ? l.replace("h", "sa") : l)), values: [0.652, 0.321, 0.129] },
  ], { x: 0.6, y: 1.35, w: 7.4, h: 5.3, barDir: "col", barGrouping: "clustered", chartColors: [HEX.accent2, HEX.dk1],
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.00", valAxisMaxVal: 0.9, valAxisMinVal: 0,
    valAxisLabelFormatCode: "0.0", showLegend: true, legendPos: "t", showTitle: true, title: tr ? "Kritik başarı indeksi (CSI), 2022–2026 test sezonları" : "Critical success index (CSI), test seasons 2022–2026",
    titleFontFace: "+mj-lt", titleFontSize: 16, titleColor: HEX.dk1, valGridLine: { color: "E1E7EC", size: 0.5 }, catGridLine: { style: "none" },
    ...chartText });
  stat(s, 8.5, 1.5, 4.2, tr ? "%12, %45, %130" : "12%, 45%, 130%", tr ? "LightGBM'in 1, 3 ve 6 saatte kalıcılığa göre CSI kazancı" : "CSI gain of LightGBM over persistence at 1, 3 and 6 h", { size: 30, color: C.accent2 });
  stat(s, 8.5, 3.15, 4.2, "12 / 13", tr ? "model her sürede kalıcılıktan anlamlı biçimde iyi (istisna: 1 saatte analog)" : "models significantly better at every lead time (exception: analog at 1 h)", { size: 34 });
  stat(s, 8.5, 4.8, 4.2, `FAR ${num(0.517, 2)}`, tr ? "6 saatte topluluğun uyarılarının yarısından biraz fazlası boşa çıkıyor" : "at 6 h slightly more than half of the ensemble's warnings are false", { size: 30, color: C.accent3 });
}
{
  const s = slide("CONTENT", tr ? "13 model aynı koşullarda: topluluk birinci" : "13 models compared: the ensemble comes first",
    tr ? "Burada on üç model aynı koşullarda yan yana. Koyu renk daha iyi demek. Beş skor ve üç öngörü süresinin ortalamasında, diğer modelleri birleştiren topluluk birinci, LightGBM ikinci, LSTM üçüncü. Öndeki modellerin arasındaki farkların çoğu anlamlı değil, asıl fark modellerle kalıcılık arasında. EBM okunabilir bir model ve 1 saatte en iyiden yalnızca 0,001 geride. Yani bu sürede okunabilir bir model seçmek neredeyse hiçbir şey kaybettirmiyor. Süre uzayınca bunun bedeli artıyor."
       : "Here the thirteen models stand side by side under the same conditions. Darker is better. Averaged over five scores and three lead times, the ensemble that combines the others is first, LightGBM second and the LSTM third. Most differences among the leading models are not significant; the real gap is between the models and persistence. The EBM is a readable model and at 1 hour it is only 0.001 behind the best. So at this lead time choosing a readable model costs almost nothing. The price rises as the lead time grows.");
  image(s, "benchmark.png", 0.6, 1.3, 8.4, 3.94);
  stat(s, 9.4, 1.35, 3.3, num(2.3, 1), tr ? "topluluğun ortalama sırası; LightGBM 3,9, LSTM 4,5" : "mean rank of the ensemble; LightGBM 3.9, LSTM 4.5", { size: 36, color: C.accent2 });
  stat(s, 9.4, 3.0, 3.3, num(0.728, 3), tr ? "okunabilir EBM'nin 1 saatlik CSI'sı (en iyi 0,729)" : "CSI of the readable EBM at 1 h (best 0.729)", { size: 36, color: C.accent4 });
  stat(s, 9.4, 4.65, 3.3, tr ? "3 sn" : "3 s", tr ? "LightGBM'in eğitim süresi (EBM 275 sn)" : "training time of LightGBM (EBM 275 s)", { size: 36 });
  s.addText(tr ? "Ekonomik değer (maliyet/kayıp 0,05; 1, 3 ve 6 sa): topluluk 0,89, 0,77 ve 0,70, kalıcılık 0,78, 0,46 ve 0,19. Öndeki modellerin aralarındaki farkların çoğu istatistiksel olarak anlamlı değil."
               : "Economic value (cost/loss 0.05; 1, 3 and 6 h): ensemble 0.89, 0.77 and 0.70, persistence 0.78, 0.46 and 0.19. Most differences among the leading models are not statistically significant.",
    { x: 0.6, y: 5.6, w: 8.4, h: 0.95, fontSize: 15, color: C.text2, margin: 0, valign: "top", isTextBox: true });
}
{
  const s = slide("CONTENT", tr ? "TREND, değişen havayı seyrek bildiriyor" : "The TREND seldom announces a change",
    tr ? "TREND, tahmincinin METAR'ın sonuna eklediği 2 saatlik resmî tahmin. 1 saatte CSI'sı 0,62, yani kalıcılığın bile biraz altında. LightGBM'de bu değer 0,73 ve aradaki 0,106'lık fark anlamlı. Nedenini sağdaki grafik gösteriyor. Test sezonlarında 94 yarım saatlik dilimde bir saat içinde sis oluşmuş, 94 dilimde de var olan sis kalkmış. TREND'in en kötü durumu esas alan okuması bile oluşan sislerin 9'unu, dağılanların 10'unu bildirmiş. LightGBM aynı dilimlerde 22 oluşumu ve 46 dağılmayı bildi. Kalıcılık tanımı gereği hiçbirini bilemez."
       : "The TREND is the official 2-hour forecast that the forecaster adds to the end of the METAR. At 1 hour its CSI is 0.62, even slightly below persistence. LightGBM reaches 0.73, and the difference of 0.106 is significant. The chart on the right shows why. In 94 half-hour slots of the test seasons fog formed within an hour, and in another 94 the existing fog cleared. Even the worst-case reading of the TREND announced only 9 of the fogs that formed and 10 of those that cleared. In the same slots LightGBM forecast 22 formations and 46 clearings. Persistence cannot forecast any of them by definition.");
  const rows = tr ? [["LightGBM", "0,73"], ["Kalıcılık", "0,65"], ["TREND (resmî)", "0,62"]] : [["LightGBM", "0.73"], ["Persistence", "0.65"], ["TREND (official)", "0.62"]];
  s.addText(tr ? "1 saatlik tahminde CSI" : "CSI at 1 h", { x: 0.6, y: 1.45, w: 4.3, h: 0.45, fontFace: "Cambria", fontSize: 20, bold: true, color: C.text1, margin: 0, isTextBox: true });
  rows.forEach(([n, v], i) => {
    const y = 2.05 + i * 0.8;
    card(s, 0.6, y, 4.3, 0.65, i === 0 ? HEX.accent2 : HEX.lt2);
    s.addText(n, { x: 0.8, y, w: 2.8, h: 0.65, fontSize: 17, bold: i === 0, color: i === 0 ? HEX.lt1 : HEX.dk1, valign: "middle", margin: 0, isTextBox: true });
    s.addText(v, { x: 3.4, y, w: 1.3, h: 0.65, fontSize: 22, bold: true, align: "right", color: i === 0 ? HEX.lt1 : HEX.dk1, valign: "middle", margin: 0, isTextBox: true });
  });
  stat(s, 0.6, 4.75, 4.4, tr ? "+0,106" : "+0.106", tr ? "LightGBM ile TREND arasındaki CSI farkı, %95 güven aralığı [0,073; 0,138]" : "CSI difference between LightGBM and the TREND, 95% interval [0.073, 0.138]", { size: 36, color: C.accent2, lh: 0.8 });
  const L = tr ? ["Oluşan sis (94 dilim)", "Dağılan sis (94 dilim)"] : ["Fog that formed (94 slots)", "Fog that cleared (94 slots)"];
  s.addChart(pres.charts.BAR, [
    { name: "LightGBM", labels: L, values: [22, 46] },
    { name: tr ? "TREND, en kötü okuma" : "TREND, worst case", labels: L, values: [9, 10] },
    { name: tr ? "TREND, hâkim okuma" : "TREND, prevailing", labels: L, values: [0, 10] },
    { name: tr ? "Kalıcılık" : "Persistence", labels: L, values: [0, 0] },
  ], { x: 5.3, y: 1.35, w: 7.4, h: 5.3, barDir: "col", barGrouping: "clustered", chartColors: [HEX.accent2, HEX.accent5, HEX.accent1, HEX.dk1],
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0", valAxisMinVal: 0, valAxisMaxVal: 60, valAxisLabelFormatCode: "0",
    showLegend: true, legendPos: "t", showTitle: true, title: tr ? "Bir saat içindeki değişimlerden kaçı bildirildi?" : "How many of the changes within an hour were announced?", titleFontFace: "+mj-lt",
    titleFontSize: 16, titleColor: HEX.dk1, valGridLine: { color: "E1E7EC", size: 0.5 }, catGridLine: { style: "none" }, ...chartText });
}
{
  const s = slide("CONTENT", tr ? "Zor olan, sisin başlangıcı" : "The hard part is the onset of fog",
    tr ? "En az 2 saat sissiz geçtikten sonra oluşan sisleri ayrı saydım. Test sezonlarında 48 tane var ve çalışmanın en zayıf yeri burası. Uyarı eşiğinde topluluk 6 saat önceden 48 başlangıçtan yalnızca 11'ini bildi. Bu yüzden uygulamada eşiğin yarısında bir izleme seviyesi var. LightGBM bu seviyede başlangıçların 1, 3 ve 6 saat önceden yüzde 25, 21 ve 38'ini işaretliyor. Karşılığında CSI biraz düşüyor, 1 saatte 0,73'ten 0,69'a. Dağılma daha kolay: 6 saat önceden LSTM ve EBM yüzde 77'sini bildi, ama bu sürede kalıcılık da yüzde 68'i buluyor."
       : "I counted separately the fogs that form after at least 2 hours without fog. The test seasons have 48 of them, and this is the weakest point of the study. At the warning threshold the ensemble forecast only 11 of the 48 onsets 6 hours ahead. This is why the application has a watch level at half the threshold. At this level LightGBM flags 25, 21 and 38 percent of the onsets 1, 3 and 6 hours ahead. In return the CSI drops a little, from 0.73 to 0.69 at 1 hour. Clearing is easier: 6 hours ahead the LSTM and the EBM forecast 77 percent of the clearings, but persistence also gets 68 percent at this lead time.");
  const L = tr ? ["1 sa", "3 sa", "6 sa"] : ["1 h", "3 h", "6 h"];
  s.addChart(pres.charts.BAR, [
    { name: tr ? "Uyarı eşiği" : "Warning threshold", labels: L, values: [12.5, 6.3, 20.8] },
    { name: tr ? "İzleme seviyesi (eşiğin yarısı)" : "Watch level (half the threshold)", labels: L, values: [25.0, 20.8, 37.5] },
    { name: tr ? "Kalıcılık" : "Persistence", labels: L, values: [0, 2.1, 4.2] },
  ], { x: 0.6, y: 1.35, w: 7.6, h: 5.3, barDir: "col", barGrouping: "clustered", chartColors: [HEX.accent2, HEX.accent1, HEX.dk1],
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0", valAxisMinVal: 0, valAxisMaxVal: 45, valAxisLabelFormatCode: "0", showLegend: true, legendPos: "t",
    showTitle: true, title: tr ? "LightGBM'in önceden işaretlediği sis başlangıçları (%)" : "Fog onsets flagged in advance by LightGBM (%)",
    titleFontFace: "+mj-lt", titleFontSize: 16, titleColor: HEX.dk1, valGridLine: { color: "E1E7EC", size: 0.5 }, catGridLine: { style: "none" }, ...chartText });
  stat(s, 8.7, 1.5, 4.0, "11 / 48", tr ? "topluluğun 6 saat önceden bildiği başlangıç" : "onsets forecast by the ensemble 6 h ahead", { size: 40, color: C.accent3, lh: 0.8 });
  stat(s, 8.7, 3.35, 4.0, tr ? "0,73'ten 0,69'a" : "0.73 to 0.69", tr ? "izleme seviyesinin 1 saatlik CSI'ya bedeli" : "cost of the watch level in CSI at 1 h", { size: 36, lh: 0.8 });
  stat(s, 8.7, 5.2, 4.0, tr ? "%77" : "77%", tr ? "6 saat önceden bilinen dağılmalar (LSTM ve EBM; kalıcılık %68)" : "clearings forecast 6 h ahead (LSTM and EBM; persistence 68%)", { size: 40, color: C.accent4, lh: 0.8 });
}
{
  const s = slide("CONTENT", tr ? "ILS kategorisi tahmini" : "Forecasting the ILS category",
    tr ? "ILS kategorisi sıralı bir değişken. Bu yüzden iki model kuruldu: biri RVR'nin 550 metrenin, öbürü 350 metrenin altına inme olasılığını veriyor. Skor olarak RPSS kullanıldı; sıfır klimatoloji kadar iyi, bir kusursuz demek. Topluluk 1, 3 ve 6 saatte 0,64, 0,43 ve 0,28 alıyor, kalıcılık 6 saatte eksi 0,70'e iniyor. Soldaki matrisler LightGBM'e ait. 1 saat önceden CAT III dilimlerinin yüzde 76'sı doğru sınıfa konmuş. En çok karışan sınıf CAT II, çünkü 350 ile 550 metre arası dar bir geçiş aralığı."
       : "The ILS category is an ordered variable, so two models were built: one gives the probability that the RVR falls below 550 meters, the other below 350 meters. The score is the RPSS; zero means as good as climatology and one means perfect. The ensemble gets 0.64, 0.43 and 0.28 at 1, 3 and 6 hours, while persistence falls to minus 0.70 at 6 hours. The matrices on the left belong to LightGBM. One hour ahead, 76 percent of the CAT III slots were put in the right class. CAT II is confused most, because 350 to 550 meters is a narrow transition range.");
  image(s, "rvr_confusion.png", 0.6, 1.4, 8.4, 3.15);
  const r = tr ? [["0,64", "1 saatte RPSS (topluluk)"], ["0,43", "3 saatte RPSS (topluluk)"], ["0,28", "6 saatte RPSS (topluluk)"]]
               : [["0.64", "RPSS at 1 h (ensemble)"], ["0.43", "RPSS at 3 h (ensemble)"], ["0.28", "RPSS at 6 h (ensemble)"]];
  r.forEach(([b, l], i) => stat(s, 9.4, 1.45 + i * 1.6, 3.3, b, l, { size: 38, color: C.accent2 }));
  bullets(s, tr ? ["Matrisler LightGBM'e ait; CAT III dilimlerinin %76'sı 1 saat önceden doğru sınıfta", "CAT II dar bir geçiş aralığı, komşu sınıflarla karışıyor", "Kalıcılığın RPSS'si 1, 3 ve 6 saatte 0,43, −0,17 ve −0,70"]
                : ["Matrices are for LightGBM; 76% of the CAT III slots in the right class 1 h ahead", "CAT II is a narrow transition range and is confused with its neighbors", "RPSS of persistence at 1, 3 and 6 h: 0.43, −0.17 and −0.70"],
    0.6, 4.85, 8.3, 1.8, 16);
}
{
  const s = slide("CONTENT", tr ? "Model neye bakıyor?" : "What does the model look at?",
    tr ? "SHAP, bir tahmini özniteliklerin katkılarına ayırıyor. 1 saatte katkının yüzde 78'i o anki duruma ait: nem, görüş, çiy noktası farkı. 6 saatte bu pay yüzde 41'e iniyor, Güneş ile takvim yüzde 28'e, bellek yüzde 21'e çıkıyor. Alttaki grafikler 3 saatlik modelden ve radyasyon sisi hakkında bilinenlerle uyuşuyor: çiy noktası farkı 2 dereceyi, rüzgâr 3 knotu geçmiyorsa sis olasılığı artıyor, Güneş yükselince azalıyor."
       : "SHAP splits a forecast into the contributions of the features. At 1 hour, 78 percent of the contribution belongs to the current state: humidity, visibility, dew-point depression. At 6 hours this share falls to 41 percent, while the sun and calendar rise to 28 percent and the memory to 21 percent. The plots below are from the 3-hour model and agree with what is known about radiation fog: the probability rises when the dew-point depression is at most 2 degrees and the wind at most 3 knots, and falls as the sun climbs.");
  image(s, "shap_groups.png", 0.6, 1.25, 4.6, 2.95);
  bullets(s, tr ? ["1 saat: katkının %78'i o anki nem, görüş ve çiy noktası farkından", "6 saat: Güneş ve takvim %28, önceki saatlerin belleği %21", "Çiy noktası farkı ≤ 2 °C ve rüzgâr ≤ 3 kt sis olasılığını artırıyor", "Güneş ufkun yaklaşık 15° üzerine çıkınca katkı eksiye dönüyor"]
                : ["1 h: 78% of the contribution from the current humidity, visibility and dew-point depression", "6 h: sun and calendar 28%, memory of the previous hours 21%", "Dew-point depression ≤ 2 °C and wind ≤ 3 kt raise the probability", "Once the sun is about 15° above the horizon, the contribution turns negative"],
    4.4, 1.5, 8.3, 2.6, 17);
  image(s, "shap_dependence.png", 0.6, 4.35, 12.1, 2.65);
}
{
  const s = slide("CONTENT", tr ? "Örnek olay: 17–18 Aralık 2022" : "Example: 17–18 December 2022",
    tr ? "Test döneminden bir örnek. Sis 17 Aralık'ta öğleden sonra açılmış, 16:50 UTC'de yeniden gelmiş. 16:20'de görüş hâlâ 1200 metreyken 3 saatlik model yüzde 82 olasılıkla sis bekliyordu. Sağdaki grafik nedenini gösteriyor: düşen görüş, 650 metrelik RVR, 1 derecelik çiy noktası farkı ve yüzde 93 nem. Şunu da belirtmek gerekir: sisin 16:50'de geleceğini 3 ya da 6 saat önceden gören bir tahmin yok. Model yarım saat kala uyardı, sonra da sisin gece boyunca süreceğini doğru bildi."
       : "An example from the test period. The fog cleared in the afternoon of 17 December and returned at 16:50 UTC. At 16:20, with the visibility still at 1200 meters, the 3-hour model expected fog with a probability of 82 percent. The chart on the right shows why: the falling visibility, an RVR of 650 meters, a dew-point depression of 1 degree and a humidity of 93 percent. I should also say that no forecast saw 3 or 6 hours ahead that the fog would arrive at 16:50. The model warned half an hour before, and then correctly said that the fog would last through the night.");
  image(s, "case_study.png", 0.6, 1.35, 8.15, 3.0);
  image(s, "shap_waterfall.png", 8.95, 1.35, 3.75, 3.45);
  stat(s, 0.6, 4.5, 3.8, tr ? "0,82" : "0.82", tr ? "16:20 UTC'de verilen 3 saatlik sis olasılığı (eşik 0,33)" : "3-h fog probability issued at 16:20 UTC (threshold 0.33)", { size: 38, color: C.accent3, lh: 0.8 });
  stat(s, 4.8, 4.5, 4.1, tr ? "30 dk" : "30 min", tr ? "sonra, 16:50 UTC'de sis oluştu" : "later, at 16:50 UTC, the fog formed", { size: 38, lh: 0.8 });
  s.addText(tr ? "Sisin geleceğini 3 ya da 6 saat önceden gören bir tahmin yoktu. Sis oluştuktan sonra gece boyunca süreceği doğru bilindi." : "No forecast saw the fog coming 3 or 6 h ahead. Once it had formed, the forecasts correctly said that it would last through the night.",
    { x: 0.6, y: 6.15, w: 12.1, h: 0.7, fontSize: 15, color: C.text2, margin: 0, valign: "top", isTextBox: true });
}

newSection(tr ? "Uygulama ve sonuç" : "Application and conclusion");
{
  const s = slide("CONTENT", tr ? "Canlı erken uyarı uygulaması" : "The live early-warning application",
    tr ? "Uygulama yarım saatte bir yeni METAR'ı alıp aynı kodla tahmin üretiyor ve sonucu herkese açık bir sayfada yayımlıyor. Dört uyarı seviyesi var. Her tahmin kaydediliyor, saati geldiğinde gerçekleşenle karşılaştırılıyor. Temmuz–Ekim 2026 arşivi bu kodla yeniden oynatıldığında her öngörü süresi için 5 700'den fazla tahmin üretildi. O dönemde sis olmadı, sistem de hiç uyarı vermedi. İsterseniz sayfayı canlı açabilirim."
       : "Every half hour the application takes the new METAR, produces a forecast with the same code and publishes it on a public page. There are four alert levels. Every forecast is stored and compared with what happened when its time comes. When the archive of July–October 2026 was replayed with this code, more than 5 700 forecasts were produced for each lead time. There was no fog in that period and the system gave no warning. I can open the page live if you like.");
  image(s, "app_screenshot.png", 0.6, 1.3, 5.75, 5.58);
  bullets(s, tr ? ["Yarım saatte bir yeni METAR ile tahmin (NOAA, yedeği IEM)", "Eğitimdekiyle aynı kod: 240 karşılaştırmada fark 0,0",
                   "Dört seviye: yeşil, sarı (izleme), turuncu, kırmızı", "Tahmini etkileyen etkenler sade bir dille gösteriliyor",
                   "Her tahmin kaydediliyor ve saati gelince otomatik doğrulanıyor", "Temmuz–Ekim 2026: sis yok, yanlış uyarı da yok", "atasakik.github.io/esenboga-fog-nowcasting"]
                : ["A forecast with every new METAR, every half hour (NOAA, IEM as backup)", "Same code as in training: difference 0.0 in 240 comparisons",
                   "Four levels: green, yellow (watch), orange, red", "The factors behind each forecast are shown in plain language",
                   "Every forecast is stored and verified automatically", "July–October 2026: no fog and no false warning", "atasakik.github.io/esenboga-fog-nowcasting"],
    6.75, 1.45, 5.95, 5.3, 18);
}
{
  const s = slide("CONTENT", tr ? "Gerçek zamanlı ilk 46 gün" : "The first 46 days in real time",
    tr ? "Sistem 29 Ekim'den beri gerçek zamanlı çalışıyor. Buradaki kayıt 15 Aralık'ta donduruldu ve 46 günü kapsıyor. Bu sürede beş düşük görüş olayı yaşandı: dört sis, bir kar. Üçünde başlangıçtan önce uyarı verildi. 2 saatten itibaren model kalıcılıktan iyi, örneğin 3 saatte CSI 0,34'e karşı 0,26. 1 saatte ise kalıcılık önde. Ana nedeni 11 Aralık'taki kar: model radyasyon sisini öğrendiği için karı göremedi, tahminciler ise TAF'ta neredeyse bir gün önceden yazmıştı. Beş olay az olduğu için kalıcılığa karşı farkların hiçbiri henüz istatistiksel olarak anlamlı değil."
       : "The system has been running in real time since 29 October. The record used here was frozen on 15 December and covers 46 days. Five low-visibility episodes occurred: four fogs and one snowfall. Before three of them a warning was given. From 2 hours on the model is better than persistence, for example a CSI of 0.34 against 0.26 at 3 hours. At 1 hour persistence is ahead. The main reason is the snowfall of 11 December: the model had learned radiation fog and could not see the snow, while the forecasters had written it in the TAF almost a day ahead. Five episodes are few, so none of the differences from persistence is statistically significant yet.");
  image(s, "live_season.png", 0.6, 1.3, 8.35, 5.3);
  stat(s, 9.3, 1.35, 3.4, tr ? "3 / 5" : "3 of 5", tr ? "başlangıçtan önce uyarı verilen olay, en erkeni 6 saat önce" : "episodes with a warning before the onset, the earliest 6 h ahead", { size: 38, color: C.accent4, lh: 0.8 });
  stat(s, 9.3, 3.15, 3.4, tr ? "0,34 / 0,26" : "0.34 / 0.26", tr ? "3 saatte CSI, model ve kalıcılık; 1 saatte kalıcılık önde (kar)" : "CSI at 3 h, model and persistence; persistence leads at 1 h (snow)", { size: 34, color: C.accent2, lh: 0.8 });
  stat(s, 9.3, 4.95, 3.4, tr ? "5 olay" : "5 episodes", tr ? "az: kalıcılığa karşı farklar henüz istatistiksel olarak anlamlı değil" : "are few: the differences from persistence are not yet statistically significant", { size: 34, color: C.accent3, lh: 0.8 });
}
{
  const s = slide("CLOSING_DARK", tr ? "Sonuç" : "Conclusion",
    tr ? "Özetle, yalnızca havalimanının kendi rasatlarıyla sis 1 saat önceden iyi, 3 saat önceden orta, 6 saat önceden zayıf ama kalıcılıktan çok daha iyi tahmin edilebiliyor. 1 saatte resmî TREND tahminini de geçtik. TAF'ta ise tahminci sayısal modellere de baktığı için kar gibi olayları bir gün önceden görebiliyor, bu yüzden model TAF'ın yanında kullanılmalı. Solda çalışmanın sınırları, sağda bundan sonra yapılacaklar var. Çalışma bir TÜBİTAK 2209-A önerisine de dönüştürüldü. Teşekkür ederim, sorularınız varsa alabilirim."
       : "In short, from the airport's own reports alone fog can be forecast well 1 hour ahead, moderately 3 hours ahead, and 6 hours ahead weakly but much better than by persistence. At 1 hour we also beat the official TREND. For the TAF the forecaster looks at numerical models too and can see events such as snow a day ahead, so the model should be used next to the TAF. The limits of the study are on the left and the next steps on the right. The work has also been turned into a TÜBİTAK 2209-A proposal. Thank you, I will be glad to take your questions.");
  const pts = tr ? [["0,73 / 0,47 / 0,34", "1, 3 ve 6 saatte en iyi CSI (kalıcılık 0,65 / 0,32 / 0,13)"],
                    ["+0,106", "1 saatte resmî TREND tahminine göre CSI farkı"],
                    ["3 / 5 olay", "ilk 46 günlük canlı kayıtta önceden uyarı"]]
                 : [["0.73 / 0.47 / 0.34", "best CSI at 1, 3 and 6 h (persistence 0.65 / 0.32 / 0.13)"],
                    ["+0.106", "CSI gain over the official TREND at 1 h"],
                    ["3 of 5 episodes", "warned in advance in the first 46 days of the live record"]];
  pts.forEach(([b, l], i) => {
    const x = 0.6 + i * 4.15;
    s.addText(b, { x, y: 1.4, w: 3.9, h: 0.8, fontFace: "Cambria", fontSize: 28, bold: true, color: C.accent1, margin: 0, isTextBox: true });
    s.addText(l, { x, y: 2.2, w: 3.7, h: 0.8, fontSize: 15, color: HEX.lt2, margin: 0, valign: "top", isTextBox: true });
  });
  const two = tr ? [["Sınırlar", ["Uyarı eşiğinde sis başlangıçlarının çoğu kaçıyor", "Canlı kayıtta kalıcılığa üstünlük henüz anlamlı değil", "Tek havalimanı, yalnızca yer rasatları"]],
                    ["Bundan sonra", ["Sayısal hava tahminini modele eklemek", "Karı ayrı ele almak", "Kaydı sezon sonuna kadar sürdürüp TAF ile yeniden karşılaştırmak", "Diğer havalimanları (TÜBİTAK 2209-A önerisi)"]]]
                 : [["Limits", ["Most fog onsets are missed at the warning threshold", "The live advantage over persistence is not yet significant", "One airport, surface reports only"]],
                    ["Next steps", ["Add numerical weather prediction to the model", "Handle snow separately", "Keep the record until the end of the season and compare with the TAF again", "Other airports (TÜBİTAK 2209-A proposal)"]]];
  two.forEach(([h, items], i) => {
    const x = 0.6 + i * 6.2;
    s.addText(h, { x, y: 3.35, w: 5.7, h: 0.5, fontFace: "Cambria", fontSize: 20, bold: true, color: C.background1, margin: 0, isTextBox: true });
    s.addText(items.map((t, k, a) => ({ text: t, options: { bullet: true, breakLine: k < a.length - 1 } })),
      { x, y: 3.9, w: 5.8, h: 1.95, fontSize: 16, color: HEX.lt2, paraSpaceAfter: 6, margin: 0.05, valign: "top", isTextBox: true });
  });
  s.addText("github.com/AtaSakik/esenboga-fog-nowcasting", { x: 0.6, y: 6.25, w: 8, h: 0.45, fontSize: 16, color: C.accent1, margin: 0, isTextBox: true,
    hyperlink: { url: "https://github.com/AtaSakik/esenboga-fog-nowcasting" } });
  s.addText(tr ? "Teşekkürler" : "Thank you", { x: 8.9, y: 6.0, w: 3.8, h: 0.8, fontFace: "Cambria", fontSize: 32, bold: true, color: C.background1, align: "right", valign: "middle", margin: 0, isTextBox: true });
}

// ------------------------------------------------------------------ write + theme
const out = path.join(__dirname, tr ? "Esenboga_Sunum_TR.pptx" : "Esenboga_Presentation_EN.pptx");
pres.writeFile({ fileName: out }).then(async () => {
  if (APPLY_THEME) {
    const { applyTheme } = require(APPLY_THEME);
    await applyTheme(out, THEME);
  }
  console.log("wrote", out);
});

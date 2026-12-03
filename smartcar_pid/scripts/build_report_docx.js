// 한컴오피스(한글)에서 열어 편집할 수 있는 리포트 파일(.docx)을 만든다.
// 사용: node scripts/build_report_docx.js  (먼저 python3 scripts/plot_report_figures.py 실행)
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell,
  AlignmentType, WidthType, BorderStyle, ShadingType, VerticalAlign, HeightRule,
} = require("docx");

const OUT = path.join(__dirname, "..", "report");
const FONT = { ascii: "함초롬바탕", eastAsia: "함초롬바탕", hAnsi: "함초롬바탕", cs: "함초롬바탕" };
const MM = (mm) => Math.round((mm / 25.4) * 1440); // mm -> DXA
const PX = (mm) => Math.round((mm / 25.4) * 96);   // mm -> px
const TEXT_W = MM(160);                             // A4 210mm - 좌우 여백 25mm씩

const run = (text, opt = {}) => new TextRun({ text, font: FONT, size: 22, ...opt });
const body = (text) => new Paragraph({
  children: [run(text)], alignment: AlignmentType.JUSTIFIED,
  spacing: { line: 384, after: 120 }, indent: { firstLine: MM(3.5) },
});
const h1 = (text, pageBreakBefore = false) => new Paragraph({
  children: [run(text, { bold: true, size: 28 })], keepNext: true, pageBreakBefore, spacing: { before: 360, after: 160 },
});
const h2 = (text) => new Paragraph({
  children: [run(text, { bold: true, size: 24 })], keepNext: true, spacing: { before: 200, after: 100 },
});
const caption = (text, above) => new Paragraph({
  children: [run(text, { size: 20 })], alignment: AlignmentType.CENTER, keepNext: !!above,
  spacing: above ? { before: 160, after: 80 } : { before: 60, after: 240 },
});
const figure = (file, wmm, ratio) => new Paragraph({
  alignment: AlignmentType.CENTER, keepNext: true, spacing: { before: 160, after: 0 },
  children: [new ImageRun({
    type: "png", data: fs.readFileSync(path.join(OUT, file)),
    transformation: { width: PX(wmm), height: PX(wmm * ratio) },
  })],
});

const border = { style: BorderStyle.SINGLE, size: 6, color: "000000" };
const borders = { top: border, bottom: border, left: border, right: border };
const cell = (text, w, opt = {}) => new TableCell({
  width: { size: w, type: WidthType.DXA }, borders, verticalAlign: VerticalAlign.CENTER,
  margins: { top: 60, bottom: 60, left: 100, right: 100 },
  shading: opt.header ? { type: ShadingType.CLEAR, fill: "E6E6E6", color: "auto" } : undefined,
  children: [new Paragraph({
    alignment: AlignmentType.CENTER, keepNext: !!opt.header,
    children: [run(text, { size: 20, bold: !!opt.header, color: opt.color })],
  })],
});
const table = (widths, rows, heights = []) => new Table({
  width: { size: widths.reduce((a, b) => a + b, 0), type: WidthType.DXA },
  columnWidths: widths, alignment: AlignmentType.CENTER,
  rows: rows.map((r, i) => new TableRow({
    height: heights[i] ? { value: heights[i], rule: HeightRule.ATLEAST } : undefined,
    children: r.map((t, j) => cell(t, widths[j], { header: i === 0, color: t === "[사진 넣기]" ? "808080" : undefined })),
  })),
});

const children = [
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 0, after: 80 },
    children: [run("스마트카의 일정 속도 제어", { bold: true, size: 40 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 80 },
    children: [run("경사와 적재 하중에 따른 PID 제어 성능 평가", { size: 26 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 240 },
    children: [run("제어시스템설계 기말 실습 리포트", { size: 22 })] }),
  new Paragraph({ alignment: AlignmentType.RIGHT, spacing: { after: 240 },
    children: [run("학번:                    이름:                    ")] }),
  body("같은 PID 이득과 같은 목표 속도 60 RPM으로 평지·미적재와 평지·적재를 주행한 결과, 3.0-5.0초 평균 속도는 각각 60.11 RPM과 60.26 RPM으로 거의 같았고, 적재의 영향은 출발 가속 지연과 PWM 증가로 나타났다."),

  h1("1. 제어기 설계"),
  body("목표 속도는 60 RPM, PID 이득은 교재 예제값인 Kp 0.25, Ki 0.000025, Kd 1.25로 정했다."),
  h2("이득을 정한 근거"),
  body("평지·미적재에서 Kp를 0.20, 0.25, 0.30으로 바꿔 각 1회 주행했을 때, Kp 0.25가 목표와의 평균 절대오차가 가장 작았다(Ki와 Kd는 교재값 고정)."),
  caption("표 1. Kp에 따른 평지·미적재 주행 결과", true),
  table([MM(30), MM(60), MM(60)], [
    ["Kp", "3.0-5.0초 평균 속도 (RPM)", "목표와의 평균 오차 (RPM)"],
    ["0.20", "59.01", "2.09"],
    ["0.25", "60.11", "1.43"],
    ["0.30", "59.71", "1.61"],
  ]),
  new Paragraph({ spacing: { after: 120 }, children: [] }),
  body("Ki와 Kd는 교재 예제값을 그대로 썼다. 값을 바꿔 주행해도 목표와의 평균 오차가 1.36-1.76 RPM으로 뚜렷한 차이가 없었다."),
  figure("fig1_gain_selection.png", 150, 9.4 / 7.2),
  caption("그림 1. 이득을 하나씩 바꾼 평지·미적재 주행의 속도 (시리얼 모니터 기록, 주행 7회, 0.1초 간격)"),

  h1("2. 실험 사진", true),
  body("모든 조건에서 목표 60 RPM과 이득(Kp 0.25, Ki 0.000025, Kd 1.25)은 같고, 짐을 실었는지만 다르다."),
  caption("표 2. 실험 조건과 사진", true),
  table([MM(80), MM(80)], [
    ["기준 (평지, 짐 없음)", "적재 (평지, 책을 출발 전에 실음)"],
    ["[사진 넣기]", "[사진 넣기]"],
  ], [0, MM(58)]),

  h1("3. 그래프와 해석"),
  body("같은 이득에서 적재 주행의 속도는 출발 구간에서만 기준보다 늦었고, 약 2초 이후에는 두 주행 모두 목표 60 RPM 부근에서 유지되었다."),
  figure("fig2_noload_vs_load.png", 118, 6.6 / 7.2),
  caption("그림 2. 같은 이득에서 미적재와 적재 주행의 속도(위)와 PWM(아래) (시리얼 모니터 기록, 0.1초 간격, 0.1-5.0초)"),
  h2("속도가 목표에서 벗어난 정도"),
  caption("표 3. 미적재와 적재 주행의 속도 비교", true),
  table([MM(40), MM(40), MM(40), MM(40)], [
    ["조건", "3.0-5.0초 평균 속도 (RPM)", "목표와의 평균 오차 (RPM)", "57-63 RPM에 처음 들어온 시각 (초)"],
    ["평지·미적재 (기준)", "60.11", "1.43", "1.8"],
    ["평지·적재", "60.26", "1.50", "2.1"],
  ]),
  new Paragraph({ spacing: { after: 120 }, children: [] }),
  body("적재 주행의 평균 속도는 기준보다 0.15 RPM 높았다. 차이가 매우 작아서, 기록된 구간에서는 짐을 실어도 평균 속도가 달라지지 않았다."),
  h2("목표 속도로 회복했는지"),
  body("적재 주행은 목표의 ±5%인 57-63 RPM 범위에 기준보다 0.3초 늦게 들어왔고, 그 뒤 5.0초까지 목표 부근을 유지했다."),
  body("제어기는 적재 시 PWM을 평균 7.0 높여 같은 속도를 유지했다. 하중의 영향은 속도 저하가 아니라 출발 가속 지연과 제어 입력 증가로 나타난 것으로 해석된다."),
  h2("다른 이득에서 같은 비교"),
  body("이득을 정하는 과정에서 시험한 다른 조합 6개에서도 미적재와 적재를 같은 이득으로 주행했고, 결과는 위와 같았다."),
  figure("fig3_other_gains.png", 128, 8.4 / 7.2),
  caption("그림 3. 다른 이득 조합 6개에서 미적재와 적재 주행의 속도 (시리얼 모니터 기록, 조합마다 1회씩)"),

  h1("4. 결론"),
  body("목표 속도 60 RPM, PID 이득 Kp 0.25, Ki 0.000025, Kd 1.25로 제어기를 구성하고, 같은 이득으로 평지에서 짐을 싣지 않은 주행과 짐을 실은 주행을 비교하였다. 3.0-5.0초 평균 속도는 미적재 60.11 RPM, 적재 60.26 RPM으로 거의 같았고, 목표와의 평균 오차도 각각 1.43 RPM과 1.50 RPM으로 비슷하였다."),
  body("짐을 실었을 때는 출발 가속이 늦어져 목표의 ±5% 범위에 0.3초 늦게 도달하였고, 평균 PWM이 73.6에서 80.6으로 증가하였다. 즉 PID 제어기는 이득을 바꾸지 않아도 하중 증가를 PWM 증가로 보상하여 목표 속도를 유지하였다. 이득을 하나씩 바꾼 다른 6개 조합에서도 같은 경향이 나타났다."),
  body("다만 각 조건은 1회 주행한 결과이며, 짐은 출발 전에 실었으므로 주행 중에 짐이 실린 직후의 속도 하락과 회복 시간은 측정하지 못하였다."),
];

const doc = new Document({
  styles: { default: { document: { run: { font: FONT, size: 22 } } } },
  sections: [{
    properties: { page: { margin: { top: MM(20), bottom: MM(20), left: MM(25), right: MM(25) } } },
    children,
  }],
});

Packer.toBuffer(doc).then((buf) => {
  const out = path.join(OUT, "스마트카_PID_속도제어_리포트.docx");
  fs.writeFileSync(out, buf);
  console.log("saved", out);
});

// Setzt die Formeln der Berichtsseiten mit MathJax und speichert sie als SVG in formeln.json.
// Aufruf:  npm install mathjax-full@3 && node formeln.js
// \cssId{n1}{...} markiert eine Zahl, die später live aus dem Power-BI-Modell kommt.
const { mathjax } = require('mathjax-full/js/mathjax.js');
const { TeX } = require('mathjax-full/js/input/tex.js');
const { SVG } = require('mathjax-full/js/output/svg.js');
const { liteAdaptor } = require('mathjax-full/js/adaptors/liteAdaptor.js');
const { RegisterHTMLHandler } = require('mathjax-full/js/handlers/html.js');
const { AllPackages } = require('mathjax-full/js/input/tex/AllPackages.js');

const adaptor = liteAdaptor();
RegisterHTMLHandler(adaptor);

const formeln = {
  f1: String.raw`{}_{20}p_{65}=\prod_{k=0}^{19}\left(1-q_{65+k}\right)=\cssId{n1}{60{,}3}\,\%`,
  f2: String.raw`R=\frac{K}{12\cdot\ddot a_{65}^{(12)}\cdot(1+\beta)}=\frac{\cssId{n1}{100.000}\ \text{Euro}}{12\cdot\cssId{n2}{25{,}29}\cdot\cssId{n3}{1{,}015}}\approx\cssId{n4}{325}\ \text{Euro}`,
  f3: String.raw`\begin{gathered}b^{*}=\min\left\{a>65:\ S_R(t)\ge S_P(t)\ \ \forall\,t\ge a\right\}=\cssId{n1}{93}\\[4pt]\text{nur Garantierente:}\quad b^{*}=\cssId{n2}{99}\end{gathered}`,
  f4: String.raw`\text{EPV}=\sum_{m\ge 0}v^{\frac{m}{12}}\,{}_{\frac{m}{12}}p_{65}\,Z_m,\qquad\cssId{n1}{85.021}+\cssId{n2}{14.979}=K`,
  f5: String.raw`\begin{gathered}{\textstyle\prod_{t=1}^{20}}(1+r_t)=1{,}025^{20},\qquad r_1=-30\,\%\\[4pt]\text{Rate mit }\cssId{n1}{68}\text{: }\cssId{n2}{302}\text{ statt }\cssId{n3}{451}\text{, Summe: }\cssId{n4}{108.304}\text{ statt }\cssId{n5}{129.795}\end{gathered}`,
  ziffern: String.raw`0123456789.{,}`,
};

const ergebnis = {};
for (const [name, tex] of Object.entries(formeln)) {
  const doc = mathjax.document('', { InputJax: new TeX({ packages: AllPackages }), OutputJax: new SVG({ fontCache: 'local' }) });
  ergebnis[name] = adaptor.innerHTML(doc.convert(tex, { display: true }));
}
require('fs').writeFileSync('formeln.json', JSON.stringify(ergebnis));
for (const n in ergebnis) console.log(n, ergebnis[n].match(/viewBox="([^"]+)"/)[1]);

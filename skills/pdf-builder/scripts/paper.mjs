/**
 * Paper geometry.
 *
 * A4 portrait is the default. A document may ask for A5, Letter, a custom
 * millimetre size, or a presentation format such as 16:9; `--orientation`
 * swaps width and height. The geometry is injected as `--page-w` / `--page-h`
 * and as an `@page { size }` rule, so covers, plates, dividers and .page-fill
 * follow the paper instead of a hard-coded A4.
 */

const NAMED = {
  A4: [210, 297],
  A5: [148, 210],
  A3: [297, 420],
  A2: [420, 594],
  Letter: [215.9, 279.4],
  Legal: [215.9, 355.6],
  Tabloid: [279.4, 431.8],
  "16:9": [338.667, 190.5], // 13.333 × 7.5 in, the common slide format
  "4:3": [280, 210],
  "16:10": [338.667, 211.667],
  square: [210, 210],
};

const NUM = String.raw`([\d.]+)\s*(mm|cm|in|pt)?`;

function parse(paper) {
  const text = String(paper ?? "A4").trim();
  if (NAMED[text]) return { name: text, size: [...NAMED[text]] };
  const custom = new RegExp(`^${NUM}\\s*[,xX]\\s*${NUM}$`).exec(text);
  if (custom) {
    const factor = (unit) => ({ cm: 10, in: 25.4, pt: 25.4 / 72, mm: 1 }[unit || "mm"]);
    const w = parseFloat(custom[1]) * factor(custom[2]);
    const h = parseFloat(custom[3]) * factor(custom[4]);
    if (w > 0 && h > 0) return { name: `${w}×${h} mm`, size: [w, h] };
  }
  throw new Error(
    `unknown paper "${paper}". Use A4, A5, A3, Letter, Legal, 16:9, 4:3, square, ` +
      `or a custom size such as "210mm,297mm".`,
  );
}

/** @returns {{name: string, width: number, height: number, css: string, cli: string, orientation: string}} */
export function paperGeometry(paper = "A4", orientation = null) {
  const { name, size } = parse(paper);
  let [width, height] = size;
  let resolved = orientation || (width > height ? "landscape" : "portrait");
  if (resolved === "landscape" && width < height) [width, height] = [height, width];
  if (resolved === "portrait" && width > height) [width, height] = [height, width];
  width = Math.round(width * 1000) / 1000;
  height = Math.round(height * 1000) / 1000;
  return {
    name,
    width,
    height,
    orientation: resolved,
    css: `${width}mm ${height}mm`,
    cli: `${width}mm,${height}mm`,
  };
}

/** The CSS that makes the page tokens and the page box agree with the paper. */
export function paperCss(geometry) {
  return (
    `:root { --page-w: ${geometry.width}mm; --page-h: ${geometry.height}mm; }\n` +
    `@page { size: ${geometry.css}; }\n`
  );
}

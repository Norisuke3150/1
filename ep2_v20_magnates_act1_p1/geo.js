// 八町四方(872m)の中心と、国土地理院空中写真の位置合わせ。単位m, x=東, y=南
export const CENTER = [135.84316, 34.60119];
const mx = 1 / (111320 * Math.cos(CENTER[1] * Math.PI / 180)), my = 1 / 110940;
export const HALF = 436, STEP = 872 / 19;
export const SQ = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([x, y]) => [CENTER[0] + x * HALF * mx, CENTER[1] - y * HALF * my]);
// 中央棟から外を向いて左が負
export const place = (s, k) => ({ E: [HALF, k * STEP], W: [-HALF, -k * STEP], S: [-k * STEP, HALF], N: [k * STEP, -HALF] })[s];
// 画像の中心座標px, 1mあたりpx, 傾き(rad)
export const GEO = { gsi: { cx: 2600, cy: 2600, ppm: 3, rot: 0 }, gsi2008: { cx: 2600, cy: 1670, ppm: 2, rot: 0 } };

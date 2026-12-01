// QR-koodi PNG:ksi ilman verkkopalvelua: node tools/qr.mjs <url> <out.png>
import QRCode from "qrcode";
const [url, out] = process.argv.slice(2);
if (!url || !out) { console.error("Käyttö: node tools/qr.mjs <url> <out.png>"); process.exit(1); }
await QRCode.toFile(out, url, { width: 800, margin: 1, color: { dark: "#542583", light: "#FFFFFF" } });
console.log(`QR: ${out}`);

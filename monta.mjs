// Sceglie la pagina del formato, la fotografa fotogramma per fotogramma e la unisce alla musica.
import { execFileSync, spawn } from "node:child_process";
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import puppeteer from "puppeteer-core";
const FPS = 30, url = process.env.DATI;
const r = await fetch(url, { signal: AbortSignal.timeout(60000) });
if (!r.ok) throw new Error("notizie non disponibili: " + r.status);
let d = await r.json();
// Prova di un formato che la funzione non ha dato: si usano le notizie vere salvate in prove/.
const provino = `prove/${(process.env.FORMATO ?? "").replace(/[^a-z]/g, "")}.json`;
if (process.env.PROVA === "true" && d.formato !== process.env.FORMATO && existsSync(provino)) d = JSON.parse(readFileSync(provino, "utf8"));
const FORMATI = { numeri: ["video.html", 3], vero: ["vero.html", 3], classifica: ["classifica.html", 5] };
const formato = Object.hasOwn(FORMATI, d.formato ?? "numeri") ? d.formato ?? "numeri" : null, variante = Number(d.variante) % 3 || 0;
if (d.voci && !formato) throw new Error("formato sconosciuto");
if (!Array.isArray(d.voci) || d.voci.length !== FORMATI[formato][1]) { console.log("Oggi niente reel."); process.exit(0); }
writeFileSync("dati.js", "window.DATI=" + JSON.stringify({ voci: d.voci, variante }).replace(/</g, "\\u003c") + ";");
writeFileSync("ultimo.json", JSON.stringify({ giorno: d.giorno, formato, voci: d.voci }, null, 1) + "\n");
execFileSync("python3", ["musica.py", formato, String(variante)], { stdio: "inherit" });
const b = await puppeteer.launch({ executablePath: "/usr/bin/google-chrome", args: ["--no-sandbox", "--allow-file-access-from-files", "--hide-scrollbars"] });
const p = await b.newPage();
await p.setViewport({ width: 1080, height: 1920 });
await p.goto("file://" + process.cwd() + "/" + FORMATI[formato][0], { waitUntil: "networkidle0", timeout: 60000 });
await p.evaluate(() => window.pronto);
const TOT = await p.evaluate(() => window.DURATA);
if (!(TOT > 5 && TOT < 60)) throw new Error("durata non valida");
const ok = await p.evaluate(() => window.CARATTERI.every((c) => document.fonts.check(c)));
if (!ok) throw new Error("caratteri non caricati");
const f = spawn("ffmpeg", ["-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", String(FPS), "-c:v", "mjpeg", "-i", "-", "-i", "musica.wav", "-t", String(TOT), "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-profile:v", "high", "-preset", "medium", "-crf", "19", "-maxrate", "8M", "-bufsize", "16M", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-movflags", "+faststart", "reel.mp4"], { stdio: ["pipe", "inherit", "inherit"] });
const fine = new Promise((s, n) => f.on("close", (c) => c ? n(new Error("ffmpeg " + c)) : s()));
for (let i = 0; i < Math.round(FPS * TOT); i++) {
  await p.evaluate((t) => scena(t), i / FPS);
  const foto = await p.screenshot({ type: "jpeg", quality: 93, optimizeForSpeed: true });
  if (!f.stdin.write(foto)) await new Promise((s) => f.stdin.once("drain", s));
}
f.stdin.end(); await fine; await b.close();
console.log(`reel.mp4 pronto: ${formato}, ${d.giorno}`);

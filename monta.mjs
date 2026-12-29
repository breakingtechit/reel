// Fotografa video.html fotogramma per fotogramma e lo unisce alla musica.
import { spawn } from "node:child_process";
import { writeFileSync } from "node:fs";
import puppeteer from "puppeteer-core";
const FPS = 30, TOT = 15, url = process.env.DATI;
const r = await fetch(url, { signal: AbortSignal.timeout(60000) });
if (!r.ok) throw new Error("notizie non disponibili: " + r.status);
const d = await r.json();
if (!Array.isArray(d.voci) || d.voci.length !== 3) { console.log("Oggi niente reel."); process.exit(0); }
writeFileSync("dati.js", "window.DATI=" + JSON.stringify({ voci: d.voci }).replace(/</g, "\\u003c") + ";");
writeFileSync("ultimo.json", JSON.stringify({ giorno: d.giorno, voci: d.voci }, null, 1) + "\n");
const b = await puppeteer.launch({ executablePath: "/usr/bin/google-chrome", args: ["--no-sandbox", "--allow-file-access-from-files", "--hide-scrollbars"] });
const p = await b.newPage();
await p.setViewport({ width: 1080, height: 1920 });
await p.goto("file://" + process.cwd() + "/video.html", { waitUntil: "networkidle0", timeout: 60000 });
await p.evaluate(() => window.pronto);
const ok = await p.evaluate(() => document.fonts.check("100px Anton") && document.fonts.check("800 50px Inter"));
if (!ok) throw new Error("caratteri non caricati");
const f = spawn("ffmpeg", ["-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", String(FPS), "-c:v", "mjpeg", "-i", "-", "-i", "musica.wav", "-t", String(TOT), "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-profile:v", "high", "-preset", "medium", "-crf", "19", "-maxrate", "8M", "-bufsize", "16M", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-movflags", "+faststart", "reel.mp4"], { stdio: ["pipe", "inherit", "inherit"] });
const fine = new Promise((s, n) => f.on("close", (c) => c ? n(new Error("ffmpeg " + c)) : s()));
for (let i = 0; i < FPS * TOT; i++) {
  await p.evaluate((t) => scena(t), i / FPS);
  const foto = await p.screenshot({ type: "jpeg", quality: 93, optimizeForSpeed: true });
  if (!f.stdin.write(foto)) await new Promise((s) => f.stdin.once("drain", s));
}
f.stdin.end(); await fine; await b.close();
console.log("reel.mp4 pronto per " + d.giorno);

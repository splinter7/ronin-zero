// Static server for the browser tests. It serves the built site (dist/) the way
// Vercel does: with the headers from vercel.json applied, and with HTTP Range
// support so video seeking works.
//
// Usage: node tests/serve.js <dir> <port> <vercel.json>
const fs = require("fs");
const http = require("http");
const path = require("path");

const [, , dir, port, configPath] = process.argv;
if (!dir || !port || !configPath) {
  console.error("Usage: node tests/serve.js <dir> <port> <vercel.json>");
  process.exit(2);
}

const root = path.resolve(dir);
const rules = (JSON.parse(fs.readFileSync(configPath, "utf8")).headers || [])
  .map((rule) => ({ re: new RegExp("^" + rule.source + "$"), headers: rule.headers }));
const types = {
  ".html": "text/html; charset=utf-8", ".css": "text/css", ".js": "text/javascript",
  ".webp": "image/webp", ".woff2": "font/woff2", ".mp4": "video/mp4", ".webm": "video/webm",
};

http.createServer((req, res) => {
  const urlPath = decodeURIComponent(new URL(req.url, "http://localhost").pathname);
  for (const rule of rules) {
    if (rule.re.test(urlPath)) for (const h of rule.headers) res.setHeader(h.key, h.value);
  }
  const file = path.join(root, urlPath === "/" ? "index.html" : urlPath);
  if (!file.startsWith(root)) { res.writeHead(403).end(); return; }

  fs.stat(file, (err, stat) => {
    if (err || !stat.isFile()) { res.writeHead(404).end("Not found"); return; }
    res.setHeader("Content-Type", types[path.extname(file)] || "application/octet-stream");
    res.setHeader("Accept-Ranges", "bytes");
    const range = req.headers.range && /bytes=(\d*)-(\d*)/.exec(req.headers.range);
    if (range) {
      const start = range[1] ? Number(range[1]) : 0;
      const end = range[2] ? Number(range[2]) : stat.size - 1;
      res.writeHead(206, { "Content-Length": end - start + 1, "Content-Range": `bytes ${start}-${end}/${stat.size}` });
      fs.createReadStream(file, { start, end }).pipe(res);
    } else {
      res.writeHead(200, { "Content-Length": stat.size });
      fs.createReadStream(file).pipe(res);
    }
  });
}).listen(Number(port), "127.0.0.1", () => console.log(`ready on ${port}`));

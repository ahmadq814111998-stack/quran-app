"use strict";
// Simple HTTP Server for Node.js (TypeScript)
// Run: npx ts-node server.ts  OR  tsc server.ts && node server.js
Object.defineProperty(exports, "__esModule", { value: true });
var http = require("http");
var fs = require("fs");
var path = require("path");
var os = require("os");
var port = 8080;
var root = __dirname;
console.log('');
console.log('\x1b[32m============================================\x1b[0m');
console.log('\x1b[32m   Quran App Server Starting...\x1b[0m');
console.log('\x1b[32m============================================\x1b[0m');
console.log('');
// Get local IP address
function getLocalIP() {
    var interfaces = os.networkInterfaces();
    for (var _i = 0, _a = Object.keys(interfaces); _i < _a.length; _i++) {
        var name_1 = _a[_i];
        var netInterface = interfaces[name_1];
        if (netInterface) {
            for (var _b = 0, netInterface_1 = netInterface; _b < netInterface_1.length; _b++) {
                var iface = netInterface_1[_b];
                if (iface.family === 'IPv4' && !iface.internal && !iface.address.startsWith('169.')) {
                    return iface.address;
                }
            }
        }
    }
    return null;
}
var ip = getLocalIP();
console.log('\x1b[33mServer running at:\x1b[0m');
console.log('');
console.log("\u001B[36m  Local:   http://localhost:".concat(port, "\u001B[0m"));
if (ip) {
    console.log("\u001B[36m  Network: http://".concat(ip, ":").concat(port, "\u001B[0m"));
    console.log('');
    console.log('\x1b[32mShare the Network URL with others on same WiFi!\x1b[0m');
}
console.log('');
console.log('\x1b[90mPress Ctrl+C to stop the server\x1b[0m');
console.log('');
// Content types
var mimeTypes = {
    '.html': 'text/html; charset=utf-8',
    '.css': 'text/css; charset=utf-8',
    '.js': 'application/javascript; charset=utf-8',
    '.ts': 'application/typescript; charset=utf-8',
    '.json': 'application/json; charset=utf-8',
    '.png': 'image/png',
    '.jpg': 'image/jpeg',
    '.jpeg': 'image/jpeg',
    '.gif': 'image/gif',
    '.svg': 'image/svg+xml',
    '.ico': 'image/x-icon',
    '.mp3': 'audio/mpeg',
    '.woff': 'font/woff',
    '.woff2': 'font/woff2'
};
var server = http.createServer(function (req, res) {
    try {
        var localPath = (req.url || '/').split('?')[0]; // Remove query string
        if (localPath === '/')
            localPath = '/index.html';
        var filePath = path.join(root, localPath);
        // Security: prevent directory traversal
        if (!filePath.startsWith(root)) {
            res.writeHead(403);
            res.end('403 - Forbidden');
            return;
        }
        if (fs.existsSync(filePath) && fs.statSync(filePath).isFile()) {
            var extension = path.extname(filePath).toLowerCase();
            var contentType = mimeTypes[extension] || 'application/octet-stream';
            res.setHeader('Content-Type', contentType);
            res.setHeader('Access-Control-Allow-Origin', '*');
            var content = fs.readFileSync(filePath);
            res.writeHead(200);
            res.end(content);
            var time = new Date().toLocaleTimeString('en-US', { hour12: false });
            console.log("\u001B[32m".concat(time, " - 200 - ").concat(localPath, "\u001B[0m"));
        }
        else {
            res.writeHead(404);
            res.end('404 - File not found');
            var time = new Date().toLocaleTimeString('en-US', { hour12: false });
            console.log("\u001B[31m".concat(time, " - 404 - ").concat(localPath, "\u001B[0m"));
        }
    }
    catch (err) {
        var errorMessage = err instanceof Error ? err.message : 'Unknown error';
        console.error("\u001B[31mError: ".concat(errorMessage, "\u001B[0m"));
        res.writeHead(500);
        res.end('500 - Internal Server Error');
    }
});
server.on('error', function (err) {
    if (err.code === 'EADDRINUSE') {
        console.log("\u001B[31mError: Port ".concat(port, " is in use. Close other apps and try again.\u001B[0m"));
    }
    else {
        console.error("\u001B[31mError: ".concat(err.message, "\u001B[0m"));
    }
    process.exit(1);
});
server.listen(port, '0.0.0.0', function () {
    console.log('\x1b[32mNetwork access ENABLED - Others can connect!\x1b[0m');
    console.log('');
});

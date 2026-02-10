// Simple HTTP Server for Node.js (TypeScript)
// Run: npx ts-node server.ts  OR  tsc server.ts && node server.js

import * as http from 'http';
import { IncomingMessage, ServerResponse } from 'http';
import * as fs from 'fs';
import * as path from 'path';
import * as os from 'os';

const port: number = 8080;
const root: string = __dirname;

console.log('');
console.log('\x1b[32m============================================\x1b[0m');
console.log('\x1b[32m   Quran App Server Starting...\x1b[0m');
console.log('\x1b[32m============================================\x1b[0m');
console.log('');

// Get local IP address
function getLocalIP(): string | null {
    const interfaces = os.networkInterfaces();
    for (const name of Object.keys(interfaces)) {
        const netInterface = interfaces[name];
        if (netInterface) {
            for (const iface of netInterface) {
                if (iface.family === 'IPv4' && !iface.internal && !iface.address.startsWith('169.')) {
                    return iface.address;
                }
            }
        }
    }
    return null;
}

const ip: string | null = getLocalIP();

console.log('\x1b[33mServer running at:\x1b[0m');
console.log('');
console.log(`\x1b[36m  Local:   http://localhost:${port}\x1b[0m`);
if (ip) {
    console.log(`\x1b[36m  Network: http://${ip}:${port}\x1b[0m`);
    console.log('');
    console.log('\x1b[32mShare the Network URL with others on same WiFi!\x1b[0m');
}
console.log('');
console.log('\x1b[90mPress Ctrl+C to stop the server\x1b[0m');
console.log('');

// Content types
const mimeTypes: Record<string, string> = {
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

const server = http.createServer((req: IncomingMessage, res: ServerResponse): void => {
    try {
        let localPath: string = (req.url || '/').split('?')[0]; // Remove query string
        if (localPath === '/') localPath = '/index.html';

        const filePath: string = path.join(root, localPath);

        // Security: prevent directory traversal
        if (!filePath.startsWith(root)) {
            res.writeHead(403);
            res.end('403 - Forbidden');
            return;
        }

        if (fs.existsSync(filePath) && fs.statSync(filePath).isFile()) {
            const extension: string = path.extname(filePath).toLowerCase();
            const contentType: string = mimeTypes[extension] || 'application/octet-stream';

            res.setHeader('Content-Type', contentType);
            res.setHeader('Access-Control-Allow-Origin', '*');

            const content: Buffer = fs.readFileSync(filePath);
            res.writeHead(200);
            res.end(content);

            const time: string = new Date().toLocaleTimeString('en-US', { hour12: false });
            console.log(`\x1b[32m${time} - 200 - ${localPath}\x1b[0m`);
        } else {
            res.writeHead(404);
            res.end('404 - File not found');

            const time: string = new Date().toLocaleTimeString('en-US', { hour12: false });
            console.log(`\x1b[31m${time} - 404 - ${localPath}\x1b[0m`);
        }
    } catch (err) {
        const errorMessage = err instanceof Error ? err.message : 'Unknown error';
        console.error(`\x1b[31mError: ${errorMessage}\x1b[0m`);
        res.writeHead(500);
        res.end('500 - Internal Server Error');
    }
});

server.on('error', (err: NodeJS.ErrnoException): void => {
    if (err.code === 'EADDRINUSE') {
        console.log(`\x1b[31mError: Port ${port} is in use. Close other apps and try again.\x1b[0m`);
    } else {
        console.error(`\x1b[31mError: ${err.message}\x1b[0m`);
    }
    process.exit(1);
});

server.listen(port, '0.0.0.0', (): void => {
    console.log('\x1b[32mNetwork access ENABLED - Others can connect!\x1b[0m');
    console.log('');
});

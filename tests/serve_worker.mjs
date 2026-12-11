import http from 'node:http';
import fs from 'node:fs/promises';
import {resolve, sep} from 'node:path';
import {fileURLToPath} from 'node:url';
import worker from '../worker.mjs';

const publicRoot=fileURLToPath(new URL('../public/',import.meta.url));
const types={json:'application/json',html:'text/html; charset=utf-8',css:'text/css',js:'application/javascript',gz:'application/gzip',webm:'video/webm'};
const env={ASSETS:{async fetch(request){
  const pathname=new URL(request.url).pathname;
  const file=resolve(publicRoot,pathname==='/'?'index.html':'.'+pathname);
  if(!file.startsWith(resolve(publicRoot)+sep))return new Response(null,{status:404});
  try {
    return new Response(await fs.readFile(file),{headers:{'Content-Type':types[file.split('.').at(-1)]||'application/octet-stream'}});
  } catch {
    return new Response(null,{status:404});
  }
}}};
http.createServer(async (req,res)=>{
  try {
    const response=await worker.fetch(new Request('http://127.0.0.1:8765'+req.url,{method:req.method}),env);
    res.writeHead(response.status,Object.fromEntries(response.headers));
    res.end(Buffer.from(await response.arrayBuffer()));
  }catch(error){
    res.writeHead(500);
    res.end(String(error));
  }
}).listen(8765,'127.0.0.1');

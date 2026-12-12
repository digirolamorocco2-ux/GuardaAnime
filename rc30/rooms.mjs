import site from './worker.mjs';
import {DurableObject} from 'cloudflare:workers';
import {cleanSignal,validRoom} from './signals.mjs';
const path='/api/sala-film/';
export default {
 async fetch(req,env,ctx){
  const u=new URL(req.url);
  if(!u.pathname.startsWith(path))return site.fetch(req,env,ctx);
  const token=u.pathname.slice(path.length);
  if(req.method!=='GET'||req.headers.get('Origin')!==u.origin||req.headers.get('Upgrade')?.toLowerCase()!=='websocket'||!validRoom(token,Date.now()))return new Response('Invito non valido',{status:403});
  return env.GA_ROOM.get(env.GA_ROOM.idFromName(token)).fetch(req)
 }
};
export class FilmRoom extends DurableObject{
 async fetch(req){
  const token=new URL(req.url).pathname.slice(path.length);
  if(!validRoom(token,Date.now())||this.ctx.getWebSockets().length>=8)return new Response('Sala non disponibile',{status:403});
  const pair=new WebSocketPair(),client=pair[0],server=pair[1];
  this.ctx.acceptWebSocket(server);
  server.serializeAttachment({until:Number(token.split('-')[0]),last:0});
  this.count();
  return new Response(null,{status:101,webSocket:client})
 }
 all(packet,except){
  const data=JSON.stringify(packet);
  for(const s of this.ctx.getWebSockets())if(s!==except&&s.readyState===1){try{s.send(data)}catch{}}
 }
 count(except){
  const n=this.ctx.getWebSockets().filter(s=>s!==except&&s.readyState===1).length;
  this.all({count:n},except)
 }
 webSocketMessage(ws,raw){
  const session=ws.deserializeAttachment(),now=Date.now();
  if(!session||session.until<=now){ws.close(1000,'Scaduta');return}
  if(now-session.last<1250)return;
  const signal=cleanSignal(raw);
  if(!signal){ws.close(1008,'Non consentito');return}
  session.last=now;ws.serializeAttachment(session);
  this.all(signal,ws);
  ws.send(JSON.stringify({sent:true}))
 }
 webSocketClose(ws){this.count(ws)}
 webSocketError(ws){this.count(ws)}
}

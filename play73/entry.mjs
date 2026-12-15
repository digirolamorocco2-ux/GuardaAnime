// Final HTML-only presentation layer. Legacy routing, profile and room behavior stay intact.
import rooms, { FilmRoom } from './rooms.mjs';
export { FilmRoom };
const skin='<link rel="icon" href="/play73/tab.png"><link rel="stylesheet" href="/play73/editorial.css"><script defer src="/play73/editorial.js"></script>';
const rename=s=>s.replace(/\bguarda\s*anime\b(?![.-][\w])/gi,'Play');
export function editorial(response,request){
 if(request.method!=='GET'||response.status!==200||!response.headers.get('content-type')?.toLowerCase().includes('text/html'))return response;
 const headers=new Headers(response.headers);
 for(const key of ['content-length','content-encoding','etag','last-modified'])headers.delete(key);
 let present=false,title='';
 const rewrite=new HTMLRewriter()
  .on('html',{element(el){el.setAttribute('data-dr-play','true')}})
  .on('link[href="/play73/editorial.css"]',{element(){present=true}})
  .on('link[rel~="icon"]',{element(el){if(el.getAttribute('href')!=='/play73/tab.png')el.remove()}})
  .on('head',{element(el){el.onEndTag(tag=>{if(!present)tag.before(skin,{html:true})})}})
  .on('title',{text(t){title+=t.text;if(t.lastInTextNode){t.replace(rename(title));title=''}else t.remove()}})
  .on('meta[content]',{element(el){const key=el.getAttribute('name')||el.getAttribute('property')||'';if(/^(og:title|og:site_name|twitter:title|description|application-name|apple-mobile-web-app-title)$/i.test(key)){const v=el.getAttribute('content');if(v)el.setAttribute('content',rename(v))}}})
  .on('img[src*="/studio20/sign.svg"],img[src*="/cinema18/mark.svg"]',{element(el){el.remove()}})
  .on('.brand24,.logo28',{element(el){el.setInnerContent('Play');el.setAttribute('aria-label','Play');el.setAttribute('class',(el.getAttribute('class')||'')+' drPlayWordmark')}})
  .on('.brand18 strong',{element(el){el.setInnerContent('Play')}})
  .on('.brand18[aria-label]',{element(el){el.setAttribute('aria-label','Play')}})
  .on('footer',{text(t){if(t.lastInTextNode)t.replace(rename(t.text))}});
 return rewrite.transform(new Response(response.body,{status:response.status,headers}));
}
export default {async fetch(request,env,ctx){return editorial(await rooms.fetch(request,env,ctx),request)}};

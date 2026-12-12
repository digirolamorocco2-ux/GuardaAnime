async function serveVideo(request,env){
 const asset=await env.ASSETS.fetch(request);
 const header=request.headers.get('Range');
 if(!header||asset.status!==200||request.method!=='GET'||request.headers.has('If-Range'))return asset;
 const match=/^bytes=(\d*)-(\d*)$/i.exec(header.trim());
 if(!match||(!match[1]&&!match[2]))return asset;
 const n=Number(asset.headers.get('Content-Length'));
 if(!Number.isSafeInteger(n)||n<=0||n>25000000||asset.headers.get('Content-Encoding'))return asset;
 const start=match[1]?Number(match[1]):Math.max(0,n-Number(match[2]));
 const end=match[1]&&match[2]?Math.min(n-1,Number(match[2])):n-1;
 if(start>end||start>=n)return new Response(null,{status:416,headers:{'Content-Range':'bytes */'+n}});
 const headers=new Headers(asset.headers);
 headers.set('Content-Range','bytes '+start+'-'+end+'/'+n);
 headers.set('Accept-Ranges','bytes');headers.set('Content-Length',String(end-start+1));
 if(start===0&&end===n-1)return new Response(asset.body,{status:206,headers});
 const bytes=await asset.arrayBuffer();
 return new Response(new Uint8Array(bytes,start,end-start+1),{status:206,headers});
}

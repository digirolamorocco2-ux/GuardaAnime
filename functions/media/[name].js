export async function onRequest({request,env,params}) {
 const name=params.name;
 if(!['morevna-3.mp4','morevna-4.mp4'].includes(name)||!env.MEDIA)return new Response('Not available',{status:404});
 if(!['GET','HEAD'].includes(request.method))return new Response(null,{status:405});
 const obj=await env.MEDIA.head(name);if(!obj)return new Response(null,{status:404});
 const h=new Headers({'Content-Type':'video/mp4','Accept-Ranges':'bytes','Content-Length':String(obj.size),'Cache-Control':'public, max-age=3600'});
 if(request.method==='HEAD')return new Response(null,{headers:h});
 let range=request.headers.get('Range'), start=0,end=obj.size-1;
 if(range){const m=/^bytes=(\d+)-(\d*)$/.exec(range);if(!m)return new Response(null,{status:416,headers:{'Content-Range':`bytes */${obj.size}`}});start=Number(m[1]);end=m[2]?Math.min(Number(m[2]),end):end;if(start>end)return new Response(null,{status:416,headers:{'Content-Range':`bytes */${obj.size}`}});h.set('Content-Range',`bytes ${start}-${end}/${obj.size}`);h.set('Content-Length',String(end-start+1));}
 const data=await env.MEDIA.get(name,range?{range:{offset:start,length:end-start+1}}:{});if(!data)return new Response(null,{status:404});return new Response(data.body,{status:range?206:200,headers:h});
}

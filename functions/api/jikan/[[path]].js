export async function onRequestGet({ request, params }) {
  const path = (params.path || []).join('/');
  if (!/^(?:anime(?:\/[1-9]\d{0,8}(?:\/(?:full|characters|episodes))?)?|top\/anime|seasons\/(?:now|upcoming)|schedules)$/.test(path)) {
    return Response.json({ error: 'Endpoint sconosciuto' }, {status: 404});
  }
  const query = new URL(request.url).searchParams;
  const target = new URL('https://api.jikan.moe/v4/' + path);
  for (const key of ['q','sfw','page','limit','filter','genres','type','status','min_score','order_by','sort','start_date','end_date']) {
    const value = query.get(key);
    if (value && value.length <= 160) target.searchParams.set(key, value);
  }
  try {
    const upstream = await fetch(target, {signal: AbortSignal.timeout(5000), cf:{cacheEverything:true,cacheTtlByStatus:{'200-299':600,'400-599':0}}});
    if (upstream.ok) return new Response(upstream.body, {headers:{'Content-Type':'application/json','Cache-Control':'public, max-age=120'}});
    return Response.json({error:'Jikan non disponibile', upstream:upstream.status}, {status:upstream.status===429?429:502});
  } catch {
    return Response.json({error:'Timeout o rete Jikan non disponibile'}, {status:503});
  }
}

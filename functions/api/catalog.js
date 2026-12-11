export async function onRequestGet({env}) {
  if (!env.CATALOG_DB) return Response.json({error:'D1 non configurato'}, {status:503});
  const release = await env.CATALOG_DB.prepare(
    'SELECT * FROM catalog_release ORDER BY id DESC LIMIT 1'
  ).first();
  return Response.json(release ?? {error:'Snapshot assente'}, {
    status: release ? 200 : 404,
    headers: {'Cache-Control':'public, max-age=3600'}
  });
}

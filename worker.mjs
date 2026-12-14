import {animePage, sitemap} from './anime-pages.mjs';
import { onRequestGet as jikan } from './functions/api/jikan/[[path]].js';

export default {
  async fetch(request, env) {
    const path = new URL(request.url).pathname;
    if ((path.startsWith('/anime/') || /^\/sitemap(?:-[1-9])?\.xml$/.test(path) || path === '/robots.txt') && !['GET','HEAD'].includes(request.method)) {
      return new Response(null, {status:405, headers:{Allow:'GET, HEAD'}});
    }
    const page = /^\/anime\/([1-9]\d{0,8}|x[0-9a-f]{8})\/?$/.exec(path);
    if (page) return animePage(request, env.ASSETS, page[1]);
    if (path.startsWith('/anime/')) return new Response('Scheda assente',{status:404});
    const map = /^\/sitemap(?:-([1-9]))?\.xml$/.exec(path);
    if (map) return sitemap(request, env.ASSETS, map[1]);
    if (path === '/robots.txt') return new Response('User-agent: *\nAllow: /\nSitemap: '+new URL('/sitemap.xml',request.url).href+'\n',{headers:{'Content-Type':'text/plain'}});
    if (path.startsWith('/api/jikan/')) {
      if (request.method !== 'GET') return new Response(null, {status:405, headers:{Allow:'GET'}});
      return jikan({request, params:{path:path.slice('/api/jikan/'.length).split('/')}});
    }
    if (path.startsWith('/api/') || path.startsWith('/media/')) {
      return new Response('Risorsa non disponibile', {status:404});
    }
    return env.ASSETS.fetch(request);
  }
};

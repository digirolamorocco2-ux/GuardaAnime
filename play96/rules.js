/* Play96 - regole sui diritti (stessa logica di rules.py; il test di parita le confronta).
   Non e una consulenza legale: produce una proposta motivata che una persona deve approvare.
   Fonti: L. 633/1941 art. 25 e 32 (70 anni dalla morte; per i film: ultimo sopravvissuto tra
   regista, autori di sceneggiatura e dialoghi, autore della musica creata per il film);
   territorialita del pubblico dominio; licenze Creative Commons. */
(function (root) {
  'use strict';
  const FILM_AUTHOR_ROLES = ['regia', 'sceneggiatura', 'dialoghi', 'musica_originale'];
  const OPEN = { 'CC0': 'cc0', 'CC BY': 'by', 'CC BY-SA': 'by', 'CC BY-ND': 'nd' };
  const NC = /^CC BY-NC/;
  const STATUSES = ['proposta', 'in_verifica', 'approvato', 'pubblicato', 'respinto'];
  const NEXT = { proposta: ['in_verifica', 'respinto'], in_verifica: ['approvato', 'respinto', 'proposta'],
    approvato: ['pubblicato', 'in_verifica', 'respinto'], pubblicato: ['in_verifica'], respinto: ['proposta'] };

  // Pubblico dominio in Italia per opere cinematografiche (art. 32) o altre opere (art. 25).
  function pdItaly(r, year) {
    const authors = (r.authors || []).filter(a => a && a.name);
    const kind = r.work_kind || 'cinematografica';
    if (!authors.length) return { ok: false, why: 'Autori non indicati: impossibile calcolare la durata in Italia.' };
    if (kind === 'cinematografica') {
      const missing = FILM_AUTHOR_ROLES.filter(role => !authors.some(a => a.role === role) && !(r.roles_absent || []).includes(role));
      if (missing.length) return { ok: false, why: 'Ruoli art. 32 mancanti (indicare autore o "assente"): ' + missing.join(', ') + '.' };
    }
    if (authors.some(a => a.alive === true)) return { ok: false, why: 'Almeno un autore rilevante e in vita.' };
    if (authors.some(a => !Number.isInteger(a.death_year))) return { ok: false, why: 'Anno di morte mancante per almeno un autore rilevante.' };
    const last = Math.max(...authors.map(a => a.death_year));
    const freeFrom = last + 71; // tutela fino al 31/12 del 70esimo anno dopo la morte
    return freeFrom <= year
      ? { ok: true, why: `Ultimo autore rilevante morto nel ${last}: libero in Italia dal 1/1/${freeFrom}.` }
      : { ok: false, why: `Ultimo autore rilevante morto nel ${last}: tutelato in Italia fino al 31/12/${last + 70}.` };
  }

  // Modalita consentita: player_interno | link_ufficiale | bloccato, con motivazioni.
  function evaluate(r, opts) {
    const year = (opts && opts.year) || new Date().getFullYear();
    const commercialSite = !opts || opts.commercialSite !== false; // Play ha lo Shop: prudenza
    const why = [], warn = [];
    const territoryOk = Array.isArray(r.territories) && (r.territories.includes('IT') || r.territories.includes('WORLD'));
    if (!territoryOk) why.push('Territorio Italia non confermato.');
    const basis = r.rights_basis;
    let internal = false, link = false;
    if (basis === 'pubblico_dominio_it') {
      const pd = pdItaly(r, year); why.push(pd.why);
      if (pd.ok && r.copy_is_free === true) internal = true;
      else if (pd.ok) why.push('Serve conferma che la copia usata (restauro, colonna sonora aggiunta, sottotitoli) non abbia diritti propri.');
    } else if (basis === 'licenza_aperta') {
      const lic = r.license || '';
      if (NC.test(lic)) {
        why.push(commercialSite ? 'Licenza non commerciale: il sito ha uno Shop, quindi solo link alla fonte salvo autorizzazione scritta.' : 'Licenza non commerciale.');
        link = !!r.official_url;
      } else if (OPEN[lic]) {
        if (!r.license_url) why.push('Manca il link al testo della licenza.');
        else if (OPEN[lic] !== 'cc0' && !(r.credit || '').trim()) why.push('Licenza con attribuzione: manca il credito.');
        else if (OPEN[lic] === 'nd' && r.file_unmodified !== true) why.push('CC BY-ND: consentito solo il file originale non modificato.');
        else if (!r.source_url) why.push('Manca la pagina della fonte del file.');
        else internal = true;
        if (r.license_verified_at_source !== true) { internal = false; why.push('Licenza non ancora verificata sulla pagina della fonte.'); }
      } else why.push('Licenza non riconosciuta: serve revisione manuale.');
    } else if (basis === 'autorizzazione_scritta') {
      if (!(r.permission_ref || '').trim()) why.push('Manca il riferimento al documento di autorizzazione.');
      else if (!(r.permission_scope || []).includes('streaming_interno')) { why.push('L\'autorizzazione non copre lo streaming nel player interno.'); link = !!r.official_url; }
      else internal = true;
    } else if (basis === 'distributore_ufficiale') {
      if (!r.official_url) why.push('Manca il link ufficiale del distributore.');
      else if (r.official_is_rightsholder_channel !== true) why.push('Non confermato che il link sia del titolare o di un distributore autorizzato.');
      else link = true;
    } else {
      why.push('Base giuridica non indicata. "Gratuito online" non equivale a un diritto d\'uso.');
    }
    if (!territoryOk) { internal = false; link = false; }
    if (internal && !r.media_sha256) warn.push('Player interno consentito, ma il file non e ancora presente e verificato (SHA-256): Play96 non scarica video.');
    if (link && r.official_url && !/^https:\/\//.test(r.official_url)) { link = false; why.push('Il link ufficiale deve essere HTTPS.'); }
    const mode = internal ? 'player_interno' : link ? 'link_ufficiale' : 'bloccato';
    return { mode, why, warn };
  }

  // Requisiti per cambiare stato.
  function canTransition(r, to, who, opts) {
    const from = r.status || 'proposta', errors = [];
    if (!STATUSES.includes(to)) errors.push('Stato sconosciuto.');
    else if (!(NEXT[from] || []).includes(to)) errors.push(`Passaggio non consentito: ${from} -> ${to}.`);
    if (['approvato', 'respinto'].includes(to) && !(who || '').trim()) errors.push('Serve il nome di chi decide.');
    if (to === 'approvato') {
      const ev = evaluate(r, opts);
      if (ev.mode === 'bloccato') errors.push('Le verifiche non consentono la pubblicazione: ' + ev.why.join(' '));
      if (!(r.evidence_urls || []).filter(u => /^https:\/\//.test(u)).length) errors.push('Serve almeno una prova (URL HTTPS) dei diritti.');
      if (!(r.title || '').trim()) errors.push('Manca il titolo.');
    }
    if (to === 'pubblicato') errors.push('La pubblicazione avviene solo con l\'export approvato e il build (mai dallo strumento).');
    return { ok: !errors.length, errors };
  }

  const api = { evaluate, canTransition, pdItaly, STATUSES, NEXT, FILM_AUTHOR_ROLES };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.Rights96 = api;
})(typeof window !== 'undefined' ? window : globalThis);

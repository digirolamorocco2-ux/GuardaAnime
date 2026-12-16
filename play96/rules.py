"""Play96 - regole sui diritti (autorevoli in fase di build). Stessa logica di rules.js.
Non e una consulenza legale: produce una proposta motivata che una persona deve approvare.
"""
import datetime, re

FILM_AUTHOR_ROLES = ['regia', 'sceneggiatura', 'dialoghi', 'musica_originale']
OPEN = {'CC0': 'cc0', 'CC BY': 'by', 'CC BY-SA': 'by', 'CC BY-ND': 'nd'}
NC = re.compile(r'^CC BY-NC')
STATUSES = ['proposta', 'in_verifica', 'approvato', 'pubblicato', 'respinto']
NEXT = {'proposta': ['in_verifica', 'respinto'], 'in_verifica': ['approvato', 'respinto', 'proposta'],
        'approvato': ['pubblicato', 'in_verifica', 'respinto'], 'pubblicato': ['in_verifica'], 'respinto': ['proposta']}


def _int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def pd_italy(r, year):
    authors = [a for a in (r.get('authors') or []) if a and a.get('name')]
    kind = r.get('work_kind') or 'cinematografica'
    if not authors:
        return {'ok': False, 'why': 'Autori non indicati: impossibile calcolare la durata in Italia.'}
    if kind == 'cinematografica':
        missing = [role for role in FILM_AUTHOR_ROLES
                   if not any(a.get('role') == role for a in authors) and role not in (r.get('roles_absent') or [])]
        if missing:
            return {'ok': False, 'why': 'Ruoli art. 32 mancanti (indicare autore o "assente"): ' + ', '.join(missing) + '.'}
    if any(a.get('alive') is True for a in authors):
        return {'ok': False, 'why': 'Almeno un autore rilevante e in vita.'}
    if any(not _int(a.get('death_year')) for a in authors):
        return {'ok': False, 'why': 'Anno di morte mancante per almeno un autore rilevante.'}
    last = max(a['death_year'] for a in authors)
    free_from = last + 71
    if free_from <= year:
        return {'ok': True, 'why': f'Ultimo autore rilevante morto nel {last}: libero in Italia dal 1/1/{free_from}.'}
    return {'ok': False, 'why': f'Ultimo autore rilevante morto nel {last}: tutelato in Italia fino al 31/12/{last + 70}.'}


def evaluate(r, opts=None):
    opts = opts or {}
    year = opts.get('year') or datetime.date.today().year
    commercial = opts.get('commercialSite', True) is not False
    why, warn = [], []
    terr = r.get('territories') if isinstance(r.get('territories'), list) else []
    territory_ok = 'IT' in terr or 'WORLD' in terr
    if not territory_ok:
        why.append('Territorio Italia non confermato.')
    basis = r.get('rights_basis')
    internal = link = False
    if basis == 'pubblico_dominio_it':
        pd = pd_italy(r, year); why.append(pd['why'])
        if pd['ok'] and r.get('copy_is_free') is True:
            internal = True
        elif pd['ok']:
            why.append('Serve conferma che la copia usata (restauro, colonna sonora aggiunta, sottotitoli) non abbia diritti propri.')
    elif basis == 'licenza_aperta':
        lic = r.get('license') or ''
        if NC.match(lic):
            why.append('Licenza non commerciale: il sito ha uno Shop, quindi solo link alla fonte salvo autorizzazione scritta.' if commercial else 'Licenza non commerciale.')
            link = bool(r.get('official_url'))
        elif lic in OPEN:
            if not r.get('license_url'):
                why.append('Manca il link al testo della licenza.')
            elif OPEN[lic] != 'cc0' and not (r.get('credit') or '').strip():
                why.append('Licenza con attribuzione: manca il credito.')
            elif OPEN[lic] == 'nd' and r.get('file_unmodified') is not True:
                why.append('CC BY-ND: consentito solo il file originale non modificato.')
            elif not r.get('source_url'):
                why.append('Manca la pagina della fonte del file.')
            else:
                internal = True
            if r.get('license_verified_at_source') is not True:
                internal = False; why.append('Licenza non ancora verificata sulla pagina della fonte.')
        else:
            why.append('Licenza non riconosciuta: serve revisione manuale.')
    elif basis == 'autorizzazione_scritta':
        if not (r.get('permission_ref') or '').strip():
            why.append('Manca il riferimento al documento di autorizzazione.')
        elif 'streaming_interno' not in (r.get('permission_scope') or []):
            why.append("L'autorizzazione non copre lo streaming nel player interno."); link = bool(r.get('official_url'))
        else:
            internal = True
    elif basis == 'distributore_ufficiale':
        if not r.get('official_url'):
            why.append('Manca il link ufficiale del distributore.')
        elif r.get('official_is_rightsholder_channel') is not True:
            why.append('Non confermato che il link sia del titolare o di un distributore autorizzato.')
        else:
            link = True
    else:
        why.append('Base giuridica non indicata. "Gratuito online" non equivale a un diritto d\'uso.')
    if not territory_ok:
        internal = link = False
    if internal and not r.get('media_sha256'):
        warn.append('Player interno consentito, ma il file non e ancora presente e verificato (SHA-256): Play96 non scarica video.')
    if link and r.get('official_url') and not str(r['official_url']).startswith('https://'):
        link = False; why.append('Il link ufficiale deve essere HTTPS.')
    mode = 'player_interno' if internal else 'link_ufficiale' if link else 'bloccato'
    return {'mode': mode, 'why': why, 'warn': warn}


def can_transition(r, to, who, opts=None):
    frm = r.get('status') or 'proposta'; errors = []
    if to not in STATUSES:
        errors.append('Stato sconosciuto.')
    elif to not in NEXT.get(frm, []):
        errors.append(f'Passaggio non consentito: {frm} -> {to}.')
    if to in ('approvato', 'respinto') and not (who or '').strip():
        errors.append('Serve il nome di chi decide.')
    if to == 'approvato':
        ev = evaluate(r, opts)
        if ev['mode'] == 'bloccato':
            errors.append('Le verifiche non consentono la pubblicazione: ' + ' '.join(ev['why']))
        if not [u for u in (r.get('evidence_urls') or []) if str(u).startswith('https://')]:
            errors.append('Serve almeno una prova (URL HTTPS) dei diritti.')
        if not (r.get('title') or '').strip():
            errors.append('Manca il titolo.')
    if to == 'pubblicato':
        errors.append("La pubblicazione avviene solo con l'export approvato e il build (mai dallo strumento).")
    return {'ok': not errors, 'errors': errors}

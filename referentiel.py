"""Rapprochement conservateur avec propositions séparées des liens validés."""
from collections import Counter, defaultdict
from datetime import date
from random import Random
from io_local import DATA, OUT, read, write, dump

SITES = {'N1':'Nord','S1':'Sud','E1':'Est','O1':'Ouest'}
ATELIERS = ['Usinage','Assemblage','Finition','Logistique']
FIELDS = ['reference','id_gmao','site_erp','site_gmao','motif','decision','date_effet']
ASOF = '2026-09-30'


def generate():
    rng=Random(42)
    erp,gmao,history,operations=[],[],[],[]
    write('mapping_sites',[dict(code=k,site=v,atelier=a) for (k,v),a in zip(SITES.items(),ATELIERS)])
    for i in range(1,201):
        j=(i-1)%100+1
        ref=f'ERP-{i:04}'
        serial=f'{i:08}'
        code=list(SITES)[i%4] if i<=192 else ('E1' if i in (193,194,195,198) else 'O1' if i in (197,199) else 'N1')
        label=f'{rng.choice(["Pompe","Moteur","Presse","Convoyeur"])} série {i:03}'
        if j in (20,21,99): label=f'Presse 400 · secteur {(i-1)//100+1}'
        erp.append(dict(reference=' '+ref.lower()+' ',serie=serial if j!=99 else '',site=code,
                        designation=label,criticite='Haute' if j==98 else rng.choice(['Haute','Moyenne','Faible'])))
        if 93<=j<=97: continue
        target=code if j!=100 else 'S1'
        old='N1' if j==2 else target
        key=f'GM-{i:04}'
        if j==2:
            history.append(dict(reference=ref,id_gmao=key,ancien_site=old,nouveau_site=target,
                                date_effet='2026-06-15',preuve=f'MVT-{i:04}'))
        row=dict(id_gmao=key,serie=serial,atelier=ATELIERS[list(SITES).index(target)],
                 statut='Actif',designation=label,maj='2026-09-28')
        gmao.append(row)
        if j==98:
            gmao.append({**row,'id_gmao':key+'B','statut':'En révision','maj':'2026-08-10'})
        for t in (3,7):
            operations.append(dict(ordre=f'OT-{i:04}-{t}',id_gmao=key,
                                  date=f'2026-{t:02}-10',action='Inspection' if t==3 else 'Entretien'))
    operations.append(dict(ordre='OT-9999',id_gmao='GM-ABS',date='2026-07-14',action='Inspection'))
    for name,rows in [('actifs_erp',erp),('actifs_gmao',gmao),('interventions',operations),('transferts',history)]:
        write(name,rows)
    write('decisions_exemple',[dict(reference='ERP-0098',id_gmao='GM-0098',decision='Approuvé',
                                    date_effet='2026-09-30',preuve='Visa fictif A98')])


def norm(text):
    return text.upper().strip()


def clean(site):
    return norm(site).replace(' ','')


def site_at(current,transfers,day):
    date.fromisoformat(day)
    for t in sorted(transfers,key=lambda x:x['date_effet'],reverse=True):
        if date.fromisoformat(t['date_effet'])>date.fromisoformat(day):
            if current!=t['nouveau_site']: raise ValueError('Mouvement incohérent')
            current=t['ancien_site']
    return current


def build(folder=DATA):
    mapping=read('mapping_sites',folder)
    sites={r['code']:r['site'] for r in mapping}
    workshops={r['atelier']:r['code'] for r in mapping}
    inventory=read('actifs_erp',folder)
    machines=read('actifs_gmao',folder)
    serials=Counter(clean(r['serie']) for r in inventory)
    by_serial,by_name=defaultdict(list),defaultdict(list)
    if len(set(r['id_gmao'] for r in machines))!=len(machines):
        raise ValueError('Identifiant GMAO dupliqué')
    if len(set(norm(r['reference']) for r in inventory))!=len(inventory):
        raise ValueError('Identifiant ERP dupliqué')
    machine_ids=set()
    for machine in machines:
        machine['site']=workshops[machine['atelier']]
        machine_ids.add(machine['id_gmao'])
        if clean(machine['serie']): by_serial[clean(machine['serie'])].append(machine)
        by_name[norm(machine['designation'])].append(machine)
    moves=defaultdict(list)
    for move in read('transferts',folder):
        moves[move['id_gmao']].append(move)
    events=defaultdict(list)
    orphans=[]
    for operation in read('interventions',folder):
        key=operation['id_gmao']
        if key not in machine_ids:
            orphans.append(operation)
        else:
            events[key].append(operation)
    for machine in machines:
        key=machine['id_gmao']
        for op in events[key]:
            code=site_at(machine['site'],moves[key],op['date'])
            op['site']=sites[code]
    records=[]
    for idx,r in enumerate(inventory):
        ref=norm(r['reference'])
        serial=clean(r['serie'])
        code=clean(r['site'])
        candidates=by_serial[serial]
        if not serial:
            candidates=by_name[norm(r['designation'])]
            rule='Série absente'
        elif not candidates:
            rule='Aucune série correspondante'
        elif len(candidates)>1 or serials[serial]>1:
            rule='Série multiple'
        elif candidates[0]['site']!=code:
            rule='Sites discordants'
        else:
            rule='Série et site concordants'
        state='Isolé' if not candidates else 'Apparié' if rule=='Série et site concordants' else 'Ambigu'
        records.append(dict(reference=ref,serie=serial,site=sites[code],designation=r['designation'],
                            criticite=r['criticite'],atelier=next(w for w,k in workshops.items() if k==code),
                            statut=state,motif=rule,id_gmao=candidates[0]['id_gmao'] if state=='Apparié' else '',
                            candidats=[x['id_gmao'] for x in candidates],lot=idx//100+1))
    return dict(rows=records,gmao={x['id_gmao']:x for x in machines},sites=sites,
                mouvements=moves,historique=events,orphelins=orphans,arret=ASOF)


def proposals(model,decisions=()):
    accepted={r['id_gmao'] for r in model['rows'] if r['id_gmao']}
    reviews={}
    for d in decisions:
        if d['reference'] in reviews: raise ValueError('Deux décisions pour la même référence')
        if d['decision']!='Approuvé' or not d.get('preuve','').strip():
            raise ValueError('Visa manquant')
        if date.fromisoformat(d['date_effet'])>date.fromisoformat(ASOF):
            raise ValueError('Visa postérieur à l’arrêté')
        reviews[d['reference']]=d
    changes=[]
    for r in model['rows']:
        if r['statut']!='Ambigu' or r['reference'] not in reviews: continue
        d=reviews.pop(r['reference'])
        key=d['id_gmao']
        if key not in r['candidats'] or key in accepted:
            raise ValueError('Candidat inconnu ou déjà lié')
        accepted.add(key)
        changes.append(dict(reference=r['reference'],id_gmao=key,site_erp=r['site'],
                            site_gmao=model['sites'][model['gmao'][key]['site']],motif=r['motif'],
                            decision=d['decision'],date_effet=d['date_effet']))
    if reviews: raise ValueError('Visa hors de la file des ambiguïtés')
    return changes


def export(model):
    rows=model['rows']
    journal=[{**x,'candidats':'|'.join(x['candidats'])} for x in rows]
    write('journal',journal,OUT)
    write('orphelins',model['orphelins'],OUT)
    write('a_instruire',[x for x in journal if not x['id_gmao']],OUT)
    write('modifications',proposals(model),OUT,FIELDS)
    write('simulation_avec_visa',proposals(model,read('decisions_exemple')),OUT,FIELDS)
    dump('manifeste',dict(arret=ASOF,actifs=len(rows),couverture=sum(bool(r['id_gmao']) for r in rows)/len(rows),
         statuts=dict(Counter(r['statut'] for r in rows)),regles=dict(Counter(r['motif'] for r in rows)),
         mouvements=sum(map(len,model['mouvements'].values())),orphelins=len(model['orphelins'])))


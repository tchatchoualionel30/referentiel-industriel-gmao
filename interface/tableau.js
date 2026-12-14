let workshop='',severity='',lot='',reference='ERP-0002',changes=[],filterRule='',list=[];
const linked=new Set(data.rows.filter(r=>r.id_gmao).map(r=>r.id_gmao));
const taken=key=>linked.has(key)||changes.some(x=>x.id_gmao===key);
const chosen=ref=>changes.find(x=>x.reference===ref);
function inspect(ref){
  reference=ref;show(1);
}
function review(ref,key){
  const r=data.rows.find(x=>x.reference===ref);
  if(!r||r.statut!=='Ambigu'||!r.candidats.includes(key)||chosen(ref)||taken(key)||!$('visa').checked) return;
  changes.push({reference:ref,id_gmao:key,site_erp:r.site,site_gmao:data.sites[data.gmao[key].site],motif:r.motif,decision:'Approuvé',date_effet:data.arret});
  show(2);
}
function dossier(x){
  const c=x.candidats.map(k=>data.gmao[k]),a=chosen(x.reference);
  const fields=[['Référence',x.reference],['Désignation',x.designation],['Série',x.serie||'Absente'],['Site',x.site],['Criticité',x.criticite]];
  const affected=c.map(v=>[v.id_gmao,v.serie,data.sites[v.site],v.atelier,v.statut,date(v.maj)]);
  const actions=c.flatMap(v=>(data.historique[v.id_gmao]||[]).map(t=>[v.id_gmao,date(t.date),t.action,t.site,t.ordre]));
  const moves=c.flatMap(v=>(data.mouvements[v.id_gmao]||[]).map(t=>[v.id_gmao,date(t.date_effet),data.sites[t.ancien_site],data.sites[t.nouveau_site],t.preuve]));
  let validation='';
  if(x.statut==='Ambigu'&&!a){
    validation=card('Décision simulée',`<p>Comparer les justificatifs avant de sélectionner un lien. Un identifiant déjà lié reste indisponible.</p><div class="line"></div><label style="display:block"><input id="visa" style="width:auto" type="checkbox" onchange="document.querySelectorAll('.validate').forEach(b=>b.disabled=!this.checked)"> Je simule un visa de la maintenance pour ce rapprochement.</label><p class="row">${c.map(v=>taken(v.id_gmao)?pill(v.id_gmao+' déjà lié','warn'):`<button class="primary validate" disabled onclick="review('${x.reference}','${v.id_gmao}')">Proposer ${v.id_gmao}</button>`).join('')}</p>`);
  }
  return `<div class="row banner"><strong>${x.designation} · ${x.motif}</strong>${select('Référence ERP','reference',list.map(r=>r.reference),reference,'inspect(this.value)')}</div>`+
    '<div class="pair">'+
    card('Fiche ERP simulée',table(['Attribut','Valeur'],fields),pill(x.statut,x.id_gmao?'ok':'warn'))+
    card(x.id_gmao?'GMAO · correspondance':'GMAO · candidats',table(['Clé','Série','Site','Atelier','État','Mise à jour'],affected)+(a?'<p>Visa pour '+a.id_gmao+' enregistré dans la proposition.</p>':''))+'</div>'+validation+
    (moves.length?card('Transferts à date d’effet',table(['Équipement','Date','Départ','Arrivée','Justificatif'],moves)):'')+
    card('Interventions par identifiant GMAO',table(['Équipement','Date','Action','Site à date','Ordre'],actions));
}
function draw(){
  list=data.rows.filter(r=>(!workshop||workshop===r.atelier)&&(!severity||severity===r.criticite)&&(!lot||lot==r.lot));
  if(!list.some(x=>x.reference===reference)) reference=list[0]?.reference||'';
  const exact=list.filter(x=>x.id_gmao).length,open=list.filter(x=>!x.id_gmao),amb=open.filter(x=>x.statut==='Ambigu');
  $('stamp').innerHTML='Arrêté au '+date(data.arret);
  $('filters').innerHTML=select('Parc','lot',[['','Tous les actifs'],['1','Échantillon A'],['2','Échantillon B']],lot,'lot=this.value;draw()')+
    select('Atelier ERP','atelier',[['','Tous les ateliers'],...uniq(data.rows,'atelier')],workshop,'workshop=this.value;draw()')+
    select('Criticité','niveau',[['','Toutes'],'Haute','Moyenne','Faible'],severity,'severity=this.value;draw()')+
    '<button onclick="workshop=severity=lot=\'\';inspect(\'ERP-0002\')">Voir un transfert</button><button onclick="location.reload()">Réinitialiser</button>';
  tabs(['Santé du parc','Fiche équipement','Rapprochements']);
  const kpis=`<div class="kpis">${kpi('Couverture',pct(exact,list.length),exact+' liens fiables sur '+list.length)}${kpi('Sans correspondance',open.length-amb.length,'Aucune série reconnue')}${kpi('Ambiguïtés',amb.length,'Visa requis avant proposition')}${kpi('Criticité haute',open.filter(r=>r.criticite==='Haute').length,'Parmi les '+open.length+' dossiers ouverts')}</div>`;
  let html='';
  if(page===0){
    const dist=uniq(list,'atelier').map(w=>{
      const a=list.filter(r=>r.atelier===w),n=a.filter(r=>r.id_gmao).length;
      return bar(w,n/a.length,n+' / '+a.length,n<a.length*.9);
    }).join('');
    const cause=uniq(open,'motif').map(m=>[m,open.filter(x=>x.motif===m).length]);
    html=kpis+'<div class="pair">'+card('Couverture par atelier','<small>Actifs appariés par série et site sur le parc éligible</small><div class="bars">'+dist+'</div>',pill(list.length+' actifs'))+
      card('Dossiers ouverts par règle',table(['Règle','Actifs'],cause),'<button class="plain" onclick="show(2)">Instruire →</button>')+'</div>'+
      card('Priorité maintenance',table(['Actif','Désignation','Site','Criticité','Constat','Détail'],open.sort((a,b)=>Number(b.criticite==='Haute')-Number(a.criticite==='Haute')).slice(0,5).map(x=>[x.reference,x.designation,x.site,pill(x.criticite,x.criticite==='Haute'?'warn':''),x.motif,`<button onclick="inspect('${x.reference}')">Ouvrir</button>`])),pill(data.orphelins.length+' intervention orpheline sur le parc','warn'));
  }else if(page===1){
    const x=list.find(x=>x.reference===reference);
    html=x?dossier(x):'<div class="banner">Aucun actif dans cette sélection.</div>';
  }else{
    const cases=open.filter(x=>!filterRule||x.motif===filterRule);
    html=card('Propositions avec visa · tout le parc',`<p>Les propositions restent séparées du référentiel. La couverture initiale reste inchangée.</p>${table(['ERP','GMAO','Date d’effet','Règle','Décision'],changes.map((x,i)=>[x.reference,x.id_gmao,date(x.date_effet),x.motif,`<button onclick="changes.splice(${i},1);draw()">Retirer</button>`]))}`,`<button class="primary" onclick="download('modifications',changes)" ${changes.length?'':'disabled'}>Exporter ${changes.length} proposition(s)</button>`)+
      card('File à instruire · '+cases.length,table(['ERP','Atelier','Criticité','Règle','Candidats','Décision'],cases.map(x=>[x.reference,x.atelier,x.criticite,x.motif,x.candidats.length,`<button onclick="inspect('${x.reference}')">${chosen(x.reference)?'Voir le visa':'Examiner'}</button>`])),select('Motif','regle',[['','Tous les motifs'],...uniq(data.rows.filter(x=>!x.id_gmao),'motif')],filterRule,'filterRule=this.value;draw()'))+
      card('Interventions orphelines · tout le parc',table(['Ordre','GMAO','Date','Nature'],data.orphelins.map(x=>[x.ordre,x.id_gmao,date(x.date),x.action])));
  }
  $('view').innerHTML=html;
}
draw();


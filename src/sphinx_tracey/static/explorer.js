/* REQ-066/REQ-067: browser presentation over validated TIF, no source parser. */
(() => {
  "use strict";
  const key = x => JSON.stringify([x.project, x.id]);
  const compare = (a, b) => {
    const aa=Array.from(a), bb=Array.from(b);
    for(let i=0;i<Math.min(aa.length,bb.length);i++) {
      const n=aa[i].codePointAt(0)-bb[i].codePointAt(0);
      if(n) return n;
    }
    return aa.length-bb.length;
  };
  const order = (a,b) => compare(a.project,b.project) || compare(a.id,b.id);
  // Pure portable traversal; only existing direct resolved edges are read.
  const analyze = (model, sources, targets, types=[], direction="forward", depth=1, projects=[]) => {
    const artifacts = model.artifacts.map(a => a.identity)
      .filter(a => !projects.length || projects.includes(a.project));
    const byKey = new Map(artifacts.map(a => [key(a),a]));
    const src = sources.filter(a => byKey.has(key(a))).sort(order);
    const dst = targets.filter(a => byKey.has(key(a))).sort(order);
    const adjacent = new Map(artifacts.map(a => [key(a),[]]));
    const incident = new Set(), paths=[], covered=new Set();
    for(const e of model.relationships) {
      const a=key(e.source), b=key(e.target);
      if(!byKey.has(a)||!byKey.has(b)||(types.length&&!types.includes(e.type))) continue;
      incident.add(a); incident.add(b);
      if(direction!=="backward") adjacent.get(a).push({end:b, edge:e, direction:"forward"});
      if(direction!=="forward") adjacent.get(b).push({end:a, edge:e, direction:"backward"});
    }
    for(const arcs of adjacent.values()) arcs.sort((a,b) => order(byKey.get(a.end),byKey.get(b.end))
      || compare(a.edge.type,b.edge.type) || order(a.edge.source,b.edge.source)
      || order(a.edge.target,b.edge.target) || compare(a.direction,b.direction));
    for(const a of src) {
      const start=key(a), previous=new Map([[start,null]]), queue=[[start,0]];
      for(let pos=0;pos<queue.length;pos++) {
        const [cur,hops]=queue[pos];
        if(depth&&hops>=depth) continue;
        for(const arc of adjacent.get(cur)) if(!previous.has(arc.end)) {
          previous.set(arc.end,{cur,...arc}); queue.push([arc.end,hops+1]);
        }
      }
      for(const b of dst) {
        let cur=key(b);
        if(cur===start||!previous.has(cur)) continue;
        covered.add(start); const steps=[];
        while(cur!==start) {
          const p=previous.get(cur);
          steps.push({...p.edge,direction:p.direction}); cur=p.cur;
        }
        paths.push({source:a,target:b,steps:steps.reverse()});
      }
    }
    const ok=model.validity==="valid"&&model.purpose==="export"&&model.selection.complete&&model.selection.kind==="project";
    return {schemaVersion:"1.0",status:ok?"complete":"unknown",validity:model.validity,
      numerator:covered.size, denominator:src.length,targetCount:dst.length,
      coverage:src.length?100*covered.size/src.length:null,source:src,target:dst,
      covered:src.filter(a=>covered.has(key(a))),uncovered:src.filter(a=>!covered.has(key(a))),
      orphans:src.filter(a=>!incident.has(key(a))),paths};
  };
  if(typeof module!=="undefined"&&module.exports) { module.exports={analyze}; return; }
  const el=(tag,text,cls) => {const e=document.createElement(tag); if(text!==undefined)e.textContent=text; if(cls)e.className=cls; return e;};
  const add=(parent,...children) => {parent.append(...children);return parent;};
  const options=(select,values,selected) => {
    for(const value of values) {const option=el("option",value||"All");option.value=value;option.selected=value===selected;select.append(option);}
  };
  const label=(title,control) => {
    control.setAttribute("aria-label",title);
    return add(el("label"),el("span",title),control);
  };
  const named=(identity) => identity.project+" · "+identity.id;
  const unique=values=>[...new Set(values.filter(Boolean))].sort(compare);
  function mount(root,data) {
    const m=data.model, artifacts=m.artifacts, meta=new Map(data.presentation.map(a=>[key(a.identity),a]));
    const byKey=new Map(artifacts.map(a=>[key(a.identity),a]));
    const sourceById=new Map(m.sources.map(s=>[s.id,s]));
    const evidenceSource=location=>location?.source?sourceById.get(location.source):undefined;
    const initial=JSON.parse(root.dataset.options||"{}");
    const control=el("div",undefined,"tx-controls"), output=el("div",undefined,"tx-output"), detail=el("div",undefined,"tx-detail");
    const history=[]; let current=null;
    const search=el("input"); search.type="search";search.placeholder="ID or title";
    const view=el("select"); options(view,["table","cards","tree","relationships","matrix","findings","paths"],initial.view||"table");
    const family=el("select"); options(family,["",...unique(data.presentation.map(a=>a.family))],initial.family?.length===1?initial.family[0]:"");
    const project=el("select");options(project,["",...unique(artifacts.map(a=>a.identity.project))],initial.project?.length===1?initial.project[0]:"");
    const doc=el("select");options(doc,["",...unique(artifacts.map(a=>a.document))],"");
    const scope=el("select");options(scope,["",...unique(artifacts.map(a=>a.scope.kind))],"");
    const type=el("select");options(type,["",...unique(m.relationshipTypes.map(a=>a.key))],initial.relationship?.length===1?initial.relationship[0]:"");
    const direction=el("select");options(direction,["forward","backward","both"],"forward");
    const target=el("select");options(target,["",...unique(data.presentation.map(a=>a.family))],"");
    const targetProject=el("select");options(targetProject,["",...unique(artifacts.map(a=>a.identity.project))],"");
    const traversal=el("select");options(traversal,["",...unique(artifacts.map(a=>a.identity.project))],"");
    const depth=el("input");depth.type="number";depth.min="0";depth.step="1";depth.value="1";
    const group=el("select");options(group,["containment","project","document","family"],"containment");
    const sort=el("select");options(sort,["identity","title","document","family"],"identity");
    const reset=el("button","Reset filters");reset.type="button";
    const initialFamilies=new Set(initial.family||[]), initialProjects=new Set(initial.project||[]), initialTypes=new Set(initial.relationship||[]);
    let useInitialFamilies=initialFamilies.size>1,useInitialProjects=initialProjects.size>1,useInitialTypes=initialTypes.size>1;
    const multiInitial=(control,values)=>{
      if(values.size<2)return;
      const option=el("option",[...values].join(", "));
      option.value="__initial__";option.selected=true;control.append(option);
    };
    multiInitial(family,initialFamilies);multiInitial(project,initialProjects);multiInitial(type,initialTypes);
    const selectedTypes=()=>useInitialTypes?[...initialTypes]:type.value?[type.value]:[];
    const complete=m.validity==="valid"&&m.purpose==="export"&&m.selection.complete&&m.selection.kind==="project";
    const status=el("p",complete?"Complete model · "+artifacts.length+" artifacts":m.validity+" model · incomplete or unknown evidence; observations are not complete.","tx-notice");
    const btn=(id) => {const b=el("button",named(id));b.type="button";b.onclick=()=>open(id);return b;};
    const link=(id) => {
      const href=meta.get(key(id))?.href;
      // Python supplied native routes; guard against executable schemes again.
      if(!href||/^[\s/]*\/\//.test(href)||(/[\x00-\x1f\x7f\\]/.test(href)||href.trim()!==href)||(/^[a-z][a-z0-9+.-]*:/i.test(href)&&!/^https?:\/\//i.test(href)))return el("span","Destination unavailable");
      const a=el("a","Open documentation");a.setAttribute("href",href);return a;
    };
    const filtered=()=>artifacts.filter(a=>{
      const p=meta.get(key(a.identity)), q=search.value.toLowerCase();
      return (!q||[a.identity.id,a.title||""].some(s=>s.toLowerCase().includes(q))) &&
        (useInitialFamilies?initialFamilies.has(p.family):!family.value||p.family===family.value)&&
        (useInitialProjects?initialProjects.has(a.identity.project):!project.value||a.identity.project===project.value)&&
        (!doc.value||doc.value===a.document)&&(!scope.value||scope.value===a.scope.kind);
    }).sort((a,b)=>{
      const value=x=>sort.value==="family"?meta.get(key(x.identity)).family:String(x[sort.value]||"");
      return (sort.value==="identity"?0:compare(value(a),value(b)))||order(a.identity,b.identity);
    });
    function table(headers,rows) {
      if(!rows.length)return el("p","No matching results.");
      const t=el("table"),head=el("tr");
      for(const h of headers){const th=el("th",h);th.scope="col";head.append(th);}
      t.append(add(el("thead"),head));const body=el("tbody");
      for(const row of rows){const tr=el("tr");for(const cell of row)tr.append(add(el("td"),typeof cell==="string"?document.createTextNode(cell):cell));body.append(tr);}
      t.append(body);return t;
    }
    const edgeRows=edges=>table(["Source","Type","Target","Evidence"],edges.map(e=>[btn(e.source),e.type,btn(e.target),String(e.evidence.length)]));
    function open(id,remember=true) {
      if(current&&remember)history.push(current);current=id;
      const a=byKey.get(key(id));if(!a)return;
      detail.replaceChildren(el("h3",named(id)),el("p",a.title||"No title"),link(id),el("p",(a.document||"Document unavailable")+" · "+a.scope.kind+" · "+a.scope.status));
      const scopeDetails=el("details");
      scopeDetails.append(el("summary","Source and scope provenance"),el("pre",JSON.stringify({
        marker:a.marker,markerSource:evidenceSource(a.marker),scope:a.scope,
        fragmentSources:a.scope.fragments?.map(f=>evidenceSource(f.location)),
      },null,2)));
      detail.append(scopeDetails);
      if(history.length){const back=el("button","Back");back.type="button";back.onclick=()=>open(history.pop(),false);detail.append(back);}
      if(a.parent)detail.append(add(el("p","Parent: "),btn(a.parent)));
      const children=artifacts.filter(x=>x.parent&&key(x.parent)===key(id));
      if(children.length)detail.append(add(el("div"),el("h4","Children"),...children.map(x=>btn(x.identity))));
      for(const [heading,edges] of [["Outgoing",m.relationships.filter(e=>key(e.source)===key(id))],["Incoming",m.relationships.filter(e=>key(e.target)===key(id))]]) {
        detail.append(el("h4",heading),edgeRows(edges));
        for(const e of edges) {
          const d=el("details");d.append(el("summary",e.type+" evidence ("+e.evidence.length+")"));
          for(const witness of e.evidence) {
            const o=m.occurrences.find(x=>x.id===witness.occurrence&&x.declaringProject===witness.declaringProject);
            d.append(el("pre",JSON.stringify({witness,occurrence:o,source:evidenceSource(o?.location)},null,2)));
          }
          detail.append(d);
        }
      }
      const mentions=m.occurrences.filter(o=>o.resolved&&key(o.resolved)===key(id));
      detail.append(el("h4","Authored mentions"),table(["Project","Document","Target","Status"],mentions.map(o=>[o.declaringProject,o.document,o.target,o.status])));
      detail.scrollIntoView({block:"nearest"});
    }
    function tree(items) {
      if(!items.length)return el("p","No matching results.");
      const result=el("div"), maps=new Map();
      if(group.value==="containment") {
        const keys=new Set(items.map(a=>key(a.identity)));
        const children=new Map();
        for(const a of items){const p=a.parent&&keys.has(key(a.parent))?key(a.parent):"";if(!children.has(p))children.set(p,[]);children.get(p).push(a);}
        const branch=(a)=>{const li=add(el("li"),btn(a.identity));if(children.has(key(a.identity)))li.append(add(el("ul"),...children.get(key(a.identity)).map(branch)));return li;};
        return add(result,add(el("ul"),...(children.get("")||[]).map(branch)));
      }
      for(const a of items){const k=group.value==="family"?meta.get(key(a.identity)).family:group.value==="project"?a.identity.project:a.identity.project+" · "+(a.document||"Unknown");if(!maps.has(k))maps.set(k,[]);maps.get(k).push(a);}
      for(const [name,rows] of maps)result.append(add(el("details"),el("summary",name+" ("+rows.length+")"),...rows.map(a=>add(el("p"),btn(a.identity)))));
      return result;
    }
    function render() {
      const rows=filtered(), keys=new Set(rows.map(a=>key(a.identity))), types=selectedTypes();
      const eligible=m.relationships.filter(e=>!types.length||types.includes(e.type));
      const targetRows=artifacts.filter(a=>(!target.value||meta.get(key(a.identity)).family===target.value)&&(!targetProject.value||a.identity.project===targetProject.value));
      const projects=traversal.value?[traversal.value]:[];
      output.replaceChildren(el("p",rows.length+" matching artifacts"));
      if(view.value==="table")output.append(table(["Artifact","Title","Family","Document","Scope"],rows.map(a=>[btn(a.identity),a.title||"",meta.get(key(a.identity)).family,a.document||"",a.scope.kind])));
      if(view.value==="cards")output.append(add(el("div",undefined,"tx-cards"),...rows.map(a=>add(el("div",undefined,"tx-card"),btn(a.identity),el("p",a.title||"No title"),el("p",a.scope.kind),link(a.identity)))));
      if(view.value==="tree")output.append(tree(rows));
      if(view.value==="relationships")output.append(edgeRows(eligible.filter(e=>direction.value==="forward"?keys.has(key(e.source)):direction.value==="backward"?keys.has(key(e.target)):keys.has(key(e.source))||keys.has(key(e.target)))));
      const hops=view.value==="matrix"?1:Number(depth.value);
      if(["findings","paths"].includes(view.value)&&(!depth.value.trim()||!Number.isSafeInteger(hops)||hops<0)) {
        output.append(el("p","Depth must be a nonnegative integer."));return;
      }
      if(view.value==="findings") {
        const result=analyze(m,rows.map(a=>a.identity),targetRows.map(a=>a.identity),types,direction.value,hops,projects);
        output.append(el("h3","Orphans in selected relationship types"),...result.orphans.map(x=>add(el("p"),btn(x))),el("h3","Uncovered sources"),...result.uncovered.map(x=>add(el("p"),btn(x))),el("h3","Unresolved or ambiguous occurrences"),
          table(["Project","Document","Target","Status"],m.occurrences.filter(o=>o.status!=="resolved").map(o=>[o.declaringProject,o.document,o.target,o.status])),el("h3","Pending allocations"),
          table(["ID","Document"],m.pending.map(p=>[p.id,p.document])),el("h3","Diagnostics"),table(["Code","Severity","Message"],m.diagnostics.map(d=>[d.code,d.severity,d.message])));
      }
      if(view.value==="matrix"||view.value==="paths") {
        const result=analyze(m,rows.map(a=>a.identity),targetRows.map(a=>a.identity),types,direction.value,hops,projects);
        output.append(el("p","Coverage: "+result.numerator+"/"+result.denominator+" ("+(result.coverage===null?"no sources":result.coverage.toFixed(2)+"%")+") · "+result.status+(result.targetCount?"":" · no targets")));
        if(view.value==="matrix"){
          const columns=targetRows.slice(0,40), displayed=rows.slice(0,40);
          const matches=new Set();
          const within=id=>!projects.length||projects.includes(id.project);
          for(const e of eligible) {
            if(!within(e.source)||!within(e.target))continue;
            if(direction.value!=="backward")matches.add(JSON.stringify([key(e.source),key(e.target)]));
            if(direction.value!=="forward")matches.add(JSON.stringify([key(e.target),key(e.source)]));
          }
          output.append(el("p","Cells show direct authored edges; self-edges do not count as coverage."));
          if(targetRows.length>40||rows.length>40)output.append(el("p","Matrix shows the first 40 rows/columns; counts cover the full selection. Narrow filters to inspect other cells."));
          output.append(table(["Source",...columns.map(a=>named(a.identity))],displayed.map(a=>[btn(a.identity),...columns.map(b=>{
            const p=matches.has(JSON.stringify([key(a.identity),key(b.identity)]));
            if(!p)return "—";const cell=el("button","✓");cell.type="button";cell.setAttribute("aria-label",named(a.identity)+" to "+named(b.identity));cell.onclick=()=>open(b.identity);return cell;
          })])));
        } else {
          output.append(table(["Source","Target","Canonical path"],result.paths.map(p=>[btn(p.source),btn(p.target),p.steps.map(s=>named(s.source)+" "+s.type+" "+named(s.target)+" ("+s.direction+")").join("; ")])));
        }
        output.append(el("h4","Uncovered sources"),...result.uncovered.map(x=>add(el("p"),btn(x))));
      }
    }
    root.replaceChildren(el("h3","Traceability explorer"),status,control,output,detail);
    for(const [name,c] of [["View",view],["Search",search],["Family",family],["Project",project],["Document",doc],["Scope",scope],["Sort",sort],["Relationship",type],["Direction",direction],["Target family",target],["Target project",targetProject],["Traversal project",traversal],["Max depth (0 = unlimited)",depth],["Tree grouping",group]])control.append(label(name,c));
    control.append(reset);
    output.setAttribute("aria-live","polite");
    for(const c of [view,search,family,project,doc,scope,type,direction,target,targetProject,traversal,depth,group,sort])c.addEventListener(c===search?"input":"change",()=>{if(c===family)useInitialFamilies=c.value==="__initial__";if(c===project)useInitialProjects=c.value==="__initial__";if(c===type)useInitialTypes=c.value==="__initial__";render();});
    reset.onclick=()=>{for(const c of [search,family,project,doc,scope,type,target,targetProject,traversal])c.value="";depth.value="1";direction.value="forward";useInitialFamilies=useInitialProjects=useInitialTypes=false;render();};
    render();
  }
  function boot(){
    const node=document.querySelector(".tracey-explorer-data");if(!node)return;
    const data=JSON.parse(node.textContent);
    for(const root of document.querySelectorAll(".tracey-explorer"))mount(root,data);
  }
  if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",boot,{once:true});else boot();
})();

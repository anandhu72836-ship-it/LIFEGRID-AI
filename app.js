let overviewData = null;
let dashboardMap = null, fullMap = null, categoryChart = null, priorityChart = null, analyticsCategoryChart = null;

const $ = (id) => document.getElementById(id);
const escapeHtml = (value) => String(value ?? "").replace(/[&<>"']/g, ch => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[ch]));
const categoryName = value => ({road_accident:"Road accident",medical:"Medical emergency",fire:"Fire",flood:"Flood",missing_person:"Missing person",other:"Other"}[value] || value);
function toast(message){const el=$("toast");el.textContent=message;el.classList.add("show");setTimeout(()=>el.classList.remove("show"),2800)}
function showPage(name){
  document.querySelectorAll(".page").forEach(p=>p.classList.remove("active"));
  $("page-"+name).classList.add("active");
  document.querySelectorAll(".nav-link").forEach(b=>b.classList.toggle("active",b.dataset.page===name));
  $("page-title").textContent=({dashboard:"Command Centre",incidents:"Incident Management",map:"Operations Map",resources:"Resource Directory",analytics:"Analytics & Insights"})[name];
  if(name==="map") setTimeout(()=>{if(fullMap)fullMap.invalidateSize();},100);
}
document.querySelectorAll(".nav-link").forEach(btn=>btn.addEventListener("click",()=>showPage(btn.dataset.page)));
document.querySelectorAll("[data-goto]").forEach(btn=>btn.addEventListener("click",()=>showPage(btn.dataset.goto)));
$("today-label").textContent=new Date().toLocaleDateString(undefined,{day:"2-digit",month:"short",year:"numeric"}).toUpperCase();

function openModal(){
  $("incident-modal").classList.add("open");
  $("incident-modal").setAttribute("aria-hidden","false");
  $("analysis-result").classList.add("hidden");
}
function closeModal(){
  $("incident-modal").classList.remove("open");
  $("incident-modal").setAttribute("aria-hidden","true");
}
["new-incident-top","new-incident-list","quick-create"].forEach(id=>$(id).addEventListener("click",openModal));
$("close-modal").addEventListener("click",closeModal);
$("incident-modal").addEventListener("click",e=>{if(e.target.id==="incident-modal")closeModal()});

async function api(url,options={}){
  const response=await fetch(url,{headers:{"Content-Type":"application/json"},...options});
  const data=await response.json();
  if(!response.ok)throw new Error(data.error||"Request failed");
  return data;
}
function initMap(elementId){
  if(!window.L || !$(elementId)) return null;
  const map=L.map(elementId).setView([8.15,77.48],10);
  L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",{maxZoom:18,attribution:"&copy; OpenStreetMap contributors"}).addTo(map);
  return map;
}
function addMarker(map,lat,lon,color,title,detail){
  if(!map)return;
  const marker=L.circleMarker([lat,lon],{radius:8,color,fillColor:color,fillOpacity:.85,weight:2}).addTo(map);
  marker.bindPopup(`<b>${escapeHtml(title)}</b><br>${escapeHtml(detail)}`);
}
function renderMaps(data){
  if(!dashboardMap)dashboardMap=initMap("dashboard-map");
  if(!fullMap)fullMap=initMap("full-map");
  [dashboardMap,fullMap].forEach(map=>{
    if(!map)return;
    map.eachLayer(layer=>{if(layer instanceof L.CircleMarker)map.removeLayer(layer)});
    data.hospitals.forEach(h=>addMarker(map,h.latitude,h.longitude,"#6ca8ff",h.name,`Demo hospital · ${h.area} · sample capacity ${h.demo_capacity}`));
    data.responders.forEach(r=>addMarker(map,r.latitude,r.longitude,"#52d6a0",r.name,`Demo ${r.kind} responder · ${r.status}`));
    data.incidents.forEach(i=>addMarker(map,i.latitude,i.longitude,"#ff647c",`Incident #${i.id}`,`${categoryName(i.category)} · ${i.priority} · ${i.status}`));
  });
}
function renderRecent(incidents){
  const list=$("recent-list");
  if(!incidents.length){list.innerHTML='<div class="empty">No demo incidents yet. Create one to begin.</div>';return}
  list.innerHTML=incidents.slice(0,6).map(i=>`<div class="recent-item"><div><b>#${i.id} · ${escapeHtml(categoryName(i.category))}</b><small>${escapeHtml(i.status)} · ${new Date(i.created_at).toLocaleString()}</small></div><span class="priority ${i.priority}">${i.priority}</span></div>`).join("");
}
function renderTable(incidents){
  const body=$("incident-table");
  if(!incidents.length){body.innerHTML='<tr><td colspan="7" class="empty">No incidents submitted yet.</td></tr>';return}
  body.innerHTML=incidents.map(i=>`<tr><td>#${i.id}</td><td><strong>${escapeHtml(categoryName(i.category))}</strong><br><small>${escapeHtml(i.description.slice(0,65))}</small></td><td><span class="priority ${i.priority}">${i.priority}</span></td><td>${i.score}/100</td><td>${escapeHtml(i.assigned_resource||"No matching demo resource")}</td><td><select class="status-select" data-status-id="${i.id}">${["New","Acknowledged","Responding","Resolved"].map(s=>`<option ${i.status===s?"selected":""}>${s}</option>`).join("")}</select></td><td><button class="text-btn" data-view-id="${i.id}">Details</button></td></tr>`).join("");
  document.querySelectorAll("[data-status-id]").forEach(sel=>sel.addEventListener("change",async e=>{
    try{await api(`/api/incidents/${e.target.dataset.statusId}`,{method:"PATCH",body:JSON.stringify({status:e.target.value})});toast("Incident status updated");await loadData()}catch(err){toast(err.message)}
  }));
  document.querySelectorAll("[data-view-id]").forEach(btn=>btn.addEventListener("click",()=>{const i=incidents.find(x=>x.id===Number(btn.dataset.viewId));alert(`INCIDENT #${i.id}\n\nCategory: ${categoryName(i.category)}\nPriority: ${i.priority} (${i.score}/100)\nReason: ${i.reasons}\nDescription: ${i.description}\nAssigned demo resource: ${i.assigned_resource||"None"}\nStatus: ${i.status}\n\nDEMO ONLY — no emergency services contacted.`)}));
}
function renderResources(data){
  $("hospital-list").innerHTML=data.hospitals.map(h=>`<div class="resource-item"><div><b>${escapeHtml(h.name)}</b><small>${escapeHtml(h.area)} · ${escapeHtml(h.facility_type)} · ${h.demo_capacity} sample capacity units</small></div><span class="resource-tag">DEMO DATA</span></div>`).join("");
  $("responder-list").innerHTML=data.responders.map(r=>`<div class="resource-item"><div><b>${escapeHtml(r.name)}</b><small>${escapeHtml(r.kind)} · ${r.status}</small></div><span class="resource-tag">SIMULATED</span></div>`).join("");
}
function chartOrUpdate(existing,canvasId,type,data,options={}){
  if(!window.Chart)return existing;
  if(existing){existing.data=data;existing.update();return existing}
  return new Chart($(canvasId),{type,data,options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{labels:{color:"#9aabc1",font:{size:10}}}},scales:type==="bar"?{x:{ticks:{color:"#9aabc1"},grid:{color:"#26364a"}},y:{ticks:{color:"#9aabc1"},grid:{color:"#26364a"}}}:{},...options}});
}
function renderCharts(incidents){
  const cats=["road_accident","medical","fire","flood","missing_person","other"];
  const catData=cats.map(c=>incidents.filter(i=>i.category===c).length);
  categoryChart=chartOrUpdate(categoryChart,"category-chart","bar",{labels:cats.map(categoryName),datasets:[{label:"Reports",data:catData,backgroundColor:"#4bd6d0",borderRadius:5}]});
  analyticsCategoryChart=chartOrUpdate(analyticsCategoryChart,"analytics-category-chart","doughnut",{labels:cats.map(categoryName),datasets:[{data:catData,backgroundColor:["#4bd6d0","#6ca8ff","#ff647c","#ffb45e","#9c8cff","#52d6a0"],borderWidth:0}]});
  const levels=["CRITICAL","HIGH","MEDIUM","LOW"];
  const counts=levels.map(p=>incidents.filter(i=>i.priority===p).length);
  priorityChart=chartOrUpdate(priorityChart,"priority-chart","bar",{labels:levels,datasets:[{label:"Incidents",data:counts,backgroundColor:["#ff647c","#ffb45e","#e5dc83","#52d6a0"],borderRadius:5}]});
}
async function loadData(){
  try{
    const data=await api("/api/overview");overviewData=data;
    $("stat-total").textContent=data.stats.total;$("stat-active").textContent=data.stats.active;$("stat-critical").textContent=data.stats.critical;$("stat-resolved").textContent=data.stats.resolved;
    $("side-count").textContent=data.stats.active;
    const avg=data.incidents.length?Math.round(data.incidents.reduce((a,b)=>a+b.score,0)/data.incidents.length):0;
    $("avg-score").textContent=avg;$("high-count").textContent=data.incidents.filter(i=>["HIGH","CRITICAL"].includes(i.priority)).length;
    renderRecent(data.incidents);renderTable(data.incidents);renderResources(data);renderMaps(data);renderCharts(data.incidents);
  }catch(err){toast("Could not load dashboard: "+err.message)}
}
$("incident-form").addEventListener("submit",async e=>{
  e.preventDefault();
  const form=new FormData(e.target);const payload=Object.fromEntries(form.entries());
  try{
    const result=await api("/api/incidents",{method:"POST",body:JSON.stringify(payload)});
    const match=result.resource_match?`${escapeHtml(result.resource_match.name)} · ${result.resource_match.distance_km} km away (demo)`:"No available matching demo resource";
    $("analysis-result").innerHTML=`<h3>Analysis complete · ${result.priority}</h3><p><b>Risk score:</b> ${result.score}/100</p><p><b>Why this score?</b></p><ul>${result.reasons.map(r=>`<li>${escapeHtml(r)}</li>`).join("")}</ul><p><b>Suggested resource:</b> ${match}</p><p style="color:#ffc27a">${escapeHtml(result.safety_notice)}</p>`;
    $("analysis-result").classList.remove("hidden");toast("Demo incident submitted");await loadData();
  }catch(err){toast(err.message)}
});
loadData();

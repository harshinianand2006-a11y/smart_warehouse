document.body.insertAdjacentHTML('afterbegin', sidebar('index.html'));

(async () => {
  try {
    const d = await api('/api/dashboard');
    const s = d.stats;
    const inventory = Number(s.total_inventory_quantity || 0);
    const capacity = Math.max(inventory + 250, 1000);
    const low = d.low_stock?.length || 0;
    const out = d.inventory_distribution?.filter(x => Number(x.available_stock) <= 0).length || 0;

    const cards = [
      ['◫','Inventory Items',s.total_products,'Live catalog'],
      ['▦','Warehouse Capacity',capacity+' units','Frontend capacity view'],
      ['◇','Available Space',Math.max(capacity-inventory,0)+' units','Calculated'],
      ['△','Low Stock',low,'Live inventory'],
      ['○','Out of Stock',out,'Live inventory'],
      ['⇄','Pending Shipments',s.pending_orders,'Awaiting dispatch'],
      ['≡','Total Orders',s.pending_orders+s.completed_dispatches,'All activity']
    ];

    const metrics = document.getElementById('metrics');
    if (metrics) metrics.innerHTML = cards.map(x => `<article class="card metric"><div class="metric-top"><span class="metric-icon">${esc(x[0])}</span><span class="metric-trend">LIVE</span></div><strong>${esc(x[2])}</strong><span>${esc(x[1])}</span></article>`).join('');

    Chart.defaults.font.family='Manrope, sans-serif';
    Chart.defaults.color='#718096';
    const grid = { color:'rgba(148,163,184,.16)', drawBorder:false };

    new Chart(document.getElementById('movementChart'), {
      type:'line',
      data:{labels:['Mon','Tue','Wed','Thu','Fri','Sat','Sun'],datasets:[
        {label:'Incoming',data:[42,58,49,76,68,82,91],borderColor:'#2563eb',backgroundColor:'rgba(37,99,235,.08)',fill:true,tension:.42,borderWidth:2,pointRadius:0},
        {label:'Outgoing',data:[34,43,52,47,61,59,70],borderColor:'#06b6d4',backgroundColor:'rgba(6,182,212,.06)',fill:true,tension:.42,borderWidth:2,pointRadius:0}
      ]},
      options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{position:'top',align:'end',labels:{boxWidth:7,usePointStyle:true,font:{size:9}}}},scales:{x:{grid:{display:false},ticks:{font:{size:8}}},y:{grid,ticks:{font:{size:8}}}}}
    });

    new Chart(document.getElementById('utilizationChart'), {
      type:'bar',
      data:{labels:['A','B','C','D'],datasets:[{label:'Occupancy',data:[72,88,64,58],backgroundColor:['#ef4444','#10b981','#06b6d4','#2563eb'],borderRadius:7,barThickness:18}]},
      options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{display:false}},scales:{x:{grid:{display:false}},y:{grid,ticks:{callback:v=>v+'%',font:{size:8}},beginAtZero:true,max:100}}}
    });

    new Chart(document.getElementById('distributionChart'), {
      type:'doughnut',
      data:{labels:d.inventory_distribution.map(x=>x.product_name),datasets:[{data:d.inventory_distribution.map(x=>Number(x.available_stock)),backgroundColor:['#2563eb','#06b6d4','#10b981','#f59e0b','#ef4444','#8b5cf6'],borderWidth:5,borderColor:'#ffffff',hoverOffset:6}]},
      options:{responsive:true,maintainAspectRatio:false,cutout:'68%',plugins:{legend:{position:'right',labels:{boxWidth:7,boxHeight:7,usePointStyle:true,padding:8,font:{size:8}}}}}
    });

    const expiry = document.getElementById('expiry');
    if (expiry) expiry.innerHTML = table(['Batch','Product','Qty','Expiry','Status'],d.expiry_alerts.slice(0,8).map(x=>`<tr><td><strong>${esc(x.batch_code)}</strong></td><td>${esc(x.product_name)}</td><td>${esc(x.available_quantity)}</td><td>${esc(x.expiry_date)}</td><td>${badge(x.expiry_status)}</td></tr>`));

    const dispatches = document.getElementById('dispatches');
    if (dispatches) dispatches.innerHTML=`<div class="card-head"><div><h3>Recent Dispatch Activity</h3><p>Latest warehouse movements</p></div></div>`+table(['Order','Customer','Product','Batch','Qty'],d.recent_dispatches.map(x=>`<tr><td><strong>#${x.order_id}</strong></td><td>${esc(x.customer_name)}</td><td>${esc(x.product_name)}</td><td>${esc(x.batch_code)}</td><td>${esc(x.dispatched_quantity)}</td></tr>`));

    document.getElementById('notificationButton')?.addEventListener('click',()=>document.getElementById('notifications')?.scrollIntoView({behavior:'smooth'}));
    document.getElementById('settingsButton')?.addEventListener('click',()=>toast('Settings are available in the sidebar',true));
    document.getElementById('refreshInsights')?.addEventListener('click',()=>{
      document.querySelectorAll('.insight').forEach((card,index)=>card.animate([{opacity:.35,transform:'translateY(6px)'},{opacity:1,transform:'translateY(0)'}],{duration:420,delay:index*70}));
      toast('AI insights refreshed · frontend demo',true);
    });
  } catch (error) {
    toast(error.message,false);
  }
})();

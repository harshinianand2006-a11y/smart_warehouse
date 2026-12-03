document.body.insertAdjacentHTML('afterbegin',sidebar('index.html'));
(async()=>{try{
const d=await api('/api/dashboard');
const s=d.stats;
const cards=[
['Total Products',s.total_products],['Total Suppliers',s.total_suppliers],['Total Batches',s.total_batches],['Inventory Quantity',s.total_inventory_quantity],
['Pending Orders',s.pending_orders],['Completed Dispatches',s.completed_dispatches],['Damaged Stock',s.total_damaged_stock],['Wastage Cost','₹'+Number(s.total_wastage_cost).toFixed(2)]];
$('#metrics').innerHTML=cards.map(x=>`<div class="card metric"><span>${esc(x[0])}</span><strong>${esc(x[1])}</strong></div>`).join('');
new Chart($('#inventoryChart'),{type:'bar',data:{labels:d.inventory_distribution.map(x=>x.product_name),datasets:[{label:'Available stock',data:d.inventory_distribution.map(x=>Number(x.available_stock)),backgroundColor:'#20c997'}]},options:{responsive:true,plugins:{legend:{display:false}}}});
new Chart($('#supplierChart'),{type:'doughnut',data:{labels:d.supplier_wastage.map(x=>x.supplier_name),datasets:[{data:d.supplier_wastage.map(x=>Number(x.total_loss)),backgroundColor:['#20c997','#247b60','#f59e0b','#ef4444']}]},options:{responsive:true}});
$('#expiry').innerHTML=table(['Batch','Product','Qty','Expiry','Status'],d.expiry_alerts.map(x=>`<tr><td>${esc(x.batch_code)}</td><td>${esc(x.product_name)}</td><td>${esc(x.available_quantity)}</td><td>${esc(x.expiry_date)}</td><td>${badge(x.expiry_status)}</td></tr>`));
$('#dispatches').innerHTML=table(['Order','Customer','Product','Batch','Qty'],d.recent_dispatches.map(x=>`<tr><td>#${x.order_id}</td><td>${esc(x.customer_name)}</td><td>${esc(x.product_name)}</td><td>${esc(x.batch_code)}</td><td>${x.dispatched_quantity}</td></tr>`));
$('#lowstock').innerHTML=table(['Product','Available','Minimum'],d.low_stock.map(x=>`<tr><td>${esc(x.product_name)}</td><td>${x.available_stock}</td><td>${x.minimum_stock}</td></tr>`));
}catch(e){toast(e.message,false)}})();

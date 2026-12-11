import {useEffect,useState} from 'react';
import {api} from '../services/api';
export default function OPMedicines({appointment,onOrder}:{appointment:any,onOrder:()=>void}){
 const [items,setItems]=useState<any[]>([]),[msg,setMsg]=useState(''),[qty,setQty]=useState<Record<number,number>>({}),[busy,setBusy]=useState(false);
 async function load(){try{setItems(await api<any[]>(`/medicines/op/${appointment.id}`))}catch(e){setMsg((e as Error).message)}}
 useEffect(()=>{load();const t=setInterval(load,5000);return()=>clearInterval(t)},[appointment.id]);
 async function order(id:number){setBusy(true);try{await api('/orders',{method:'POST',body:JSON.stringify({appointment_id:appointment.id,items:[{medicine_id:id,quantity:qty[id]||1}]})});setMsg('Order submitted for pharmacist review.');onOrder();load()}catch(e){setMsg((e as Error).message)}finally{setBusy(false)}}
 return <section className="panel"><h2>Medicines from OP #{appointment.id}</h2><p>{appointment.report.medicines||'No medicines prescribed'}</p><p className="muted">Name matches only. Confirm strength and formulation with the pharmacist; no automatic substitutions.</p>{msg&&<p className="notice">{msg}</p>}{!items.length&&<p>No matching catalog items. Ask the pharmacy to add the exact prescribed medicine.</p>}<div className="productgrid">{items.map(m=><article className="product" key={m.id}><h3>{m.name}</h3><strong>₹{m.price}</strong><small>{m.stock} in stock</small><label>Quantity<input type="number" min={1} max={m.stock} value={qty[m.id]||1} onChange={e=>setQty({...qty,[m.id]:Number(e.target.value)})}/></label><button className="primary" disabled={busy||!m.stock||!Number.isInteger(qty[m.id]||1)||(qty[m.id]||1)>m.stock||(qty[m.id]||1)<1} onClick={()=>order(m.id)}>Request order</button></article>)}</div></section>
}

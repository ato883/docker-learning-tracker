const $=s=>document.querySelector(s), list=$("#lessons");
async function api(path,opts={}) {
 const r=await fetch("/api"+path,{headers:{"Content-Type":"application/json"},...opts});
 const d=await r.json().catch(()=>({}));
 if(!r.ok) throw Error(d.error||"Request failed: "+r.status); return d;
}
function esc(v){return String(v).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}
async function refresh(){
 try{
  const a=await api("/lessons"), done=a.filter(x=>x.completed).length;
  $("#total").textContent=a.length;$("#completed").textContent=done;$("#remaining").textContent=a.length-done;
  list.innerHTML=a.length?a.map(x=>`<article class="lesson ${x.completed?"done":""}">
  <div><div class="session">${esc(x.session_name)}</div><code>${esc(x.command_text)}</code><p>${esc(x.explanation)}</p></div>
  <div class="actions"><button class="light" data-toggle="${x.id}" data-done="${x.completed}">${x.completed?"Undo":"Complete"}</button>
  <button class="light" data-delete="${x.id}">Delete</button></div></article>`).join(""):'<p class="empty">No lessons yet. Add your first command above.</p>';
 }catch(e){list.innerHTML=`<p class="empty">Could not load lessons: ${esc(e.message)}</p>`;}
}
async function health(){try{let d=await api("/health");$("#status").textContent=`API ${d.status} · MySQL ${d.database}`;}catch{$("#status").textContent="Backend / database unavailable";}}
$("#form").addEventListener("submit",async e=>{
 e.preventDefault();$("#message").textContent="";
 try{await api("/lessons",{method:"POST",body:JSON.stringify({session_name:$("#session").value,command_text:$("#command").value,explanation:$("#explanation").value})});e.target.reset();$("#message").textContent="Lesson saved.";refresh();}
 catch(err){$("#message").textContent=err.message;}
});
list.addEventListener("click",async e=>{
 const t=e.target.closest("[data-toggle]"),d=e.target.closest("[data-delete]");
 try{
  if(t){await api("/lessons/"+t.dataset.toggle,{method:"PATCH",body:JSON.stringify({completed:t.dataset.done!=="true"})});refresh();}
  if(d&&confirm("Delete this lesson?")){await api("/lessons/"+d.dataset.delete,{method:"DELETE"});refresh();}
 }catch(err){alert(err.message);}
});
$("#refresh").addEventListener("click",refresh);health();refresh();

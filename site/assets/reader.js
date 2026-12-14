const $=s=>document.querySelector(s), all=s=>Array.from(document.querySelectorAll(s)), root=document.documentElement;
function read(k){try{return localStorage.getItem(k)}catch{return null}}
function remember(k,v){try{localStorage.setItem(k,v)}catch{}}
function link(url,label){const a=document.createElement("a");a.href=url;a.textContent=label;return a}
const dl=$("#downloads");
document.addEventListener("click",e=>{if(!dl.contains(e.target)||e.target.closest(".drop a"))dl.open=false});
$("#theme").onclick=()=>remember("linux-reader-theme",root.classList.toggle("dark")?"dark":"light");
const side=$("#sidebar"), menu=$("#menu"), veil=$("#veil"), media=matchMedia("(max-width:940px)");
function drawer(open){
 root.classList.toggle("drawer",open);menu.setAttribute("aria-expanded",open);veil.hidden=!open;
 for(const el of all("main,header,#rail,#top"))el.inert=open;
 if(open){$("#closeMenu").focus({preventScroll:true});alignNav()}
}
menu.onclick=()=>drawer(true);
$("#closeMenu").onclick=veil.onclick=()=>{drawer(false);menu.focus()};
side.addEventListener("click",e=>{if(e.target.closest("a")&&media.matches)drawer(false)});
media.addEventListener("change",()=>drawer(false));
function addQuiz(page,id,legend,prompts,expected,hint,success){
 const prompt=all("#p"+page+" p").find(p=>p.textContent.trim().startsWith(id));
 if(!prompt)return;
 const card=document.createElement("div"),title=document.createElement("b"),grid=document.createElement("div");
 const check=document.createElement("button"),feedback=document.createElement("span"),foot=document.createElement("div");
 card.className="selftest";card.id="quiz"+id;card.setAttribute("role","group");
 title.id="title"+id;title.textContent=legend;card.setAttribute("aria-labelledby",title.id);
 grid.className="fields";grid.classList.add("n"+expected.length);
 check.className="primary";check.textContent="核对答案";
 feedback.setAttribute("role","status");feedback.textContent="填好后可逐项核对。";
 const inputs=prompts.map((label,i)=>{
   const wrap=document.createElement("label"),f=document.createElement("input");
   f.id="field"+id+"_"+i;f.autocomplete="off";f.spellcheck=false;f.maxLength=8;
   if(id!=="15A") f.inputMode="numeric";
   const key="linux-net-practice-"+f.id;
   f.value=read(key)||"";
   f.oninput=()=>{
     f.removeAttribute("aria-invalid");f.removeAttribute("title");
     remember(key,f.value);feedback.textContent="修改后可再次核对。"
   };
   f.onkeydown=e=>{if(e.key==="Enter"&&!e.isComposing){e.preventDefault();if(i+1<inputs.length)inputs[i+1].focus();else check.click()}};
   wrap.append(label,f);grid.append(wrap);return f
 });
 check.onclick=()=>{
   const bad=[];
   inputs.forEach((f,i)=>{
    const val=f.value.normalize("NFKC").trim();
    const ok=val===expected[i];f.setAttribute("aria-invalid",String(!ok));
    f.title=ok?"正确":val?"请再检查":"尚未填写";
    if(!ok)bad.push(prompts[i]);
   });
   feedback.textContent=bad.length?"请复查「"+bad.join("」「")+"」。"+hint:"全部正确。"+success
 };
 foot.className="practice";foot.append(check,feedback);card.append(title,grid,foot);
 prompt.after(card);
}
addQuiz(94,"15A","15A　预测三次查询的出口接口",["无源地址约束","指定源地址","标记 0x102"],["s0","s1","s1"],"先按优先级查规则，再看标记的低八位。","依次命中 main、表 100、表 100。再解释第三次查找为何先匹配优先级 90。");
addQuiz(95,"17A","17A　计算隧道内的上限（字节）",["外层 IPv4 · MTU","外层 IPv4 · 负载","外层 IPv6 · MTU","外层 IPv6 · 负载"],["1450","1422","1430","1402"],"算出内层 MTU 后，还要扣除内层 IPv4 和 ICMP 头。","外层首部增加了 20 字节，两项上限都减少 20 字节。");
addQuiz(96,"20B","20B　拆分请求耗时（毫秒）",["从开始到建连","建连到首字节","首字节到结束"],["4","220","6"],"curl 的三个时刻使用同一起点，注意把秒换成毫秒。","三段合计 230 毫秒。中间的 220 毫秒还可能包含传输和服务端处理。");

const captureFrames=SAMPLE_FRAMES;
function runPrefix(){
 const n=Number($("#trialIp").value),exact=$("#with32").checked, dest="192.168.10."+n;
 const self=n===130,special=exact&&n===190,attached=(n&192)===128;
 $("#winner").textContent=self||special?dest+"/32":attached?"192.168.10.128/26":"0.0.0.0/0";
 $("#askFor").textContent=self?"无需 ARP":special||!attached?"192.168.10.129":dest;
 $("#basis").textContent=self?"规则 0 先在 local 表确认是本机地址，本地交付。":
 special?"目标同时匹配 /32、/26 和 /0。/32 更具体，先把帧发给 .129。包头里的目的 IP 仍是 .190。":
 attached?"末字节 "+n+" 与掩码 192 按位与得到 128。/26 比 /0 更具体，eth0 上直接解析目标自己。":
 "末字节 "+n+" 与掩码 192 按位与得到 192，未命中 192.168.10.128/26。只剩默认路由，经 .129 交付。"
}
$("#trialIp").onchange=$("#with32").onchange=runPrefix;
runPrefix();
function runRules(){
 const src=$("#trialSrc").value, rule=$("#trialRule").value;
 const list=$("#lookupSteps");list.replaceChildren();
 function add(s){const item=document.createElement("li");item.textContent=s;list.append(item)}
 add("优先级 0 查 local。目标属于客户端，本表没有匹配结果。");
 let result="经 s0 发给 198.51.100.1",main=true;
 if(src==="s1"){
   add("优先级 100 匹配源 203.0.113.20，进入表 100。");
   if(rule==="none"){
    add("表 100 的 /0 命中。到此结束，main 的 /32 不参与比较。");
    result="经 s1 发给 203.0.113.1";main=false;
   }else if(rule==="throw"){
    add("表 100 的 /32 throw 胜过 /0，离开本表并继续检查规则。")
   }else{
    add("表 100 的 /32 "+rule+" 命中，停止查找，不再尝试 main。");
    result=rule==="prohibit"?"策略拒绝，未选择出口":"黑洞路由，未选择出口";main=false;
   }
 }else add("优先级 100 的来源条件未满足，跳过表 100。");
 if(main)add("优先级 32766 查 main，命中 192.0.2.10/32。");
 $("#routeResult").textContent=result;
}
$("#trialSrc").onchange=$("#trialRule").onchange=runRules;
runRules();
const explanations={
 baseline:["客户端查找默认网关 .1 的 MAC。此时还没有向服务器发送 ICMP。","网关 lan0 将自己的 MAC 告诉客户端。","第一段链路上，目的 MAC 属于 lan0，目的 IP 却属于服务器。","网关已选出 srv0，开始独立解析右侧服务器。对照第一帧的询问对象。","服务器返回 s0 的 MAC，网关可以完成出站帧封装。","与第 3 帧对照。两端 IP 不变，MAC 均改变，TTL 从 64 降到 63。","服务器生成一份新的应答，源和目的 IP 对调，TTL 从 64 开始。","应答离开网关。与第 7 帧相比，TTL 减少 1，目的 MAC 换为客户端。"],
 direct:["客户端误把服务器当成左侧邻居。注意 ARP 询问的是 .20，正常情况应当问网关 .1。","在 lan0 上再次看到客户端直接询问远端，仍没有得到对应应答。","第三次询问无人应答。这组抓包没有客户端发出的 ICMP 请求。","这是网关对客户端的单播邻居探测。请求者和查询目标都已改变。","服务器在右侧查询它的网关。这次 ARP 由右侧服务器独立发起。","客户端回复网关的邻居探测，没有解答最初对服务器地址的查询。","网关回答服务器对 .1 的查询。切换到只看 ICMP，核对是否有回显请求。"],
 return:["网关左侧收到回显请求。留意 id 541 和 TTL。","同一请求已出现在右侧，TTL 减 1。正向转发已完成。","服务器询问 .254，正常回程应经 .1。请先核对服务器的路由。","再次询问错误下一跳。仅看回显报文会遗漏这条线索。","仍无对应的 ARP 应答，也没有 ICMP 回包。删除错误的 /32 后，实验恢复正常。"]
};
function element(tag,s){const d=document.createElement(tag);d.textContent=s;return d}
function showPackets(){
 const scene=$("#capCase").value,filter=$("#capView").value,box=$("#seqRows"),detail=$("#packetDetail");
 box.replaceChildren();detail.replaceChildren();
 for(const [i,f] of captureFrames[scene].entries()){
   if(filter!=="all"&&f.proto!==filter)continue;
   const b=document.createElement("button");
   const label=f.proto==="ICMP"?"回显"+f.kind+" · TTL "+f.ttl:f.kind==="查询"?"查询 "+f.dst:f.src+" 应答";
   b.append(element("small",String(i+1).padStart(2,"0")),element("span","+"+f.time.toFixed(3)+" ms"),element("b",f.nic),element("span",label));
   b.setAttribute("aria-pressed","false");
   b.onclick=()=>{
     for(const a of box.children)a.setAttribute("aria-pressed",String(a===b));
     const fields=f.proto==="ICMP"?"ICMP "+f.kind+"   id "+f.id+"   seq "+f.seq+"   TTL "+f.ttl:"ARP "+f.kind;
     detail.replaceChildren(element("b","第 "+(i+1)+" 帧  ·  "+f.nic+"  ·  "+fields),
       element("div","MAC   "+f.sm+" → "+f.dm),element("div",(f.proto==="ICMP"?"IP   ":"ARP   ")+f.src+" → "+f.dst),element("p",explanations[scene][i]));
   };
   box.append(b)
 }
 if(box.firstElementChild)box.firstElementChild.click();
 else detail.textContent="这组记录中没有 ICMP。改成只看 ARP，看看是谁一直在询问 198.51.100.20 的 MAC。";
}
$("#capCase").onchange=$("#capView").onchange=showPackets;
for(const a of all("[data-scene]"))a.onclick=()=>{$("#capCase").value=a.dataset.scene;$("#capView").value="all";showPackets()};
showPackets();

const tcpFrames=TCP_DATA;
function exhibit(id,fw){
 const controls=[$("#"+id+"0"),$("#"+id+"1")],out=$("#"+id+"Out");
 const run=()=>{
   const [title,rows,desc]=fw(...controls.map(v=>v.selectedIndex));
   out.replaceChildren();
   const heading=document.createElement("b");heading.textContent=title;
   out.append(heading);
   for(const [label,text] of rows){
     const row=document.createElement("div"),tag=document.createElement("strong"),value=document.createElement("span");
     tag.textContent=label;value.textContent=text;row.className="moment";row.append(tag,value);out.append(row)
   }
   const note=document.createElement("p");note.textContent=desc;out.append(note);
 };
 controls.forEach(v=>v.addEventListener("change",run));run()
}
exhibit("hook",(route,msg)=>{
 const rev=msg===1,own=route===1;
 const sent="OUTPUT → POSTROUTING",recv="PREROUTING → INPUT",pass="PREROUTING → FORWARD → POSTROUTING";
 const src=rev?(own?"网关":"服务器"):"客户端";
 const r=own?(rev?sent:recv):pass;
 const lines=[["客户端",rev?recv:sent],["网关",r],["服务器",own?"这份报文没有到达后端":rev?sent:recv]];
 let text=["这次通信的 TCP 端点是客户端和服务器。网关经另一个接口发送原包，仍是转发。","这次服务运行在网关。它的 TCP 栈确认收到的 SYN，自己生成 SYN+ACK。","网关先把目标改为后端。应答回来时，已有映射还原客户端看见的服务来源。","源地址在转发后的 POSTROUTING 才改成网关地址。回包的目的在查表前先还原为客户端。"][route];
 return [src+"生成 "+["SYN","SYN+ACK","ACK"][msg],rev?lines.reverse():lines,text]
});
exhibit("ipt",(k,extra)=>{
 let rows=[],ok=false,desc="";
 const push=(t,v)=>rows.push([t,v]);
 push("FORWARD 1",k===4?"命中 INVALID，立即 DROP":"未匹配 INVALID");
 if(k!==4){
  push("FORWARD 2",k===2?"回复已关联，ACCEPT":"新请求，继续");
  if(k===2)ok=true;
  else{
   push("FORWARD 3",k===3?"来源不符，不调用 WEB_IN":"入口、出口和来源相符，跳转到 WEB_IN");
   if(k!==3){
    push("WEB_IN 1",k===0?"匹配目标和 NEW，ACCEPT":"端口 8001 不匹配");
    if(k===0)ok=true;
    else push("WEB_IN 2","执行 RETURN，回到 FORWARD 的跳转之后")
   }
   if(!ok&&extra){ok=k===1;push("新增许可",ok?"匹配原客户端到 8001，ACCEPT":"未匹配本客户端的 8001 许可")}
   if(!ok)push("内建链尾","默认策略 DROP")
  }
 }
 desc=k===1?"RETURN 把控制权交回调用链。修改跳转之后的规则，比较最终判决。":ok?"当前表作出接受判决。仍需确认后续挂钩与服务本身。":"核对最后一次匹配与终止判决。只有到达链尾时才会使用默认策略。";
 return [ok?"ACCEPT · 本表放行":"DROP · 终止处理",rows,desc]
});
exhibit("ct",(policy,alive)=>{
 const active=!!alive,changed=policy===3&&!active,drop=policy===1&&!active;
 const rows=[["端点", "写入之前两端均为 ESTAB"],["跟踪器",active?"已有双向记录，匹配 ESTABLISHED":"假设允许中途接手，重新观察的首包匹配 NEW"],["过滤",drop?"未匹配状态许可，丢弃":"允许继续转发"],["后端看到",drop?"没有这份报文":changed?"198.51.100.1:54000，原映射为 53000":policy>1?"198.51.100.1:53000，仍为原端点":"客户端原来的地址与端口"]];
 return [drop?"旧连接写入后可能超时":changed?"新来源不匹配原 TCP 连接":"满足继续通信所需的条件",rows,active?"原绑定仍有效时不会为同一流重新选另一个源端口。此处假设两端序号、窗口和路由都正常。":drop?"若跟踪器无法接手而分类为 INVALID，这份只允许已建立与相关包的策略也不会放行。":changed?"服务器可能返回 RST，也可能丢弃。跟踪器创建新映射不等于端点重新握手。":"这里假定端点序号、窗口和路由均正常。宽松跟踪和允许转发的无 NAT 场景可对照第 11.7 节。"]
});
function combineCapture(key){
 const pool=tcpFrames[key].slice(),pairs=[];
 while(pool.length){
   let p=pool.shift();
   const j=pool.findIndex(q=>q.nic!==p.nic && q.seq===p.seq && q.ack===p.ack && q.flags===p.flags && q.size===p.size && Math.abs(q.ttl-p.ttl)===1);
   if(j<0)throw Error("unmatched capture");
   const q=pool.splice(j,1)[0];pairs.push(p.ttl>q.ttl?[p,q]:[q,p])
 }
 return pairs.sort((x,y)=>x[0].t-y[0].t)
}
const pairSets=["dnat","both"].map(combineCapture);
function loadTcp(){
 const s=$("#nat1"),index=s.selectedIndex;
 s.replaceChildren();
 pairSets[$("#nat0").selectedIndex].forEach(([p],i)=>{
  const opt=document.createElement("option");opt.value=i;
  opt.textContent=(i+1)+"　"+p.flags+(p.size?" · "+p.size+" B":"");s.append(opt);
 });
 s.selectedIndex=Math.max(0,index)
}
$("#nat0").addEventListener("change",loadTcp);loadTcp();
for(const [name,d] of [["#stepPrev",-1],["#stepNext",1]])$(name).onclick=()=>{const s=$("#nat1");s.selectedIndex+=d;s.dispatchEvent(new Event("change"))};
exhibit("nat",(k,index)=>{
 const set=pairSets[k],[p,q]=set[index],reverse=p.nic==="srv0";
 $("#stepPrev").disabled=!index;$("#stepNext").disabled=index===set.length-1;$("#stepText").textContent=(index+1)+" / "+set.length;
 const desc=(reverse?(k?"回程先还原客户端目标，再还原网关入口来源。":"应答由服务器生成，离开网关时源端点还原为入口。"):(k?"目标和来源都被改写，仍然经过 FORWARD。":"DNAT 改写目标，客户端的源端点保持不变。"))+(p.size?"本次载荷为 "+p.size+" 字节。":"此包没有 TCP 载荷。");
 return [p.flags+(reverse?" · 服务器回客户端":" · 客户端到服务器"),[[p.nic+" 入",p.src+" → "+p.dst],[q.nic+" 出",q.src+" → "+q.dst],["绝对序号","seq "+p.seq+(p.ack?"　ack "+p.ack:"")],["TTL 与时间",p.ttl+" → "+q.ttl+"　+"+(p.t/1000).toFixed(3)+" → +"+(q.t/1000).toFixed(3)+" ms"]],desc]
});
exhibit("nft",(mode,dest)=>{
 const dst=dest===2?"198.51.100.20:8001":"198.51.100.20:8000",ok=!dest||mode===1&&dest===1;
 return [ok?"ACCEPT · 新建许可命中":"DROP · 命中默认策略",[["入口目标",dest?dst:"192.0.2.1:8080"],["PREROUTING",dest?"无 DNAT，保留原目标":"映射到后端 8000"],["FORWARD",dst+"，匹配 NEW"],["入口约束",mode?"仅检查来源集合与当前后端等条件":dest?"没有对应的 DNAT 和原始入口":"ct status dnat 和原始端点均匹配"]],dest===2?"目的端口 8001 不满足两份许可。":dest===1?"切换两份规则，观察直连后端的结果。这说明只看当前目的不能识别入口。":"本例匹配完整入口。实测 trace id 4856ebb2 记录了 8080 到 8000 的变化。"]
});

// Interactive teaching models. No network or cluster access.
function showKernelSteps(key,steps,reason,alarm=false){
 const host=$("#"+key+"Result");host.replaceChildren();
 for(const [a,b] of steps){
  let row=document.createElement("div");row.className="moment";
  let label=document.createElement("strong"),detail=document.createElement("span");
  label.textContent=a;detail.textContent=b;row.append(label,detail);host.append(row)
 }
 const answer=document.createElement("p");answer.textContent=reason;
 answer.className=alarm?"kWarn":"kOK";host.append(answer);
}
function drawClusterPath(){
 const mode=$("#pathStyle").value, back=$("#pathDir").value==="reply",socket=mode==="bpf",localNode=mode==="node";
 const app=localNode?"10.0.1.11:49152":"10.244.1.10:49152", vip="10.96.0.8:8080", pod="10.244.2.20:80";
 let rows=back?[
   ["后端 Pod",pod+" → "+app+" ｜ SYN+ACK"],
   ["节点 B","PREROUTING → FORWARD → POSTROUTING"],
   ["节点 A",socket?"回复以真实后端为源，返回到客户端网络空间。":localNode?"本地交付，回复源在反向转换后呈现为 VIP。":"按原有连接跟踪绑定还原回复源，经 FORWARD 交付。"],
   ["客户端所见",socket?"应用通过套接字语义识别原服务地址。":vip+" → "+app]
 ]:[
   ["应用目标",app+" → "+vip],
   ["选择位置",socket?"客户端 connect() 钩子选择后端":localNode?"节点 nat OUTPUT → KUBE-SERVICES":"节点 nat PREROUTING → KUBE-SERVICES"],
   ["节点 A 出口",app+" → "+pod],
   ["节点 B","转发到后端 Pod，监听套接字接收 SYN。"]
 ];
 showKernelSteps("path",rows, socket?"假设 Pod 内启用了 Socket LB。第一个离开 Pod 的 SYN 已使用后端地址。":localNode?"节点 A 是 TCP 客户端。它自己的请求走 OUTPUT，不走本机 FORWARD。":"从 Pod 看是本地发包，从节点 A 看是入站转发。两台节点都无需响应这个 SYN。")
}
function drawEniRoute(){
 let n=Number($("#eniCase").value),fault=$("#eniMissing").checked;
 let endpoints=[[".21",".22"],[".21",".23"],[".23",".21"],[".21","10.0.2.30"]][n];
 let short=x=>x.startsWith(".")?"10.0.8"+x:x;
 let localTarget=n===0||n===2, broken=fault&&n===2;
 let path=broken?"default via 10.0.1.1 dev eth0":["10.0.8.22/32 dev vb","10.0.8.0/24 dev eth1","10.0.8.21/32 dev va","default via 10.0.8.1 dev eth1"][n];
 let why=broken?"回包走错了网卡。main 的默认路由已经匹配，所以查表成功也可能无法交付。":["本机目标先命中 main 表。即使源地址也符合规则 1536，内核也无须再查它。","目标在远端，源地址选中表 2003。表内直连前缀优先于默认路由。","目标规则把回复送到 va，完成本机交付。试试移除 .21/32。","表 2003 查不到更长前缀，由辅助网卡经容器子网网关发往 CVM。"][n];
 showKernelSteps("eni",[["节点 A",endpoints.map(short).join(" → ")],["优先级 512",localTarget?"目的为本机 Pod，查 main":"目的不是本机 Pod，继续查规则"],["优先级 1536",localTarget?"前一条已找到路由，不再查询":"源 10.0.8.21 匹配，查表 2003"],["最终选路",path]],why+(fault&&!broken?" 移除的 .21/32 只影响本例中发往 .21 的方向。":""),broken)
}
function drawGrRoute(){
 let f=$("#grFault").value,first=f==="dst",second=f==="src",stale=f==="stale";
 let route=[["Pod A","10.244.1.10 → 10.244.2.20 ｜ SYN"],["云端查去程",first?"10.244.2.0/24 没有可用路由":stale?"10.244.2.0/24 → 10.0.1.19（旧节点）":"10.244.2.0/24 → 10.0.1.12"]];
 if(!first&&!stale)route.push(["节点 B","eth0 → cbr0 → Pod B"],["Pod B","10.244.2.20 → 10.244.1.10 ｜ SYN+ACK"],["云端查回程",second?"10.244.1.0/24 没有可用路由":"10.244.1.0/24 → 10.0.1.11"]);
 if(f==="normal")route.push(["Pod A","收到 SYN+ACK，发出第三次握手的 ACK。"]);
 showKernelSteps("gr",route,{normal:"下一跳决定转交给哪台节点，目的 IP 一直指向对端 Pod。",dst:"节点 A 能发出 SYN，但 B 看不到。核对目的网段及其是否已经生效。",src:"B 收到了请求，也发出了回包。此时重点查 A 的 PodCIDR 和返回路径。",stale:"有路由也可能送错。把 GatewayIp 和 B 的 InternalIP 逐项核对。"}[f],f!=="normal")
}
for(const [fn,inputs] of [[drawClusterPath,["pathStyle","pathDir"]],[drawEniRoute,["eniCase","eniMissing"]],[drawGrRoute,["grFault"]]]){
 for(const id of inputs)$("#"+id).addEventListener("change",fn);fn()
}

const sections=all("#book section"),navLinks=all("#nav a.chapter"), local=$("#local"),pgr=$("#progress"),up=$("#top");
let prevN=0,lastG=0,markers=[],scheduled=false;
const toggles=all("#nav .unfold"),subLinks=all("#nav .subs a");
function expand(btn,isOpen){
 const box=document.getElementById(btn.getAttribute("aria-controls"));
 btn.setAttribute("aria-expanded",String(isOpen));box.hidden=!isOpen;
}
for(const btn of toggles){
 btn.onclick=()=>{
  const y=btn.getBoundingClientRect().top;
  expand(btn,btn.getAttribute("aria-expanded")!=="true");
  side.scrollTop+=btn.getBoundingClientRect().top-y;
 }
 btn.previousElementSibling.addEventListener("click",()=>expand(btn,true))
}
function alignNav(){
 const a=side.querySelector(".subs:not([hidden]) [aria-current]")||side.querySelector(".chapter.selected")||side.querySelector(".chapter[aria-current]");
 if(!a)return;
 const top=a.getBoundingClientRect().top-side.getBoundingClientRect().top;
 if(top<64||top+a.offsetHeight>side.clientHeight-12)side.scrollTop+=top-side.clientHeight*.38;
}
function setPage(n){
 const el=sections[n-1],g=Number(el.dataset.group),ch=Number(el.dataset.ch),sec=Number(el.dataset.sec);prevN=n;
 if(g!==lastG){
  lastG=g;
  for(const a of navLinks){
    const yes=a.hash===(g===102?"#a-1":"#p"+g);
    a.classList.toggle("selected",yes);
    if(yes&&!ch)a.setAttribute("aria-current","location");else a.removeAttribute("aria-current")
  }
  for(const btn of toggles)expand(btn,btn.parentNode.dataset.ch===(g===102?"A":String(ch)))
 }
 for(const a of subLinks){
    if(Number(a.dataset.n)===n||(ch===17&&sec>0&&a.hash==="#s17-"+sec))a.setAttribute("aria-current","location");else a.removeAttribute("aria-current")
 }
 if(!media.matches || root.classList.contains("drawer"))alignNav();
 $("#position").textContent=n+" / "+info.length;
 for(const [button,k] of [[$("#prev"),n-1],[$("#next"),n+1]]){
  if(k<1||k>info.length){button.removeAttribute("href");button.setAttribute("aria-disabled","true")}
  else{button.href="#"+sections[k-1].id;button.removeAttribute("aria-disabled")}
 }
 const ex=$("#exercise"); let practice=133,cap="分章练习",lab=141,lt="实验环境搭建";
 if(ch===3){practice=sec===19?31:30;cap=sec===19?"本节参考答案":sec===20?"返回对应练习":"本章诊断练习";lab=22;lt="三节点实验"}
 else if(ch>=4 && ch<=8)practice=135;
 else if(ch>=9&&ch<=13){
  practice=n-sec+(sec===13?14:13);cap=sec===13?"本节参考答案":sec===14?"返回对应练习":"本章诊断练习";
  lab=[63,76,84,100,114][ch-9];lt="本章实验"
 }else if(n>=133&&n<=140){
   practice=n<=136?n+4:n-4;cap=n<=136?"本页参考答案":"返回对应练习"
 }else if(ch===17){
   lab=sec<=8?167:sec<=12?177:sec<=18?185:202;
   lt=sec<=8?"Service 实验":sec<=12?"回程排查":sec<=18?"跨节点实验":"网络策略实验";
   cap=n===205?"进阶练习":"本章综合练习";practice=n===205?221:205;
 }else if(n>=144){
   lab=226;lt="进阶实验索引";practice=ch>=18?222:ch>=16?221:220;cap="进阶练习";
   if(n>=220&&n<=225){practice=n<=222?n+3:n-3;cap=n<=222?"本页参考答案":"返回对应练习"}
 }
 if(g===102 || (n>=41 && n<=48)){
   practice=48;cap="TCP 诊断练习";lab=g===102?41:125;lt=g===102?"TCP 专题导读":"内核参数速查"
 }
 ex.href=practice===48?"#tcpClinic":"#"+sections[practice-1].id;ex.querySelector("span").textContent=cap;
 $("#labIndex").href="#"+sections[lab-1].id;$("#labIndex span").textContent=lt;
 $("#refIndex").href=ch===17?"#p74":n>=144?"#p101":"#p59"; $("#refIndex").querySelector("span").textContent=ch===17?"第十七章目录":"参考资料";
 all(".volumes a").forEach((a,i)=>a.classList.toggle("current-volume", i===Number(n>=144)));
 markers=[el,...el.querySelectorAll("h3, .walk>h4")];local.replaceChildren();
 markers.forEach((node,i)=>local.append(link("#"+node.id,i?node.textContent:n===1?"实验拓扑":info[n-1][3])));
}
function onScroll(){
 scheduled=false;let cur=1,offset=$("header").offsetHeight+65;
 for(const s of sections){if(s.getBoundingClientRect().top>offset)break;cur=Number(s.dataset.page)}
 if(cur!==prevN)setPage(cur);
 let active=0;markers.forEach((m,i)=>{if(m.getBoundingClientRect().top<offset)active=i});
 [...local.children].forEach((a,i)=>a.classList.toggle("active",i===active));
 pgr.style.width=100*Math.max(0,scrollY)/Math.max(1,root.scrollHeight-innerHeight)+"%";up.hidden=scrollY<innerHeight;
}
function update(){if(!scheduled){scheduled=true;requestAnimationFrame(onScroll)}}
addEventListener("scroll",update,{passive:true});addEventListener("resize",update);
addEventListener("load",update);onScroll();
up.onclick=()=>{location.hash="p1";scrollTo(0,0)};
function jump(hash){const t=document.getElementById(hash.slice(1));if(!t)return;location.hash=hash;t.scrollIntoView({block:"start"});update()}
const search=$("#find"),q=$("#q"),results=$("#results"),summary=$("#summary"),view=$("#view");
const chapterTags=new Map(all("#p2 .rowlink,#p60 .rowlink").map(a=>[a.hash.slice(1),a.querySelector("small").textContent]));
const records=sections.map((el,i)=>{
 const items=[];let anchor=el.id;
 for(const c of el.children){
  if(c.matches(".secAlias,.walk,.jump3,.start,.practice,.selftest,.paired,.crumb,h1,h2"))continue;
  if(c.matches("h3"))anchor=c.id;
  let text=c.matches("figure")?c.querySelector("img").alt:c.matches(".snippet")?c.querySelector("code").textContent:c.textContent;
  if(c.matches(".scroll-table")&&el.dataset.group==="102"){
    // The printed tables show a common prefix. Index each full sysctl path as well.
    const prefix=c.querySelector("th").textContent.match(/^net[.][a-z0-9]+/i)?.[0];
    if(prefix)for(const row of c.querySelectorAll("tbody tr")){
      const keys=row.cells[0].textContent.split(" / ");
      const names=keys.flatMap(k=>k.includes(".IF.")?["all","default","IF"].map(iface=>prefix+"."+k.replace(".IF.","."+iface+".")):[prefix+"."+k]);
      row.id="key-"+names[0].replaceAll(".","-");
      items.push([row.id,names.join("  ")+"　"+row.cells[1].textContent,keys.concat(names)])
    }
  }
  items.push([anchor,text.replace(/\s+/g," ").trim()])
 }
 return {id:el.id,title:info[i][3],n:i+1,chapter:info[i][2],items};
});
function mark(box,text,term){
 const idx=term?text.toLowerCase().indexOf(term):-1;
 if(idx<0){box.textContent=text;return}
 const hi=document.createElement("mark");hi.textContent=text.slice(idx,idx+term.length);
 box.append(text.slice(0,idx),hi,text.slice(idx+term.length))
}
function showResults(){
 const term=q.value.toLowerCase().trim().replace(/\s+/g," ");results.replaceChildren();
 let entries=[];
 if(term){
  for(const r of records){
   const keyrow=r.items.find(row=>row[2]?.some(key=>key.toLowerCase()===term));
   const match=keyrow || r.items.find(row=>row[1].toLowerCase().includes(term));
   const topic=chapterTags.get(r.id)||"",named=topic.toLowerCase().includes(term);
   let rank=r.title.toLowerCase().includes(term)?0:r.chapter.toLowerCase().includes(term)?1:2;
   if(named && rank>0)rank=0.5;
   if(rank<2||match){
    if((r.n===2||r.n===144)&&rank===2)rank=3;
    const line=named&&!match?topic:match?match[1]:r.items[0]?.[1]||r.chapter, idx=line.toLowerCase().indexOf(term);
    const start=Math.max(0,idx-24),end=start+80;
    entries.push({r,rank:keyrow?-1:rank,id:keyrow?keyrow[0]:rank<2?r.id:match[0],line:(start?"…":"")+line.slice(start,end)+(line.length>end?"…":"")})
   }
  }
  if(/^\d+\.\d+$/.test(term)){
    entries=entries.filter(e=>e.r.title.split("　",1)[0]===term);
    if(term.startsWith("17."))entries=entries.slice(0,1)
  }
  if(/^6[.]4[.]\d+$/.test(term)||/^a[.]\d+$/.test(term))entries=entries.filter(e=>e.r.title.split("　",1)[0].toLowerCase()===term);
  if(/^17\.\d+\.\d+$/.test(term))entries=entries.filter(e=>e.id==="s"+term.replaceAll(".","-"));
  entries.sort((a,b)=>a.rank-b.rank);
  summary.textContent=entries.length?"在 "+entries.length+" 页中找到匹配内容":"没有匹配内容，试试关键词或命令的一部分。"
 }else{
  summary.textContent="常用入口";
  entries=[41,48,125,127,131,55,57,73,84,89,101,117,12,16,19,23,134,145,154,158,162,175,190,200,209,219,226].map(n=>({r:records[n-1],id:records[n-1].id,line:records[n-1].chapter}))
 }
 for(const e of entries){
  const a=link("#"+e.id,""),b=document.createElement("b"),s=document.createElement("small");
  mark(b,"第 "+e.r.n+" 页  ·  "+e.r.title,term);mark(s,e.line,term);
  a.append(b,s);results.append(a)
 }
 results.scrollTop=0;
}
function openFind(){
 drawer(false);dl.open=false;search.showModal();q.focus();q.select();showResults()
}
if(navigator.platform.includes("Mac"))$("kbd").textContent="⌘ K";
$("#openSearch").onclick=openFind;q.oninput=showResults;
results.addEventListener("click",e=>{
 const a=e.target.closest("a");if(!a)return;
 e.preventDefault();search.close();jump(a.hash)
});
search.addEventListener("keydown",e=>{
 if(e.isComposing)return;
 if(e.key==="Enter"&&e.target===q){e.preventDefault();results.firstElementChild?.click()}
 if(["ArrowDown","ArrowUp"].includes(e.key)){
  e.preventDefault();const down=e.key==="ArrowDown";
  if(e.target===q)(down?results.firstElementChild:results.lastElementChild)?.focus();
  else if(e.target.closest("#results"))((down?e.target.nextElementSibling:e.target.previousElementSibling)||q).focus();
 }
});
document.addEventListener("keydown",e=>{
 if(e.key==="Escape"){if(root.classList.contains("drawer")){drawer(false);menu.focus()}dl.open=false}
 if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==="k"&&!view.open){e.preventDefault();if(!search.open)openFind();else q.focus()}
});
for(const modal of [search,view]){
 modal.querySelector(".close").onclick=()=>modal.close();
 modal.addEventListener("click",e=>{if(e.target===modal)modal.close()})
}
const canvas=$("#canvas");
canvas.onclick=()=>canvas.classList.toggle("full");
$("#book").addEventListener("click",async e=>{
 if(e.target.closest(".figure,.expand")){
  const f=e.target.closest("figure"),img=f.querySelector("img");
  $("#figureTitle").textContent=f.querySelector("figcaption").textContent.replace(/放大$/,"");
  canvas.classList.remove("full");const big=$("#canvas img");big.src=img.src;big.alt=img.alt;
  view.showModal();canvas.scrollTo(0,0);return
 }
 const b=e.target.closest(".copy");if(!b)return;
 const code=b.parentNode.querySelector("code"),str=code.textContent;
 let ok=false;
 try{await navigator.clipboard.writeText(str);ok=true}catch{
  const sel=window.getSelection();sel.removeAllRanges();sel.selectAllChildren(code);
  try{ok=document.execCommand("copy")}catch{}
  if(ok)sel.removeAllRanges();
 }
 const orig=b.innerHTML;
 b.textContent=ok?"已复制":"请手动复制";b.disabled=true;
 setTimeout(()=>{b.innerHTML=orig;b.disabled=false},1400)
});
const fields=all("#routes input"),fb=$("#feedback");
const fieldKey=f=>"linux-network-v1-"+f.id;
for(const f of fields){
 f.value=read(fieldKey(f))||"";
 f.oninput=()=>{
  f.removeAttribute("aria-invalid");f.removeAttribute("title");
  remember(fieldKey(f),f.value);fb.textContent="修改后可再次核对。"
 }
}
$("#check").onclick=()=>{
 let right=0,blank=0,first;
 fields.forEach((f,i)=>{
  const answer=keys[Math.floor(i/3)][i%3];
  let val=f.value.trim();
  if(i%3===0&&val==="default")val="0.0.0.0/0";
  const good=val===answer;
  if(good)right++;else{if(!val)blank++;first=first||f}
  f.setAttribute("aria-invalid",String(!good));
  f.title=good?"正确":val?"请复查路由表":"尚未填写"
 });
 fb.textContent=right===21?"21 项全部正确。试着解释最后一行的 metric。":"答对 "+right+" / 21 项，未填 "+blank+" 项。请复查标出的单元格。";
 if(first)first.focus({preventScroll:true});
};


// Each pair contains a first observation and a second one that can change the diagnosis.
function startTcpClinic(){
 const cases=[
  ["服务器的 SYN_RECV 增多，Cookie 发送数增加 420，LISTEN 排队 2/128。","服务器出口看到重发的 SYN+ACK，但故障客户端的入口始终没有这份回复。",
   ["wire","先核对 SYN+ACK 的回程和最终 ACK。单看 Cookie 增量仍无法区分正常突发与恶意流量。","#s6-4-1"],
   ["wire","仍先查回程。两侧的差异已把范围缩到服务端出口与客户端入口之间。还要排除采集遗漏。","#s6-4-1"]],
  ["LISTEN 排队 128/128，监听溢出增加 87 次，工作进程调度变慢。","复核端口发现，积压在 9000。目标 8000 端口已取走连接，其请求日志显示持续等待后端。",
   ["worker","先核对 accept 速度和调度。加深队列可能只延后失败，无法提高持续处理能力。","#a-3"],
   ["host","全局计数混入了另一个端口的事件。故障连接已交给应用，应跟进等待后端的具体请求。","#s6-4-2"]],
  ["服务端 Send-Q 增长，客户端通告窗口 0，并继续回应窗口探测。","客户端恢复读取后窗口重新打开，服务端的积压很快消失。",
   ["peer","客户端限制了接收，先查读循环和缓冲。保活无法判断应用进度。","#s6-4-4"],
   ["peer","窗口更新后发送恢复，进一步支持接收端流控。仍然没有证据说明对端有意慢读。","#s6-4-4"]],
  ["网关出现跟踪表满日志。第一次采样在入口看到新 SYN，在出口没有找到它。","按四元组和时间重查，故障 SYN 已抵达服务端。之前的出口抓包漏掉了它。",
   ["edge","先核对网关分配失败的增量、路由和防火墙。不要仅凭表满日志认定这条流也受影响。","#a-7"],
   ["host","既然这份 SYN 已到主机，应转向服务端入站路径、监听和 SYN+ACK。同期表满可能影响其他流。","#s6-4-6"]]
 ];
 const chosen=$("#clinicCase"), second=$("#clinicExtra"), answer=$("#clinicChoice"),out=$("#clinicExplain");
 const refresh=()=>{
   const x=cases[Number(chosen.value)];
   $("#clinicClue").textContent=x[0]+(second.checked?"　"+x[1]:"");
   answer.value="";out.textContent="选择检查位置后核对判断。";
 };
 chosen.onchange=()=>{second.checked=false;refresh()};
 second.onchange=refresh;
 answer.onchange=()=>out.textContent="选择检查位置后核对判断。";
 $("#clinicCheck").onclick=()=>{
   if(!answer.value){out.textContent="先选一个观察点。";answer.focus();return}
   const [key,why,dest]=cases[Number(chosen.value)][second.checked?3:2];
   const text=answer.value===key?"判断正确。":"优先检查"+answer.querySelector('option[value="'+key+'"]').textContent+"。";
   out.replaceChildren(text+why+"　",link(dest,"回看依据"));
 };
 refresh();
}
startTcpClinic();

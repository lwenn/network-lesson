import re
from catalog import where
def section(i, title, text):
    assert len(pages)==i-1,(title,i,len(pages))
    new(where(i)[0],title)
    for k,u in enumerate(text.strip().split('\n\n')):
        u=u.strip()
        if u.startswith('#'):h(u[1:])
        elif u.startswith('>'):lines(u[1:].strip(),9.75 if max(map(len,u.splitlines()))<=85 else 9.1)
        elif u.startswith('!'):small(u[1:])
        elif u.startswith('%'):fig(*u[1:].split('|'))
        elif u.startswith('$'):src(u[1:].strip(),sz=9.55)
        elif u.startswith('|'):
            sizes,*data=u[1:].splitlines()
            widths=[int(i) for i in sizes.split()]
            widths.append(510-sum(widths))
            heads,*rows=[line.split('|') for line in data]
            table(heads,rows,widths,py=4.3)
        elif k==0:lead(u)
        else:body(u,pre=4 if text.find('|')>=0 else 0)
def quiz(ch, title, qs, extra, note):
    assert len(qs)==6
    for side in (0,1):
        new(ch,('诊断练习　' if side==0 else '答案　')+title)
        lead(extra[side])
        for i,(question,ans) in enumerate(qs):
            if i%2==0:h(note[i//2])
            q(str(ch)+chr(ord('C')+i),ans if side else question)
        h('综合推演　只改变一个条件')
        stem,reply,evidence={
        9:('外部客户端访问映射端口成功，在网关本机访问同一地址却失败。两次请求都应该命中相同的 lan0 规则吗？','网关本机先走本地发包路径，入站规则限定 lan0。即使经回环回到本机，接口也不同。外部成功与本地失败可以同时成立。','核对发起位置、网关本地路由和入口命中增量。'),
        10:('本轮 WEB_IN 返回一包，默认丢弃计数也增加一包。若在跳转之后新增一条端口许可，哪项结果可以改变？','返回仍回到调用点后。新增许可可能接受它，策略 DROP 的增量变成零。若前面已有终止动作，后面的规则才不会生效。','比较第 77 页中跳转、返回与策略计数的关系。'),
        11:('一条经历 SNAT 的空闲流丢失跟踪状态，重建时分配了另一个源端口。服务器可否把新数据交给旧 Socket？','普通 TCP 用两端地址与端口识别连接。新端口使远端四元组发生变化，不能交给旧套接字。可能收到 RST，也可能超时。','与第 90 页无地址转换且允许转发的情况做对照。'),
        12:('同一份 HTTP 数据在两个接口分别被捕获。序号相同，载荷长 78；DNAT 规则计数没变。能推断它没有被改写吗？'.replace('；','，'),'不能。后续数据可直接使用已有绑定。对齐两侧的绝对序号、方向和长度，再查目标端口是否从 8080 变成了 8000。','对照第 101 至 102 页的抓包与计数。'),
        13:('映射访问 trace 显示 accept，直接访问时 trace 内什么都没有，但末尾 counter 增加。两个证据矛盾吗？','不矛盾。选择器在转换前只标记进入 8080 的 SYN，直接访问 8000 不会产生这条 trace，仍会接受转发过滤的检查。','核对第 118 页的 trace 选择器和第 117 页的链尾策略。')
        }[ch]
        q(str(ch)+'I',reply if side else stem)
        body(evidence,4)
        if not side:
            small('写下第一项检查、预期输出和一条能推翻原判断的证据。第 '+str(len(pages)+1)+' 页有参考答案。第 136 页还有两道本章综合题。')
        else:
            small('复盘时用不同颜色标出实测事实和由此作出的推断。把最容易误判的一步写在相应命令旁，再用另一条连接验证。' if ch==9 else {10:'先读链的入口与调用关系，再看哪些包有机会匹配。把测试前后两个快照做差，保留执行命令和实际规则版本。',11:'回到第 84 页，在两端对照 TCP 套接字，再读网关的两组元组。端点与路径上每个跟踪器都要单独取证。',12:'用第 101 页的两份抓包核对源端口、序号和回包方向。若重新实验，端口和时间可能变化。',13:'把临时修改、验证证据和恢复步骤记在一起。第 136 页可继续做跨章节诊断，下一组实验从第 145 页开始。'}[ch])

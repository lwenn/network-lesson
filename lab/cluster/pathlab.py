#!/usr/bin/env python3
"""第十七章离线选路推演。只处理本文件内的示例，不访问集群或本机网络。"""
import argparse
from ipaddress import ip_address, ip_network

def longest(dst, rows):
    matches = [(ip_network(p), via) for p, via in rows if ip_address(dst) in ip_network(p)]
    return max(matches, key=lambda row: row[0].prefixlen, default=(None, None))

def eni(src, dst, fault="none"):
    main = [("10.0.8.22/32", "vb"), ("0.0.0.0/0", "eth0")]
    if fault != "missing-local":
        main += [("10.0.8.21/32", "va")]
    tables = {"main": main, "2003": [("10.0.8.0/24", "eth1"),
                                     ("0.0.0.0/0", "eth1 via 10.0.8.1")]}
    local = {"10.0.8.21", "10.0.8.22"}
    # 限于教材这几个目标，节点 local 表都无命中。
    rules = [(512, dst in local, "main"), (1536, src in local, "2003"),
             (32766, True, "main")]
    print(f"{src} → {dst}")
    for priority, match, name in rules:
        if not match:
            print(f"  {priority} 规则不匹配")
            continue
        prefix, via = longest(dst, tables[name])
        print(f"  {priority} 查 {name}  命中 {prefix}  出口 {via}")
        if via:
            return via
    return None

def gr(fault="none"):
    rows = [("10.244.2.0/24", "10.0.1.12")]
    if fault != "missing-return":
        rows.append(("10.244.1.0/24", "10.0.1.11"))
    for label, dest in (("请求", "10.244.2.20"), ("回包", "10.244.1.10")):
        prefix, via = longest(dest, rows)
        if via is None:
            print(f"{label} 目的 {dest} 无匹配的集群路由，回程中断")
            return False
        print(f"{label} 目的 {dest}  命中 {prefix}  下一跳 {via}  目的 IP 保持不变")
    return True

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("eni", "gr"))
    p.add_argument("--fault", choices=("none", "missing-local", "missing-return"), default="none")
    a = p.parse_args()
    if a.fault not in ("none", {"eni":"missing-local","gr":"missing-return"}[a.mode]):
        p.error("eni 对应 missing-local，gr 对应 missing-return")
    if a.mode == "gr":
        print("双向路由具备" if gr(a.fault) else "缺少回程前缀。能收到请求不代表能建连。")
    else:
        for src,dst in [(21,22),(21,23),(23,21)]:
            dev=eni(f"10.0.8.{src}",f"10.0.8.{dst}",a.fault)
            if dst==21 and dev!="va":
                print("异常。主表有默认路由，但它不能把回包交给 Pod A。")
if __name__=="__main__":
    main()

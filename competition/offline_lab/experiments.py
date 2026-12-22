"""Deterministic fault injection, independent of ROS and hardware."""
import json
import math
import csv


GROUPS = {"base":"A 原始", "ema":"B 转向滤波", "slow":"C 接近减速", "trial":"D 综合"}


def verify(rows, Candidate, LEASE):
    checks = {}
    def check(label, result):
        if not result:
            raise AssertionError(label)
        checks[label] = "通过"

    start = 1_000_000_000
    def frame(t=0, x=.38, width=.1, score=.9):
        return json.dumps(dict(captured_ns=start+t,
                               target=dict(center_x=x,width=width,confidence=score)))

    def running():
        c = Candidate()
        c.step(frame(), start)
        return c

    for label, data, reason in [
        ("重复帧",frame(),"bad_time"), ("乱序帧",frame(-1),"bad_time"),
        ("未来时间戳",frame(2),"bad_time"), ("损坏 JSON","{","invalid"),
        ("零宽度",frame(1,width=0),"invalid"), ("坐标越界",frame(1,x=2),"invalid"),
        ("非有限值",frame(1,x=math.nan),"invalid"),
        ("低置信度",frame(1,score=.44),"low_confidence"),
        ("目标丢失",json.dumps(dict(captured_ns=start+1,target=None)),"target_lost"),
        ("接近阈值",frame(1,width=.28),"too_close")]:
        c = running()
        check(label,c.step(data,start+1)==(0,0,reason) and not c.deadline)
    check("过期帧",Candidate().step(frame(),start+LEASE)==(0,0,"bad_time"))
    c = running()
    check("断流截止前保持",c.tick(start+LEASE-1)[0]>0)
    check("断流到期归零",c.tick(start+LEASE)==(0,0,"camera_timeout"))
    c = running()
    check("换向无反向残留",c.output[1]>0 and c.step(frame(1,x=.62),start+1)[1]<0)
    check("中心死区",c.step(frame(2,x=.5),start+2)[1]==0)
    check("大偏差原地转向",c.step(frame(3,x=.01),start+3)[:2]==(0,.65))
    states=[c.step(frame(i,width=w),start+i)[2] for i,w in enumerate([.29,.27,.26,.25],4)]
    check("停车与恢复滞回",states==["too_close","hold_near","hold_near","tracking"])
    check("全序列速度限幅",all(0<=r[g+"_v"]<=.1 and abs(r[g+"_w"])<=.65
                                for r in rows for g in GROUPS))
    check("原策略零速时各组均零速",all(not (r[g+"_v"] or r[g+"_w"]) for r in rows
                                 if not (r["base_v"] or r["base_w"]) for g in GROUPS))
    check("单因素隔离",all(r["base_v"]==r["ema_v"] and r["base_w"]==r["slow_w"]
                            for r in rows))
    return checks


def publish(s, rows, out):
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    from matplotlib.font_manager import fontManager
    fonts = {f.name for f in fontManager.ttflist}
    for name in ("Microsoft YaHei","Noto Sans CJK SC","SimHei","WenQuanYi Zen Hei"):
        if name in fonts:
            plt.rcParams["font.family"]=name
            break
    else:
        raise RuntimeError("Install a Chinese font, e.g. Noto Sans CJK SC")
    plt.rcParams.update({"axes.unicode_minus":False,"axes.spines.top":False,
                         "axes.spines.right":False,"axes.edgecolor":"#ccd7dc",
                         "text.color":"#163449","axes.titleweight":"bold",
                         "axes.titlelocation":"left","axes.titlepad":12})
    blue,teal,amber,red = "#355ac8","#008674","#cd792a","#bd405b"
    figdir=out/"figures"
    figdir.mkdir()
    def save(name):
        plt.tight_layout(pad=1.6)
        plt.savefig(figdir/(name+".png"),dpi=185,bbox_inches="tight")
        plt.close()
    def line(ax, key, color, label, data=rows):
        ax.plot([r["sec"] for r in data],[r[key] for r in data],lw=1.25,color=color,label=label)
        ax.grid(axis="y",alpha=.2)
        ax.legend(loc="upper right",ncol=2)
        ax.set_xlabel("相对采集时间（秒）")

    fig,axs=plt.subplots(2,1,figsize=(11,6))
    for ax,k,title in zip(axs,["to_cmd_ms","to_ack_ms"],["采集至命令","命令至底盘回执"]):
        ax.set_title(title+"（毫秒）")
        line(ax,k,blue if ax==axs[0] else teal,title)
    save("01-stages")
    a=sorted(r["total_ms"] for r in rows if r["total_ms"] is not None)
    fig,axs=plt.subplots(1,2,figsize=(11,4))
    axs[0].hist(a,bins=35,color=blue,rwidth=.93)
    axs[0].set_title("采集至底盘回执 · 记录数")
    axs[1].plot(a,[(i+1)*100/len(a) for i in range(len(a))],color=teal)
    axs[1].set_title("经验累积分布（%）")
    for ax in axs:
        ax.set_xlabel("延迟（毫秒）")
        p=s["latency"]["total_ms"]["p95"]
        ax.axvline(p,ls="--",color=amber,label=f"P95  {p:.2f} ms")
        ax.legend(loc="upper left")
    save("02-latency")
    fig,axs=plt.subplots(2,1,figsize=(11,6))
    for ax,k,title in zip(axs,["right","left"],["M0 右轮","M1 左轮"]):
        ax.set_title(title+" · 驱动指令（%，非实测轮速）")
        line(ax,k,blue if k=="right" else teal,title)
    save("03-motors")
    # First motion, fixed duration, no manual selection of favorable intervals.
    first=next((r["sec"] for r in rows if r["base_v"] or r["base_w"]),0)
    window=[r for r in rows if first-1<=r["sec"]<=first+19]
    fig,axs=plt.subplots(2,1,figsize=(11,6))
    for ax,k,title in zip(axs,["v","w"],["线速度（m/s）","角速度（rad/s）"]):
        ax.set_title("首次运动附近 · "+title)
        for group,col in [("base",blue),("trial",teal)]:
            line(ax,group+"_"+k,col,GROUPS[group],window)
    save("04-commands")
    fig,axs=plt.subplots(2,2,figsize=(11,6.4))
    for ax,k,title in zip(axs.flat,["moving","stops","linear_tv","angular_tv"],
                         ["运动帧数","运动转停车次数","线速度总变差（m/s）","角速度总变差（rad/s）"]):
        values=[s[g][k] for g in GROUPS]
        bars=ax.bar(GROUPS.values(),values,color=[blue,amber,red,teal],width=.58)
        ax.bar_label(bars,padding=2,fmt="%g")
        ax.set_ylim(0,max(values)*1.28 or 1)
        ax.set_title(title)
    save("05-ablation")
    with (out/"comparison.csv").open("x",encoding="utf-8-sig",newline="") as f:
        w=csv.writer(f)
        w.writerow(["策略",*s["base"]])
        for g in GROUPS:
            w.writerow([GROUPS[g],*s[g].values()])
    report=["# ROCK 4D 离线实验记录","",
            f"输入 SHA-256 `{s['sha256']}`","",
            f"采集跨度 {s['duration']:.2f} 秒，共 {len(rows)} 帧，含目标 {s['targets']} 帧。平均 {s['fps']} 帧/秒。",
            f"匹配 {s['matched']} 条回执。原算法核对 {s['checked']} 条，不一致 {s['changed']} 条。未匹配时间戳 {s['missing']}。",
            f"非零双轮指令 {s['motor_active']} 条，其中 {s['at_limit']} 条至少一轮达到配置上限。回执延迟达到 400 ms 的记录共 {s['over_400']} 条。",
            "","## 实车历史延迟（毫秒）","","|阶段|均值|总体标准差|P50|P95|P99|最大|","|---|---:|---:|---:|---:|---:|---:|"]
    for name,m in zip(["采集至命令","命令至回执","采集至回执"],s["latency"].values()):
        report.append("|"+name+"|"+"|".join(map(str,m.values()))+"|")
    report+=["",f"原策略在全部检测帧中请求前进 {s['forward']} 帧、左转 {s['turn_left']} 帧、右转 {s['turn_right']} 帧，前进和转向允许重叠。"]
    report+=["","## 相同输入下的请求速度","","|策略|运动帧|转停车次数|线速度总变差|角速度总变差|帧均线速度|","|---|---:|---:|---:|---:|---:|"]
    for g in GROUPS:
        report.append("|"+GROUPS[g]+"|"+"|".join(map(str,s[g].values()))+"|")
    report+=["","线速度单位 m/s，角速度单位 rad/s。总变差为相邻指令差的绝对值之和。运动减少也会降低总变差。不能从回放推断实车距离、轮速或停稳时间。",
             "",f"## 验证结果（{len(s['checks'])} 项）",""]+[f"- {k}　{v}" for k,v in s["checks"].items()]
    report+=["","## 图表",""]+[f"![{p.stem}](figures/{p.name})" for p in sorted(figdir.glob("*.png"))]
    (out/"实验记录.md").write_text("\n".join(report),encoding="utf8")

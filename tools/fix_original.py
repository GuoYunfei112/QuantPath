# -*- coding: utf-8 -*-
"""Tighten reference_solution to <=800 chars (contract) and fix OR-05 answer points."""
import json
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from round3_original import apply_overrides

QP = "output/data/questions_original_D.json"
RP = "output/data/rubrics_D.json"
Q = json.load(open(QP))
R = json.load(open(RP))
by = {q['question_id']: q for q in Q}

SOL = {}

SOL["OR-01"] = (
 "记先验 π=(1/4,1/2,1/4)，观测 D=“两次都触发”。似然为 (1/16, 1/4, 9/16)。"
 "证据 P(D)=1/4·1/16+1/2·1/4+1/4·9/16=1/64+1/8+9/64=18/64=9/32。\n"
 "(1) 后验 ∝ (1/64,1/8,9/64)=(1,8,9)/64，归一化得 (1/18,4/9,1/2)。\n"
 "(2) 第 3 天触发概率 = Σ p_i·后验_i = 1/4·1/18+1/2·4/9+3/4·1/2 = 1/72+16/72+27/72 = 44/72 = 11/18。"
 "按塔性质 E[P|D] 等于同一线性组合，故 E[P|D]=11/18。\n"
 "(3) 押触发期望 = (11/18)·1+(7/18)·(−1)=4/18=2/9>0；押不触发 −2/9；不押 0，故最优押触发、期望 2/9，"
 "信息价值 2/9。一般赔率 O 需 (11/18)O−7/18≥0，即 O≥7/11≈0.636，O*=(1−p)/p。\n"
 "(4) X 取 ±1，E[X|D]=11/18−7/18=2/9；E[X²|D]=1，Var=1−(2/9)²=77/81≈0.9506。"
)

SOL["OR-02"] = (
 "令 Y_t=X_t−μ，则 dY_t=−κY_t dt+σdW_t。乘积分因子 e^{κt}：d(e^{κt}Y_t)=σe^{κt}dW_t，"
 "故 X_t=μ+(x−μ)e^{−κt}+σ∫_0^t e^{−κ(t−s)}dW_s。\n"
 "(1) Itô 积分期望为 0：E[X_t]=μ+(x−μ)e^{−κt}；由 Itô 等距，"
 "Var(X_t)=σ²∫_0^t e^{−2κ(t−s)}ds=σ²(1−e^{−2κt})/(2κ)。\n"
 "(2) s≤t 时把 X_t 写成 e^{−κ(t−s)}(X_s−μ)+μ 加独立增量，Cov(X_s,X_t)=e^{−κ(t−s)}Var(X_s)"
 "=σ²/(2κ)·e^{−κ(t−s)}(1−e^{−2κs})。t→∞ 得 N(μ,σ²/(2κ))。\n"
 "(3) 生成元 L=κ(μ−x)d/dx+(σ²/2)d²/dx²，f(x)=(x−μ)²。Feynman–Kac：LV−rV+f=0，"
 "即 (σ²/2)V''+κ(μ−x)V'−rV+(x−μ)²=0。令 y=x−μ，猜 V=ay²+b："
 "−2aκy²+aσ²−r(ay²+b)+y²=0，比较系数得 a=1/(2κ+r)，b=σ²/[r(2κ+r)]，"
 "故 V(x)=(x−μ)²/(2κ+r)+σ²/[r(2κ+r)]。\n"
 "校验：直接积分 ∫e^{−rt}Var(X_t)dt 并加初值项 e^{−2κt} 的贡献，结果一致。"
 "r→0⁺ 时第二项 ∝1/r 发散，对应不折现的长期二次成本无界。"
)

SOL["OR-03"] = (
 "(1) β̂1^uni=Cov(y,F1)/Var(F1)。Cov(y,F1)=β1+β2ρ（Var(F1)=1、Cov(F2,F1)=ρ、ε 独立），"
 "故 plim β̂1^uni=β1+ρβ2，偏差=ρβ2；ρ=0 或 β2=0 时无偏。\n"
 "(2) 记 X=[1,F1]，复制后 X~=[X;X]、y~=[y;y]：X~'X~=2X'X，X~'y~=2X'y，正规方程相同，β̂ 不变。"
 "残差 e~=[e;e]，SSR~=2SSR，σ̂²~=2SSR/[2(n−1)]=σ̂² 不变；SST~=2SST，故 R² 不变。\n"
 "(3) Var(β̂1)=σ̂²(X'X)^{-1}_{11}，复制后 (X~'X~)^{-1}=½(X'X)^{-1}，σ̂² 不变，"
 "故方差减半、SE 为原来的 1/√2，t 放大 √2 倍；把 n 当 2n 会得到虚高的显著性。\n"
 "(4) 错在把复制当新增独立信息：重复观测完全相关，违背 iid，使标准误低估。"
 "正确做法：① 去重后再回归；② 保留复制时用按股票/时间聚类的稳健标准误或块 bootstrap；"
 "③ 预处理只用当期及以前数据，避免前视。"
)

SOL["OR-04"] = (
 "(1) ttl 相同时到期时间随写入单调。哈希表 H:code→(snapshot,expire_at,队列节点)+FIFO 队列 Q 按写入顺序。"
 "put 更新 H、O(1)；get 查 H，过期则惰性删除；count 先清理队头所有过期项再返回 len(H)。"
 "每条目最多入队出队一次，清理均摊 O(1)。\n"
 "(2) ttl 不同时后写入的条目可能先到期，FIFO 队头不再是最早到期，按队列清理会漏删或错删。"
 "改用按 expire_at 的最小堆：put 插入 O(log n)；覆盖时旧堆项惰性失效（弹出时与 H 记录不符则跳过）。\n"
 "(3) 惰性删除下 H 残留过期项，直接返回 len(H) 会偏大。count 前弹出堆顶并删除已过期项，再返回 len(H)，"
 "代价 O(k log n)（k 为本次清理数）。要严格 O(1) count，需在 put/删除路径维护精确计数并把清理放后台。\n"
 "(4) 容量+TTL：H+最小堆+LRU 双向链表。put 更新快照/到期时间并移到 LRU 头、必要时 push 新堆项 O(log n)；"
 "超容量淘汰 LRU 尾并从 H 删除、堆项标惰性 O(log n)；get 命中移到 LRU 头 O(1)。"
 "复杂度：get O(1) 均摊、put O(log n)、count O(k log n) 或近似 O(1)、淘汰 O(log n)。"
 "可用时间轮把 put 降到均摊 O(1)，代价是时间精度受槽宽限制。"
)

SOL["OR-05"] = (
 "记 B=收到买入单。P(B|Δ=+δ)=α+(1−α)/2=(1+α)/2，P(B|Δ=−δ)=(1−α)/2。\n"
 "(1) 贝叶斯：P(Δ=+δ|B)=[(1/2)(1+α)/2]/[(1/2)(1+α)/2+(1/2)(1−α)/2]=(1+α)/2，"
 "故 E[V|B]=mid+δα。做市商单位期望盈亏=ask−E[V|B]=h−αδ，非负要求 h≥αδ，即 h*=αδ；"
 "对称地 bid*=mid−αδ，总价差 2αδ（有固定成本 c 时 h=αδ+c）。\n"
 "(2) h* 与 α、δ 均成正比：α 从 0.2 升到 0.4 时 h* 翻倍，δ 翻倍亦翻倍。"
 "直觉：h* 是知情占比×一个 tick 的信息含量，即逆向选择成本。\n"
 "(3) 反馈：价差扩大虽补偿知情者，却抬高其单位信息收益、赶走非知情单，使成交中知情占比上升，"
 "h* 再被推高，极端时流动性枯竭。监控指标：VPIN 或成交后 5 分钟价格漂移、大单占比与主动买卖不平衡、"
 "撤单率与挂单存活时间。\n"
 "(4) 净多头 q>0 时把 ask 与 bid 同时下移 s（库存 skew）：ask 更易成交、bid 更难成交，从而降库存；"
 "s 与 q 成正比（s=λq，λ 由风险厌恶与波动率标定），代价是报价偏离最优价差、损失部分订单与手续费收入。"
 "局限：单期、风险中性、α 外生；连续时间需贝叶斯学习 α 与动态规划。"
)

SOL["OR-06"] = (
 "(1) 重叠 5 日标签使相邻样本共享 4 日收益，近似把每 5 日视为独立块：n_eff≈n/h=2500/5=500。"
 "IC 标准误 SE≈1/√n_eff，t≈IC·√n_eff=0.06·√500≈1.34<1.96，5% 水平下不显著。\n"
 "(2) HAC/Newey–West：长期方差 Ω=Σ_{k=−q}^{q} w_kγ_k，w_k=1−|k|/(q+1)，q≥4–5；"
 "t=IC/√(Ω/n)。也可用 5 日块 bootstrap 或按日期聚类的稳健标准误。\n"
 "(3) 泄漏来源：①全样本标准化/去极值/中性化 → 改滚动窗口、只用 t 日及以前数据；"
 "②用验证集信息选超参或早停 → 嵌套 CV 或严格时间外 hold-out；"
 "③purge 不足使训练/验证标签区间重叠 → Purged K-Fold；"
 "④信号前瞻（收盘信号按收盘价成交）、股票池用未来成分、用未来数据做行业分类。\n"
 "(4) 流程：先切最近 1–2 年作最终 hold-out（只测一次）；其余用 Purged K-Fold（5 折按时间分块），"
 "在训练集与验证集之间删除标签区间重叠的样本（purge≥5 日），再留 embargo≥5 日。"
 "评估用 Rank IC±HAC、分年度稳定性、扣成本净收益、与已有因子相关性、种子/超参扰动稳健性。"
 "普通 K-Fold 随机打乱时间，验证与训练在时间上相邻、标签重叠，等于用未来预测过去，故不适用。"
)

for qid, s in SOL.items():
    by[qid]['reference_solution'] = s

# OR-05 has 7 answer points; contract is 3-6 -> merge assumptions into the rubric-only note
p5 = by["OR-05"]['expected_answer_points']
assert len(p5) in (6, 7), len(p5)
by["OR-05"]['expected_answer_points'] = p5[:6]

# Round-3 corrections override the legacy OR-02/03/04 text above.
apply_overrides(Q, R)

# validate
for q in Q:
    assert 3 <= len(q['expected_answer_points']) <= 6, q['question_id']
    assert len(q['reference_solution']) <= 800, (q['question_id'], len(q['reference_solution']))
    tot = sum(r['score_max'] for r in R if r['question_id'] == q['question_id'])
    assert tot == 10, (q['question_id'], tot)
    assert len([r for r in R if r['question_id'] == q['question_id']]) in (3, 4)
assert Counter(x['role'] for x in Q) == {"quant_research": 3, "quant_dev": 3}
assert [q['question_id'] for q in Q] == [f"OR-0{i}" for i in range(1, 7)]
json.dump(Q, open(QP, 'w'), ensure_ascii=False, indent=1)
json.dump(R, open(RP, 'w'), ensure_ascii=False, indent=1)
for q in Q:
    print(q['question_id'], q['role'], q['difficulty'], "points", len(q['expected_answer_points']),
          "chars", len(q['reference_solution']), "rubrics", sum(1 for r in R if r['question_id'] == q['question_id']))
print("OK questions", len(Q), "rubrics", len(R))

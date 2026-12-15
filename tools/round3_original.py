# -*- coding: utf-8 -*-
"""Round-3 independent corrections for OR-02, OR-03, OR-04.

This module is the single source of truth for the third-round fixes to the
original-question set.  Both work/gen_original.py and work/fix_original.py call
apply_overrides() before writing, so a full regeneration reproduces the same
files.  Only OR-02/03/04 are touched; OR-01/05/06 stay as before.
"""
from copy import deepcopy


OR_PROMPTS = {
    "OR-02": (
        "某价差过程满足随机微分方程 dX_t = κ(μ − X_t) dt + σ dW_t，其中 κ>0、σ>0、μ 为常数，"
        "W 为标准布朗运动，初值 X_0=x。\n"
        "(1) 求 X_t 的显式解，并求 E[X_t] 与 Var(X_t)。\n"
        "(2) 求 Cov(X_s, X_t)（s≤t）；再求 t→∞ 时的极限分布。\n"
        "(3) 设 r>0。定义 V(x) = E[ ∫_0^∞ e^{−rt} (X_t − μ)² dt | X_0 = x ]。"
        "用 Feynman–Kac 公式（写出 V 满足的常微分方程并求解）给出 V(x) 的闭式解，"
        "说明在 |x|→∞ 时为保证解唯一所需的增长条件，并讨论 r→0⁺ 时的行为。"
    ),
    "OR-03": (
        "你负责实现一个收益归因模块。真实数据生成过程为 y = β1·F1 + β2·F2 + ε，其中 F1、F2 已标准化"
        "（均值 0、方差 1），相关系数 Corr(F1,F2)=ρ，ε 与 F1、F2 独立，E[ε]=0、Var(ε)=σ²。"
        "团队图省事，只对 F1 做含截距的一元 OLS 得到 β̂1^uni。记原样本 n 个观测的残差平方和为 SSRₙ，"
        "σ̂²ₙ=SSRₙ/(n−2)。\n"
        "(1) 推导 plim β̂1^uni 与 β1、β2、ρ 的关系，并说明什么时候一元回归是“安全的”。\n"
        "(2) 有人把每个观测复制一份（同一只股票、同一期数据出现两次），样本量从 n 变成 2n，再跑同样的"
        "含截距 OLS。证明 OLS 系数不变，说明 SSR、σ̂² 与 R² 如何变化。\n"
        "(3) 求“直接对复制样本做普通 OLS”的标准误与原始标准误之比（给出有限 n 的精确式与 n→∞ 极限），"
        "并说明若按原始股票/时间聚类（或先去重）标准误应如何变化。解释为什么“样本翻倍、t 值翻倍”是错的。\n"
        "(4) 指出这套做法在统计上错在哪里，给出两种正确做法。"
    ),
    "OR-04": (
        "交易系统里需要缓存行情快照，并提供三个操作：\n"
        "  put(code, snapshot, ttl)：写入/覆盖某代码的快照，过期时间 = 调用时刻 + ttl（覆盖会重置过期时间）；\n"
        "  get(code, now)：若未过期返回快照，否则返回空；\n"
        "  count(now)：返回当前未过期的条目数。\n"
        "写入频率高（每秒数万次），读多写少，内存有上限。\n"
        "(1) 若所有条目的 ttl 相同，设计 put/get 均摊 O(1) 的方案，并说明覆盖写如何维护顺序；"
        "count(now) 要精确，惰性清理下单次调用的最坏代价是什么？\n"
        "(2) 若各品种 ttl 不同，FIFO 为什么失效？给出支持覆盖、内存 O(n) 的替代方案，"
        "说明如何避免惰性堆项无限增长与失效项误计。给出 put/get/清理复杂度。\n"
        "(3) 若要求 count(now) 单次 O(1) 精确，仅靠惰性删除与“put 时维护计数”是否足够？需要什么机制？\n"
        "(4) 内存有上限，如何同时支持 TTL 与容量淘汰（LRU）？容量计数是否包含已过期条目？"
        "给出数据结构组合与各操作复杂度。"
    ),
}

OR_POINTS = {
    "OR-02": [
        "显式解 X_t = μ + (x−μ)e^{−κt} + σ∫_0^t e^{−κ(t−s)} dW_s",
        "E[X_t] = μ + (x−μ)e^{−κt}，Var(X_t) = σ²(1−e^{−2κt})/(2κ)",
        "Cov(X_s,X_t) = e^{−κ(t−s)}Var(X_s)（s≤t）；t→∞ 极限为 N(μ, σ²/(2κ))",
        "V 满足 (σ²/2)V'' + κ(μ−x)V' − rV + (x−μ)² = 0",
        "唯一性的增长条件：在 |x|→∞ 两端排除指数增长解（V 至多多项式增长，本题 V=O((x−μ)²)）；不能用“x=μ 附近有界”代替",
        "V(x) = (x−μ)²/(2κ+r) + σ²/[r(2κ+r)]；r→0⁺ 时第二项 ∝1/r 发散（长期二次成本无界）",
    ],
    "OR-03": [
        "plim β̂1^uni = β1 + ρ·β2，即遗漏变量偏差方向由 ρ 与 β2 的符号乘积决定；ρ=0 或 β2=0 时无偏",
        "复制后 X~'X~ 与 X~'y~ 同比例翻倍，故 β̂ 不变；SSR 精确翻倍，SST 也翻倍，故 R² 不变",
        "原模型 σ̂²ₙ=SSRₙ/(n−2)；复制后 σ̂²_2n=2SSRₙ/(2n−2)=SSRₙ/(n−1)，故 σ̂² 并不严格不变，比值=(n−2)/(n−1)；Var(β̂1)=σ̂²(X'X)^{-1}_{22}（X=[1,F1]）",
        "普通 OLS 的 SE 比 = √[(n−2)/(2(n−1))] → 1/√2；t 值放大 √[2(n−1)/(n−2)] → √2，而非样本翻倍 t 翻倍",
        "按原始股票/时间聚类或先去重时，重复记录不提供新独立信息；同层级、渐近（不做或对比相同有限样本修正）下 SE 比=1、t 值不变",
        "错误在把复制当成新增独立信息、违背独立观测假设导致标准误低估；修正为去重或按原始观测聚类稳健标准误/块 bootstrap",
    ],
    "OR-04": [
        "统一 TTL：哈希表 H + FIFO 队列（按到期/写入顺序）；覆盖写重置到期时间并移到队尾，put 均摊 O(1)、get O(1)",
        "统一 TTL 的 count：从队头清理全部到期项后返回 H 中有效数；单次最坏 O(k)，每条目至多清理一次、整体均摊 O(1)",
        "TTL 不同时到期时间不再单调，FIFO 队头不是最早到期；改用按 expire_at 的最小堆，put O(log n)",
        "覆盖/删除若只做惰性堆项，内存会超 O(n)；应用索引堆支持删除/改键，或版本号+定期压缩并保证堆大小 O(n)（如堆>2n 时重建）",
        "惰性删除下 count 必须清理到期项（O(k log n)）；要 count 单次 O(1) 需主动到期机制（定时器/时间轮/后台事件队列），仅 put 时维护计数不够",
        "容量+TTL：H + 索引最小堆 + LRU 双向链表，删除路径完整且容量只计未过期条目；给出 put/get/淘汰/清理复杂度表（有效 get O(1)、过期删除 O(log n)）",
    ],
}

OR_SOLUTIONS = {
    "OR-02": (
        "令 Y_t=X_t−μ，则 dY_t=−κY_tdt+σdW_t。乘积分因子 e^{κt}：d(e^{κt}Y_t)=σe^{κt}dW_t，"
        "故 X_t=μ+(x−μ)e^{−κt}+σ∫_0^t e^{−κ(t−s)}dW_s。\n"
        "(1) E[X_t]=μ+(x−μ)e^{−κt}；由 Itô 等距 Var(X_t)=σ²(1−e^{−2κt})/(2κ)。\n"
        "(2) s≤t 时 X_t=e^{−κ(t−s)}(X_s−μ)+μ+独立增量，故 Cov=e^{−κ(t−s)}Var(X_s)"
        "=σ²/(2κ)e^{−κ(t−s)}(1−e^{−2κs})（s→0 时为 0）；t→∞ 得 N(μ,σ²/(2κ))。\n"
        "(3) 生成元 L=κ(μ−x)∂_x+(σ²/2)∂_xx；Feynman–Kac 给出 "
        "(σ²/2)V''+κ(μ−x)V'−rV+(x−μ)²=0。令 y=x−μ，设 V=ay²+b，比较系数得 "
        "a=1/(2κ+r)，b=σ²/[r(2κ+r)]，故 V(x)=(x−μ)²/(2κ+r)+σ²/[r(2κ+r)]。\n"
        "增长条件：齐次方程在 +∞ 与 −∞ 各有一个指数增长解，均须排除；Feynman–Kac 解满足 V=O((x−μ)²)（至多多项式增长），"
        "这一两端多项式增长条件（配合 r>0）选出唯一解，不能只用“x=μ 附近有界”。r→0⁺ 时第二项 ∝1/r 发散。"
    ),
    "OR-03": (
        "(1) β̂1^uni=Cov(y,F1)/Var(F1)=β1+β2ρ，故 plim=β1+ρβ2；偏差=ρβ2，ρ=0 或 β2=0 时安全。\n"
        "(2) X=[1,F1]（含截距），复制后 X~=[X;X]、y~=[y;y]，X~'X~=2X'X、X~'y~=2X'y，故 β̂ 不变。"
        "e~=[e;e]，SSR~=2SSR，SST~=2SST，R² 不变。原 σ̂²ₙ=SSR/(n−2)，复制后 "
        "σ̂²_2n=2SSR/(2n−2)=SSR/(n−1)，并不严格不变，二者之比=(n−2)/(n−1)。\n"
        "(3) X=[1,F1]，Var(β̂1)=σ̂²(X'X)^{-1}_{22}。复制后 (X~'X~)^{-1}=½(X'X)^{-1}，故普通 OLS 的方差比 "
        "=(n−2)/(2(n−1))，SE 比=√[(n−2)/(2(n−1))]→1/√2；t 放大 √[2(n−1)/(n−2)]→√2。"
        "若按原始观测聚类或去重，有效信息仍为 n；渐近意义下 SE 比=1（t 不变；若用 G/(G−1) 等有限样本修正，因 n 变 2n 会略偏，但极限仍为 1）。\n"
        "(4) 错在把复制当独立信息：重复记录完全相关，违背 iid，使常规标准误低估。"
        "正确做法：去重后回归，或保留复制但使用按原始股票/时间聚类的稳健标准误（或块 bootstrap）；"
        "预处理和选样只用当时及以前信息，避免前视。"
    ),
    "OR-04": (
        "(1) 统一 TTL 时到期随写入单调。H:code→(snapshot,expire_at,队列节点)+FIFO 队列 Q。"
        "put 更新 H 并把节点放队尾；覆盖时重置 expire_at 且把旧节点移到队尾，均摊 O(1)。get 查 H、"
        "过期则删，O(1)。count 前从队头移除全部到期项；单次最坏 O(k)，但每条目至多清理一次，整体均摊 O(1)。\n"
        "(2) TTL 不同时后写可能先到期，FIFO 失效。改用按 expire_at 的最小堆；但覆盖/删除只留惰性堆项会随"
        "写入无限增长，内存不再是 O(n)。用索引堆（删/改键 O(log n)）或版本号+定期压缩（堆>2n 时重建），"
        "保证堆 O(n)；堆顶过期时核对版本，跳过失效项。put O(log n)；get 有效命中 O(1)，发现过期并同步删除 O(log n)；"
        "惰性清理 O(log n)/项。\n"
        "(3) 惰性删除下 H 含过期项，直接返回 len(H) 会高估。count 前清理到期项，代价 O(k log n)；"
        "要 count 单次 O(1) 精确，需主动到期机制（时间轮/后台）在到期时提前删除，"
        "仅靠 put 时维护计数不够，因为两次 put 之间也会到期。\n"
        "(4) H+索引最小堆+LRU 双向链表；put 更新快照/到期并移到 LRU 头 O(log n)，get 命中移到头 O(1)，"
        "超容量淘汰 LRU 尾中未过期条目 O(log n)，过期删除同步从 H/堆/LRU 移除，容量只计未过期条目。"
        "容量只计未过期；惰性清理下容量检查前须摊还清理，否则高估。"
        "复杂度：统一TTL put/get/清理均摊O(1)、count最坏O(k)；任意TTL put O(log n)、"
        "有效 get O(1)、过期 get/删除 O(log n)、count O(k log n)（主动 O(1)）；淘汰 O(log n)。"
    ),
}

OR_FAILURE_MODES = {
    "OR-02": [
        "SDE 解漏掉 Itô 修正项或把 e^{−κt} 写成 e^{κt}",
        "方差用确定性积分算，忽略布朗积分的随机性（应用 Itô 等距）",
        "协方差只考虑 e^{−κ(t−s)} 而忘记乘 Var(X_s)，导致 s→0 时不趋于 0",
        "无条件套用平稳协方差 σ²/(2κ)e^{−κ|t−s|}（仅在初值服从平稳分布时成立）",
        "Feynman–Kac 方程符号写错（LV − rV + f = 0 与 rV − LV = f 混淆）",
        "把边界条件写成 x=μ 附近有界，而非无穷远处的增长条件",
        "r→0 时不讨论发散，默认解仍然有限",
    ],
    "OR-03": [
        "认为一元回归一定无偏，忽略遗漏变量偏差 ρβ2",
        "复制样本后声称系数变大/变小（实际不变）",
        "把 SSR 变化写成不变，或忽略含截距时自由度为 n−2、2n−2 导致 σ̂² 不严格不变",
        "把标准误缩小算成恰好 1/√2 或 t 值放大 2 倍，未区分有限 n 与极限",
        "混淆普通 OLS 标准误与按原始观测聚类/去重后的有效标准误",
        "只指出“重复样本不好”，给不出聚类稳健标准误或去重等可执行修正",
    ],
    "OR-04": [
        "TTL 不同仍用 FIFO，或认为“写入时间单调”本身就能保证到期顺序",
        "覆盖写漏掉重置过期时间和调整队列位置，导致旧过期时间生效",
        "只给惰性最小堆，不处理覆盖/删除留下的陈旧项，导致内存超过 O(n)",
        "count 直接返回哈希表大小，忽略惰性删除残留的过期项",
        "用 put 时维护的计数声称 count 严格 O(1)，忽略到期发生在两次 put 之间",
        "组合 LRU 与 TTL 时删除路径不完整，或把已过期条目计入容量、复杂度写错",
    ],
}

NEW_RUBRICS = {
    "RB-OR-02-1": {
        "criterion": "SDE 显式解与一阶矩",
        "expected_evidence": "用积分因子得 X_t=μ+(x−μ)e^{−κt}+σ∫e^{−κ(t−s)}dW_s；E[X_t]=μ+(x−μ)e^{−κt}；Var=σ²(1−e^{−2κt})/(2κ)",
        "score_max": 4,
        "accepted_alternatives": "先求 Y=X−μ 再平移亦可",
        "notes": "解与方差各 2 分",
    },
    "RB-OR-02-2": {
        "criterion": "协方差与长期分布",
        "expected_evidence": "Cov(X_s,X_t)=e^{−κ(t−s)}Var(X_s)（s≤t）；极限 N(μ,σ²/(2κ))",
        "score_max": 2,
        "accepted_alternatives": "仅在初值服从平稳分布 N(μ,σ²/(2κ)) 时，协方差才可写成 σ²/(2κ)e^{−κ|t−s|}；不得作为一般初值的替代",
        "notes": "s→0 时协方差不为 0 扣 1 分；无条件套用平稳公式扣 1 分",
    },
    "RB-OR-02-3": {
        "criterion": "Feynman–Kac ODE 及其解",
        "expected_evidence": "写出 (σ²/2)V''+κ(μ−x)V'−rV+(x−μ)²=0；解 V=(x−μ)²/(2κ+r)+σ²/[r(2κ+r)]",
        "score_max": 3,
        "accepted_alternatives": "用直接积分验证结果一致亦给满分",
        "notes": "只写方程未解给 1 分",
    },
    "RB-OR-02-4": {
        "criterion": "增长条件与折现行为",
        "expected_evidence": "指出 r→0⁺ 时 V∝1/r 发散；说明 |x|→∞ 的增长条件（至多二次增长/多项式增长，排除指数增长解），不接受“x=μ附近有界”",
        "score_max": 1,
        "accepted_alternatives": "用 Feynman–Kac 可积性或随机控制论证亦可",
        "notes": "只写 r→0 发散不写增长条件给 0.5 分",
    },
    "RB-OR-03-1": {
        "criterion": "遗漏变量偏差",
        "expected_evidence": "β̂1^uni→β1+ρβ2，偏差方向由 ρβ2 决定；ρ=0 或 β2=0 时无偏",
        "score_max": 3,
        "accepted_alternatives": "用 Cov(y,F1)/Var(F1) 推导亦可",
        "notes": "只写结论给 1 分",
    },
    "RB-OR-03-2": {
        "criterion": "复制样本后的系数、SSR 与 R²",
        "expected_evidence": "X'X 与 X'y 翻倍 ⇒ β̂ 不变；SSR 翻倍、SST 翻倍、R² 不变",
        "score_max": 2,
        "accepted_alternatives": "用矩阵形式 (X~'X~)=2X'X 证明亦可",
        "notes": "漏答 R² 扣 1 分",
    },
    "RB-OR-03-3": {
        "criterion": "自由度、σ̂² 与普通 OLS 的伪精度",
        "expected_evidence": "含截距时原 σ̂²=SSR/(n−2)，复制后=SSR/(n−1)；naive SE 比=√[(n−2)/(2(n−1))]→1/√2，t 放大 √[2(n−1)/(n−2)]→√2",
        "score_max": 3,
        "accepted_alternatives": "若明确改用无截距模型，精确式改为 √[(n−1)/(2n−1)]，须注明与题设含截距不同",
        "notes": "把 σ̂² 写成严格不变扣 1 分；把 SE 比写成恰好 1/√2 未给精确式扣 1 分；系数下标须为 (X'X)^{-1}_{22}",
    },
    "RB-OR-03-4": {
        "criterion": "有效标准误与修正",
        "expected_evidence": "指出违背独立观测/伪精度；按原始股票/时间聚类（或去重）后渐近 SE 比=1、t 不变（有限样本修正下略偏，需说明）；给出至少一种正确做法",
        "score_max": 2,
        "accepted_alternatives": "块 bootstrap 或从原始层面重抽样亦可",
        "notes": "只批评不给方案给 1 分；把聚类后的 SE 仍写成缩小给 0 分",
    },
    "RB-OR-04-1": {
        "criterion": "统一 TTL 的 FIFO 与覆盖语义",
        "expected_evidence": "哈希表+FIFO 队列按到期/写入顺序；覆盖重置到期并移到队尾；put 均摊 O(1)、get O(1)；count 清理队头，单次最坏 O(k)",
        "score_max": 3,
        "accepted_alternatives": "用双端队列存节点并在哈希表中保存节点引用亦可",
        "notes": "覆盖写不调整位置扣 1 分；声称 count 最坏 O(1) 不给分",
    },
    "RB-OR-04-2": {
        "criterion": "不同 TTL 的排序与内存控制",
        "expected_evidence": "到期时间不再单调、FIFO 失效；用最小堆，put O(log n)；用索引堆或版本号+压缩避免陈旧堆项无限增长",
        "score_max": 3,
        "accepted_alternatives": "用时间轮/分桶（含溢出处理）亦可作为替代，需说明内存 O(n)",
        "notes": "只给堆、不处理陈旧项内存问题扣 1 分",
    },
    "RB-OR-04-3": {
        "criterion": "精确 count 与到期机制",
        "expected_evidence": "惰性删除残留高估；count 前清理 O(k log n)；要单次 O(1) 需主动到期机制（定时器/时间轮/后台队列）；仅 put 时计数不足",
        "score_max": 2,
        "accepted_alternatives": "说明后台清理与 count 的一致性/并发处理亦可",
        "notes": "直接返回哈希表大小给 0 分；只写 put 时更新计数给 0 分",
    },
    "RB-OR-04-4": {
        "criterion": "容量+TTL 组合与复杂度",
        "expected_evidence": "哈希表+最小堆+LRU 双向链表，删除路径完整、容量只计未过期条目；惰性方案容量检查前需清理；给出 put/get/淘汰/过期清理复杂度（有效 get O(1)、过期 O(log n)）",
        "score_max": 2,
        "accepted_alternatives": "分片/时间轮优化可加分，但需说明一致性",
        "notes": "复杂度写错或容量含过期项扣 1 分",
    },
}


def apply_overrides(Q, R):
    """Mutate the loaded question/rubric lists in place."""
    for q in Q:
        qid = q["question_id"]
        if qid in OR_PROMPTS:
            q["prompt"] = OR_PROMPTS[qid]
            q["expected_answer_points"] = deepcopy(OR_POINTS[qid])
            q["reference_solution"] = OR_SOLUTIONS[qid]
            q["common_failure_modes"] = deepcopy(OR_FAILURE_MODES[qid])
    for r in R:
        rid = r["rubric_id"]
        if rid in NEW_RUBRICS:
            r.update(deepcopy(NEW_RUBRICS[rid]))
    return Q, R

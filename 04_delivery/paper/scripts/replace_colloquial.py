import re
from pathlib import Path

def process_file(p, replacements):
    text = p.read_text(encoding='utf-8')
    for old, new in replacements:
        text = re.sub(old, new, text, flags=re.DOTALL)
    p.write_text(text, encoding='utf-8')

base = Path('04_delivery/paper/sections')

rep_eval = [
    (r'这让计算密集的活儿和数据交互密的活儿', r'这使得计算密集型操作与数据通信密集型操作'),
    (r'活儿是多但搬运费高。由于不同的算例脾气迥异', r'虽能提升并行度但将引发高昂的搬运开销。鉴于不同算例的拓扑特征差异显著'),
    (r'能用比较小的代价去刮下最后一点油水。', r'能够以较小的搜索代价探索边际优化空间。'),
    (r'送过去“撞”成绩', r'作为底层输入以评估真实时延'),
    (r'真刀真枪的模拟', r'高保真度的模拟'),
]
process_file(base / 'evaluation.typ', rep_eval)

rep_analysis = [
    (r'问题一是个两步走的活儿', r'问题一本质上是两阶段优化任务'),
    (r'死算硬件流水线的麻烦', r'对硬件流水线进行硬编码模拟的复杂度'),
    (r'想候选方案的脑子', r'候选方案生成逻辑'),
    (r'探讨最骨感的多核调度', r'探讨基础约束下的多核调度'),
    (r'真刀真枪的模拟', r'高保真模拟')
]
process_file(base / 'analysis.typ', rep_analysis)

rep_prob1 = [
    (r'凑出几个靠谱的', r'生成若干高质量的'),
    (r'不是瞎猜', r'并非盲目设置'),
    (r'不能瞎合', r'并非无条件合并'),
    (r'接下来就是派活儿：去哪个核？先跑谁？', r'接下来需进行任务映射：分配至哪一核心？以何种顺序执行？'),
    (r'这套“用向上秩抢首发、用 EFT 挑好坑”的打法，计算量小，而且把计算量和排队情况都考虑进去了，能很快凑出一份完整的作战计划。', r'这种基于向上秩确立优先级、利用 EFT 择优分配的策略计算开销低，且全面权衡了节点负载与队列状态，能够高效生成完整的调度序列。')
]
process_file(base / 'problem1.typ', rep_prob1)

rep_statement = [
    (r'尽量把活儿均匀分给各个核', r'尽量将计算负载均衡分配至各核心'),
    (r'怎么在核心之间以及内存体系里倒腾', r'如何在核心之间及内存体系内流转'),
]
process_file(base / 'problem_statement.typ', rep_statement)

print("Colloquial replacement complete.")

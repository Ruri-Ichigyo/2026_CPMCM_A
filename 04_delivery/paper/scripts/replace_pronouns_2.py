import re
from pathlib import Path

def process_file(p, replacements):
    text = p.read_text(encoding='utf-8')
    for old, new in replacements:
        text = re.sub(old, new, text, flags=re.DOTALL)
    p.write_text(text, encoding='utf-8')

base = Path('04_delivery/paper/sections')

eval_rep = [
    (r'并且你知道每个操作要算多久、张量有多大', r'并且已知每个操作的耗时及张量大小'),
    (r'如果你追求极限性能，多放几个候选参数跑；要是图太大、算得慢，那就少放几个。', r'若追求极限性能，可增加候选参数组合；若图规模较大或评估算力受限，则可适当减少。'),
    (r'你只要会用对应的模拟器打分，就能挑出在当前硬件下活干得最漂亮的方案。', r'只需配合对应的执行模拟器进行评估，即可在当前硬件下筛选出最优方案。')
]
process_file(base / 'evaluation.typ', eval_rep)

prob1_rep = [
    (r'挨个去问那 \$N\$ 个核：“要是把这活加在你们现在的队列尾巴上，谁能最快干完（EFT 最小）？”', r'遍历 \$N\$ 个核，评估将该子图追加至对应队列后的最早完成时间（EFT 最小者）。')
]
process_file(base / 'problem1.typ', prob1_rep)

prob3_rep = [
    (r'只要你要的数据在 L2 里，就能走 250 的高速通道，不用去跟别人挤 60 的独木桥。', r'只要所需数据在 L2 缓存中，便可使用 250 bytes/cycle 的高速通道，无需与 DDR 读写竞争 60 bytes/cycle 的带宽。'),
    (r'不仅能让你自己取数变快，还能让你给 DDR 腾出空来，让别人也跟着沾光。', r'不仅能够加速单个张量的读取，还能释放 DDR 传输配额，从而降低全局排队延迟。'),
    (r'本来大家按部就班，现在你突然快了，可能后面的操作没准备好，或者大家突然在同一个时刻都跑去抢 L2 的端口，反而引发新的堵车。', r'静态调度最初是基于各节点均匀延迟排布的，局部访存速度的突变可能导致后续操作就绪时序错位，或引发同一时刻集中竞争 L2 端口，从而造成新的阻塞。')
]
process_file(base / 'problem3.typ', prob3_rep)

print("Replacement complete.")

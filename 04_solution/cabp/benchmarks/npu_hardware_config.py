"""
昇腾Atlas A2 NPU硬件配置参数

数据来源：昇腾算子模板库开发教程
"""

# Atlas A2硬件规格
ATLAS_A2_SPEC = {
    # 内存层次结构
    'L1_size': 524 * 1024,          # 524KB
    'UB_size': 128 * 1024,          # 128KB
    'L2_size': 1 * 1024 * 1024,     # 1MB

    # 带宽参数（单位: B/cycle）
    'DDR_bandwidth': 60,             # DDR共享带宽
    'L2_bandwidth': 250,             # L2 Cache带宽

    # 对齐要求
    'alignment_requirement': 512,    # 512B对齐
    'bank_group_offset': 32,         # Bank冲突规避偏移

    # 计算单元
    'systolic_array_size': (16, 16), # 脉动阵列
    'max_cores': 24,                 # 最大核心数

    # 优化参数
    'double_buffer_stages': 2,       # Double Buffer阶段数
    'tile_shape_L1': (128, 256, 256),# L1分块大小
    'tile_shape_L0': (128, 256, 64), # L0分块大小
}

# 通信成本模型参数
COMMUNICATION_MODEL = {
    'alpha': 10,        # 链路握手时延（cycle）
    'beta_DDR': 1.0 / ATLAS_A2_SPEC['DDR_bandwidth'],   # DDR带宽倒数
    'beta_L2': 1.0 / ATLAS_A2_SPEC['L2_bandwidth'],     # L2带宽倒数
}

def get_hardware_spec():
    """获取硬件配置"""
    return ATLAS_A2_SPEC.copy()

def get_communication_model():
    """获取通信模型参数"""
    return COMMUNICATION_MODEL.copy()

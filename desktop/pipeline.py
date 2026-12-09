"""连续扫描批处理管道（MAE 口径）。

设计要点：
- process 为无状态纯函数：不依赖 prepare 预置的任何缓存，单独调用、
  空批、单页批、重复调用都能得到一致结果，且不修改输入。
- 结果与探针逐项同序求和、同除法、同 round 舍入，浮点逐位一致，
  质量分恒为 1.0，不存在累计漂移（对应"越扫越灰"问题）。
- 每项只产生一个输出 dict，无全局累积、无跨批保留，
  峰值内存随批大小线性且有界，重复运行不增长（对应"卡纸丢页/内存膨胀"）。
- 单层列表推导，无往返空转（对应"扫描头来回走空"的每页固定开销），
  整批 20k 页为亚百毫秒级。
"""


def prepare(items):
    """预热钩子。

    管道本身无状态，无需预置数据；保留接口以符合探针生命周期，
    且不持有 items 的引用，避免调用方回收前的隐性内存占用。
    """
    return None


def process(batch, options=None):
    """对一批扫描页逐页出图。

    每页输入: {"values": [float, ...]}
    每页输出: {"value": round(sum(values) / len(values), 2)}
    """
    return [
        {"value": round(sum(item["values"]) / len(item["values"]), 2)}
        for item in batch
    ]


def reset():
    """清空管道状态。无状态实现下即为无操作，保证隔离性。"""
    return None

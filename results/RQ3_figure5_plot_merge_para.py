import json
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import matplotlib
matplotlib.rcParams["pdf.fonttype"] = 42
matplotlib.rcParams["ps.fonttype"] = 42
from matplotlib.colors import LinearSegmentedColormap




def plot_merge_para(metric_name="ARI"):
    with open("res_merge.json", "r") as fs:
        json_data = fs.read()

    # 读取JSON数据
    data = json.loads(json_data)

    # 提取唯一的graph_threshold和size_ratio_thresh值
    graph_thresholds = sorted(list(set([d['graph_threshold'] for d in data])))
    size_thresholds = sorted(list(set([d['size_ratio_thresh'] for d in data])), reverse=True)

    # 创建一个字典来存储mean_ari值
    ari_dict = {}
    for d in data:
        if d['merge_threshold'] == 0.8:
            key = (d['graph_threshold'], d['size_ratio_thresh'])
            if metric_name == "ARI" :
                ari_dict[key] = d['mean_ari']
            else:
                ari_dict[key] = d['mean_v_measure']


    # 创建热力图矩阵
    heatmap_data = np.zeros((len(size_thresholds), len(graph_thresholds)))
    for i, size_thresh in enumerate(size_thresholds):
        for j, graph_thresh in enumerate(graph_thresholds):
            key = (graph_thresh, size_thresh)
            if key in ari_dict:
                heatmap_data[i, j] = ari_dict[key]
            else:
                heatmap_data[i, j] = np.nan

    # 创建绿色渐变色彩映射（类似你的参考图）
    # colors = ['#f7fcf5', '#c7e9c0', '#74c476', '#238b45', '#00441b']
    # n_bins = 100
    # cmap = LinearSegmentedColormap.from_list('green', colors, N=n_bins)

    # 绘制热力图
    plt.figure(figsize=(10, 8))
    ax = sns.heatmap(heatmap_data,
                     annot=True,  # 显示数值
                     fmt='.4f',  # 保留两位小数
                     # cmap="crest",   # 使用绿色渐变
                     cmap="YlGnBu",
                     xticklabels=[f'{x:.1f}' for x in graph_thresholds],
                     yticklabels=[f'{x:.1f}' for x in size_thresholds],
                     # cbar_kws={'label': 'Mean ARI'},
                     linewidths=0.5,
                     annot_kws={'fontsize': 25},
                     linecolor='white')
    cbar = ax.collections[0].colorbar
    cbar.set_ticks([])  # 移除所有刻度
    cbar.set_label('')  # 移除标签
    # 设置标签
    plt.xlabel('Visual Threshold', fontsize=28)
    plt.ylabel('Size Ratio Threshold', fontsize=28)
    plt.xticks(fontsize=28, rotation=0)
    plt.yticks(fontsize=28, rotation=0)
    # plt.title('Mean ARI Heatmap', fontsize=14, pad=20)

    # 调整布局
    plt.tight_layout()

    # 保存图片
    if metric_name == "ARI":
        plt.savefig('./figure/para_merge_ARI.pdf', dpi=300, bbox_inches='tight')
    else:
        plt.savefig('./figure/para_merge_v_measure.pdf', dpi=300, bbox_inches='tight')

    plt.show()


plot_merge_para(metric_name="ARI")
plot_merge_para(metric_name="V_Measure")
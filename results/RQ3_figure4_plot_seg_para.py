import json
import matplotlib.pyplot as plt
import numpy as np
import matplotlib
matplotlib.rcParams["pdf.fonttype"] = 42
matplotlib.rcParams["ps.fonttype"] = 42

# 读取JSON文件
with open('res_seg.json', 'r') as f:
    data = json.load(f)

# 筛选adjust_ratio为0的数据
filtered_data = [d for d in data if d['adjust_ratio'] == 0 and d['overlap_ratio'] <= 0.7]

# 按overlap_ratio排序
filtered_data.sort(key=lambda x: x['overlap_ratio'])

# 提取数据
overlap_ratios = [d['overlap_ratio'] for d in filtered_data]
precisions = [d['overall']['precision'] for d in filtered_data]
recalls = [d['overall']['recall'] for d in filtered_data]
accuracies = [d['overall']['accuracy'] for d in filtered_data]
f1_scores = [d['overall']['f1'] for d in filtered_data]
mean_ious = [d['overall']['mean_iou'] for d in filtered_data]

# ===== 图1: Precision, Recall, Accuracy, F1-Score =====
fig1, ax1 = plt.subplots(figsize=(7, 6))

ax1.plot(overlap_ratios, precisions, marker='o', linestyle='-', linewidth=2.5,
         markersize=8, label='Precision', color='#1f77b4')
ax1.plot(overlap_ratios, recalls, marker='s', linestyle='--', linewidth=2.5,
         markersize=8, label='Recall', color='#ff7f0e')
ax1.plot(overlap_ratios, accuracies, marker='^', linestyle='-.', linewidth=2.5,
         markersize=8, label='Accuracy', color='#2ca02c')
ax1.plot(overlap_ratios, f1_scores, marker='D', linestyle='-', linewidth=2.5,
         markersize=8, label='F1-Score', color='#d62728')

# 设置图表属性
ax1.set_xlabel('Overlap Ratio', fontsize=20)
ax1.set_ylabel('Metrics', fontsize=20)
# ax1.set_title('Classification Metrics vs Overlap Ratio (Adjust Ratio = 0)',
#               fontsize=16, fontweight='bold', pad=20)

# 设置网格
ax1.grid(True, linestyle=':', alpha=0.6)

# 设置图例
ax1.legend(loc='best', fontsize=20, framealpha=0.9, frameon=False, ncol=2
           )

# 设置y轴范围
y_min = min(min(precisions), min(recalls), min(accuracies), min(f1_scores))
y_max = max(max(precisions), max(recalls), max(accuracies), max(f1_scores))
ax1.set_ylim(y_min - 0.01, y_max + 0.01)

# 设置x轴刻度
ax1.set_xticks(overlap_ratios)
ax1.tick_params(axis='x', labelsize=20)
ax1.tick_params(axis='y', labelsize=20)

# 调整布局
plt.tight_layout()

# 保存图片
plt.savefig('./figure/para_seg_classify.pdf', dpi=300, bbox_inches='tight')


# ===== 图2: Mean IoU =====
fig2, ax2 = plt.subplots(figsize=(7, 6))

ax2.plot(overlap_ratios, mean_ious, marker='v', linestyle='--', linewidth=2.5,
         markersize=10, label='Mean IoU', color='#9467bd')

# 设置图表属性
ax2.set_xlabel('Overlap Ratio', fontsize=20)
ax2.set_ylabel('IoU Score', fontsize=20)
# ax2.set_title('Mean IoU vs Overlap Ratio (Adjust Ratio = 0)',
#               fontsize=16, fontweight='bold', pad=20)

# 设置网格
ax2.grid(True, linestyle=':', alpha=0.6)

# 设置图例
ax2.legend(loc='upper right', fontsize=20, framealpha=0.9, frameon=False)

# 设置y轴范围
y_min_iou = min(mean_ious)
y_max_iou = max(mean_ious)
# ax2.set_ylim(y_min_iou - 0.01, y_max_iou + 0.01)
ax2.set_ylim(0.62, 0.64)
# 设置x轴刻度
ax2.set_xticks(overlap_ratios)
ax2.tick_params(axis='x', labelsize=20)
ax2.tick_params(axis='y', labelsize=20)

# 调整布局
plt.tight_layout()

# 保存图片
plt.savefig('./figure/para_seg_iou.pdf', dpi=300, bbox_inches='tight')

# 打印数据摘要
print("\n数据摘要 (Adjust Ratio = 0):")
print("="*70)
print(f"{'Overlap Ratio':<15} {'Precision':<12} {'Recall':<12} {'Accuracy':<12} {'F1-Score':<12} {'Mean IoU':<12}")
print("="*70)
for i, ratio in enumerate(overlap_ratios):
    print(f"{ratio:<15.1f} {precisions[i]:<12.4f} {recalls[i]:<12.4f} {accuracies[i]:<12.4f} {f1_scores[i]:<12.4f} {mean_ious[i]:<12.4f}")
print("="*70)

plt.show()
import matplotlib.pyplot as plt
import numpy as np
import matplotlib
matplotlib.rcParams["pdf.fonttype"] = 42
matplotlib.rcParams["ps.fonttype"] = 42

methods = [
    'UICopilot',
    'Text-Aug',
    'Self-Refine',
    'DCGen',
    'Component',
    'LatCoder',
    'LayoutCoder',
    'ComUICoder'
]

data = {
    'Win':  [21.6, 29.4, 31.4, 33.3, 41.2, 47.1, 54.9, 58.8],
    'Tie':  [29.4, 39.2, 43.1, 13.7, 25.5, 25.5, 17.6, 23.5],
    'Lose': [49.0, 31.4, 25.5, 52.9, 33.3, 27.5, 27.5, 17.6]
}



# 验证数据总和
for i in range(len(methods)):
    total = data['Win'][i] + data['Tie'][i] + data['Lose'][i]
    if total != 100:
        print(f"Warning: {methods[i]} total is {total}%")

# 创建图表
fig, ax = plt.subplots(figsize=(11, 6))

# 定义颜色（参考原图）
colors = {
    'Win': '#a8d5a8',  # 浅绿色
    'Tie': '#7fc7e8',  # 浅蓝色
    'Lose': '#f08a8a'  # 浅红色
}

# 反转方法列表，使得性能最好的在底部
methods_reversed = methods[::-1]
win_reversed = data['Win'][::-1]
tie_reversed = data['Tie'][::-1]
lose_reversed = data['Lose'][::-1]

# 创建堆叠条形图
y_pos = np.arange(len(methods_reversed))

# 绘制Win部分（左侧）
p1 = ax.barh(y_pos, win_reversed, color=colors['Win'],
             edgecolor='white', linewidth=1.5, label='Win')

# 绘制Tie部分（中间）
p2 = ax.barh(y_pos, tie_reversed, left=win_reversed,
             color=colors['Tie'], edgecolor='white', linewidth=1.5, label='Tie')

# 绘制Lose部分（右侧）
left_lose = [win_reversed[i] + tie_reversed[i] for i in range(len(methods_reversed))]
p3 = ax.barh(y_pos, lose_reversed, left=left_lose,
             color=colors['Lose'], edgecolor='white', linewidth=1.5, label='Lose')

# 在每个区域添加百分比标签
for i in range(len(methods_reversed)):
    # Win标签
    if win_reversed[i] > 8:  # 只在足够宽的区域显示
        ax.text(win_reversed[i] / 2, i, f"{win_reversed[i]}%",
                ha='center', va='center', fontsize=20, fontweight='bold')

    # Tie标签
    tie_center = win_reversed[i] + tie_reversed[i] / 2
    if tie_reversed[i] > 8:
        ax.text(tie_center, i, f"{tie_reversed[i]}%",
                ha='center', va='center', fontsize=20, fontweight='bold')

    # Lose标签
    lose_center = win_reversed[i] + tie_reversed[i] + lose_reversed[i] / 2
    if lose_reversed[i] > 8:
        ax.text(lose_center, i, f"{lose_reversed[i]}%",
                ha='center', va='center', fontsize=20, fontweight='bold')

# 设置y轴标签
ax.set_yticks(y_pos)
ax.set_yticklabels(methods_reversed, fontsize=25)

# 设置x轴
ax.set_xlabel('Percentage (%)', fontsize=25)
ax.set_xlim(0, 100)
ax.set_xticks(range(0, 101, 20))
ax.tick_params(axis='x', labelsize=25)

# 添加图例
ax.legend(loc='upper center', bbox_to_anchor=(0.5, 1.15),
          ncol=3, frameon=False, fontsize=25, edgecolor='black')

# 添加网格
ax.grid(axis='x', alpha=0.3, linestyle='--')
ax.set_axisbelow(True)

# 去除上边框和右边框
ax.spines['top'].set_visible(True)
ax.spines['right'].set_visible(True)

# 调整布局
plt.tight_layout()

# 保存图片
plt.savefig('./figure/human_eval.pdf',
            dpi=300, bbox_inches='tight')
# print("性能对比图已保存到 /mnt/user-data/outputs/performance_comparison.png")

# 打印数据摘要
print("\n数据摘要（从上到下性能逐渐提升）:")
print("=" * 60)
print(f"{'Method':<20} {'Win':<10} {'Tie':<10} {'Lose':<10}")
print("=" * 60)
for i in range(len(methods)):
    print(f"{methods[i]:<20} {data['Win'][i]:<10}% {data['Tie'][i]:<10}% {data['Lose'][i]:<10}%")
print("=" * 60)

plt.show()
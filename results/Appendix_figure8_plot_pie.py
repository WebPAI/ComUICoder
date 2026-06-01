import matplotlib.pyplot as plt
from collections import Counter
import numpy as np

# 原始数据
data_text = """
1: News
2: Product
3: Technology
5: News
6: Business
7: Technology
8: News
9: Software
11: AI
12: AI
13: AI
14: Market
16: Technology
17: Technology
18: Product
19: Shop
20: Service
21: Service
22: Business
23: Shop
24: Service
25: Social Media
26: Business
27: Research
28: Create
29: Travel
31: Software
32: Trade
33: Software
37: Service
39: Market
41: Technology
42: Market
43: Market
44: Shop
45: News
46: Software
47: Education
48: Public welfare
49: Social Media
"""

# 解析数据
categories = []
for line in data_text.strip().split('\n'):
    if ':' in line:
        # 提取类别（冒号后面的部分）
        category = line.split(':')[1].strip()
        categories.append(category)

# 统计每个类别的数量
category_counts = Counter(categories)

# 按数量排序
sorted_categories = dict(sorted(category_counts.items(), key=lambda x: x[1], reverse=True))

# 准备数据
labels = list(sorted_categories.keys())
sizes = list(sorted_categories.values())
total = sum(sizes)

# 合并最后三个类别为Others
if len(labels) > 3:
    others_count = sum(sizes[-3:])
    labels = labels[:-3] + ['Others']
    sizes = sizes[:-3] + [others_count]

# 计算百分比
percentages = [size/total*100 for size in sizes]

# 定义一组漂亮的颜色
colors = [
    '#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8',
    '#F7DC6F', '#BB8FCE', '#85C1E2', '#F8B88B', '#ABEBC6',
    '#F5B7B1', '#D7BDE2', '#A9CCE3', '#A3E4D7', '#FAD7A0'
]

# 创建图表
fig, ax = plt.subplots(figsize=(13, 8))

# 突出显示最大的几个类别
explode = [0.1 if i < 3 else 0 for i in range(len(labels))]

# 绘制饼图（平面，无阴影）
wedges, texts, autotexts = ax.pie(sizes,
                                    labels=labels,
                                    autopct='%1.1f%%',
                                    startangle=90,
                                    colors=colors[:len(labels)],
                                    explode=explode,
                                    textprops={'fontsize': 14, 'weight': 'bold'})

# 美化百分比文字（增大字体）
for autotext in autotexts:
    # autotext.set_color('white')
    autotext.set_fontsize(18)
    autotext.set_weight('bold')

# 美化标签文字（增大字体）
for text in texts:
    text.set_fontsize(22)
    text.set_weight('bold')

# 添加标题
# ax.set_title('Category Distribution', fontsize=18, fontweight='bold', pad=20)

# 添加图例（增大字体）
ax.legend(wedges, [f'{label}:  {pct:.1f}%'
                   for label, size, pct in zip(labels, sizes, percentages)],
          # title="Categories",
          loc="center left",
          bbox_to_anchor=(1, 0, 0.5, 1),
          fontsize=25, frameon=False)

# 确保饼图是圆形
ax.axis('equal')

# 调整布局
plt.tight_layout()

# 保存图片
plt.savefig('figure/category_pie_chart.pdf', dpi=300, bbox_inches='tight')
# print("饼状图已保存到 /mnt/user-data/outputs/category_pie_chart.png")

# 打印统计信息
print("\n类别统计:")
print("="*50)
print(f"{'Category':<20} {'Count':<10} {'Percentage':<12}")
print("="*50)
for label, size, pct in zip(labels, sizes, percentages):
    print(f"{label:<20} {size:<10} {pct:<12.2f}%")
print("="*50)
print(f"{'Total':<20} {total:<10} {100.0:<12.2f}%")
print("="*50)

plt.show()
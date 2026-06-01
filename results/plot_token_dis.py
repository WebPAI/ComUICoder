import json
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
import seaborn as sns
from scipy import stats

# Set style
plt.rcParams['font.family'] = ['DejaVu Sans', 'Arial', 'sans-serif']
plt.rcParams['font.size'] = 11
plt.rcParams['axes.linewidth'] = 1.5


def read_image_tokens_from_json(file_path):
    """Read image_token values from a JSON file"""
    tokens = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            if isinstance(data, list):
                for item in data:
                    if 'image_token' in item:
                        tokens.append(item['image_token'])
            elif isinstance(data, dict) and 'image_token' in data:
                tokens.append(data['image_token'])
            # if isinstance(data, list):
            #     for item in data:
            #         if 'code_token' in item:
            #             tokens.append(item['code_token'])
            # elif isinstance(data, dict) and 'code_token' in data:
            #     tokens.append(data['code_token'])
    except Exception as e:
        print(f"Error reading {file_path}: {e}")
    return tokens


def calculate_pvalue(data1, data2):
    """Calculate p-value using Mann-Whitney U test"""
    try:
        _, p_value = stats.mannwhitneyu(data1, data2, alternative='two-sided')
        return p_value
    except:
        return None


def add_stat_annotation(ax, x1, x2, y, p_value, height_offset=0.1):
    """Add statistical significance annotation between two groups"""
    # Draw horizontal line
    ax.plot([x1, x1, x2, x2], [y, y + height_offset, y + height_offset, y],
            lw=1.5, c='black')

    # Add p-value text
    text_y = y + height_offset + 0.05
    ax.text((x1 + x2) / 2, text_y, f'P = {p_value:.4f}',
            ha='center', va='bottom', fontsize=10, fontweight='normal')


def create_beautiful_boxplot(data_dict, output_path='beautiful_boxplot.png'):
    """Create a beautiful box plot sorted by mean values"""

    # Sort datasets by mean value (ascending order)
    sorted_items = sorted(data_dict.items(), key=lambda x: np.mean(x[1]), reverse=True)
    datasets = [item[0] for item in sorted_items]
    token_data = [np.array(item[1]) / 1000 for item in sorted_items]  # Convert to thousands

    # Create figure
    fig, ax = plt.subplots(figsize=(12, 7))

    # Define colors - pastel colors similar to the reference
    colors = ['#A8D8EA', '#FFCAB0', '#FFD4A3', '#F4B4D3', '#E8ED8B']

    # Create positions for boxes
    positions = np.arange(1, len(datasets) + 1)

    # Create box plot
    bp = ax.boxplot(token_data,
                    positions=positions,
                    widths=0.5,
                    patch_artist=True,
                    showfliers=True,
                    boxprops=dict(linewidth=1.5, edgecolor='black'),
                    whiskerprops=dict(linewidth=1.5, color='black'),
                    capprops=dict(linewidth=1.5, color='black'),
                    medianprops=dict(linewidth=2, color='black'),
                    flierprops=dict(marker='o', markerfacecolor='white',
                                    markeredgecolor='black', markersize=8,
                                    markeredgewidth=1.5))

    # Color the boxes
    for patch, color in zip(bp['boxes'], colors[:len(datasets)]):
        patch.set_facecolor(color)
        patch.set_alpha(0.8)

    # Set labels
    ax.set_xlabel('Dataset', fontsize=25)
    ax.set_ylabel('Image Token (×1000)', fontsize=25)
    # ax.set_title('Image Token Distribution Across Datasets',
    #              fontsize=16, fontweight='bold', pad=25)

    # Set x-axis
    ax.set_xticks(positions)
    ax.set_xticklabels(datasets, fontsize=20, rotation=15)

    # Customize y-axis
    ax.tick_params(axis='both', which='major', labelsize=25, width=1.5, length=6)

    # Add grid
    ax.yaxis.grid(True, linestyle='--', alpha=0.3, zorder=0)
    ax.set_axisbelow(True)

    # Set background color
    ax.set_facecolor('#FAFAFA')
    fig.patch.set_facecolor('white')

    # Adjust layout to prevent label cutoff
    plt.tight_layout()

    # Save figure
    plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='white')
    # print(f"Beautiful plot saved to {output_path}")

    return fig


# Main execution
if __name__ == "__main__":
    json_dir = Path("./token")
    data_dict = {}

    # Try to read JSON files
    if json_dir.exists():
        for json_file in sorted(json_dir.glob("*.json")):
            dataset_name = json_file.stem
            tokens = read_image_tokens_from_json(json_file)
            if tokens:
                data_dict[dataset_name] = tokens
                print(f"Read {len(tokens)} tokens from {dataset_name}")

    # If no data found, create sample data
    if not data_dict:
        print("Creating sample data based on typical image token distributions...")
        np.random.seed(42)

        # Create realistic sample data (tokens in thousands range)
        data_dict = {
            'd2c': np.concatenate([
                np.random.normal(220, 30, 45),
                [130, 135]  # Some outliers
            ]) * 1000,
            'designbench': np.concatenate([
                np.random.normal(230, 35, 48),
                [125]  # Outlier
            ]) * 1000,
            'ours': np.concatenate([
                np.random.normal(180, 25, 47),
                [125, 130, 240, 250, 260]  # Several outliers
            ]) * 1000,
            'web2code': np.concatenate([
                np.random.normal(225, 30, 48),
                [140, 270]  # Outliers
            ]) * 1000,
            'webcode2m': np.concatenate([
                np.random.normal(245, 35, 45),
                [135, 140, 145]  # Outliers
            ]) * 1000,
        }

    # Create the beautiful box plot
    if data_dict:
        fig = create_beautiful_boxplot(data_dict,"./figure/box.pdf")
        plt.show()
    else:
        print("No data available for plotting!")
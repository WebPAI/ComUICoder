from skimage.metrics import structural_similarity as ssim
import os
import numpy as np
import pandas as pd
from PIL import Image
import torch
import lpips
import cv2
import json



##################################
#     Component Blocks Merge     #
##################################
def parse_key(key):
    # You may need to modify the rule as you need
    # key format：folderIdx_fileIdx_name_idx_idx
    key = os.path.splitext(key)[0]
    parts = key.split("_")
    # file = parts[0]
    # tail = parts[1:]

    file = parts[0:2]
    file = "_".join(file)
    tail = parts[2:]

    # There may exist one or more {_idx}
    idx_count = 0
    for p in reversed(tail):
        if p.isdigit():
            idx_count += 1
        else:
            break
    if idx_count > 0:
        name_parts = tail[:-idx_count]
    else:
        name_parts = tail
    name = "_".join(name_parts) if name_parts else ""
    return file, name



class UnionFind:
    def __init__(self, n):
        self.parent = list(range(n))

    def find(self, x):
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])
        return self.parent[x]

    def union(self, x, y):
        rx, ry = self.find(x), self.find(y)
        if rx != ry:
            self.parent[ry] = rx

def merge_by_union_find(num_nodes, merge_pairs, node_keys):
    uf = UnionFind(num_nodes)
    for i, j in merge_pairs:
        uf.union(i, j)

    merged = {}
    for idx in range(num_nodes):
        root = uf.find(idx)
        merged.setdefault(root, []).append(node_keys[idx])

    return merged


def group_similarity(lpips_model, groupA, groupB, use_ssim=True,
                     weights={"lpips": 0.5, "size": 0.25, "ssim": 0.25}):

    #################################
    # 1. LPIPS
    #################################
    lpips_scores = []
    for a in groupA:
        for b in groupB:
            with torch.no_grad():
                dist = lpips_model(a["img"], b["img"]).item()
            lpips_scores.append(1 - dist)

    lpips_mean = float(np.mean(lpips_scores)) if lpips_scores else 0
    #################################
    # 2. bbox area similarity
    #################################
    def size_similarity(box1, box2, aspect_tol=0.3):
        w1 = box1[2] - box1[0]
        h1 = box1[3] - box1[1]
        w2 = box2[2] - box2[0]
        h2 = box2[3] - box2[1]

        if w1 <= 0 or h1 <= 0 or w2 <= 0 or h2 <= 0:
            return 0.0

        is_vert_1 = h1 > w1
        is_vert_2 = h2 > w2
        if is_vert_1 != is_vert_2:
            return 0.0

        area1 = w1 * h1
        area2 = w2 * h2
        area_sim = min(area1, area2) / max(area1, area2)

        ar1 = w1 / h1
        ar2 = w2 / h2
        ar_sim = min(ar1, ar2) / max(ar1, ar2)
        return area_sim * ar_sim

    size_scores = []
    for a in groupA:
        for b in groupB:
            s = size_similarity(a["bbox"], b["bbox"])
            size_scores.append(s)
    size_mean = float(np.mean(size_scores)) if size_scores else 0

    #############################
    # 3. SSIM
    #############################
    ssim_mean = 0.0
    if use_ssim and weights.get("ssim", 0) > 0:
        ssim_scores = []
        for a in groupA:
            for b in groupB:
                s = ssim(a["img_gray"], b["img_gray"], data_range=255)
                ssim_scores.append(s)
        ssim_mean = float(np.mean(ssim_scores)) if ssim_scores else 0

    sim = (
        weights.get("lpips", 0) * lpips_mean +
        weights.get("size", 0)  * size_mean  +
        weights.get("ssim", 0)  * ssim_mean
    )
    return sim

def split_group_by_consistency(items, lpips_model, sim_threshold=0.5):

    n = len(items)
    if n <= 1:
        return [items]

    uf = UnionFind(n)

    for i in range(n):
        for j in range(i + 1, n):
            sim = group_similarity(lpips_model, [items[i]], [items[j]])
            if sim >= sim_threshold:
                uf.union(i, j)

    clusters = {}
    for i in range(n):
        r = uf.find(i)
        clusters.setdefault(r, []).append(items[i])

    return list(clusters.values())



def compute_group_merge(item_dict, device, merge_threshold=0.8, graph_threshold=0.5,
                        size_ratio_thresh=0.7, aspect_thresh = 0.8, step2_merge_threshold=0.65):
    lpips_model = lpips.LPIPS(net='alex').to(device)
    ######################################################
    # Step 1：group by {folder} {file} {name}
    ######################################################

    groups_by_file = {}

    for key, (crop_path, bbox, json_path) in item_dict.items():
        file, name = parse_key(key)

        groups_by_file.setdefault(file, {})
        groups_by_file[file].setdefault(name, [])
        groups_by_file[file][name].append({
            "key": key,
            "path": crop_path,
            "bbox": bbox,
            "json_path": json_path
        })

    for _, name_groups in groups_by_file.items():
        for name, items in name_groups.items():
            for it in items:
                img = Image.open(it["path"]).convert("RGB").resize((256, 256))
                t = torch.tensor(np.array(img)).float() / 255.0
                t = t.permute(2, 0, 1).unsqueeze(0).to(device)
                it["img"] = t
                img_gray = img.convert("L")
                it["img_gray"] = np.array(img_gray)  # uint8, H×W

    ######################################################
    # Step 2：Split by intra-group similarity score
    ######################################################
    new_groups_by_file = {}
    for file, name_groups in groups_by_file.items():
        new_groups_by_file[file] = {}
        for name, items in name_groups.items():
            if len(items) == 1:
                new_groups_by_file[file][name] = items
                continue
            sub_groups = split_group_by_consistency(
                items,
                lpips_model,
                sim_threshold=0.7
            )
            if len(sub_groups) == 1:
                new_groups_by_file[file][name] = sub_groups[0]
            else:
                for idx, sub in enumerate(sub_groups):
                    new_name = f"{name}_{idx}"
                    new_groups_by_file[file][new_name] = sub
    groups_by_file = new_groups_by_file

    ######################################################
    # Step 3：Merge by inter-group similarity score
    ######################################################

    group_keys = []  # [(file, name)]
    group_items = []  # [items list]

    for file, name_groups in groups_by_file.items():
        for name, items in name_groups.items():
            group_keys.append((file, name))
            group_items.append(items)
    G = len(group_keys)
    sim_matrix = np.zeros((G, G))
    merge_list=[]
    for i in range(G):
        file_i, name_i = group_keys[i]
        items_i = group_items[i]
        for j in range(i, G):
            file_j, name_j = group_keys[j]
            items_j = group_items[j]

            # if two files are in the same group, continue
            if file_i == file_j:
                sim = 0.0
            else:
                sim = group_similarity(
                    lpips_model,
                    items_i,
                    items_j,
                    device,
                    weights={"lpips": 0.5, "size": 0.25, "ssim": 0.25}
                )

                if sim >= merge_threshold:
                    merge_list.append(((file_i, name_i), (file_j, name_j)))
                elif graph_threshold < sim < merge_threshold:
                    if graph_based_merge(items_i, items_j, size_ratio_thresh=size_ratio_thresh, aspect_thresh=aspect_thresh):
                        print((file_i, name_i), (file_j, name_j))
                        merge_list.append(((file_i, name_i), (file_j, name_j)))

            sim_matrix[i, j] = sim
            sim_matrix[j, i] = sim

    group_labels = [f"{file}_{name}" for file, name in group_keys]
    df = pd.DataFrame(
        np.round(sim_matrix, 3),
        index=group_labels,
        columns=group_labels
    )

    # df.to_csv(f"./sim_matrix/similarity_matrix_{folder_idx}.csv", encoding="utf-8-sig")

    ######################################################
    # Step 4：Merge Groups based on Graph Similarity
    ######################################################

    gid = {g: i for i, g in enumerate(group_keys)}
    uf = UnionFind(G)

    for g1, g2 in merge_list:
        uf.union(gid[g1], gid[g2])


    cluster_keys = {}  # root -> [item, item, ...]

    for i, (file, name) in enumerate(group_keys):
        root = uf.find(i)
        cluster_keys.setdefault(root, []).extend(
            groups_by_file[file][name]
        )

    ######################################################
    # Step 5：Merge Groups based on Visual Similarity
    ######################################################

    cluster_items = list(cluster_keys.values())
    C = len(cluster_items)

    uf2 = UnionFind(C)

    for i in range(C):
        for j in range(i + 1, C):

            sim = group_similarity(
                lpips_model,
                cluster_items[i],
                cluster_items[j],
                device,
                weights={"lpips": 0.85, "size": 0, "ssim": 0.15}
            )
            if sim >= step2_merge_threshold:
                uf2.union(i, j)

    new_cluster_keys = {}

    for i in range(C):
        root = uf2.find(i)
        new_cluster_keys.setdefault(root, []).extend(cluster_items[i])

    cluster_keys = new_cluster_keys


    clusters_paths = [
        [it["path"] for it in items]
        for items in cluster_keys.values()
    ]


    return df, clusters_paths


import networkx as nx
from networkx.algorithms import isomorphism


def graph_based_merge(items_i,items_j, size_ratio_thresh=0.8, aspect_thresh = 0.8):
    len_i = len(items_i)
    len_j = len(items_j)
    # Skip merging when both groups consist of more than one item
    if len_i > 1 and len_j > 1:
        return False
    elif len_i == 1 and len_j > 1:
        for k in range(len_j):
            if is_subgraph_directed(items_i[0], items_j[k], size_ratio_thresh=size_ratio_thresh, aspect_thresh=aspect_thresh):
                return True
    elif len_j == 1 and len_i > 1:
        for k in range(len_i):
            if is_subgraph_directed(items_i[k], items_j[0], size_ratio_thresh=size_ratio_thresh, aspect_thresh = aspect_thresh):
                return True
    elif len_i == 1 and len_j == 1:
        if is_subgraph_directed(items_i[0], items_j[0], size_ratio_thresh=size_ratio_thresh, aspect_thresh = aspect_thresh):
            return True


def build_digraph_from_json(data):
    G = nx.DiGraph()
    connections = data.get("connections", None)

    if not connections:
        return G

    if isinstance(connections, dict):
        for u, neighs in connections.items():
            if not isinstance(neighs, dict):
                continue
            for d, v in neighs.items():
                if v is None:
                    continue
                G.add_edge(str(u), str(v), direction=d)
        return G

    return G


def extract_node_info_from_json(data):
    node_info = {}

    def parse_bbox(pos):
        return (
            int(pos["column_min"]),
            int(pos["row_min"]),
            int(pos["column_max"]),
            int(pos["row_max"])
        )

    # compos
    for comp in data.get("compos", []):
        nid = str(comp["id"])
        bbox = parse_bbox(comp["position"])
        node_info[nid] = {
            "class": comp["class"],   # Block
            "bbox": bbox,
            "text": None
        }

    # texts
    for text in data.get("texts", []):
        nid = str(text["id"])
        bbox = parse_bbox(text["position"])
        node_info[nid] = {
            "class": text["class"],   # Text
            "bbox": bbox,
            "text": text.get("text_content", "")
        }

    return node_info

def is_subgraph_directed(data1, data2, size_ratio_thresh=0.8, aspect_thresh = 0.8):
    def choose_big_small(data1, data2):
        with open(data1["json_path"], "r", encoding="utf-8") as f:
            json1 = json.load(f)
        with open(data2["json_path"], "r", encoding="utf-8") as f:
            json2 = json.load(f)
        img1 = data1["path"]
        img2 = data2["path"]
        G1 = build_digraph_from_json(json1)
        G2 = build_digraph_from_json(json2)
        if G1.number_of_edges() > G2.number_of_edges():
            return G1, json1, img1, G2, json2, img2
        elif G1.number_of_edges() < G2.number_of_edges():
            return G2, json2, img2, G1, json1, img1
        else:
            if G1.number_of_nodes() >= G2.number_of_nodes():
                return G1, json1, img1, G2, json2, img2
            else:
                return G2, json2, img2, G1, json1, img1

    def edge_match(e1, e2):
        return e1["direction"] == e2["direction"]

    def mapping_geometry( small_to_big, small_node_info, big_node_info,
                          small_img_path, big_img_path):
        small_img = cv2.imread(small_img_path)
        big_img = cv2.imread(big_img_path)

        H1, W1 = small_img.shape[:2]
        H2, W2 = big_img.shape[:2]

        img_area1 = H1 * W1
        img_area2 = H2 * W2
        for s_node, b_node in small_to_big.items():
            b1 = small_node_info[s_node]["bbox"]
            b2 = big_node_info[b_node]["bbox"]

            x1_min, y1_min, x1_max, y1_max = b1
            x2_min, y2_min, x2_max, y2_max = b2

            w1 = max(1, x1_max - x1_min)
            h1 = max(1, y1_max - y1_min)
            w2 = max(1, x2_max - x2_min)
            h2 = max(1, y2_max - y2_min)

            # ---------- size (area ratio) ----------
            area1 = w1 * h1
            area2 = w2 * h2
            ratio1 = area1 / img_area1
            ratio2 = area2 / img_area2
            size_sim = min(ratio1, ratio2) / max(ratio1, ratio2)

            if size_sim < size_ratio_thresh:
                return False

            # ---------- aspect ratio ----------
            ar1 = w1 / h1
            ar2 = w2 / h2
            aspect_sim = min(ar1, ar2) / max(ar1, ar2)

            if aspect_sim < aspect_thresh:
                return False
            # if not (abs(x1_min - x2_min) <= align_thresh or abs(y1_min - y2_min) <= align_thresh or
            #     abs(x1_max - x2_max) <= align_thresh or abs(y1_max - y2_max) <= align_thresh):
            #     return False

        return True

    G_big, big_data, big_image, G_small, small_data, small_image = choose_big_small(data1, data2)
    if G_small.number_of_edges() == 0:
        return False
    GM = isomorphism.DiGraphMatcher(
        G_big,
        G_small,
        edge_match=edge_match
    )
    for mapping in GM.subgraph_isomorphisms_iter():
        small_to_big = {v: k for k, v in mapping.items()}
        big_node_info = extract_node_info_from_json(big_data)
        small_node_info = extract_node_info_from_json(small_data)
        if mapping_geometry(small_to_big,small_node_info,big_node_info, small_image, big_image):
            print("Find similar groups based on graph")
            return True

    return False

def load_all_jsons(json_dir):
    json_files = [
        os.path.join(json_dir, f)
        for f in os.listdir(json_dir)
        if f.endswith(".json")
    ]

    data_list = []
    for path in json_files:
        with open(path, "r") as f:
            data = json.load(f)
        data_list.append((os.path.basename(path), data))

    return data_list



######################################
#       Bounding Boxes Merge         #
######################################
from collections import defaultdict
import re

def draw_boxes_from_json(json_path, img_path, output_path):
    # Load image
    if not os.path.exists(img_path):
        print(f"Error: Image not found: {img_path}")
        return
    img = cv2.imread(img_path)
    if img is None:
        print(f"Error: Failed to read image: {img_path}")
        return

    # Load JSON
    if not os.path.exists(json_path):
        print(f"Error: JSON file not found: {json_path}")
        return
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Draw bounding boxes
    for item in data:
        bbox = item.get("bbox_2d", None)
        label = item.get("label", "")
        if bbox and len(bbox) == 4:
            x1, y1, x2, y2 = map(int, bbox)
            cv2.rectangle(img, (x1, y1), (x2, y2), (0, 0, 255), 3)
            cv2.putText(img, label, (x1, max(y1 - 10, 0)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 0, 0), 2)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    cv2.imwrite(output_path, img)
    print(f"Saved image with boxes: {output_path}")


def compute_iou(box1, box2):
    """
    Compute intersection-over-union ratio for two boxes.
    box: [x1, y1, x2, y2]
    """
    x1 = max(box1[0], box2[0])
    y1 = max(box1[1], box2[1])
    x2 = min(box1[2], box2[2])
    y2 = min(box1[3], box2[3])

    inter_w = max(0, x2 - x1)
    inter_h = max(0, y2 - y1)
    inter_area = inter_w * inter_h

    box1_area = max(0, box1[2]-box1[0]) * max(0, box1[3]-box1[1])
    box2_area = max(0, box2[2]-box2[0]) * max(0, box2[3]-box2[1])

    union_area = box1_area + box2_area - inter_area
    return inter_area, box1_area, box2_area, union_area


def filter_small_boxes(json_data, min_width=20, min_height=20):
    """
    Filter out small boxes likely to be text/noise.
    """
    filtered = []
    for item in json_data:
        x1, y1, x2, y2 = item
        width = x2 - x1
        height = y2 - y1
        if width >= min_width and height >= min_height:
            filtered.append(item)
    return filtered

def has_common_ref_intersection(box_u, box_l, ref_boxes, min_overlap=0.01):

    for ref in ref_boxes:
        inter_u, _, ref_area, _ = compute_iou(box_u, ref)
        inter_l, _, _, _ = compute_iou(box_l, ref)

        if inter_u / ref_area > min_overlap and inter_l / ref_area > min_overlap:
            return True
    return False



def merge_split(heights_data, main_data, ref_boxes, x_tolerance=30, y_tolerance=30):
    main_data_cleaned = []

    # Step 1. Build the list of upper and lower boxes for each split line
    line_pairs = []  # [(h, upper_idx, lower_idx, vertical_gap), ...]

    for h in heights_data["split_lines"]:
        upper_boxes = []
        lower_boxes = []

        for i, box in enumerate(main_data):
            x1, y1, x2, y2 = box["bbox_2d"]

            # If the bottom edge is close to the split line → upper box
            if abs(y2 - h) <= y_tolerance:
                upper_boxes.append((i, box))
            # If the top edge is close to the split line → lower box
            elif abs(y1 - h) <= y_tolerance:
                lower_boxes.append((i, box))

        # Step 2. Match upper and lower box pairs for each line
        for i_u, upper in upper_boxes:
            x1_u, y1_u, x2_u, y2_u = upper["bbox_2d"]

            candidates = []
            for i_l, lower in lower_boxes:
                if i_u == i_l:
                    continue
                x1_l, y1_l, x2_l, y2_l = lower["bbox_2d"]

                # Rough horizontal alignment
                if abs(x1_l - x1_u) <= x_tolerance or abs(x2_l - x2_u) <= x_tolerance:
                    if has_common_ref_intersection(
                            upper["bbox_2d"],
                            lower["bbox_2d"],
                            ref_boxes
                    ):
                        gap = abs(y1_l - y2_u)
                        candidates.append((gap, i_u, i_l))

            if candidates:
                # Take the pair with the smallest gap
                candidates.sort(key=lambda x: x[0])
                gap, i_u_best, i_l_best = candidates[0]
                line_pairs.append((h, i_u_best, i_l_best, gap))

    # Step 3. Determine merge priority globally
    # If the same box appears in multiple pairs, keep the one with the smallest gap
    best_pairs = {}
    for h, i_u, i_l, gap in line_pairs:
        for idx in [i_u, i_l]:
            if idx not in best_pairs or gap < best_pairs[idx][3]:
                best_pairs[idx] = (h, i_u, i_l, gap)

    merged_indices = set()
    for h, i_u, i_l, gap in best_pairs.values():
        if i_u in merged_indices or i_l in merged_indices:
            continue

        box_u = main_data[i_u]
        box_l = main_data[i_l]

        x1_u, y1_u, x2_u, y2_u = box_u["bbox_2d"]
        x1_l, y1_l, x2_l, y2_l = box_l["bbox_2d"]

        new_box = {
            "bbox_2d": [
                min(x1_u, x1_l),
                min(y1_u, y1_l),
                max(x2_u, x2_l),
                max(y2_u, y2_l)
            ],
            "label": f"merged_{box_u.get('label', '')}_{box_l.get('label', '')}"
        }
        main_data_cleaned.append(new_box)
        merged_indices.add(i_u)
        merged_indices.add(i_l)

    # Step 4. Add back boxes that were not merged
    for idx, box in enumerate(main_data):
        if idx not in merged_indices:
            main_data_cleaned.append(box)

    return main_data_cleaned


def component_add(img, ref_boxes, main_data_merged, min_area = 100000):
    img_gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(img_gray, 100, 200)
    added_count = 0

    for ref_coords in ref_boxes:
        x1_r, y1_r, x2_r, y2_r = ref_coords
        area = (x2_r - x1_r) * (y2_r - y1_r)
        if area < min_area:
            continue

        # check if this ref box is mostly inside any existing main box
        overlap_with_any = False
        for main_box in main_data_merged:
            main_coords = main_box["bbox_2d"]
            inter_area, _, _, _ = compute_iou(main_coords, ref_coords)
            if inter_area / area > 0:
                overlap_with_any = True
                break
        if overlap_with_any:
            continue

        # check whether there is an obvious baseline
        patch = edges[y1_r:y2_r, x1_r:x2_r]
        if patch.size == 0:
            continue

        h, w = patch.shape
        top_edge = np.mean(patch[:max(2, int(0.02 * h)), :]) / 255.0
        bottom_edge = np.mean(patch[-max(2, int(0.02 * h)):, :]) / 255.0
        left_edge = np.mean(patch[:, :max(2, int(0.02 * w))]) / 255.0
        right_edge = np.mean(patch[:, -max(2, int(0.02 * w)):]) / 255.0

        edge_threshold = 0.1
        strong_edges = sum(e > edge_threshold for e in [top_edge, bottom_edge, left_edge, right_edge])

        if strong_edges >= 2:
            if added_count == 0:
                new_label = "added_from_ref"
            else:
                new_label = f"added_from_ref_{added_count}"
            added_count += 1

            main_data_merged.append({
                "bbox_2d": [x1_r, y1_r, x2_r, y2_r],
                "label": new_label
            })

    return main_data_merged



def data_cleaning(img, main_data):
    h, w, _ = img.shape
    filtered_main_data = []
    for main_box in main_data:
        x1_m, y1_m, x2_m, y2_m = main_box["bbox_2d"]
        if x2_m > w:
            x2_m = w
        if y2_m > h:
            y2_m = h
        width = x2_m - x1_m
        height = y2_m - y1_m
        if width <= 100 or height >= 10 * width:
            continue
        filtered_main_data.append(main_box)
    return filtered_main_data

def check_contained_boxes(main_data):
    adjusted_data = []
    n = len(main_data)
    removed = [False] * n

    for item in main_data:
        item["bbox_2d"] = list(item["bbox_2d"])

    for i in range(n):
        if removed[i]:
            continue
        x1_i, y1_i, x2_i, y2_i = main_data[i]["bbox_2d"]
        a_coords = (x1_i, y1_i, x2_i, y2_i)
        area_i = (x2_i - x1_i) * (y2_i - y1_i)

        for j in range(i + 1, n):
            if removed[j]:
                continue

            x1_j, y1_j, x2_j, y2_j = main_data[j]["bbox_2d"]
            b_coords = (x1_j, y1_j, x2_j, y2_j)
            area_j = (x2_j - x1_j) * (y2_j - y1_j)

            inter_area, _, _, _ = compute_iou(a_coords, b_coords)

            if inter_area == area_i == area_j:
                removed[j] = True
            elif inter_area == area_i and area_j > area_i:
                removed[i] = True
                break
            elif inter_area == area_j and area_i > area_j:
                removed[j] = True

        if not removed[i]:
            adjusted_data.append(main_data[i])

    return adjusted_data



def data_overlap_adjust(main_data):
    # check overlap
    n = len(main_data)
    for i in range(n):
        main_data[i]["bbox_2d"] = list(main_data[i]["bbox_2d"])
        x1_i, y1_i, x2_i, y2_i = main_data[i]["bbox_2d"]
        a_coords = x1_i, y1_i, x2_i, y2_i
        for j in range(n):
            if i == j:
                continue
            main_data[j]["bbox_2d"] = list(main_data[j]["bbox_2d"])
            x1_j, y1_j, x2_j, y2_j = main_data[j]["bbox_2d"]
            b_coords = x1_j, y1_j, x2_j, y2_j
            # vertical adjust
            inter_area, main_area, ref_area, _ = compute_iou(a_coords, b_coords)
            if inter_area > 0:

                vert_overlap = min(abs(y2_i - y1_j), abs(y1_i - y2_j))
                hori_overlap = min(abs(x2_i - x1_j), abs(x1_i - x2_j))

                if vert_overlap > 0 and hori_overlap > 0:

                    if vert_overlap >= hori_overlap:
                        if x1_i < x1_j:
                            main_data[i]["bbox_2d"][2] = min(x2_i, x1_j)
                        else:
                            main_data[j]["bbox_2d"][2] = min(x2_j, x1_i)

                    else:
                        if y1_i < y1_j:
                            main_data[i]["bbox_2d"][3] = min(y2_i, y1_j)
                        else:
                            main_data[j]["bbox_2d"][3] = min(y2_j, y1_i)


                    print(f"Adjusted overlap between box {i} and {j}")

    # check illegal boxes
    adjusted_data=[]
    for main_box in main_data:
        main_box["bbox_2d"] = list(main_box["bbox_2d"])
        x1_i, y1_i, x2_i, y2_i = main_box["bbox_2d"]
        if x2_i - x1_i <= 30 or y2_i - y1_i <= 30:
            continue
        adjusted_data.append(main_box)

    return adjusted_data


def merge_align(main_data):
    """
    Merge boxes that are tightly aligned and have same width (for vertical merge)
    or same height (for horizontal merge). Works iteratively to handle chains of boxes.
    """
    changed = True

    while changed:
        changed = False
        n = len(main_data)
        merged_indices = set()

        for i in range(n):
            if i in merged_indices:
                continue
            x1_i, y1_i, x2_i, y2_i = main_data[i]["bbox_2d"]
            for j in range(i + 1, n):
                if j in merged_indices:
                    continue
                x1_j, y1_j, x2_j, y2_j = main_data[j]["bbox_2d"]

                # merge horizontally
                if abs(y1_i - y1_j) < 10 and abs(y2_i - y2_j) < 10:
                    if abs(x2_i - x1_j) < 10 or abs(x2_j - x1_i) < 10:
                        new_box = {
                            "bbox_2d": [
                                min(x1_i, x1_j),
                                min(y1_i, y1_j),
                                max(x2_i, x2_j),
                                max(y2_i, y2_j)
                            ],
                            "label": f"merged_{main_data[i].get('label', '')}_{main_data[j].get('label', '')}"
                        }
                        main_data[i] = new_box
                        merged_indices.add(j)
                        changed = True

                elif abs(x1_i - x1_j) < 10 and abs(x2_i - x2_j) < 10:
                    if abs(y2_i - y1_j) < 10 or abs(y2_j - y1_i) < 10:
                        new_box = {
                            "bbox_2d": [
                                min(x1_i, x1_j),
                                min(y1_i, y1_j),
                                max(x2_i, x2_j),
                                max(y2_i, y2_j)
                            ],
                            "label": f"merged_{main_data[i].get('label', '')}_{main_data[j].get('label', '')}"
                        }
                        main_data[i] = new_box
                        merged_indices.add(j)
                        changed = True

        main_data = [box for idx, box in enumerate(main_data) if idx not in merged_indices]
    return main_data


def remove_contained_box(ref_boxes, img_w, img_h, edge_thresh=10):
    """
    Remove large background-like boxes:
    - box A contains box B
    - AND box A touches image boundary (left/right or top/bottom)
    """
    to_remove = set()

    def touches_image_edge(box):
        x1, y1, x2, y2 = box
        return (
            x1 <= edge_thresh or
            y1 <= edge_thresh or
            (img_w - x2) <= edge_thresh or
            (img_h - y2) <= edge_thresh
        )

    for i in range(len(ref_boxes)):
        box_a = ref_boxes[i]
        x1_a, y1_a, x2_a, y2_a = box_a

        if not touches_image_edge(box_a):
            continue

        for j in range(len(ref_boxes)):
            if i == j:
                continue

            box_b = ref_boxes[j]
            x1_b, y1_b, x2_b, y2_b = box_b

            if (x1_a <= x1_b and y1_a <= y1_b and x2_a >= x2_b and y2_a >= y2_b):
                to_remove.add(i)
                break

    return [box for i, box in enumerate(ref_boxes) if i not in to_remove]



def adjust_main_boxes(main_json_path, ref_json_path, split_h_path, org_img_path, output_path, overlap_ratio = 0.1,adjust_ratio=0.5):
    with open(split_h_path, "r", encoding="utf-8") as f:
        heights_data = json.load(f)
    with open(main_json_path, "r", encoding="utf-8") as f:
        main_data = json.load(f)
    with open(ref_json_path, "r", encoding="utf-8") as f:
        ref_data = json.load(f)
    img = cv2.imread(org_img_path)
    h, w, _ = img.shape


    # reference (LayoutCoder) box format should be like:
    # { ..., "compos": {"column_min": 116, "row_min": 1565, "column_max": 576, "row_max": 1586}, ...}
    ref_boxes = []
    for item in ref_data["compos"]:
        x1 = item["position"]["column_min"]
        y1 = item["position"]["row_min"]
        x2 = item["position"]["column_max"]
        y2 = item["position"]["row_max"]
        item=item["position"]
        ref_boxes.append([x1, y1, x2, y2])
    for item in ref_data["texts"]:
        x1 = item["position"]["column_min"]
        y1 = item["position"]["row_min"]
        x2 = item["position"]["column_max"]
        y2 = item["position"]["row_max"]
        item=item["position"]
        ref_boxes.append([x1, y1, x2, y2])
    ref_boxes = remove_contained_box(ref_boxes, w, h)
    #ref_boxes = filter_small_boxes(ref_boxes, min_width=min_width, min_height=min_height)
    print(len(main_data))
    main_data = data_cleaning(img, main_data)
    print(len(main_data))
    main_data = check_contained_boxes(main_data)

    def orientation(box, eps=0.95):
        w = box[2] - box[0]
        h = box[3] - box[1]
        if h >= w * eps:
            return "vertical"
        elif w >= h * eps:
            return "horizontal"
        else:
            return "square"

    new_main_data = []

    for main_box in main_data:
        x1_m, y1_m, x2_m, y2_m = main_box["bbox_2d"]
        main_coords = x1_m, y1_m, x2_m, y2_m
        main_ori = orientation(main_coords)

        inside_refs = []
        for ref_coords in ref_boxes:
            inter_area, main_area, ref_area, _ = compute_iou(main_coords, ref_coords)
            overlap_ratio_ref = inter_area / ref_area

            # if 0.5 < overlap_ratio_ref < 0.9:
            #     ref_ori = orientation(ref_coords)
            #     if main_ori == ref_ori or ref_ori == "square":
            #         inside_refs.append(ref_coords)
            # elif 0.9 <= overlap_ratio_ref <= 1:
            if overlap_ratio_ref > overlap_ratio:
                inside_refs.append(ref_coords)

        if not inside_refs:
            continue

        x1_new = min(x1 for x1, _, _, _ in inside_refs)
        y1_new = min(y1 for _, y1, _, _ in inside_refs)
        x2_new = max(x2 for _, _, x2, _ in inside_refs)
        y2_new = max(y2 for _, _, _, y2 in inside_refs)

        candidate_coords = [x1_new, y1_new, x2_new, y2_new]
        inter_area, main_area, ref_area, _ = compute_iou(main_coords, candidate_coords)

        if inter_area / min(ref_area, main_area) >= adjust_ratio:
            main_box["bbox_2d"] = candidate_coords
        else:
            main_box["bbox_2d"] = main_coords

        new_main_data.append(main_box)

    main_data = new_main_data


    # you can adjust the min area that you want to add as you need
    main_data = component_add(img,ref_boxes, main_data, min_area=100000)
    print(len(main_data))
    main_data = check_contained_boxes(main_data)
    print(len(main_data))
    main_data = data_overlap_adjust(main_data)
    print(len(main_data))
    main_data = merge_align(main_data)
    print(len(main_data))
    main_data = data_cleaning(img, main_data)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(main_data, f, ensure_ascii=False, indent=2)

    #print(f"Adjusted boxes saved to: {output_path}")


def numeric_sort_key(name):
    """Extract number from filename/foldername for sorting"""
    match = re.search(r'\d+', name)
    return int(match.group()) if match else float('inf')


def merge_split_jsons_with_offset(base_dir, split_dir, base_name, is_uied = False):

    # split_dir = os.path.join(base_dir, f"{base_name}_split")
    if is_uied:
        split_dir = os.path.join(split_dir, "uied")
    split_lines_path = os.path.join(base_dir, "split_lines.json")
    with open(split_lines_path, "r", encoding="utf-8") as f:
        split_lines_data = json.load(f)
    split_offsets = split_lines_data.get("split_lines", [])
    if is_uied:
        json_files = [f for f in os.listdir(split_dir) if f.endswith(".json")]
    else:
        json_files = [f for f in os.listdir(split_dir) if f.endswith("_positions_merge.json")]
    json_files = sorted(json_files, key=numeric_sort_key)
    print(f"Found {len(json_files)} json files in {split_dir}")

    merged_data = []
    label_counter = defaultdict(int)
    if is_uied:
        merged_data = {
            "compos": [],
            "texts": []
        }

    for idx, jf in enumerate(json_files):
        jpath = os.path.join(split_dir, jf)
        with open(jpath, "r", encoding="utf-8") as f:
            data = json.load(f)

        offset = 0
        if idx > 0 and idx - 1 < len(split_offsets):
            offset = split_offsets[idx - 1]

        if is_uied:
            for key in ["compos", "texts"]:
                for obj in data.get(key, []):
                    pos = obj["position"]
                    pos["row_min"] += offset
                    pos["row_max"] += offset
                    merged_data[key].append(obj)

        else:
            for obj in data:
                x1, y1, x2, y2 = obj["bbox_2d"]
                obj["bbox_2d"] = [x1, y1 + offset, x2, y2 + offset]

                original_label = obj["label"]
                original_label = re.sub(r'(_\d+)+$', '', original_label)
                count = label_counter[original_label]
                if count == 0:
                    new_label = original_label
                else:
                    new_label = f"{original_label}_{count}"

                label_counter[original_label] += 1
                obj["label"] = new_label

                merged_data.append(obj)
    if is_uied:
        merged_path = os.path.join(base_dir, f"{base_name}_uied.json")
    else:
        merged_path = os.path.join(base_dir, f"{base_name}.json")
    with open(merged_path, "w", encoding="utf-8") as f:
        json.dump(merged_data, f, indent=2, ensure_ascii=False)

    print(f"✅ Merged {len(json_files)} files with offsets → {merged_path}")
    return merged_path
import os
import re
import numpy as np
from PIL import Image
import json


def process_single_json(json_file_path: str, image_path: str, output_dir: str, image_id: str) -> str:
    """
    Process a single JSON file: convert normalized bbox to pixel coordinates,
    group by label, and compute minimum bounding box for each group.
    (reprocess model's output)

    Args:
        json_file_path (str): Path to the input JSON file
        image_path (str): image path
        output_dir (str): Directory to save the processed JSON

    Returns:
        list: List of group bounding boxes [{'bbox_2d': [...], 'label': ...}, ...]
    """

    output_path = os.path.join(output_dir, f"{image_id}_positions_merge.json")
    json_file = os.path.basename(json_file_path)
    print(f"Processing image {image_id}...")

    with Image.open(image_path) as img:
        width, height = img.size
    print(width,height)

    # Load JSON
    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            boxes_data = json.load(f)
        print(f"  - Loaded {len(boxes_data)} bounding boxes")
    except Exception as e:
        print(f"  - Error loading JSON file: {e}")
        return False

    if not boxes_data:
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(boxes_data, f, indent=2)
        print(f"  - No bounding boxes in {json_file}, skipping")
        return False

    # Group by label but only merge consecutive same labels
    groups = []  # each item: {"label": xxx, "boxes": []}
    last_label = None

    for box in boxes_data:
        if "bbox_2d" in box and "label" in box:
            label = box["label"]

            # convert normalized to absolute pixel coords
            y1, x1, y2, x2 = box["bbox_2d"]
            abs_x1 = int(x1 / 1000 * width)
            abs_y1 = int(y1 / 1000 * height)
            abs_x2 = int(x2 / 1000 * width)
            abs_y2 = int(y2 / 1000 * height)
            abs_box = [abs_x1, abs_y1, abs_x2, abs_y2]

            # If same label and consecutive → merge into last group
            if groups and label == last_label:
                groups[-1]["boxes"].append(abs_box)
            else:
                # new group segment
                groups.append({"label": label, "boxes": [abs_box]})

            last_label = label

    # Now compute min bounding box for each group segment
    group_boxes = []
    for g in groups:
        boxes_array = np.array(g["boxes"])
        min_x = int(np.min(boxes_array[:, 0]))
        min_y = int(np.min(boxes_array[:, 1]))
        max_x = int(np.max(boxes_array[:, 2]))
        max_y = int(np.max(boxes_array[:, 3]))

        group_boxes.append({
            "bbox_2d": [min_x, min_y, max_x, max_y],
            "label": g["label"]
        })

    if not group_boxes:
        print(f"  - No valid group bounding boxes for image {image_id}")
        return False

    for i, box in enumerate(group_boxes):
        print(f"  - Group bounding box {i+1}: coordinates {box['bbox_2d']}, label: {box['label']}")

    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(group_boxes, f, indent=2)
        print(f"  - Saved group bounding boxes to: {output_path}")
    except Exception as e:
        print(f"  - Error saving JSON file: {e}")

    return output_path


def find_outer_template(text):
    start_tag = "<template"
    end_tag = "</template>"
    start_idx = text.find(start_tag)
    if start_idx == -1:
        return None

    start_tag_end = text.find(">", start_idx)

    count = 1
    idx = start_tag_end + 1
    while count > 0:
        next_start = text.find(start_tag, idx)
        next_end = text.find(end_tag, idx)

        if next_start != -1 and next_start < next_end:
            count += 1
            idx = next_start + 9
        else:
            count -= 1
            idx = next_end + 11

    return text[start_idx:idx]


def fix_placeholder_width_in_style(content: str) -> str:
    """
    For styles like:
    .xxx_placeholder {
        width: 600px;
    }
    change width to min-width.
    Only affects selectors ending with _placeholder.
    """

    style_block_pattern = re.compile(r"(<style[^>]*>)([\s\S]*?)(</style>)", re.IGNORECASE,)
    placeholder_rule_pattern = re.compile(r"(\.[\w-]*_placeholder\s*\{)([\s\S]*?)(\})")
    def replace_style_block(match):
        style_open, style_content, style_close = match.groups()

        def replace_rule(rule_match):
            selector, body, close_brace = rule_match.groups()
            # replace width: xxxpx; → min-width: xxxpx;
            body = re.sub(
                r"(?<!min-)\b(?:max-)?width\s*:\s*(\d+px)\s*;",
                r"min-width: \1;",
                body
            )
            return selector + body + close_brace

        new_style_content = placeholder_rule_pattern.sub(replace_rule, style_content)
        return style_open + new_style_content + style_close

    return style_block_pattern.sub(replace_style_block, content)


def remove_placeholder_bgcolor(vue_content):
    style_pattern = re.compile(
        r"(<style[^>]*>)(.*?)(</style>)",
        re.DOTALL | re.IGNORECASE
    )

    def process_style(match):
        style_open, css, style_close = match.groups()

        def process_block(block_match):
            selector = block_match.group(1)
            body = block_match.group(2)

            # delete background-color
            body = re.sub(
                r"background-color\s*:\s*[^;]+;",
                "",
                body,
                flags=re.IGNORECASE
            )

            return f"{selector}{{{body}}}"

        css = re.sub(
            r"(" 
            r"\.[\w\-]*_placeholder[\w\-]*"  # .xxx_placeholder
            r"|\[class\*\s*=\s*['_\"]?_placeholder['_\"]?\]"  # [class*="_placeholder"]
            r")\s*\{([^}]*)\}",  # body
            process_block,
            css,
            flags=re.DOTALL | re.IGNORECASE
        )

        return style_open + css + style_close

    return style_pattern.sub(process_style, vue_content)


def post_process(vue_dir):

    app_path = os.path.join(vue_dir, "App.vue")
    with open(app_path, "r", encoding="utf-8") as f:
        content = f.read()

    content = re.sub(r'(?i)<style\s+scoped\s*>', '<style>', content)
    content = remove_placeholder_bgcolor(content)
    pattern = r"import\s*\{\s*ref\s*\}\s*from\s*['\"]vue['\"]\s*;"
    matches = list(re.finditer(pattern, content))
    print(f"Found {len(matches)} import {{ ref }} statements in {app_path}. Removing duplicates...")
    if matches:
        first_end = matches[0].end()
        new_content = content[:first_end]
        last_index = first_end
        for match in matches[1:]:
            new_content += content[last_index:match.start()]
            last_index = match.end()
        new_content += content[last_index:]
        content = new_content

    # delete duplicate import
    import_pattern = re.compile(r"""^import\s+(\w+)\s+from\s+['"]([^'"]+\.vue)['"]\s*;?\s*$""",re.VERBOSE)
    seen = set()
    new_lines = []
    for line in content.splitlines():
        m = import_pattern.match(line)
        if m:
            var_name = m.group(1)
            path = m.group(2)
            key = (var_name, path)
            if key not in seen:
                seen.add(key)
                new_lines.append(f'import {var_name} from "{path}";')
            else:
                pass
        else:
            new_lines.append(line)
    content = "\n".join(new_lines)
    content = fix_placeholder_width_in_style(content)
    with open(app_path, "w", encoding="utf-8") as f:
        f.write(content)
    return content



def rename_duplicate_style(app_content, snippet_style, snippet_template):
    existing_style_match = re.search(r"<style[^>]*>([\s\S]*?)</style>", app_content)
    existing_style = existing_style_match.group(1) if existing_style_match else ""
    existing_classes = set(re.findall(r"\.([\w-]+)", existing_style))
    snippet_classes = re.findall(r"\.([\w-]+)", snippet_style)
    rename_map = {}
    for cls in snippet_classes:
        new_cls = cls
        counter = 1
        while new_cls in existing_classes:
            new_cls = f"{cls}-{counter}"
            counter += 1
        if new_cls != cls:
            rename_map[cls] = new_cls
            existing_classes.add(new_cls)
            snippet_style = re.sub(rf"\b{cls}\b", new_cls, snippet_style)

    for old_cls, new_cls in rename_map.items():
        snippet_template = re.sub(rf'\b{old_cls}\b', new_cls, snippet_template)
        print(f"Renamed duplicate style '{old_cls}' → '{new_cls}'")

    return snippet_style, snippet_template



from bs4 import BeautifulSoup

def rename_template_vars(template: str, rename_map: dict) -> str:
    import re

    def replace_expr(expr: str) -> str:
        for old, new in rename_map.items():
            expr = re.sub(
                rf'\b{old}\b(?=\s*[\.\[\(]|$)',  # cardData 或 cardData.xxx
                new,
                expr
            )
        return expr

    template = re.sub(
        r'(:\w+\s*=\s*)"([^"]+)"',
        lambda m: m.group(1) + '"' + replace_expr(m.group(2)) + '"',
        template
    )

    template = re.sub(
        r'(v-(?:if|for|show|bind)\s*=\s*)"([^"]+)"',
        lambda m: m.group(1) + '"' + replace_expr(m.group(2)) + '"',
        template
    )

    template = re.sub(
        r'{{([^}]+)}}',
        lambda m: '{{ ' + replace_expr(m.group(1)) + ' }}',
        template
    )

    return template


def rename_duplicate_consts(app_content, snippet_script, snippet_template):
    """
    对 snippet_script 中的 const 与 app_content 中重复的变量加序号重命名，
    并同步更新 snippet_template 中的所有引用。
    """
    # 找到已有的 const
    existing_consts = set(re.findall(r"\bconst\s+(\w+)\s*=", app_content))
    snippet_consts = re.findall(r"\bconst\s+(\w+)\s*=", snippet_script)

    rename_map = {}

    for name in snippet_consts:
        new_name = name
        counter = 1
        while new_name in existing_consts:
            new_name = f"{name}_{counter}"
            counter += 1

        if new_name != name:
            rename_map[name] = new_name
            existing_consts.add(new_name)
            snippet_script = re.sub(rf"\b{name}\b", new_name, snippet_script)

    if rename_map:
        snippet_template = rename_template_vars(snippet_template, rename_map)

    return snippet_script, snippet_template


def export_data_to_const(code, const_name="dataObj"):
    match_return = re.search(r'return\s*\{\s*(\w+)\s*:\s*\{(.+?)\}\s*\}\s*;', code, re.DOTALL)
    if not match_return:
        return ""

    const_name = match_return.group(1)
    inner_content = match_return.group(2).strip()
    const_code = f"const {const_name} = {{\n{inner_content}\n}};"

    return const_code

def remove_export_default_block(code):
    lines = code.splitlines()
    replacement = ""
    start, end = None, None
    for i, line in enumerate(lines):
        if re.match(r'^\s*export\s+default\s*\{', line):
            start = i
            break

    if start is None:
        return code

    brace_count = 0
    for i in range(start, len(lines)):
        brace_count += lines[i].count("{")
        brace_count -= lines[i].count("}")
        if brace_count == 0:
            end = i
            break
    else:
        return code

    export_block = "\n".join(lines[start:end + 1])
    const_code = export_data_to_const(export_block)
    if not const_code:
        replacement = ""
    else:
        replacement = const_code

    new_code = lines[:start] + [replacement] + lines[end + 1:]
    return "\n".join(new_code)
    # return "\n".join(lines)


def parse_vue_from_txt(txt_path, vue_dir, category_pattern, multipage_flag=False):
    with open(txt_path, "r", encoding="utf-8") as f:
        content = f.read()
    content = re.sub(r"\?(\s*):", r"\1:", content)
    base_name = os.path.basename(txt_path)
    if "fixed" in base_name:
        base_name = base_name[:-6]
    # data cleaning: replace those content with more than one ```vue to one ```component and one ```snippet
    if "cluster" in base_name:
        count=0
        def replacer(match):
            nonlocal count
            count += 1
            if count == 1:
                return "```component"
            elif count >= 2:
                return "```snippet"
            else:
                print("More than two ```vue are detected, is there something wrong?")
                return match.group(0)

        content = re.sub(r"```vue", replacer, content)
    if "masked" in base_name:
        content = re.sub(r"```app", "```vue", content)
    pattern_full = re.compile(rf"```{category_pattern}\s*(.*?)\s*```", re.DOTALL)
    # directly save
    if category_pattern == "component" or category_pattern == "vue" or category_pattern == "app":
        matches = pattern_full.findall(content)

        for idx, match in enumerate(matches):
            block = match[0] if isinstance(match, tuple) else match
        # match = pattern_full.search(content)
        # block = match.group(1)
            name_match = re.search(r'export\s+default\s*{[^}]*?\bname\s*:\s*[\'"]([^\'"]+)[\'"]', block, re.DOTALL)
            if name_match:
                comp_name = name_match.group(1).strip()
            else:
                name_match = re.search(r'defineOptions\(\s*{[^}]*name:\s*["\']([^"\']+)["\']', block)  # for original
                if name_match:
                    comp_name = name_match.group(1).strip()
                else:
                    comp_name = "UnknownComponent"
            print(comp_name)
            file_name = f"{comp_name}.vue"
            file_path = os.path.join(vue_dir, file_name)
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(block.strip())
            print(f"✅ Saved {file_name}")
        return None

    # handle snippet part
    # There may be more than one code snippets that being matched
    if category_pattern == "snippet":
        matches = pattern_full.findall(content)
        block_info=[]
        for block in matches:
            page_dir = os.path.dirname(vue_dir)
            blocks_dir = os.path.join(page_dir, "blocks")
            os.makedirs(blocks_dir, exist_ok=True)
            if multipage_flag:
                page_number = os.path.basename(os.path.dirname(vue_dir))
                base_name = re.search(rf'<!--\s*page_{page_number}_([a-zA-Z0-9_.]+)\s*-->', block)
                if not base_name:
                    continue
                base_name=base_name.group(1)
                base_name = os.path.splitext(base_name)[0]
                print(base_name)
                block = re.sub(r'<!--\s*(page_[a-zA-Z0-9_]+)\s*-->', '', block)
                file_name = f"{base_name}.vue"
                file_path = os.path.join(blocks_dir, file_name)
                pattern_comp = re.compile(rf"```component\s*(.*?)\s*```", re.DOTALL)
                comp_block = pattern_comp.search(content).group(1).strip()
                final_content = (
                        comp_block
                        + "\n\n"
                        + block.strip()
                )
                block_info.append([page_number, base_name,(comp_block, block.strip())])
                if multipage_flag:
                    with open(file_path, "w", encoding="utf-8") as f:
                        f.write(content)
                    print(f"✅ Saved {file_name}")
            else:
                base_name = os.path.splitext(os.path.basename(txt_path))[0]
                if "fixed" in base_name:
                    base_name = base_name[:-6]
            app_path = os.path.join(vue_dir, "App.vue")

            with open(app_path, "r", encoding="utf-8") as f:
                app_content = f.read()

            template_match = find_outer_template(block)
            block = re.sub(r"<!--[\s\S]*?-->", "", block)
            script_match = re.search(r"<script[^>]*>([\s\S]*?)</script>", block)
            style_match = re.search(r"<style[^>]*>([\s\S]*?)</style>", block)
            if style_match:
                snippet_style = style_match.group(1).strip()
                snippet_style, template_match = rename_duplicate_style(
                    app_content, snippet_style, template_match
                )
                # app_content = re.sub(
                #     r"(<style[^>]*>)([\s\S]*?)(</style>)",
                #     lambda m: f"{m.group(1)}{m.group(2).strip()}\n\n{snippet_style}\n{m.group(3)}",
                #     app_content,
                # )
            if script_match:
                snippet_script = script_match.group(1).strip()
                # check import error
                pattern = r"^//.*assume\s+'([\w-]+)'\s+is\s+imported.*$"
                replacement = r'import \1 from "./\1.vue"'
                snippet_script = re.sub(pattern, replacement, snippet_script, flags=re.MULTILINE)
                # check export error
                pattern = r'export\s+default\s*\{(?:[^{}]|\{[^{}]*\})*\}'
                print("[DELETE CHECK] export exists.")
                snippet_script = remove_export_default_block(snippet_script)
                # check duplicate style
                snippet_script, template_match = rename_duplicate_consts(
                    app_content, snippet_script, template_match
                )
                app_content = re.sub(
                    r"(<script[^>]*>)([\s\S]*?)(</script>)",
                    lambda m: f"{m.group(1)}{m.group(2).strip()}\n\n{snippet_script}\n{m.group(3)}",
                    app_content,
                )

            if template_match:
                start_tag_end = template_match.find(">") + 1
                end_tag_start = template_match.rfind("</template>")
                snippet_template = template_match[start_tag_end:end_tag_start].strip()
                #  map placeholder to group_{i}_placeholder
                base_name = base_name.replace(" ", "_")
                # clean first
                # placeholder_block_pattern = rf'''
                # (<[^>]+class=["\'][^"\']*\b{base_name}_placeholder\b[^"\']*["\'][^>]*>)
                # [\s\S]*?
                # (</div>)
                # '''
                # app_content, del_count = re.subn(
                #     placeholder_block_pattern, r'\1\2', app_content, flags=re.IGNORECASE | re.VERBOSE
                # )

                placeholder_pattern = rf'(<[^>]+class=["\'][^"\']*\b{base_name}_placeholder\b[^"\']*["\'][^>]*>)'

                new_div_content = r'\1\n' + snippet_template + '\n'

                app_content, count = re.subn(
                    placeholder_pattern, new_div_content, app_content, flags=re.DOTALL | re.IGNORECASE
                )
                print(count)
                if count:
                    print(f"✅ Inserted snippet inside {base_name}_placeholder")
                else:
                    print("[Warning!] There is no corresponding placeholder")
                    print(base_name)



                    fallback_pattern = rf'(<[^>]+class=["\'][^"\']*\b{base_name}\b[^"\']*["\'][^>]*>)'

                    replacement = r'\1\n' + snippet_template

                    app_content, fallback_count = re.subn(
                        fallback_pattern, replacement, app_content, flags=re.IGNORECASE | re.DOTALL | re.VERBOSE
                    )
                    print(f"Fallback count :{fallback_count}")

                match_class = re.search(r'<div[^>]*\bclass=["\']([^"\']+)["\']', snippet_template)
                if match_class and style_match:
                    class_name = match_class.group(1).split()[0]  # 如果有多个 class，只取第一个?
                    print("Class name:", class_name)
                    insert_css = "  width: 100%;\n  height: 100%;"
                    pattern = rf'(^\.{re.escape(class_name)}\s*\{{)(.*?)(\}})'

                    def insert_properties(m):
                        before = m.group(1)
                        body = m.group(2)
                        after = m.group(3)
                        new_body = body.rstrip() + "\n" + insert_css + "\n"
                        return before + new_body + after
                    snippet_style, count = re.subn(pattern, insert_properties, snippet_style, flags=re.DOTALL)
                    app_content = re.sub(
                        r"(<style[^>]*>)([\s\S]*?)(</style>)",
                        lambda m: f"{m.group(1)}{m.group(2).strip()}\n\n{snippet_style}\n{m.group(3)}",
                        app_content,
                    )

                else:
                    print("No class found in snippet_template")

            with open(app_path, "w", encoding="utf-8") as f:
                f.write(app_content)
            print(f"✅ Updated App.vue with snippet")

        return block_info


def parse_vue_from_txt_component(txt_path, vue_component_dir, multi_flag=False):
    """
    Feedback loop for a single component using UIED detection.
    """
    basename = os.path.splitext(os.path.basename(txt_path))[0]
    with open(txt_path, 'r', encoding='utf-8') as f:
        content = f.read()

    count = 0
    def replacer(match):
        nonlocal count
        count += 1
        if count == 1:
            return "```component"
        elif count == 2:
            return "```snippet"
        else:
            print("More than two ```vue are detected, is there something wrong?")
            return match.group(0)

    content = re.sub(r"```vue", replacer, content)
    app_vue_path = os.path.join(vue_component_dir, "App.vue")

    # snippet_match = re.search(r"```snippet([\s\S]+?)```", content)
    snippet_blocks = list(re.finditer(r"```snippet([\s\S]+?)```", content))

    app_vue_content = None
    if "fixed" in basename:
        basename = basename[:-6]
    snippet_pattern = rf'<!--\s*page_\d+_{re.escape(basename)}\s*-->'

    for snippet_match in snippet_blocks:
        snippet_block = snippet_match.group(1)

        if re.search(snippet_pattern, snippet_block):
            app_vue_content = snippet_block.strip()

    if not app_vue_content:
        print("No snippet found")
        return

    component_match = re.search(r"```component([\s\S]+?)```", content)
    if not component_match:
        print("No component found")
        return
    component_content = component_match.group(1).strip()

    name_match = re.search(r'export\s+default\s*{[^}]*?\bname\s*:\s*[\'"]([^\'"]+)[\'"]', content, re.DOTALL)
    component_name = name_match.group(1).strip() if name_match else "UnknownComponent"
    print(f"Component name: {component_name}")
    component_path = os.path.join(vue_component_dir, f"{component_name}.vue")

    with open(component_path, 'w', encoding='utf-8') as f:
        f.write(component_content)

    with open(app_vue_path, 'w', encoding='utf-8') as f:
        if "<script setup>" not in app_vue_content:
            app_vue_content = app_vue_content.replace("<script>", "<script setup>")
        f.write(app_vue_content)
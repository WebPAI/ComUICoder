from typing import Dict, List, Tuple, Optional


def format_bbox(bbox):
    """Format bounding box for readable output."""
    if bbox is None:
        return "N/A"
    return f"[x1={bbox[0]:.0f}, y1={bbox[1]:.0f}, x2={bbox[2]:.0f}, y2={bbox[3]:.0f}]"


def generate_detailed_report(inconsistencies: List[Dict]) -> str:
    """
    Generate a detailed text report of all inconsistencies.
    Categorizes issues by type: MISSING, EXTRA, and MATCHED_WITH_ISSUES.
    """
    report_lines = []
    report_lines.append("=" * 40)
    report_lines.append("UI INCONSISTENCY REPORT")
    report_lines.append("=" * 40)
    report_lines.append(f"Total Issues Found: {len(inconsistencies)}\n")

    # Categorize issues by match type
    missing_issues = []
    extra_issues = []
    matched_issues = []

    for issue_group in inconsistencies:
        match_type = issue_group['match_type']
        if match_type == 'MISSING':
            missing_issues.append(issue_group)
        elif match_type == 'EXTRA':
            extra_issues.append(issue_group)
        elif match_type == 'MATCHED_WITH_ISSUES':
            matched_issues.append(issue_group)

    # Report missing widgets (in GT but not in generated)
    if missing_issues:
        report_lines.append("\n" + "=" * 40)
        report_lines.append(f"MISSING WIDGETS (In Ground Truth, Not in Generated): {len(missing_issues)}")
        report_lines.append("=" * 40)
        for issue_group in missing_issues:
            report_lines.extend(_format_issue_group(issue_group))

    # Report extra widgets (in generated but not in GT)
    if extra_issues:
        report_lines.append("\n" + "=" * 40)
        report_lines.append(f"EXTRA WIDGETS (In Generated, Not in Ground Truth): {len(extra_issues)}")
        report_lines.append("=" * 40)
        for issue_group in extra_issues:
            report_lines.extend(_format_issue_group(issue_group))

    # Report matched widgets with issues
    if matched_issues:
        report_lines.append("\n" + "=" * 40)
        report_lines.append(f"MATCHED WIDGETS WITH ISSUES: {len(matched_issues)}")
        report_lines.append("=" * 40)
        for issue_group in matched_issues:
            report_lines.extend(_format_issue_group(issue_group))

    report_lines.append("\n" + "=" * 40)
    report_lines.append("END OF REPORT")
    report_lines.append("=" * 40)
    return "\n".join(report_lines)


def _format_issue_group(issue_group: Dict) -> List[str]:
    """Format a single issue group for the report."""
    lines = []
    issue_id = issue_group['issue_id']
    match_type = issue_group['match_type']

    lines.append(f"\n{'─' * 80}")
    lines.append(f"Widget #{issue_id}")
    lines.append(f"{'─' * 80}")

    # Display text information
    if issue_group['gt_text']:
        lines.append(f"Ground Truth Text: \"{issue_group['gt_text']}\"")
    if issue_group['gen_text']:
        lines.append(f"Generated Text:    \"{issue_group['gen_text']}\"")

    if not issue_group['gt_text'] and not issue_group['gen_text']:
        lines.append("(No text content)")

    # Display bounding box information
    if issue_group['gt_bbox']:
        lines.append(f"GT BBox:  {format_bbox(issue_group['gt_bbox'])}")
    if issue_group['gen_bbox']:
        lines.append(f"Gen BBox: {format_bbox(issue_group['gen_bbox'])}")

    # Display issues
    lines.append(f"\nIssues Found ({len(issue_group['issues'])}):")
    for idx, issue in enumerate(issue_group['issues'], 1):
        severity_tag = f"[{issue['severity']}]"
        lines.append(f"  {idx}. {severity_tag:8} {issue['type']}")
        lines.append(f"     └─ {issue['description']}")

        # Display detailed information if available
        if 'details' in issue:
            for key, value in issue['details'].items():
                if isinstance(value, tuple) and len(value) == 2:
                    lines.append(f"        • {key}: ({value[0]:.3f}, {value[1]:.3f})")
                elif isinstance(value, (int, float)):
                    lines.append(f"        • {key}: {value:.3f}")
                else:
                    lines.append(f"        • {key}: {value}")

    # Display related code snippet if available
    if issue_group.get('vue_code_snippet'):
        lines.append(f"\n  Related Code Snippet:")
        snippet_lines = issue_group['vue_code_snippet'].split('\n')
        for snippet_line in snippet_lines[:10]:  # Limit to 10 lines
            lines.append(f"    {snippet_line}")
        if len(snippet_lines) > 10:
            lines.append(f"    ... ({len(snippet_lines) - 10} more lines)")

    return lines


def generate_summary_report(inconsistencies: List[Dict]) -> str:
    """
    Generate a concise summary report of all inconsistencies.
    """
    missing_count = sum(1 for i in inconsistencies if i['match_type'] == 'MISSING')
    extra_count = sum(1 for i in inconsistencies if i['match_type'] == 'EXTRA')
    matched_count = sum(1 for i in inconsistencies if i['match_type'] == 'MATCHED_WITH_ISSUES')

    # Count issue types
    text_issues = sum(1 for i in inconsistencies for issue in i['issues'] if issue['type'] == 'TEXT_MISMATCH')
    position_issues = sum(1 for i in inconsistencies for issue in i['issues'] if issue['type'] == 'POSITION_MISMATCH')
    size_issues = sum(1 for i in inconsistencies for issue in i['issues'] if issue['type'] == 'SIZE_MISMATCH')

    # Count severity
    high_severity = sum(1 for i in inconsistencies for issue in i['issues'] if issue['severity'] == 'HIGH')
    medium_severity = sum(1 for i in inconsistencies for issue in i['issues'] if issue['severity'] == 'MEDIUM')
    low_severity = sum(1 for i in inconsistencies for issue in i['issues'] if issue['severity'] == 'LOW')

    lines = []
    lines.append("=" * 40)
    lines.append("INCONSISTENCY SUMMARY REPORT")
    lines.append("=" * 40)
    lines.append(f"\nTotal Widgets with Issues: {len(inconsistencies)}")
    lines.append(f"\nBy Match Type:")
    lines.append(f"  • Missing Widgets:          {missing_count:3d}")
    lines.append(f"  • Extra Widgets:            {extra_count:3d}")
    lines.append(f"  • Matched with Issues:      {matched_count:3d}")
    lines.append(f"\nBy Issue Type:")
    lines.append(f"  • Text Mismatches:          {text_issues:3d}")
    lines.append(f"  • Position Mismatches:      {position_issues:3d}")
    lines.append(f"  • Size Mismatches:          {size_issues:3d}")
    lines.append(f"\nBy Severity:")
    lines.append(f"  • High Priority:            {high_severity:3d}")
    lines.append(f"  • Medium Priority:          {medium_severity:3d}")
    lines.append(f"  • Low Priority:             {low_severity:3d}")
    lines.append("\n" + "=" * 40)

    return "\n".join(lines)


def generate_mllm_instructions(inconsistencies: List[Dict]) -> str:
    """
    Generate natural language instructions for MLLM to fix inconsistencies.

    Args:
        inconsistencies: List of issue groups from find_uied_inconsistencies

    Returns:
        Natural language instructions string
    """
    instructions = []
    instructions.append("Please fix the following issues in the Vue.js code:\n")

    for issue_group in inconsistencies:
        issue_id = issue_group['issue_id']
        match_type = issue_group['match_type']

        # Generate instruction based on match type
        if match_type == 'MISSING':
            instruction = _generate_missing_instruction(issue_group)
        elif match_type == 'EXTRA':
            instruction = _generate_extra_instruction(issue_group)
        elif match_type == 'MATCHED_WITH_ISSUES':
            instruction = _generate_matched_instruction(issue_group)
        else:
            continue

        if instruction:
            instructions.append(f"[Widget #{issue_id}]: {instruction}")

    return "\n".join(instructions)


def _generate_missing_instruction(issue_group: Dict) -> str:
    """Generate instruction for missing widgets."""
    gt_text = issue_group['gt_text']
    gt_bbox = issue_group['gt_bbox']

    if gt_text:
        return (f"Add a missing widget with text \"{gt_text}\" at position "
                f"(x: {gt_bbox[0]:.0f}-{gt_bbox[2]:.0f}, y: {gt_bbox[1]:.0f}-{gt_bbox[3]:.0f})")
    else:
        width = gt_bbox[2] - gt_bbox[0]
        height = gt_bbox[3] - gt_bbox[1]
        return (f"Add a missing widget at position "
                f"(x: {gt_bbox[0]:.0f}, y: {gt_bbox[1]:.0f}) with size {width:.0f}×{height:.0f}px")


def _generate_extra_instruction(issue_group: Dict) -> str:
    """Generate instruction for extra widgets."""
    gen_text = issue_group['gen_text']

    if gen_text:
        return f"Remove the extra widget with text \"{gen_text}\""
    else:
        gen_bbox = issue_group['gen_bbox']
        return f"Remove the extra widget at position (x: {gen_bbox[0]:.0f}, y: {gen_bbox[1]:.0f})"


def _generate_matched_instruction(issue_group: Dict) -> str:
    """Generate instruction for matched widgets with issues."""
    issues = issue_group['issues']
    gt_text = issue_group['gt_text']
    gen_text = issue_group['gen_text']
    gt_bbox = issue_group['gt_bbox']
    gen_bbox = issue_group['gen_bbox']

    # Collect all actions needed
    actions = []

    for issue in issues:
        issue_type = issue['type']
        details = issue.get('details', {})

        if issue_type == 'TEXT_MISMATCH':
            action = _generate_text_action(details, gt_text, gen_text)
            if action:
                actions.append(action)

        elif issue_type == 'POSITION_MISMATCH':
            action = _generate_position_action(details, gt_bbox, gen_bbox)
            if action:
                actions.append(action)

        elif issue_type == 'SIZE_MISMATCH':
            action = _generate_size_action(details, gt_bbox, gen_bbox)
            if action:
                actions.append(action)

    # Combine actions with proper grammar
    if len(actions) == 0:
        return ""
    elif len(actions) == 1:
        return actions[0]
    elif len(actions) == 2:
        return f"{actions[0]}, and {actions[1]}"
    else:
        return ", ".join(actions[:-1]) + f", and {actions[-1]}"


def _generate_text_action(details: Dict, gt_text: str, gen_text: str) -> str:
    """Generate text modification action."""
    expected = details.get('expected', gt_text)
    actual = details.get('actual', gen_text)

    if not actual or actual == '':
        return f"add text \"{expected}\""
    else:
        return f"change text from \"{actual}\" to \"{expected}\""


def _generate_position_action(details: Dict, gt_bbox: List, gen_bbox: List) -> str:
    """Generate position adjustment action."""
    expected_pos = details.get('expected_position')
    actual_pos = details.get('actual_position')

    if not expected_pos or not actual_pos:
        return "adjust position to match ground truth"

    # Calculate direction
    dx = expected_pos[0] - actual_pos[0]
    dy = expected_pos[1] - actual_pos[1]

    # Determine primary direction
    horizontal_dir = ""
    vertical_dir = ""

    if abs(dx) > 0.03:  # 3% threshold for mentioning horizontal movement
        if dx > 0:
            horizontal_dir = "right"
        else:
            horizontal_dir = "left"

    if abs(dy) > 0.03:  # 3% threshold for mentioning vertical movement
        if dy > 0:
            vertical_dir = "down"
        else:
            vertical_dir = "up"

    # Construct movement description
    if horizontal_dir and vertical_dir:
        return f"move it {vertical_dir} and to the {horizontal_dir}"
    elif horizontal_dir:
        return f"move it to the {horizontal_dir}"
    elif vertical_dir:
        return f"move it {vertical_dir}"
    else:
        # Small adjustment
        pixel_dx = gt_bbox[0] - gen_bbox[0]
        pixel_dy = gt_bbox[1] - gen_bbox[1]
        return f"adjust position by ({pixel_dx:+.0f}px, {pixel_dy:+.0f}px)"


def _generate_size_action(details: Dict, gt_bbox: List, gen_bbox: List) -> str:
    """Generate size adjustment action."""
    expected_size = details.get('expected_size')
    actual_size = details.get('actual_size')
    width_diff = details.get('width_diff', 0)
    height_diff = details.get('height_diff', 0)

    # Calculate actual pixel dimensions
    gt_width = gt_bbox[2] - gt_bbox[0]
    gt_height = gt_bbox[3] - gt_bbox[1]
    gen_width = gen_bbox[2] - gen_bbox[0]
    gen_height = gen_bbox[3] - gen_bbox[1]

    width_change = ""
    height_change = ""

    # Determine width change
    if width_diff > 0.15:
        if gt_width > gen_width:
            width_change = "wider"
        else:
            width_change = "narrower"

    # Determine height change
    if height_diff > 0.15:
        if gt_height > gen_height:
            height_change = "taller"
        else:
            height_change = "shorter"

    # Construct size description
    if width_change and height_change:
        if width_change == "wider" and height_change == "taller":
            return f"make it larger (increase to {gt_width:.0f}×{gt_height:.0f}px)"
        elif width_change == "narrower" and height_change == "shorter":
            return f"make it smaller (reduce to {gt_width:.0f}×{gt_height:.0f}px)"
        else:
            return f"make it {width_change} and {height_change} (resize to {gt_width:.0f}×{gt_height:.0f}px)"
    elif width_change:
        return f"make it {width_change} (width: {gen_width:.0f}px → {gt_width:.0f}px)"
    elif height_change:
        return f"make it {height_change} (height: {gen_height:.0f}px → {gt_height:.0f}px)"
    else:
        return f"resize to {gt_width:.0f}×{gt_height:.0f}px"


def generate_enhanced_mllm_instructions(inconsistencies: List[Dict],
                                        include_context: bool = True,
                                        include_severity: bool = True) -> str:
    """
    Generate enhanced natural language instructions with optional context.
    Now defaults to including severity grouping for better prioritization.

    Args:
        inconsistencies: List of issue groups
        include_context: Whether to include widget identification context
        include_severity: Whether to include severity indicators

    Returns:
        Enhanced instruction string
    """
    instructions = []
    instructions.append(
        "I have detected inconsistencies between the ground truth design and the generated Vue.js code.")
    instructions.append("Please carefully review the annotated images and fix the following issues:\n")

    # Group by severity if needed
    if include_severity:
        high_priority = []
        medium_priority = []
        low_priority = []

        for issue_group in inconsistencies:
            max_severity = _get_max_severity(issue_group)
            if max_severity == 'HIGH':
                high_priority.append(issue_group)
            elif max_severity == 'MEDIUM':
                medium_priority.append(issue_group)
            else:
                low_priority.append(issue_group)

        if high_priority:
            instructions.append("## 🔴 High Priority Issues (Fix These First):\n")
            instructions.extend(_format_issue_groups(high_priority, include_context))

        if medium_priority:
            instructions.append("\n## 🟡 Medium Priority Issues:\n")
            instructions.extend(_format_issue_groups(medium_priority, include_context))

        if low_priority:
            instructions.append("\n## 🟢 Low Priority Issues:\n")
            instructions.extend(_format_issue_groups(low_priority, include_context))
    else:
        instructions.extend(_format_issue_groups(inconsistencies, include_context))

    instructions.append(
        "\nPlease modify the Vue.js code to address all these issues and ensure it matches the ground truth design.")

    return "\n".join(instructions)


def _get_max_severity(issue_group: Dict) -> str:
    """Get the maximum severity level from an issue group."""
    severities = {'HIGH': 3, 'MEDIUM': 2, 'LOW': 1}
    max_severity = 'LOW'
    max_value = 1

    for issue in issue_group.get('issues', []):
        severity = issue.get('severity', 'LOW')
        value = severities.get(severity, 1)
        if value > max_value:
            max_value = value
            max_severity = severity

    return max_severity


def _format_issue_groups(issue_groups: List[Dict], include_context: bool) -> List[str]:
    """Format a list of issue groups into instruction strings."""
    formatted = []

    for issue_group in issue_groups:
        issue_id = issue_group['issue_id']
        match_type = issue_group['match_type']

        # Generate base instruction
        if match_type == 'MISSING':
            instruction = _generate_missing_instruction(issue_group)
        elif match_type == 'EXTRA':
            instruction = _generate_extra_instruction(issue_group)
        elif match_type == 'MATCHED_WITH_ISSUES':
            instruction = _generate_matched_instruction(issue_group)
        else:
            continue

        if not instruction:
            continue

        # Add context if requested
        if include_context:
            if match_type == 'MISSING' and issue_group.get('gt_text'):
                context = f" (missing in generated output)"
                instruction += context
            elif match_type == 'EXTRA' and issue_group.get('gen_text'):
                context = f" (not in ground truth)"
                instruction += context
            elif match_type == 'MATCHED_WITH_ISSUES':
                if issue_group.get('gen_text'):
                    context = f" (currently showing \"{issue_group['gen_text']}\")"
                    instruction += context
                elif issue_group.get('gt_text'):
                    context = f" (should show \"{issue_group['gt_text']}\")"
                    instruction += context

        formatted.append(f"[Widget #{issue_id}]: {instruction}")

    return formatted


def generate_simple_instructions(inconsistencies: List[Dict]) -> str:
    """
    Generate simple, concise instructions without technical details.
    """
    instructions = []
    instructions.append("Quick Fix List:\n")

    for issue_group in inconsistencies:
        issue_id = issue_group['issue_id']
        actions = []

        if issue_group['match_type'] == 'MISSING':
            if issue_group['gt_text']:
                actions.append(f"Add widget with text \"{issue_group['gt_text']}\"")
            else:
                actions.append("Add missing widget")

        elif issue_group['match_type'] == 'EXTRA':
            if issue_group['gen_text']:
                actions.append(f"Remove widget \"{issue_group['gen_text']}\"")
            else:
                actions.append("Remove extra widget")

        else:  # MATCHED_WITH_ISSUES
            for issue in issue_group['issues']:
                if issue['type'] == 'TEXT_MISMATCH':
                    actions.append(f"Fix text to \"{issue_group['gt_text']}\"")
                elif issue['type'] == 'POSITION_MISMATCH':
                    actions.append("Adjust position")
                elif issue['type'] == 'SIZE_MISMATCH':
                    actions.append("Adjust size")

        if actions:
            instruction = ", ".join(actions)
            instructions.append(f"[Widget #{issue_id}]: {instruction}")

    return "\n".join(instructions)

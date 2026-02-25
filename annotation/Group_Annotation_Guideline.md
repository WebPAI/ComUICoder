# Guideline 2: Block Grouping Guide

## 1. Introduction

After annotating blocks across multiple pages of a website, the next step is to group structurally and visually similar blocks together. This guide explains how to identify similarities and create meaningful component groups.

## 2. Purpose of Grouping

Grouping similar blocks helps:
- Identify reusable design patterns across the website
- Understand design consistency and variations
- Analyze component usage patterns

## 3. Definition of a Block Group

A **block group** is a collection of annotated blocks that share:
- **Similar structure**: Same type of elements arranged in comparable ways
- **Similar visual appearance**: Consistent styling, layout, and design patterns
- **Same functional purpose**: Serving the same role in the user interface
- **Comparable complexity**: Similar level of detail and nested elements

## 4. Grouping Criteria

Blocks should be grouped together if they satisfy **ALL** of the following criteria:

### 4.1 Structural Similarity (REQUIRED)
Blocks must have the same fundamental structure.

**Examples of structural similarity:**
- Both have an image on the left and text on the right
- Both contain: heading + description + button
- Both are horizontal lists of links
- Both have a grid layout with 3 columns

**NOT structurally similar:**
- One has image + text, another has only text
- One is horizontal, another is vertical
- One has 2 columns, another has 3 columns

### 4.2 Visual Similarity (REQUIRED)
Blocks must look similar in terms of design and styling.

**Visual attributes to compare:**
- **Layout**: Spacing, alignment, padding, margins
- **Typography**: Font families, sizes, weights (similar, not necessarily identical)
- **Color scheme**: Similar color palette or usage patterns
- **Visual hierarchy**: Similar emphasis and organization
- **Border/shadow**: Similar use of borders, shadows, or backgrounds
- **Iconography**: Similar icon style and placement

**Acceptable variations within a group:**
- Different text content
- Different images/media content
- Minor color variations (e.g., hover states, brand colors)
- Small spacing adjustments for responsive layouts

**NOT acceptable variations:**
- Completely different color schemes
- Different typography systems (serif vs sans-serif)
- Major layout differences (card vs list view)

### 4.3 Functional Equivalence (REQUIRED)
Blocks must serve the same purpose or role.

**Examples of functional equivalence:**
- All are navigation menus (even if placed in different locations)
- All are product cards displaying items for sale
- All are call-to-action buttons with primary emphasis
- All are form input fields for text entry

**NOT functionally equivalent:**
- Navigation menu vs breadcrumb (both for navigation but different purposes)
- Primary button vs text link (both clickable but different emphasis)
- Product card vs blog post card (different content types)

### 4.4 Complexity Similarity (RECOMMENDED)
Blocks should have similar levels of detail.

**Similar complexity:**
- Both cards have: image + title + price + button (4 elements)
- Both forms have: 3 input fields + 1 submit button

**Different complexity:**
- One card has image + title, another has image + title + price + description + button
- One form has 2 fields, another has 10 fields with validation messages

**Note**: Some complexity variation is acceptable if structure and function align.

## 5. Grouping Process

### Step 1: Initial Sorting
Sort all annotated blocks by their type (buttons, cards, forms, navigation, etc.).

### Step 2: Visual Clustering
Within each type, visually compare components and create preliminary clusters based on appearance.

### Step 3: Structural Verification
For each cluster, verify that components share the same structural elements and layout.

### Step 4: Functional Validation
Confirm that all components in a group serve the same functional purpose.

### Step 5: Refinement
Review each group and split or merge as needed:
- **Split** if there are distinct sub-patterns
- **Merge** if differences are only in content, not structure/style


## 6. Examples of Component Groups

### Example 1: Product Card Group

**Group Name**: Card_Product_Standard

**Included Components:**
- All product cards from homepage (6 instances)
- All product cards from category pages (multiple pages, 20+ instances)
- Featured product cards from landing pages (3 instances)

**Shared Characteristics:**
- Structure: Product image (top) + Product name + Price + "Add to Cart" button
- Visual: White background, rounded corners, drop shadow on hover
- Function: Display product information and enable purchase action
- Complexity: 4 main elements with consistent hierarchy

**Excluded from this group:**
- Product cards on comparison page (different layout: side-by-side specs)
- Mini product cards in checkout (simpler structure: image + name only)

### Example 2: Navigation Group

**Group Name**: Navigation_Horizontal_Main

**Included Components:**
- Main navigation on homepage
- Main navigation on product pages
- Main navigation on about page

**Shared Characteristics:**
- Structure: Horizontal list of text links with dropdowns
- Visual: Dark background, white text, underline on hover
- Function: Primary site navigation
- Complexity: 5-7 top-level items with nested submenus

**Excluded from this group:**
- Footer navigation (different structure: multi-column layout)
- Mobile hamburger menu (different visual presentation)
- Sidebar navigation (vertical orientation)

### Example 3: Button Group (with variations)

**Group Name**: Button_Primary_Action

**Included Components:**
- "Add to Cart" buttons on product cards
- "Submit" button on contact form
- "Get Started" button on hero sections
- "Download Now" buttons on landing pages

**Shared Characteristics:**
- Structure: Text label (optionally with icon)
- Visual: Solid background color (brand primary), white text, rounded corners
- Function: Primary call-to-action
- Complexity: Single-level, high-emphasis interactive element

**Acceptable variations within group:**
- Different text labels
- With or without icon
- Slightly different sizes (small, medium, large)
- Hover/active states

**Excluded from this group:**
- Secondary buttons (outlined style, not solid)
- Text links (no button appearance)
- Icon-only buttons (different structure)

## 7. Quality Assurance Checklist

For each component group, verify:

- [ ] All blocks in the group are the same type
- [ ] All blocks share the same structural elements
- [ ] Visual styling is consistent across blocks
- [ ] All blocks serve the same functional purpose
- [ ] Complexity levels are comparable
- [ ] Edge cases are handled according to guidelines
- [ ] Cross-page instances are included appropriately
- [ ] Variations are acceptable within the group criteria

## 8. Common Mistakes to Avoid

❌ **Over-splitting**: Creating too many groups for minor variations

❌ **Under-splitting**: Grouping dissimilar components because they're the same type

❌ **Content-based grouping**: Grouping by content rather than structure/appearance

❌ **Page-specific bias**: Not recognizing cross-page patterns

❌ **Ignoring function**: Grouping visually similar but functionally different components

❌ **Being too rigid**: Not allowing acceptable variations within groups

❌ **Inconsistent application**: Using different criteria for different component types

## 9. Review and Iteration

After initial grouping:

1. **Cross-check with other annotators**: Compare grouping decisions
2. **Review outliers**: Examine single-instance groups and very large groups
3. **Test consistency**: Can another annotator assign a new component to existing groups?
4. **Refine as needed**: Adjust group boundaries based on review findings
5. **Update documentation**: Record any clarifications or special cases discovered

---

**Remember**: The goal is to identify meaningful design patterns that reflect how components are actually used across the website. When in doubt, prioritize consistency in structure and function over minor visual differences.
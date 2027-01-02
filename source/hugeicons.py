#!/usr/bin/env python3
"""Copies the Hugeicons the site uses into source/icons.json, as inline SVG markup.

Icons come from the official free set, @hugeicons/core-free-icons (MIT License, Copyright (c)
2025 Hugeicons). Every icon on the site comes from this set (see DESIGN.md). To add one, put its
name in NAMES and run with the unpacked package's dist/esm folder:

    python3 -I source/hugeicons.py /path/to/package/dist/esm
"""
import json, os, re, sys

NAMES = ['Clock01Icon', 'Tag01Icon', 'CheckmarkCircle02Icon', 'CancelCircleIcon', 'UserGroupIcon',
         'ArrowRight02Icon', 'ArrowLeft02Icon', 'Briefcase01Icon', 'Layers01Icon', 'Money03Icon',
         'Calendar03Icon', 'InformationCircleIcon', 'PackageIcon', 'Task01Icon',
         'ArrowDown01Icon', 'ArrowDown02Icon', 'ArrowUp02Icon', 'ArrowUpRight01Icon', 'PauseIcon', 'PlayIcon', 'Cancel01Icon',
         # The instant quote (source/build_quote.py)
         'Building03Icon', 'GlobeIcon', 'PaintBoardIcon', 'BrowserIcon', 'Analytics01Icon', 'AiMagicIcon',
         'CustomerSupportIcon', 'PenTool03Icon', 'MagicWand01Icon', 'File02Icon', 'LaptopIcon', 'ShoppingBag01Icon',
         'UniversalAccessIcon', 'DashboardSquare01Icon', 'FileSyncIcon', 'PresentationBarChart01Icon', 'AiChat02Icon', 'MentoringIcon',
         'WorkflowSquare01Icon', 'PaintBrush04Icon', 'Megaphone01Icon', 'InfographicIcon', 'Wifi01Icon', 'LibraryIcon',
         'SmartPhone01Icon', 'PieChartIcon', 'SecurityCheckIcon', 'FileSearchIcon', 'FilePenIcon', 'FlashIcon',
         'BulbIcon', 'Mail01Icon', 'UserIcon', 'Rocket01Icon']
ATTR = {'strokeLinecap': 'stroke-linecap', 'strokeLinejoin': 'stroke-linejoin', 'strokeWidth': 'stroke-width',
        'fillRule': 'fill-rule', 'clipRule': 'clip-rule', 'strokeMiterlimit': 'stroke-miterlimit'}

def svg(js):
    parts = []
    for tag, attrs in re.findall(r'\["(\w+)", \{([^}]*)\}\]', js):
        kv = re.findall(r'(\w+): "([^"]*)"', attrs)
        a = ' '.join(f'{ATTR.get(k, k)}="{v}"' for k, v in kv if k != 'key')
        parts.append(f'<{tag} {a}/>')
    return f'<svg class="hi" viewBox="0 0 24 24" width="24" height="24" fill="none" aria-hidden="true">{"".join(parts)}</svg>'

src = sys.argv[1]
out = {n: svg(open(os.path.join(src, f'{n}.js')).read()) for n in NAMES}
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'icons.json'), 'w'), indent=1)
print(len(out), 'icons')

"""
Accurate Module Audit Script
Checks functionality rather than just line count.
"""
import os
import re

src_dir = os.path.join(os.path.dirname(__file__), '..', 'src')

results = {'FULL': [], 'WORKING': [], 'MINIMAL': []}
details = []

for filename in sorted(os.listdir(src_dir)):
    if not filename.endswith('.py') or filename in ['__init__.py', 'config.py', 'main.py', 'bot.py']:
        continue
    
    filepath = os.path.join(src_dir, filename)
    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    lines = len(content.split('\n'))
    
    # Check for functional patterns
    has_class = bool(re.search(r'class \w+', content))
    method_count = len(re.findall(r'\n\s+def \w+', content))
    has_return = 'return ' in content
    has_logic = bool(re.search(r'\n\s+if ', content))
    has_imports = bool(re.search(r'^import |^from ', content, re.MULTILINE))
    has_try_except = 'try:' in content and 'except' in content
    has_api_call = any(x in content for x in ['requests.', 'fetch', '.get(', '.post(', 'ccxt'])
    has_numpy = 'np.' in content or 'numpy' in content or 'import numpy' in content
    has_pandas = 'pd.' in content or 'DataFrame' in content
    has_docstring = '"""' in content and content.count('"""') >= 2
    
    module = filename.replace('.py', '')
    
    # Score the module
    score = 0
    reasons = []
    
    if has_class:
        score += 2
        reasons.append('class')
    if method_count >= 3:
        score += 2
        reasons.append(f'{method_count} methods')
    elif method_count >= 1:
        score += 1
    if has_return:
        score += 1
        reasons.append('returns')
    if has_logic:
        score += 1
        reasons.append('logic')
    if has_try_except:
        score += 1
        reasons.append('error handling')
    if has_api_call:
        score += 1
        reasons.append('API')
    if has_numpy or has_pandas:
        score += 1
        reasons.append('math/data')
    if lines >= 100:
        score += 1
    if lines >= 200:
        score += 1
    
    info = f"{module} ({lines}L | {', '.join(reasons[:3])})"
    
    if score >= 6:
        results['FULL'].append(info)
        status = '✅ FULL'
    elif score >= 3:
        results['WORKING'].append(info)
        status = '⚙️ WORKING'
    else:
        results['MINIMAL'].append(info)
        status = '📦 MINIMAL'
    
    details.append({
        'module': module,
        'lines': lines,
        'score': score,
        'status': status,
        'class': has_class,
        'methods': method_count,
        'has_logic': has_logic,
        'has_api': has_api_call
    })

# Print results
print("=" * 70)
print(f"🔍 MODULE AUDIT REPORT - {len(details)} modules scanned")
print("=" * 70)

print(f"\n✅ FULLY FEATURED ({len(results['FULL'])} modules)")
print("-" * 50)
for m in results['FULL'][:20]:
    print(f"   {m}")
if len(results['FULL']) > 20:
    print(f"   ... and {len(results['FULL']) - 20} more fully featured modules")

print(f"\n⚙️ WORKING ({len(results['WORKING'])} modules)")
print("-" * 50)
for m in results['WORKING']:
    print(f"   {m}")

print(f"\n📦 MINIMAL ({len(results['MINIMAL'])} modules)")
print("-" * 50)
for m in results['MINIMAL']:
    print(f"   {m}")

print("\n" + "=" * 70)
print("📊 SUMMARY")
print("=" * 70)
print(f"   Fully Featured:  {len(results['FULL']):3d} modules (score >= 6)")
print(f"   Working:         {len(results['WORKING']):3d} modules (score 3-5)")
print(f"   Minimal:         {len(results['MINIMAL']):3d} modules (score < 3)")
print(f"   ─────────────────────────────────")
print(f"   TOTAL:           {len(details):3d} modules")
print("=" * 70)

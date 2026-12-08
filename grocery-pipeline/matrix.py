import json, itertools
# Price matrix: (price, label, note) per item and store. SAMPLE DATA ONLY: these items and
# prices are made up to show the shape of the data. Real lists stay private.
M = {
    "Rice 1kg":      {"A": (3.10, "Own-brand long grain rice 1kg", ""), "B": (3.40, "Brand X long grain rice 1kg", "special"), "C": (3.25, "Own-brand rice 1kg", "")},
    "Eggs (dozen)":  {"A": (7.50, "Free range 12pk", ""), "B": (8.20, "Free range 12pk", ""), "C": (6.90, "Standard 12pk", "")},
    "Tinned tomato": {"A": (0.90, "Chopped tomatoes 400g", ""), "B": (1.10, "Chopped tomatoes 400g", ""), "C": (1.00, "Diced tomatoes 400g", "card price")},
    "Carrots 1kg":   {"A": (2.20, "Carrots loose ~1kg", ""), "B": (2.10, "Carrots loose ~1kg", ""), "C": (2.60, "Carrots loose ~1kg", "")},
}
S = ['A', 'B', 'C']
N = {'A': 'Store A', 'B': 'Store B', 'C': 'Store C'}
items = list(M)


def plan(stores):
    pick = {}; tot = 0; miss = []
    for it in items:
        c = [(M[it][s][0], s) for s in stores if s in M[it]]
        if not c:
            miss.append(it); continue
        p, s = min(c); pick[it] = s; tot += p
    return round(tot, 2), miss, pick


out = {'single': {}, 'pairs': {}}
for s in S:
    out['single'][s] = plan([s])[:2]
for a, b in itertools.combinations(S, 2):
    out['pairs'][a + '+' + b] = plan([a, b])[:2]
for k, v in sorted(list(out['single'].items()) + list(out['pairs'].items()), key=lambda x: (len(x[1][1]), x[1][0])):
    print(f"{k:8} ${v[0]:7.2f} missing {len(v[1])}: {', '.join(v[1])}")
print('--- cheapest per item')
for it in items:
    p, s = min((M[it][s][0], s) for s in M[it]); print(f"{it}: {s} ${p} {M[it][s][1]}")
json.dump({'M': M, 'out': out}, open('matrix.json', 'w'), indent=1)

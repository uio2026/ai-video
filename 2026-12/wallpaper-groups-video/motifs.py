"""Seventeen original motifs for the pattern renderer, as GLSL signed distances.

Each entry is the source of ``float motif(vec2 p)``: the signed distance (<0
inside) to a small silhouette drawn in unit coordinates, fitting in the unit
disc and facing +x.  They are drawn here from circles, ellipses and tapered
strokes in the spirit of interlocking tessellation art: birds, fish, leaves,
lizards and friends.  None is traced or copied from any artwork, M. C.
Escher's included.  Every motif is chiral and has no symmetry of its own (an
eye or a fin always breaks it), so a pattern built from one has exactly the
symmetry of its group; tests/test_patterns.py checks both.
"""

# Shared helpers, prepended to every shader that uses a motif.
LIB = r"""
vec2 rot2(vec2 p, float a){ float c = cos(a), s = sin(a); return vec2(c*p.x - s*p.y, s*p.x + c*p.y); }
float sdC(vec2 p, vec2 c, float r){ return length(p - c) - r; }
// ellipse centred at c with radii r, turned by a (approximate distance)
float sdE(vec2 p, vec2 c, vec2 r, float a){
    p = rot2(p - c, -a);
    float k0 = length(p / r), k1 = length(p / (r*r));
    return k0 * (k0 - 1.0) / max(k1, 1e-6);
}
// tapered stroke from a (radius ra) to b (radius rb)
float sdS(vec2 p, vec2 a, vec2 b, float ra, float rb){
    vec2 pa = p - a, ba = b - a;
    float h = clamp(dot(pa, ba) / dot(ba, ba), 0.0, 1.0);
    return length(pa - ba*h) - mix(ra, rb, h);
}
// tapered stroke along the quadratic Bezier a-b-c, in six pieces
float sdQ(vec2 p, vec2 a, vec2 b, vec2 c, float ra, float rb){
    float d = 1e9; vec2 prev = a;
    for (int i = 1; i <= 6; i++) {
        float s = float(i) / 6.0;
        vec2 q = mix(mix(a, b, s), mix(b, c, s), s);
        d = min(d, sdS(p, prev, q, mix(ra, rb, (s - 1.0/6.0)), mix(ra, rb, s)));
        prev = q;
    }
    return d;
}
float smin(float a, float b, float k){ float h = clamp(0.5 + 0.5*(b - a)/k, 0.0, 1.0); return mix(b, a, h) - k*h*(1.0 - h); }
float smax(float a, float b, float k){ return -smin(-a, -b, k); }
"""

MOTIFS = {
    # a swift in flight: one wing raised, forked tail
    "bird": """
float motif(vec2 p){
    float d = sdE(p, vec2(0.02, 0.0), vec2(0.48, 0.19), 0.10);
    d = smin(d, sdC(p, vec2(0.50, 0.12), 0.17), 0.08);
    d = smin(d, sdS(p, vec2(0.62, 0.11), vec2(0.92, 0.02), 0.07, 0.0), 0.03);
    d = smin(d, sdQ(p, vec2(0.08, 0.10), vec2(-0.05, 0.55), vec2(-0.42, 0.86), 0.20, 0.03), 0.06);
    d = smin(d, sdQ(p, vec2(0.00, -0.12), vec2(-0.12, -0.40), vec2(-0.08, -0.70), 0.13, 0.02), 0.05);
    d = smin(d, sdS(p, vec2(-0.38, -0.02), vec2(-0.92, -0.24), 0.12, 0.02), 0.05);
    d = smin(d, sdS(p, vec2(-0.38, 0.03), vec2(-0.88, 0.14), 0.09, 0.02), 0.05);
    d = max(d, -sdC(p, vec2(0.54, 0.16), 0.055));
    return d;
}""",
    # a plump fish with a forked tail and one dorsal fin
    "fish": """
float motif(vec2 p){
    float d = sdE(p, vec2(0.08, 0.0), vec2(0.58, 0.34), 0.06);
    d = smin(d, sdS(p, vec2(-0.45, 0.0), vec2(-0.92, 0.36), 0.12, 0.05), 0.08);
    d = smin(d, sdS(p, vec2(-0.45, -0.02), vec2(-0.88, -0.30), 0.11, 0.04), 0.08);
    d = smin(d, sdQ(p, vec2(0.15, 0.30), vec2(-0.10, 0.55), vec2(-0.32, 0.50), 0.10, 0.02), 0.05);
    d = smin(d, sdS(p, vec2(0.05, -0.28), vec2(-0.12, -0.50), 0.06, 0.02), 0.05);
    d = max(d, -sdC(p, vec2(0.68, -0.10), 0.09));
    d = max(d, -sdC(p, vec2(0.40, 0.10), 0.075));
    d = max(d, -sdS(p, vec2(0.22, 0.20), vec2(0.18, -0.20), 0.025, 0.025));
    return d;
}""",
    # a leaf curling to one side, one bite out of its edge, short stalk
    "leaf": """
float motif(vec2 p){
    float d = smax(sdC(p, vec2(0.05, -0.62), 0.95), sdC(p, vec2(0.18, 0.52), 0.88), 0.04);
    d = max(d, -sdC(p, vec2(0.38, 0.47), 0.13));
    d = smin(d, sdQ(p, vec2(-0.62, -0.08), vec2(-0.80, -0.20), vec2(-0.90, -0.48), 0.05, 0.03), 0.05);
    d = max(d, -sdQ(p, vec2(-0.55, -0.06), vec2(0.05, 0.06), vec2(0.70, -0.02), 0.022, 0.008));
    d = max(d, -sdS(p, vec2(-0.10, 0.03), vec2(0.15, -0.28), 0.018, 0.006));
    return d;
}""",
    # a lizard seen from above, body bent, legs splayed unevenly, tail curled
    "lizard": """
float motif(vec2 p){
    float d = sdQ(p, vec2(0.40, 0.05), vec2(0.0, 0.10), vec2(-0.32, -0.05), 0.15, 0.13);
    d = smin(d, sdE(p, vec2(0.58, 0.06), vec2(0.20, 0.14), 0.15), 0.06);
    d = smin(d, sdQ(p, vec2(-0.32, -0.05), vec2(-0.70, -0.15), vec2(-0.72, 0.30), 0.12, 0.02), 0.05);
    d = smin(d, sdS(p, vec2(0.25, 0.10), vec2(0.40, 0.48), 0.06, 0.04), 0.04);
    d = smin(d, sdS(p, vec2(0.22, 0.0), vec2(0.10, -0.42), 0.06, 0.04), 0.04);
    d = smin(d, sdS(p, vec2(-0.20, 0.05), vec2(-0.05, 0.45), 0.06, 0.04), 0.04);
    d = smin(d, sdS(p, vec2(-0.22, -0.10), vec2(-0.45, -0.48), 0.06, 0.04), 0.04);
    d = min(d, sdC(p, vec2(0.40, 0.50), 0.07));
    d = min(d, sdC(p, vec2(0.10, -0.45), 0.07));
    d = min(d, sdC(p, vec2(-0.05, 0.48), 0.07));
    d = min(d, sdC(p, vec2(-0.47, -0.51), 0.07));
    d = max(d, -sdC(p, vec2(0.66, 0.12), 0.045));
    return d;
}""",
    # a swan with a curved neck and a raised wing
    "swan": """
float motif(vec2 p){
    float d = sdE(p, vec2(-0.08, -0.38), vec2(0.58, 0.24), -0.05);
    d = smin(d, sdQ(p, vec2(0.38, -0.28), vec2(0.62, 0.15), vec2(0.30, 0.58), 0.11, 0.075), 0.06);
    d = smin(d, sdC(p, vec2(0.32, 0.66), 0.12), 0.05);
    d = smin(d, sdS(p, vec2(0.40, 0.66), vec2(0.70, 0.55), 0.05, 0.012), 0.03);
    d = smin(d, sdQ(p, vec2(-0.05, -0.25), vec2(-0.35, 0.15), vec2(-0.68, 0.18), 0.18, 0.04), 0.06);
    d = smin(d, sdS(p, vec2(-0.60, -0.36), vec2(-0.92, -0.18), 0.08, 0.02), 0.05);
    d = max(d, -sdC(p, vec2(0.34, 0.70), 0.04));
    return d;
}""",
    # a snail: spiral shell on a long foot, two feelers
    "snail": """
float motif(vec2 p){
    float shell = sdC(p, vec2(-0.12, 0.10), 0.50);
    float d = sdS(p, vec2(-0.72, -0.42), vec2(0.62, -0.44), 0.09, 0.12);
    d = smin(d, sdQ(p, vec2(0.50, -0.40), vec2(0.72, -0.30), vec2(0.70, -0.02), 0.13, 0.10), 0.05);
    d = smin(d, sdQ(p, vec2(0.72, -0.05), vec2(0.86, 0.10), vec2(0.88, 0.36), 0.035, 0.02), 0.03);
    d = smin(d, sdQ(p, vec2(0.66, -0.02), vec2(0.62, 0.15), vec2(0.52, 0.30), 0.03, 0.02), 0.03);
    d = min(d, sdC(p, vec2(0.88, 0.38), 0.05));
    d = smin(d, shell, 0.04);
    d = max(d, -(abs(sdC(p, vec2(-0.08, 0.14), 0.31)) - 0.035));
    d = max(d, -(abs(sdC(p, vec2(-0.03, 0.17), 0.14)) - 0.03));
    d = max(d, -sdC(p, vec2(0.74, -0.16), 0.035));
    return d;
}""",
    # a seahorse: curled tail, bent snout, one fin
    "seahorse": """
float motif(vec2 p){
    float d = sdE(p, vec2(0.05, 0.62), vec2(0.20, 0.15), 0.3);
    d = smin(d, sdS(p, vec2(0.18, 0.62), vec2(0.58, 0.50), 0.07, 0.05), 0.04);
    d = smin(d, sdQ(p, vec2(0.0, 0.50), vec2(0.30, 0.10), vec2(0.05, -0.30), 0.18, 0.13), 0.08);
    d = smin(d, sdQ(p, vec2(0.05, -0.30), vec2(-0.25, -0.70), vec2(-0.45, -0.40), 0.12, 0.05), 0.05);
    d = smin(d, sdQ(p, vec2(-0.45, -0.40), vec2(-0.50, -0.20), vec2(-0.30, -0.25), 0.05, 0.03), 0.03);
    d = smin(d, sdS(p, vec2(-0.05, 0.25), vec2(-0.32, 0.12), 0.10, 0.02), 0.04);
    d = smin(d, sdS(p, vec2(-0.05, 0.70), vec2(-0.22, 0.86), 0.06, 0.02), 0.04);
    d = max(d, -sdC(p, vec2(0.10, 0.66), 0.045));
    return d;
}""",
    # a whale with a spout, flukes up
    "whale": """
float motif(vec2 p){
    float d = sdQ(p, vec2(0.48, -0.05), vec2(0.0, 0.10), vec2(-0.48, -0.05), 0.32, 0.12);
    d = smin(d, sdQ(p, vec2(-0.48, -0.05), vec2(-0.72, -0.02), vec2(-0.78, 0.22), 0.10, 0.05), 0.05);
    d = smin(d, sdS(p, vec2(-0.78, 0.22), vec2(-0.96, 0.42), 0.06, 0.02), 0.04);
    d = smin(d, sdS(p, vec2(-0.78, 0.22), vec2(-0.60, 0.46), 0.06, 0.02), 0.04);
    d = smin(d, sdS(p, vec2(0.10, -0.25), vec2(-0.10, -0.55), 0.08, 0.03), 0.05);
    d = min(d, sdQ(p, vec2(0.30, 0.35), vec2(0.32, 0.55), vec2(0.18, 0.70), 0.035, 0.02));
    d = min(d, sdQ(p, vec2(0.30, 0.35), vec2(0.38, 0.55), vec2(0.52, 0.66), 0.035, 0.02));
    d = max(d, -sdC(p, vec2(0.45, -0.02), 0.05));
    d = max(d, -sdS(p, vec2(0.75, -0.16), vec2(0.40, -0.20), 0.02, 0.02));
    return d;
}""",
    # a hare sitting up, ears back
    "hare": """
float motif(vec2 p){
    float d = sdE(p, vec2(-0.20, -0.30), vec2(0.45, 0.36), 0.25);
    d = smin(d, sdC(p, vec2(0.33, 0.12), 0.23), 0.10);
    d = smin(d, sdQ(p, vec2(0.25, 0.30), vec2(0.05, 0.62), vec2(-0.25, 0.82), 0.09, 0.05), 0.04);
    d = smin(d, sdQ(p, vec2(0.36, 0.30), vec2(0.30, 0.65), vec2(0.06, 0.90), 0.08, 0.04), 0.04);
    d = min(d, sdC(p, vec2(-0.66, -0.12), 0.13));
    d = smin(d, sdS(p, vec2(0.25, -0.30), vec2(0.42, -0.62), 0.08, 0.06), 0.04);
    d = smin(d, sdS(p, vec2(-0.15, -0.60), vec2(0.15, -0.68), 0.10, 0.07), 0.05);
    d = max(d, -sdC(p, vec2(0.40, 0.17), 0.05));
    return d;
}""",
    # a cat sitting, tail curled round its feet
    "cat": """
float motif(vec2 p){
    float d = sdE(p, vec2(-0.05, -0.28), vec2(0.36, 0.48), -0.15);
    d = smin(d, sdC(p, vec2(0.18, 0.38), 0.24), 0.08);
    d = smin(d, sdS(p, vec2(0.10, 0.52), vec2(0.04, 0.80), 0.08, 0.0), 0.03);
    d = smin(d, sdS(p, vec2(0.30, 0.52), vec2(0.44, 0.76), 0.08, 0.0), 0.03);
    d = min(d, sdQ(p, vec2(-0.30, -0.65), vec2(-0.85, -0.70), vec2(-0.70, -0.20), 0.08, 0.04));
    d = smin(d, sdS(p, vec2(0.15, -0.55), vec2(0.38, -0.72), 0.08, 0.07), 0.04);
    d = max(d, -sdC(p, vec2(0.30, 0.42), 0.05));
    return d;
}""",
    # a curved feather with a notched vane
    "feather": """
float motif(vec2 p){
    vec2 q = rot2(p, -0.55);
    float vane = smax(sdC(q, vec2(0.0, -0.52), 0.88), sdC(q, vec2(0.12, 0.40), 0.74), 0.03);
    vane = max(vane, -sdS(q, vec2(0.22, 0.40), vec2(0.40, 0.12), 0.035, 0.01));
    vane = max(vane, -sdS(q, vec2(-0.32, -0.36), vec2(-0.16, -0.08), 0.03, 0.01));
    float d = min(vane, sdQ(q, vec2(-0.98, -0.10), vec2(0.0, 0.10), vec2(0.86, -0.02), 0.045, 0.015));
    d = max(d, -sdQ(q, vec2(-0.70, 0.0), vec2(0.0, 0.10), vec2(0.70, 0.0), 0.012, 0.006));
    return d;
}""",
    # a hummingbird hovering, long bill, wing up and back
    "hummingbird": """
float motif(vec2 p){
    float d = sdE(p, vec2(-0.05, -0.05), vec2(0.42, 0.21), -0.50);
    d = smin(d, sdC(p, vec2(0.24, 0.24), 0.18), 0.08);
    d = smin(d, sdS(p, vec2(0.34, 0.28), vec2(0.92, 0.38), 0.07, 0.025), 0.04);
    d = smin(d, sdQ(p, vec2(0.0, 0.05), vec2(-0.25, 0.50), vec2(-0.68, 0.60), 0.17, 0.07), 0.07);
    d = smin(d, sdQ(p, vec2(-0.22, -0.28), vec2(-0.40, -0.52), vec2(-0.52, -0.82), 0.13, 0.06), 0.06);
    d = smin(d, sdS(p, vec2(-0.22, -0.30), vec2(-0.30, -0.86), 0.10, 0.05), 0.06);
    d = max(d, -sdC(p, vec2(0.28, 0.29), 0.055));
    return d;
}""",
    # a leaping dolphin
    "dolphin": """
float motif(vec2 p){
    float d = sdQ(p, vec2(0.62, -0.18), vec2(0.10, 0.45), vec2(-0.55, -0.05), 0.15, 0.06);
    d = smin(d, sdS(p, vec2(0.60, -0.18), vec2(0.90, -0.30), 0.06, 0.03), 0.04);
    d = smin(d, sdS(p, vec2(0.05, 0.28), vec2(-0.10, 0.55), 0.10, 0.02), 0.04);
    d = smin(d, sdS(p, vec2(0.20, 0.08), vec2(0.15, -0.25), 0.06, 0.02), 0.04);
    d = smin(d, sdS(p, vec2(-0.55, -0.05), vec2(-0.90, 0.05), 0.06, 0.02), 0.04);
    d = smin(d, sdS(p, vec2(-0.55, -0.05), vec2(-0.75, -0.35), 0.06, 0.02), 0.04);
    d = max(d, -sdC(p, vec2(0.50, -0.07), 0.04));
    return d;
}""",
    # a tadpole with a wavy tail
    "tadpole": """
float motif(vec2 p){
    float d = sdE(p, vec2(0.42, 0.05), vec2(0.40, 0.30), 0.2);
    d = smin(d, sdQ(p, vec2(0.10, 0.0), vec2(-0.20, -0.35), vec2(-0.50, -0.05), 0.16, 0.08), 0.08);
    d = smin(d, sdQ(p, vec2(-0.50, -0.05), vec2(-0.75, 0.25), vec2(-0.95, 0.05), 0.08, 0.01), 0.05);
    d = max(d, -sdC(p, vec2(0.58, 0.20), 0.07));
    d = max(d, -sdC(p, vec2(0.78, -0.02), 0.04));
    return d;
}""",
    # a comet: a bright head and three tails of different lengths
    "comet": """
float motif(vec2 p){
    float d = sdC(p, vec2(0.55, 0.30), 0.28);
    d = smin(d, sdQ(p, vec2(0.45, 0.22), vec2(0.0, -0.05), vec2(-0.85, -0.10), 0.20, 0.02), 0.08);
    d = smin(d, sdQ(p, vec2(0.45, 0.35), vec2(-0.05, 0.35), vec2(-0.60, 0.55), 0.10, 0.01), 0.06);
    d = smin(d, sdQ(p, vec2(0.40, 0.15), vec2(0.0, -0.40), vec2(-0.45, -0.62), 0.09, 0.01), 0.06);
    d = max(d, -sdC(p, vec2(0.62, 0.36), 0.08));
    return d;
}""",
    # a flame with three uneven tongues
    "flame": """
float motif(vec2 p){
    float d = sdC(p, vec2(0.0, -0.42), 0.42);
    d = smin(d, sdQ(p, vec2(-0.10, -0.20), vec2(0.15, 0.30), vec2(-0.05, 0.92), 0.30, 0.01), 0.12);
    d = smin(d, sdQ(p, vec2(0.15, -0.25), vec2(0.45, 0.05), vec2(0.42, 0.45), 0.16, 0.01), 0.08);
    d = smin(d, sdQ(p, vec2(-0.20, -0.30), vec2(-0.45, -0.05), vec2(-0.55, 0.20), 0.13, 0.01), 0.08);
    d = max(d, -sdQ(p, vec2(0.05, -0.55), vec2(0.20, -0.20), vec2(0.02, 0.15), 0.12, 0.01));
    return d;
}""",
    # a sprout: a seed, a bent stem and two unequal leaves
    "sprout": """
float motif(vec2 p){
    float d = sdE(p, vec2(-0.30, -0.62), vec2(0.32, 0.22), 0.30);
    d = smin(d, sdQ(p, vec2(-0.20, -0.50), vec2(0.15, -0.20), vec2(0.0, 0.30), 0.06, 0.04), 0.04);
    vec2 a = rot2(p - vec2(0.0, 0.30), -0.5);
    d = min(d, smax(sdC(a, vec2(0.30, -0.30), 0.45), sdC(a, vec2(0.30, 0.30), 0.45), 0.02));
    vec2 b = rot2(p - vec2(0.0, 0.30), 2.3);
    d = min(d, smax(sdC(b, vec2(0.22, -0.18), 0.30), sdC(b, vec2(0.22, 0.20), 0.30), 0.02));
    d = max(d, -sdQ(a, vec2(0.05, 0.0), vec2(0.30, 0.03), vec2(0.55, 0.0), 0.015, 0.006));
    return d;
}""",
}

assert len(MOTIFS) == 17

// Copyright 2026 Steve Griffing
// Grid A* search [REF-ALG-001]: Hart, Nilsson, Raphael, IEEE Trans. SSC
// 4(2):100-107, 1968, doi:10.1109/TSSC.1968.300136. MIT license. Written by
// Claude Opus 5.5 (AI). Coupled-pair centreline A* - C++ core of
// tools/pair_router.py (same rules). State = (cell, layer, side, dir, run).  8
// directions, 45-degree bends only after >= min_run straight cells, via-pair
// transitions between any layers (count bounded by via_cost) (perpendicular
// vias at +/- via_half cells), leaving the via pair in the reverse half-plane
// flips the P/N side.
//
// I/O: argv[1] = parameter file (text), argv[2] = output path file (text).
// Parameter file: see pair_router.route_cpp() which writes it.
#include <cstdlib>
#include <cstdint>
#include <cmath>
#include <vector>
#include <queue>
#include <string>
#include <fstream>
#include <iostream>
#include <algorithm>
#include <functional>
#include <utility>

static const int DX[8] = {1, 1, 0, -1, -1, -1, 0, 1};
static const int DY[8] = {0, 1, 1, 1, 0, -1, -1, -1};

struct Goal {
    int r, c, L, d, s;
};

int main(int argc, char **argv) {
    if (argc < 3) {
        std::cerr << "usage: pair_astar params out\n";
        return 2;
    }
    std::ifstream pf(argv[1]);
    int           NX, NY, NL;
    pf >> NX >> NY >> NL;
    std::vector<std::string> freef(NL), softf(NL);
    for (int i = 0; i < NL; i++) pf >> freef[i] >> softf[i];
    std::string viafreef, viasoftf;
    pf >> viafreef >> viasoftf;
    int sr, sc, sL, ss, sd;
    pf >> sr >> sc >> sL >> ss >> sd;
    double via_half, via_cost, viasoft_cost, turn_cost;
    int    min_run, ng_;
    pf >> via_half >> via_cost >> viasoft_cost >> turn_cost >> min_run >> ng_;
    std::vector<Goal> goals(ng_);
    for (auto &g : goals) pf >> g.r >> g.c >> g.L >> g.d >> g.s;
    int rmin, cmin, rmax, cmax;
    pf >> rmin >> cmin >> rmax >> cmax;
    long long max_expand;
    pf >> max_expand;
    int start_run = 0;
    if (!(pf >> start_run))
        start_run = 0;  // optional: initial straight-run credit
    const size_t NC = (size_t)NX * NY;
    auto         rd = [&](const std::string &fn, size_t bytes) {
        std::vector<char> v(bytes);
        std::ifstream     f(fn, std::ios::binary);
        if (!f.read(v.data(), static_cast<std::streamsize>(bytes))) {
            std::cerr << "read " << fn << "\n";
            std::exit(3);
        }
        return v;
    };
    std::vector<std::vector<char>> fr(NL), so(NL);
    for (int i = 0; i < NL; i++) {
        fr[i] = rd(freef[i], NC);
        so[i] = rd(softf[i], NC * 4);
    }
    auto vf = rd(viafreef, NC), vs = rd(viasoftf, NC);
    auto FREE = [&](int L, int r, int c) {
        return fr[L][(size_t)r * NX + c] != 0;
    };
    auto SOFT = [&](int L, int r, int c) {
        return ((float *)so[L].data())[(size_t)r * NX + c];
    };
    const int R = min_run + 1;  // run 0..min_run
    const int LS = NL * 2;      // layer x side
    auto IDX = [&](int r, int c, int L, int s, int d, int run) -> uint64_t {
        int ls = L * 2 + (s > 0 ? 0 : 1);
        return ((((uint64_t)r * NX + c) * LS + ls) * 8 + d) * R + run;
    };
    const uint64_t        NS = (uint64_t)NC * LS * 8 * R;
    std::vector<float>    g(NS, INFINITY);
    std::vector<uint32_t> par(NS, 0xFFFFFFFFu);
    if (NS > 0xFFFFFFF0ull) {
        std::cerr << "state space too large\n";
        return 4;
    }
    std::vector<uint8_t> isgoal(NS / R + 1, 0);
    for (auto &gl : goals)
        for (int L = 0; L < NL; L++)
            if (gl.L < 0 || gl.L == L) {
                int ls = L * 2 + (gl.s > 0 ? 0 : 1);
                isgoal[(((uint64_t)gl.r * NX + gl.c) * LS + ls) * 8 + gl.d] = 1;
            }
    auto H = [&](int r, int c) {
        double b = 1e18;
        for (auto &gl : goals)
            b = std::min(b, std::hypot((double)(r - gl.r), (double)(c - gl.c)));
        return b;
    };
    typedef std::pair<float, uint64_t>                         QE;
    std::priority_queue<QE, std::vector<QE>, std::greater<QE>> pq;
    // run credit at the start (params, default 0): 0 forces min_run straight
    // cells before the first bend so the offset conductors cannot miter back
    // across GEN fan-in stubs (CSI_D0, 2026-12-27); the Ethernet starts pass
    // min_run (their U2 fan-in already sets the geometry).
    uint64_t s0 = IDX(sr, sc, sL, ss, sd, std::min(start_run, min_run));
    g[s0] = 0;
    pq.push({(float)H(sr, sc), s0});
    long long n = 0;
    uint64_t  found = UINT64_MAX;
    auto      decode = [&](uint64_t i, int &r, int &c, int &L, int &s, int &d,
                           int &run) {
        run = i % R;
        i /= R;
        d = i % 8;
        i /= 8;
        int ls = i % LS;
        i /= LS;
        L = ls / 2;
        s = (ls % 2) ? -1 : 1;
        c = i % NX;
        r = i / NX;
    };
    auto relax = [&](uint64_t from, uint64_t to, float ng, int r, int c) {
        if (ng < g[to]) {
            g[to] = ng;
            par[to] = (uint32_t)from;
            pq.push({ng + (float)H(r, c), to});
        }
    };
    while (!pq.empty()) {
        auto [f, s] = pq.top();
        pq.pop();
        int r, c, L, sd, d, run;
        decode(s, r, c, L, sd, d, run);
        float gc = g[s];
        if (f - (float)H(r, c) > gc + 1e-3f) continue;
        if (isgoal[s / R] && run >= min_run) {
            found = s;
            break;
        }  // arrive straight
        if (++n > max_expand) break;
        for (int k = -1; k <= 1; k++) {
            int dd = (d + k + 8) % 8;
            if (k != 0 && run < min_run) continue;
            int rr = r + DY[dd], cc = c + DX[dd];
            if (rr < rmin || rr > rmax || cc < cmin || cc > cmax) continue;
            if (!FREE(L, rr, cc)) continue;
            double step = (dd % 2) ? M_SQRT2 : 1.0;
            float  ng = gc + (float)(step * (1.0 + SOFT(L, rr, cc)) +
                                     (k ? turn_cost : 0.0));
            int    nrun = k ? 1 : std::min(run + 1, min_run);
            relax(s, IDX(rr, cc, L, sd, dd, nrun), ng, rr, cc);
        }
        if (run >= min_run) {  // via pair (any layer -> any layer; count
                               // limited by cost)
            double len = (d % 2) ? M_SQRT2 : 1.0;
            double nx = -DY[d] / len, ny = DX[d] / len;
            int    ra = (int)std::lround(r + ny * via_half),
                   ca = (int)std::lround(c + nx * via_half);
            int    rb = (int)std::lround(r - ny * via_half),
                   cb = (int)std::lround(c - nx * via_half);
            if (ra < 0 || rb < 0 || ra >= NY || rb >= NY || ca < 0 || cb < 0 ||
                ca >= NX || cb >= NX)
                continue;
            if (!vf[(size_t)ra * NX + ca] || !vf[(size_t)rb * NX + cb])
                continue;
            float vc = (float)(via_cost + ((vs[(size_t)ra * NX + ca] ||
                                            vs[(size_t)rb * NX + cb])
                                               ? viasoft_cost
                                               : 0.0));
            for (int L2 = 0; L2 < NL; L2++) {
                if (L2 == L || !FREE(L2, r, c)) continue;
                // leave straight on (k=0) or straight back (k=4) only: the
                // emitter places the via pair perpendicular to the ARRIVAL
                // heading, so a 45-deg exit would make P and N cross right at
                // the vias.
                for (int k : {0, 4}) {
                    int d2 = (d + k + 8) % 8;
                    int s2 = (k == 4) ? -sd : sd;
                    relax(s, IDX(r, c, L2, s2, d2, 0), gc + vc, r, c);
                }
            }
        }
    }
    std::ofstream o(argv[2]);
    if (!o) {
        std::cerr << "cannot open " << argv[2] << "\n";
        return 5;
    }
    o << n << "\n";
    if (found != UINT64_MAX) {
        std::vector<uint64_t> chain;
        for (uint64_t s = found;;) {
            chain.push_back(s);
            if (s == s0) break;
            uint32_t p = par[s];
            if (p == 0xFFFFFFFFu) break;
            s = p;
        }
        std::reverse(chain.begin(), chain.end());
        for (auto s : chain) {
            int r, c, L, sd, d, run;
            decode(s, r, c, L, sd, d, run);
            o << r << " " << c << " " << L << " " << sd << " " << d << "\n";
        }
    }
    return found != UINT64_MAX ? 0 : 1;
}

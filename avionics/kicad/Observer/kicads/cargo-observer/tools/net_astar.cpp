// Copyright 2026 Steve Griffing
// Grid A* search [REF-ALG-001]: Hart, Nilsson, Raphael, IEEE Trans. SSC
// 4(2):100-107, 1968, doi:10.1109/TSSC.1968.300136. MIT license. Written by
// Claude Opus 5.5 (AI). Single-track multi-layer A* (45-degree grid, min
// straight run between bends, single vias).  Companion of pair_astar.cpp for
// ordinary nets. Goal: reach a goal cell on an allowed layer, OR (plane goal)
// drop a via on a cell whose planegoal mask is set (via connects to the plane
// layer). params file: NX NY NL / per-layer free(u8) soft(f32) / viafree(u8)
// viasoft(u8) planegoal(u8)
//              nstart then (r c L) list / via_cost viasoft_cost turn_cost
//              min_run plane_cost ngoal then (r c L) list / max_expand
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
int              main(int argc, char **argv) {
    std::ifstream pf(argv[1]);
    int           NX, NY, NL;
    pf >> NX >> NY >> NL;
    std::vector<std::string> ff(NL), sf(NL);
    for (int i = 0; i < NL; i++) pf >> ff[i] >> sf[i];
    std::string vff, vsf, pgf;
    pf >> vff >> vsf >> pgf;
    int ns;
    pf >> ns;
    std::vector<int> sr(ns), sc(ns), sL(ns);
    for (int i = 0; i < ns; i++) pf >> sr[i] >> sc[i] >> sL[i];
    double via_cost, viasoft_cost, turn_cost, plane_cost;
    int    min_run;
    pf >> via_cost >> viasoft_cost >> turn_cost >> min_run >> plane_cost;
    int ng;
    pf >> ng;
    std::vector<int> gr(ng), gc(ng), gL(ng);
    for (int i = 0; i < ng; i++) pf >> gr[i] >> gc[i] >> gL[i];
    long long max_expand;
    pf >> max_expand;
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
        fr[i] = rd(ff[i], NC);
        so[i] = rd(sf[i], NC * 4);
    }
    auto      vf = rd(vff, NC), vs = rd(vsf, NC), pg = rd(pgf, NC);
    const int R = min_run + 1;
    // A via or plane drop needs VRUN straight cells since the last via.  It
    // was a fixed 2, which can never be met when min_run < 2 (run is capped at
    // min_run), so every min_run = 1 call silently forbade vias (2026-12-28).
    const int VRUN = std::min(2, min_run);
    auto      IDX = [&](int r, int c, int L, int d, int run) -> uint64_t {
        return ((((uint64_t)r * NX + c) * NL + L) * 8 + d) * R + run;
    };
    const uint64_t NS = (uint64_t)NC * NL * 8 * R;
    if (NS > 0xFFFFFFF0ull) {
        std::cerr << "too large\n";
        return 4;
    }
    std::vector<float>    g(NS, INFINITY);
    std::vector<uint32_t> par(NS, 0xFFFFFFFFu);
    std::vector<uint8_t>  isgoal((size_t)NC * NL, 0);
    for (int i = 0; i < ng; i++)
        isgoal[((size_t)gr[i] * NX + gc[i]) * NL + gL[i]] = 1;
    bool plane = false;
    for (size_t i = 0; i < NC; i++)
        if (pg[i]) {
            plane = true;
            break;
        }
    auto H = [&](int r, int c) {
        if (plane || ng == 0) return 0.0;
        double b = 1e18;
        for (int i = 0; i < ng; i++)
            b = std::min(b,
                         std::hypot((double)(r - gr[i]), (double)(c - gc[i])));
        return b;
    };
    typedef std::pair<float, uint64_t>                         QE;
    std::priority_queue<QE, std::vector<QE>, std::greater<QE>> pq;
    std::vector<uint64_t>                                      starts;
    for (int i = 0; i < ns; i++)
        for (int d = 0; d < 8; d++) {
            uint64_t s = IDX(sr[i], sc[i], sL[i], d, min_run);
            g[s] = 0;
            pq.push({(float)H(sr[i], sc[i]), s});
            starts.push_back(s);
        }
    auto dec = [&](uint64_t i, int &r, int &c, int &L, int &d, int &run) {
        run = i % R;
        i /= R;
        d = i % 8;
        i /= 8;
        L = i % NL;
        i /= NL;
        c = i % NX;
        r = i / NX;
    };
    long long n = 0;
    uint64_t  found = UINT64_MAX;
    int       foundplane = 0;
    // a "plane drop" is represented by a sentinel: we finish at state s with
    // foundplane=1
    std::vector<float> best_plane(1, INFINITY);
    uint64_t           best_plane_s = UINT64_MAX;
    while (!pq.empty()) {
        auto [f, s] = pq.top();
        pq.pop();
        int r, c, L, d, run;
        dec(s, r, c, L, d, run);
        float gcur = g[s];
        if (f - (float)H(r, c) > gcur + 1e-3f) continue;
        if (best_plane_s != UINT64_MAX && gcur >= best_plane[0]) {
            found = best_plane_s;
            foundplane = 1;
            break;
        }
        if (isgoal[((size_t)r * NX + c) * NL + L]) {
            found = s;
            break;
        }
        if (++n > max_expand) break;
        size_t ci = (size_t)r * NX + c;
        if (plane && pg[ci] && vf[ci] &&
            run >= VRUN) {  // drop a via to the plane here (not on a fresh via)
            float pc = gcur + (float)(plane_cost + (vs[ci] ? viasoft_cost : 0));
            if (pc < best_plane[0]) {
                best_plane[0] = pc;
                best_plane_s = s;
            }
        }
        for (int k = -1; k <= 1; k++) {
            int dd = (d + k + 8) % 8;
            if (k && run < min_run) continue;
            int rr = r + DY[dd], cc = c + DX[dd];
            if (rr < 0 || cc < 0 || rr >= NY || cc >= NX) continue;
            if (!fr[L][(size_t)rr * NX + cc]) continue;
            double step = (dd % 2) ? M_SQRT2 : 1.0;
            float  ngc =
                gcur +
                (float)(step * (1.0 +
                                ((float *)so[L].data())[(size_t)rr * NX + cc]) +
                        (k ? turn_cost : 0));
            uint64_t t = IDX(rr, cc, L, dd, k ? 1 : std::min(run + 1, min_run));
            if (ngc < g[t]) {
                g[t] = ngc;
                par[t] = (uint32_t)s;
                pq.push({ngc + (float)H(rr, cc), t});
            }
        }
        if (run >= VRUN && vf[ci]) {
            float vc = gcur + (float)(via_cost + (vs[ci] ? viasoft_cost : 0));
            for (int L2 = 0; L2 < NL; L2++) {
                if (L2 == L || !fr[L2][ci]) continue;
                for (int d2 = 0; d2 < 8; d2++) {
                    uint64_t t =
                        IDX(r, c, L2, d2,
                            0);  // run 0: no immediate second via / plane drop
                    if (vc < g[t]) {
                        g[t] = vc;
                        par[t] = (uint32_t)s;
                        pq.push({vc + (float)H(r, c), t});
                    }
                }
            }
        }
    }
    if (found == UINT64_MAX && best_plane_s != UINT64_MAX) {
        found = best_plane_s;
        foundplane = 1;
    }
    std::ofstream o(argv[2]);
    if (!o) {
        std::cerr << "cannot open " << argv[2] << "\n";
        return 5;
    }
    o << n << " " << foundplane << "\n";
    if (found != UINT64_MAX) {
        std::vector<uint64_t> ch;
        for (uint64_t s = found;;) {
            ch.push_back(s);
            if (std::find(starts.begin(), starts.end(), s) != starts.end())
                break;
            uint32_t p = par[s];
            if (p == 0xFFFFFFFFu) break;
            s = p;
        }
        std::reverse(ch.begin(), ch.end());
        for (auto s : ch) {
            int r, c, L, d, run;
            dec(s, r, c, L, d, run);
            o << r << " " << c << " " << L << " " << d << "\n";
        }
    }
    return found != UINT64_MAX ? 0 : 1;
}

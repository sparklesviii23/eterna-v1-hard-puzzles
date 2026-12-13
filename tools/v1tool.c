/* v1tool: Vienna 1.8.5 (Turner 1999, -d2, 37 C) oracle + designer, linked against libRNA.a 1.8.5.
 *
 *   v1tool eval            stdin: lines "SEQ TARGET"  -> TSV metrics (d2 primary, d1 bonus)
 *   v1tool sa TARGET SEED ITERS RESTARTS MODE [START]
 *        MODE = base  : plain baseline SA (random start, uniform moves, MFE objective)
 *        MODE = heavy : boosted start, defect-targeted moves, unique-MFE + gap objective
 *        prints one line per restart: status seq  (status = SOLVED_UNIQUE | MFE_TIE | FAIL dist)
 *   v1tool drift TARGET SEED ITERS : heavy SA, then print final seq + its own d2 MFE
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include "fold.h"
#include "fold_vars.h"
#include "subopt.h"
#include "part_func.h"
#include "utils.h"
extern int uniq_ML;
extern unsigned long subopt_cap; extern int subopt_overflow;

static unsigned long long rs = 88172645463325252ULL;
static inline unsigned long long xr(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static inline double ur(void) { return (xr() >> 11) * (1.0 / 9007199254740992.0); }
static inline int ir(int n) { return (int)(ur() * n); }

static int *ptab(const char *s) {
  int n = strlen(s), *p = malloc(sizeof(int) * n), *st = malloc(sizeof(int) * n), sp = 0;
  for (int i = 0; i < n; i++) {
    p[i] = -1;
    if (s[i] == '(') st[sp++] = i;
    else if (s[i] == ')') { int j = st[--sp]; p[i] = j; p[j] = i; }
  }
  free(st); return p;
}

static int bpdist(const int *a, const int *b, int n) {
  int d = 0;
  for (int i = 0; i < n; i++) if (a[i] != b[i]) { if (a[i] > i) d++; if (b[i] > i) d++; }
  return d;
}

/* d2 MFE */
static float mfe2(const char *seq, char *st) { dangles = 2; return fold(seq, st); }

/* subopt at d2 within delta (dcal); returns count at MFE (multiplicity), second-best energy distinct from target,
   number of structures returned. */
typedef struct { int mult; float emin; int tgt_is_mfe; float second; int nsol; int ovf; } SubInfo;
static SubInfo subinfo(char *seq, const char *target, int delta) {
  SubInfo r = {0, 0, 0, 1e9, 0, 0};
  dangles = 2; subopt_sorted = 1;
  SOLUTION *sl = subopt(seq, NULL, delta, NULL);
  if (!base_pair) base_pair = (bondT *)space(sizeof(bondT) * 2100); /* subopt/cofold frees fold's base_pair */
  r.ovf = subopt_overflow;
  float emin = 1e9;
  for (SOLUTION *s = sl; s->structure; s++) if (s->energy < emin) emin = s->energy;
  r.emin = emin;
  for (SOLUTION *s = sl; s->structure; s++) {
    r.nsol++;
    if (fabsf(s->energy - emin) < 0.005f) { r.mult++; if (!strcmp(s->structure, target)) r.tgt_is_mfe = 1; }
    if (strcmp(s->structure, target) && s->energy < r.second) r.second = s->energy;
    free(s->structure);
  }
  free(sl);
  return r;
}

static const char *TETRA[30] = {"GGGGAC","GGUGAC","CGAAAG","GGAGAC","CGCAAG","GGAAAC","CGGAAG","CUUCGG","CGUGAG","CGAAGG",
  "CUACGG","GGCAAC","CGCGAG","UGAGAG","CGAGAG","AGAAAU","CGUAAG","CUAACG","UGAAAG","GGAAGC","GGGAAC","UGAAAA","AGCAAU","AGUAAU",
  "CGGGAG","AGUGAU","GGCGAC","GGGAGC","GUGAAC","UGGAAA"};
static int tetra_moves = 0;            /* heavy mode: knowledge move that writes a bonus hexamer */
static int ntl = 0, tl_i[512];         /* closing-pair 5' index of every tetraloop hairpin */
static void find_tetra(const int *p, int n) {
  ntl = 0;
  for (int i = 0; i < n; i++) if (p[i] == i + 5) { int ok = 1; for (int k = i + 1; k < i + 5; k++) if (p[k] >= 0) ok = 0; if (ok && ntl < 512) tl_i[ntl++] = i; }
}
static void put_tetra(char *s, int i, int top) { const char *h = TETRA[top ? ir(9) : ir(30)]; memcpy(s + i, h, 6); }
static const char *PAIRS[6] = {"GC", "CG", "AU", "UA", "GU", "UG"};

static void set_pair(char *s, int i, int j, int k) { s[i] = PAIRS[k][0]; s[j] = PAIRS[k][1]; }

/* boosted Eterna-style start: GC/CG in stems (AU allowed), A in loops, G-A first mismatch on hairpins */
static void boosted_start(char *s, const int *p, int n, int heavy) {
  for (int i = 0; i < n; i++) {
    if (p[i] < 0) { double u = ur(); s[i] = heavy ? (u < 0.75 ? 'A' : u < 0.85 ? 'G' : u < 0.93 ? 'U' : 'C') : "ACGU"[ir(4)]; }
    else if (p[i] > i) {
      int k; double u = ur();
      if (heavy) k = u < 0.4 ? 0 : u < 0.8 ? 1 : u < 0.9 ? 2 : 3; else k = ir(6);
      set_pair(s, i, p[i], k);
    }
  }
  s[n] = 0;
  if (heavy && tetra_moves) for (int k = 0; k < ntl; k++) put_tetra(s, tl_i[k], 1);
  if (heavy) /* hairpin boost: first mismatch G..A and closing GC */
    for (int i = 0; i < n; i++) if (p[i] > i) {
      int j = p[i], hp = 1;
      for (int k = i + 1; k < j; k++) if (p[k] >= 0) { hp = 0; break; }
      if (hp && j - i - 1 >= 5) { s[i + 1] = 'G'; s[j - 1] = 'A'; }
    }
}

static int ncc = 0; /* fold counter */
static int d1req = 1;
static int pfobj = 0, pf_init_n = 0;
static double pf_defect(char *s, float em, float et, int n) {   /* E(T) - G  = -kT ln P(T) */
  double kT = (temperature + 273.15) * 1.98717 / 1000.0;
  dangles = 2; do_backtrack = 0;
  pf_scale = exp(-(1.07 * em) / kT / n);
  if (pf_init_n != n) { if (pf_init_n) free_pf_arrays(); init_pf_fold(n); pf_init_n = n; }
  else update_pf_params(n);
  char *tmp = malloc(n + 1);
  float G = pf_fold(s, tmp);
  free(tmp);
  return et - G;
}

/* cost: lower is better. If target is MFE, negative = -(gap) capped at gcap (kcal). */
typedef struct { double cost; int dist; int unique; float gap; } Cost;
static Cost evalc(char *s, const char *target, const int *pt, int n, char *buf, int *mbuf_unused, int heavy, double gcap) {
  Cost c; ncc++;
  float em = mfe2(s, buf);
  float et = energy_of_struct(s, target);
  int *pm = ptab(buf);
  c.dist = bpdist(pm, pt, n); free(pm);
  c.unique = 0; c.gap = 0;
  if (c.dist == 0) {
    if (!heavy) { c.cost = 0; c.unique = 1; return c; } /* baseline: any MFE match counts */
    SubInfo si = subinfo(s, target, (int)(gcap * 100 + 0.5));
    if (si.ovf) { si = subinfo(s, target, 0); if (si.ovf) { c.cost = 0.001; return c; } si.second = si.mult == 1 ? si.emin + 0.01f : si.emin; }
    if (si.tgt_is_mfe && si.mult == 1 && d1req) {
      dangles = 1; float e1 = fold(s, buf); float t1 = energy_of_struct(s, target); dangles = 2;
      if (strcmp(buf, target)) { c.cost = 0.002 + (t1 - e1); return c; }
    }
    if (si.tgt_is_mfe && si.mult == 1) {
      c.unique = 1;
      c.gap = si.second > 1e8 ? gcap : si.second - si.emin;
      c.cost = -(c.gap < gcap ? c.gap : gcap);
    } else c.cost = 0.001;
    return c;
  }
  c.cost = pfobj ? pf_defect(s, em, et, n) + 0.02 * c.dist : (et - em) + 0.1 * c.dist;
  return c;
}

/* one SA run. Returns final Cost, sequence in s */
static Cost sa_run(char *s, const char *target, const int *pt, int n, long iters, int heavy, double gcap, int stop_on_unique) {
  char *buf = malloc(n + 1), *cur = malloc(n + 1), *mfe = malloc(n + 1), *best = malloc(n + 1);
  Cost cc = evalc(s, target, pt, n, mfe, NULL, heavy, gcap), bc = cc;
  strcpy(cur, s); strcpy(best, s);
  double T0 = getenv("V1_T0") ? atof(getenv("V1_T0")) : 2.0, T1 = 0.02;
  int *mis = malloc(sizeof(int) * n);
  for (long it = 0; it < iters; it++) {
    if (stop_on_unique && bc.unique && (!heavy || bc.gap >= gcap - 1e-4)) break;
    double T = T0 * pow(T1 / T0, (double)it / iters);
    strcpy(buf, cur);
    /* choose position */
    int pos;
    int nm = 0;
    if (cc.dist > 0) {
      dangles = 2; fold(cur, mfe);
      int *pm = ptab(mfe);
      for (int i = 0; i < n; i++) if (pm[i] != pt[i]) mis[nm++] = i;
      free(pm);
    }
    if (nm > 0 && ur() < 0.7) pos = mis[ir(nm)]; else pos = ir(n);
    if (heavy && tetra_moves && ntl && ur() < 0.12) { put_tetra(buf, tl_i[ir(ntl)], 0); goto evaluate; }
    int nmut = (ur() < 0.15) ? 2 : 1;
    for (int m = 0; m < nmut; m++) {
      if (m) pos = ir(n);
      if (pt[pos] >= 0) {
        int i = pos < pt[pos] ? pos : pt[pos], j = pt[i], k;
        if (1) { double u = ur(); k = u < 0.3 ? 0 : u < 0.6 ? 1 : u < 0.73 ? 2 : u < 0.86 ? 3 : u < 0.93 ? 4 : 5; }
        else k = ir(6);
        set_pair(buf, i, j, k);
      } else {
        char b;
        do b = "ACGU"[ir(4)]; while (b == buf[pos]);
        buf[pos] = b;
      }
    }
    evaluate:;
    Cost nc = evalc(buf, target, pt, n, mfe, NULL, heavy, gcap);
    if (nc.cost <= cc.cost || ur() < exp(-(nc.cost - cc.cost) / T)) {
      strcpy(cur, buf); cc = nc;
      if (cc.cost < bc.cost) { bc = cc; strcpy(best, cur); }
    }
  }
  strcpy(s, best);
  free(buf); free(cur); free(mfe); free(best); free(mis);
  return bc;
}

static void do_eval(void) {
  char seq[4096], tgt[4096];
  printf("seq\ttarget\tlen\tmfe_d2\tE_target_d2\tmatch_d2\tmult_d2\tgap_d2\tP_target\tens_defect\tuniq_d1\tE_target_d1\tgap_d1_capped\tnsub_d2win3\tnsub_d1win\n");
  while (scanf("%4095s %4095s", seq, tgt) == 2) {
    int n = strlen(seq);
    char *st = malloc(n + 1);
    float em = mfe2(seq, st);
    float et = energy_of_struct(seq, tgt);
    int match = !strcmp(st, tgt);
    SubInfo si = subinfo(seq, tgt, 0);
    SubInfo sg = subinfo(seq, tgt, 100);
    if (sg.ovf) { sg = subinfo(seq, tgt, 20); }
    float gap = sg.second > 1e8 ? 1.0f : sg.second - sg.emin;
    /* partition function (1.8.5 pf uses d2 treatment of dangles) */
    dangles = 2;
    double kT = (temperature + 273.15) * 1.98717 / 1000.0;
    pf_scale = exp(-(1.07 * em) / kT / n);
    do_backtrack = 1;
    init_pf_fold(n);
    char *pst = malloc(n + 1);
    float G = pf_fold(seq, pst);
    double P = exp(-(et - G) / kT);
    int *pt = ptab(tgt);
    double ed = 0;
    for (int i = 1; i <= n; i++) {
      double pu = 1.0, pc = 0;
      for (int j = 1; j <= n; j++) if (j != i) {
        double pij = i < j ? pr[iindx[i] - j] : pr[iindx[j] - i];
        pu -= pij;
        if (pt[i - 1] == j - 1) pc = pij;
      }
      if (pt[i - 1] < 0) pc = pu;
      ed += 1 - pc;
    }
    free_pf_arrays();
    /* d1 (live Eterna Vienna1 = RNAfold 1.8.5 default -d1). All Turner99 dangles <= 0, hence
       E_d1(S) >= E_d2(S) for every S; d2 subopt up to E_d1(T)+0.5 is a complete enumeration of all S
       with E_d1(S) <= E_d1(T)+0.5. */
    dangles = 1;
    char *st1 = malloc(n + 1);
    float em1 = fold(seq, st1);
    float et1 = energy_of_struct(seq, tgt);
    int match1 = !strcmp(st1, tgt);
    float gap1 = 9.99f; int mult1 = 0; long nsub1 = 0; int ovf1 = 0;
    {
      float extra = 0.3f;
      int win = (int)ceilf((et1 - em + extra) * 100.0f) + 1;
      dangles = 2; subopt_sorted = 0;
      SOLUTION *sl = subopt(seq, NULL, win, NULL);
      if (!base_pair) base_pair = (bondT *)space(sizeof(bondT) * 2100);
      if (subopt_overflow) { /* retry: window just reaching E_d1(T) (uniqueness only) */
        for (SOLUTION *q = sl; q->structure; q++) free(q->structure);
        free(sl); extra = 0.01f;
        win = (int)ceilf((et1 - em + extra) * 100.0f) + 1;
        sl = subopt(seq, NULL, win, NULL);
        if (!base_pair) base_pair = (bondT *)space(sizeof(bondT) * 2100);
      }
      ovf1 = subopt_overflow;
      dangles = 1;
      float e1min = 1e9;
      for (SOLUTION *s = sl; s->structure; s++) {
        nsub1++;
        if (strcmp(s->structure, tgt)) {
          float e = energy_of_struct(seq, s->structure);
          if (e < e1min) e1min = e;
          if (e <= et1 + 0.005f) mult1++;
        }
        free(s->structure);
      }
      free(sl);
      gap1 = e1min > 1e8 ? extra : e1min - et1;
      if (gap1 > extra) gap1 = extra;
    }
    int uniq1 = ovf1 ? -1 : (match1 && mult1 == 0 && fabsf(em1 - et1) < 0.005f);
    (void)em1;
    dangles = 2;
    printf("%s\t%s\t%d\t%.2f\t%.2f\t%d\t%d\t%.2f\t%.4g\t%.4f\t%d\t%.2f\t%.2f\t%d\t%ld\n", seq, tgt, n, em, et, match,
           si.mult, gap, P, ed / n, uniq1, et1, gap1, sg.nsol, nsub1);
    fflush(stdout);
    free(st); free(pst); free(pt); free(st1);
  }
}

int main(int argc, char **argv) {
  temperature = 37.0; dangles = 2; uniq_ML = 1; subopt_cap = 300000;
  if (argc < 2) { fprintf(stderr, "usage\n"); return 2; }
  if (!strcmp(argv[1], "eval")) { do_eval(); return 0; }
  if (!strcmp(argv[1], "sa") || !strcmp(argv[1], "drift")) {
    const char *target = argv[2];
    rs ^= strtoull(argv[3], 0, 10) * 0x9E3779B97F4A7C15ULL; for (int i = 0; i < 20; i++) xr();
    long iters = atol(argv[4]);
    int restarts = argc > 5 ? atoi(argv[5]) : 1;
    int heavy = argc > 6 ? !strcmp(argv[6], "heavy") : 1;
    const char *start = argc > 7 ? argv[7] : NULL;
    double gcap = argc > 8 ? atof(argv[8]) : 0.5;
    int n = strlen(target), *pt = ptab(target);
    char *s = malloc(n + 1), *st = malloc(n + 1);
    find_tetra(pt, n); if (getenv("V1_TETRA")) tetra_moves = atoi(getenv("V1_TETRA"));
    if (getenv("V1_PF")) pfobj = atoi(getenv("V1_PF"));
    for (int r = 0; r < restarts; r++) {
      if (start && strlen(start) == (size_t)n) strcpy(s, start); else boosted_start(s, pt, n, 1);
      Cost c = sa_run(s, target, pt, n, iters, heavy, gcap, 1);
      if (!strcmp(argv[1], "drift")) { float e = mfe2(s, st); printf("%s\t%s\t%.2f\t%d\n", s, st, e, c.dist); }
      else if (c.unique) {
        SubInfo si = subinfo(s, target, 0);
        printf("%s\t%s\tmult=%d\tgap=%.2f\n", si.mult == 1 && si.tgt_is_mfe ? "SOLVED_UNIQUE" : "MFE_TIE", s, si.mult, c.gap);
      } else printf("FAIL\t%s\tdist=%d\tcost=%.2f\n", s, c.dist, c.cost);
      fflush(stdout);
    }
    return 0;
  }
  return 2;
}

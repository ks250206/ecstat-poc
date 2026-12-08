# Loop stability (self-made macromodels)

Comp settings: S0 = 4.7 pF only; S1..S4 = +100 pF / 1 nF / 10 nF / 100 nF (TMUX6112 switched); suffix pi = 1.5 MOhm PI zero resistor in series with the switched cap.
Criterion: minimum phase margin over all 0 dB crossings >= 45 deg and gain margin >= 6 dB.

| cell | mode | range | comp | f_c [Hz] | PM [deg] | PM_min [deg] | GM [dB] | verdict |
|---|---|---|---|---|---|---|---|---|
| dummy | P | R20mA | S0 | 5.259e+04 | 97.3 | 97.3 | 34.7 | OK |
| dummy | P | R20uA | S0 | 9771 | 109.2 | 109.2 | 35.5 | OK |
| dummy | P | R20mA | S1 | 4363 | 90.0 | 90.0 | 63.7 | OK |
| dummy | P | R20uA | S1 | 4362 | 89.9 | 89.9 | 63.8 | OK |
| dummy | P | R20mA | S2 | 473.3 | 90.0 | 90.0 | 72.2 | OK |
| dummy | P | R20uA | S2 | 473.3 | 90.0 | 90.0 | 72.3 | OK |
| dummy | P | R20mA | S3 | 47.74 | 90.0 | 90.0 | 73.0 | OK |
| dummy | P | R20uA | S3 | 47.74 | 90.0 | 90.0 | 73.1 | OK |
| dummy | P | R20mA | S4 | 4.778 | 90.0 | 90.0 | 73.0 | OK |
| dummy | P | R20uA | S4 | 4.778 | 90.0 | 90.0 | 73.1 | OK |
| dummy | P | R20mA | S1pi | 3.479e+04 | 105.2 | 105.2 | 39.4 | OK |
| dummy | P | R20uA | S1pi | 1218 | 134.1 | 134.1 | 39.4 | OK |
| dummy | P | R20mA | S2pi | 3.446e+04 | 106.0 | 106.0 | 39.5 | OK |
| dummy | P | R20uA | S2pi | 146.2 | 143.4 | 143.4 | 39.5 | OK |
| dummy | P | R20mA | S3pi | 3.443e+04 | 106.1 | 106.1 | 39.5 | OK |
| dummy | P | R20uA | S3pi | 14.89 | 144.5 | 144.5 | 39.5 | OK |
| dummy | P | R20mA | S4pi | 3.442e+04 | 106.1 | 106.1 | 39.5 | OK |
| dummy | P | R20uA | S4pi | 1.492 | 144.6 | 144.6 | 39.5 | OK |
| dummy | G | R20mA | S0 |  |  |  |  | sim-fail |
| dummy | G | R2mA | S0 |  |  |  |  | sim-fail |
| dummy | G | R200uA | S0 | 6.863e+04 | 33.1 | 33.1 | 27.4 | marginal |
| dummy | G | R20uA | S0 | 2.617e+05 | 11.3 | 11.3 | 6.6 | UNSTABLE |
| dummy | G | R20mA | S1 | 131.5 | 89.8 | 89.8 | 84.3 | OK |
| dummy | G | R2mA | S1 | 1314 | 87.6 | 87.6 | 64.4 | OK |
| dummy | G | R200uA | S1 | 1.227e+04 | 68.8 | 68.8 | 44.4 | OK |
| dummy | G | R20uA | S1 | 6.08e+04 | 26.3 | 26.3 | 23.5 | UNSTABLE |
| dummy | G | R20mA | S2 | 14.27 | 90.0 | 90.0 | 126.7 | OK |
| dummy | G | R2mA | S2 | 142.7 | 89.8 | 89.8 | 109.8 | OK |
| dummy | G | R200uA | S2 | 1425 | 87.5 | 87.5 | 90.2 | OK |
| dummy | G | R20uA | S2 | 1.316e+04 | 67.9 | 67.9 | 69.8 | OK |
| dummy | G | R20mA | S3 | 1.439 | 90.0 | 90.0 | 128.1 | OK |
| dummy | G | R2mA | S3 | 14.39 | 90.0 | 90.0 | 112.1 | OK |
| dummy | G | R200uA | S3 | 143.9 | 89.9 | 89.9 | 92.7 | OK |
| dummy | G | R20uA | S3 | 1438 | 88.6 | 88.6 | 73.0 | OK |
| dummy | G | R20mA | S4 | nan | nan | nan | nan | UNSTABLE |
| dummy | G | R2mA | S4 | 1.44 | 90.0 | 90.0 | 112.8 | OK |
| dummy | G | R200uA | S4 | 14.4 | 90.1 | 90.1 | 93.4 | OK |
| dummy | G | R20uA | S4 | 144 | 91.0 | 91.0 | 73.0 | OK |
| dummy | G | R20mA | S1pi |  |  |  |  | sim-fail |
| dummy | G | R2mA | S1pi |  |  |  |  | sim-fail |
| dummy | G | R200uA | S1pi | 5.477e+04 | 42.2 | 42.2 | 29.8 | marginal |
| dummy | G | R20uA | S1pi | 2.033e+05 | 13.5 | 13.5 | 9.0 | UNSTABLE |
| dummy | G | R20mA | S2pi |  |  |  |  | sim-fail |
| dummy | G | R2mA | S2pi |  |  |  |  | sim-fail |
| dummy | G | R200uA | S2pi | 5.443e+04 | 42.9 | 42.9 | 29.0 | marginal |
| dummy | G | R20uA | S2pi | 2.018e+05 | 13.6 | 13.6 | 9.1 | UNSTABLE |
| dummy | G | R20mA | S3pi |  |  |  |  | sim-fail |
| dummy | G | R2mA | S3pi |  |  |  |  | sim-fail |
| dummy | G | R200uA | S3pi | 5.439e+04 | 42.9 | 42.9 | 29.0 | marginal |
| dummy | G | R20uA | S3pi | 2.017e+05 | 13.7 | 13.7 | 9.1 | UNSTABLE |
| dummy | G | R20mA | S4pi |  |  |  |  | sim-fail |
| dummy | G | R2mA | S4pi |  |  |  |  | sim-fail |
| dummy | G | R200uA | S4pi | 5.439e+04 | 42.9 | 42.9 | 29.0 | marginal |
| dummy | G | R20uA | S4pi | 2.017e+05 | 13.7 | 13.7 | 9.1 | UNSTABLE |
| liquid | P | R20mA | S0 |  |  |  |  | sim-fail |
| liquid | P | R20uA | S0 |  |  |  |  | sim-fail |
| liquid | P | R20mA | S1 | 1530 | 57.3 | 57.3 | 73.1 | OK |
| liquid | P | R20uA | S1 | 37.74 | 24.7 | 24.7 | 56.1 | UNSTABLE |
| liquid | P | R20mA | S2 | 369.1 | 58.4 | 58.4 | 84.2 | OK |
| liquid | P | R20uA | S2 | 9.038 | 61.2 | 61.2 | 68.1 | OK |
| liquid | P | R20mA | S3 | 50.47 | 84.2 | 84.2 | 85.0 | OK |
| liquid | P | R20uA | S3 | 50.51 | 84.2 | 84.2 | 69.2 | OK |
| liquid | P | R20mA | S4 | 5.094 | 89.4 | 89.4 | 84.9 | OK |
| liquid | P | R20uA | S4 | 5.094 | 89.4 | 89.4 | 69.2 | OK |
| liquid | P | R20mA | S1pi | 4652 | 124.1 | 124.1 | 48.8 | OK |
| liquid | P | R20uA | S1pi |  |  |  |  | sim-fail |
| liquid | P | R20mA | S2pi | 4761 | 133.4 | 133.4 | 49.0 | OK |
| liquid | P | R20uA | S2pi |  |  |  |  | sim-fail |
| liquid | P | R20mA | S3pi | 4799 | 134.3 | 134.3 | 49.0 | OK |
| liquid | P | R20uA | S3pi |  |  |  |  | sim-fail |
| liquid | P | R20mA | S4pi | 4803 | 134.4 | 134.4 | 49.0 | OK |
| liquid | P | R20uA | S4pi |  |  |  |  | sim-fail |
| liquid | G | R20mA | S0 | 1.171e+05 | 26.3 | 26.3 | 21.2 | UNSTABLE |
| liquid | G | R2mA | S0 | 4.277e+05 | 3.0 | 3.0 | 1.6 | UNSTABLE |
| liquid | G | R200uA | S0 |  |  |  |  | sim-fail |
| liquid | G | R20uA | S0 |  |  |  |  | sim-fail |
| liquid | G | R20mA | S1 | 2.554e+04 | 51.9 | 51.9 | 38.4 | OK |
| liquid | G | R2mA | S1 | 9.869e+04 | 16.5 | 16.5 | 18.7 | UNSTABLE |
| liquid | G | R200uA | S1 | 2.804e+05 | 0.1 | 0.1 | 0.1 | UNSTABLE |
| liquid | G | R20uA | S1 | 4.835e+05 | -6.9 | -6.9 | inf | UNSTABLE |
| liquid | G | R20mA | S2 | 3509 | 89.7 | 89.7 | 80.1 | OK |
| liquid | G | R2mA | S2 | 2.68e+04 | 51.3 | 51.3 | 65.1 | OK |
| liquid | G | R200uA | S2 | 9.022e+04 | 20.0 | 20.0 | 48.8 | UNSTABLE |
| liquid | G | R20uA | S2 | 1.592e+05 | 12.0 | 12.0 | 40.8 | UNSTABLE |
| liquid | G | R20mA | S3 | 46.93 | 154.1 | 154.1 | 81.0 | OK |
| liquid | G | R2mA | S3 | 3544 | 92.2 | 92.2 | 67.3 | OK |
| liquid | G | R200uA | S3 | 2.586e+04 | 63.5 | 63.5 | 51.3 | OK |
| liquid | G | R20uA | S3 | 5.707e+04 | 46.3 | 46.3 | 43.3 | OK |
| liquid | G | R20mA | S4 | 1.527 | 95.3 | 95.3 | 81.0 | OK |
| liquid | G | R2mA | S4 | 47.27 | 154.5 | 154.5 | 67.3 | OK |
| liquid | G | R200uA | S4 | 4167 | 116.9 | 116.9 | 51.2 | OK |
| liquid | G | R20uA | S4 | 3.75e+04 | 89.6 | 89.6 | 43.3 | OK |
| liquid | G | R20mA | S1pi | 9.324e+04 | 30.0 | 30.0 | 23.6 | marginal |
| liquid | G | R2mA | S1pi | 3.298e+05 | 5.6 | 5.6 | 4.1 | UNSTABLE |
| liquid | G | R200uA | S1pi |  |  |  |  | sim-fail |
| liquid | G | R20uA | S1pi |  |  |  |  | sim-fail |
| liquid | G | R20mA | S2pi | 9.263e+04 | 30.4 | 30.4 | 23.7 | marginal |
| liquid | G | R2mA | S2pi | 3.274e+05 | 5.7 | 5.7 | 4.2 | UNSTABLE |
| liquid | G | R200uA | S2pi |  |  |  |  | sim-fail |
| liquid | G | R20uA | S2pi |  |  |  |  | sim-fail |
| liquid | G | R20mA | S3pi | 9.257e+04 | 30.4 | 30.4 | 23.7 | marginal |
| liquid | G | R2mA | S3pi | 3.272e+05 | 5.8 | 5.8 | 4.2 | UNSTABLE |
| liquid | G | R200uA | S3pi |  |  |  |  | sim-fail |
| liquid | G | R20uA | S3pi |  |  |  |  | sim-fail |
| liquid | G | R20mA | S4pi | 9.257e+04 | 30.4 | 30.4 | 23.7 | marginal |
| liquid | G | R2mA | S4pi | 3.272e+05 | 5.8 | 5.8 | 4.2 | UNSTABLE |
| liquid | G | R200uA | S4pi |  |  |  |  | sim-fail |
| liquid | G | R20uA | S4pi |  |  |  |  | sim-fail |
| ssb | P | R20mA | S0 |  |  |  |  | sim-fail |
| ssb | P | R20uA | S0 |  |  |  |  | sim-fail |
| ssb | P | R20mA | S1 | 2353 | 79.4 | 79.4 | 67.5 | OK |
| ssb | P | R20uA | S1 | 169.5 | 37.0 | 37.0 | 10.5 | marginal |
| ssb | P | R20mA | S2 | 286.8 | 75.8 | 75.8 | 117.0 | OK |
| ssb | P | R20uA | S2 | 286.8 | 75.8 | 75.8 | 54.7 | OK |
| ssb | P | R20mA | S3 | 44.9 | 78.9 | 78.9 | 117.7 | OK |
| ssb | P | R20uA | S3 | 44.9 | 78.8 | 78.8 | 84.4 | OK |
| ssb | P | R20mA | S4 | 4.814 | 88.7 | 88.7 | 118.3 | OK |
| ssb | P | R20uA | S4 | 4.814 | 88.7 | 88.7 | 84.7 | OK |
| ssb | P | R20mA | S1pi |  |  |  |  | sim-fail |
| ssb | P | R20uA | S1pi |  |  |  |  | sim-fail |
| ssb | P | R20mA | S2pi | 1.25e+04 | 83.3 | 83.3 | 54.9 | OK |
| ssb | P | R20uA | S2pi |  |  |  |  | sim-fail |
| ssb | P | R20mA | S3pi | 1.251e+04 | 83.5 | 83.5 | 54.9 | OK |
| ssb | P | R20uA | S3pi |  |  |  |  | sim-fail |
| ssb | P | R20mA | S4pi | 1.251e+04 | 83.6 | 83.6 | 54.9 | OK |
| ssb | P | R20uA | S4pi |  |  |  |  | sim-fail |
| ssb | G | R20mA | S0 |  |  |  |  | sim-fail |
| ssb | G | R2mA | S0 | 4.749e+04 | 40.5 | 40.5 | 34.6 | marginal |
| ssb | G | R200uA | S0 | 1.845e+05 | 19.9 | 19.9 | 14.7 | UNSTABLE |
| ssb | G | R20uA | S0 |  |  |  |  | sim-fail |
| ssb | G | R20mA | S1 | 709.8 | 95.0 | 95.0 | 71.6 | OK |
| ssb | G | R2mA | S1 | 6989 | 78.1 | 78.1 | 51.7 | OK |
| ssb | G | R200uA | S1 | 4.263e+04 | 36.3 | 36.3 | 31.7 | marginal |
| ssb | G | R20uA | S1 | 1.451e+05 | 9.4 | 9.4 | 11.3 | UNSTABLE |
| ssb | G | R20mA | S2 | 21.35 | 130.5 | 130.5 | 113.3 | OK |
| ssb | G | R2mA | S2 | 771.1 | 94.5 | 94.5 | 98.0 | OK |
| ssb | G | R200uA | S2 | 7550 | 77.5 | 77.5 | 78.8 | OK |
| ssb | G | R20uA | S2 | 4.355e+04 | 36.7 | 36.7 | 58.8 | marginal |
| ssb | G | R20mA | S3 | 1.324 | 94.0 | 94.0 | 114.2 | OK |
| ssb | G | R2mA | S3 | 21.81 | 130.9 | 130.9 | 100.2 | OK |
| ssb | G | R200uA | S3 | 777.8 | 95.0 | 95.0 | 81.2 | OK |
| ssb | G | R20uA | S3 | 7631 | 82.3 | 82.3 | 61.3 | OK |
| ssb | G | R20mA | S4 | nan | nan | nan | nan | UNSTABLE |
| ssb | G | R2mA | S4 | 1.325 | 94.0 | 94.0 | 100.2 | OK |
| ssb | G | R200uA | S4 | 21.86 | 131.1 | 131.1 | 81.2 | OK |
| ssb | G | R20uA | S4 | 784 | 100.9 | 100.9 | 61.3 | OK |
| ssb | G | R20mA | S1pi |  |  |  |  | sim-fail |
| ssb | G | R2mA | S1pi | 3.72e+04 | 55.2 | 55.2 | 37.0 | OK |
| ssb | G | R200uA | S1pi | 1.447e+05 | 21.6 | 21.6 | 17.1 | UNSTABLE |
| ssb | G | R20uA | S1pi | 4.844e+05 | -3.6 | -3.6 | inf | UNSTABLE |
| ssb | G | R20mA | S2pi |  |  |  |  | sim-fail |
| ssb | G | R2mA | S2pi | 3.697e+04 | 56.1 | 56.1 | 37.1 | OK |
| ssb | G | R200uA | S2pi | 1.437e+05 | 21.8 | 21.8 | 17.2 | UNSTABLE |
| ssb | G | R20uA | S2pi | 4.809e+05 | -3.5 | -3.5 | inf | UNSTABLE |
| ssb | G | R20mA | S3pi |  |  |  |  | sim-fail |
| ssb | G | R2mA | S3pi | 3.695e+04 | 56.2 | 56.2 | 37.1 | OK |
| ssb | G | R200uA | S3pi | 1.436e+05 | 21.8 | 21.8 | 17.2 | UNSTABLE |
| ssb | G | R20uA | S3pi | 4.806e+05 | -3.5 | -3.5 | inf | UNSTABLE |
| ssb | G | R20mA | S4pi |  |  |  |  | sim-fail |
| ssb | G | R2mA | S4pi | 3.695e+04 | 56.2 | 56.2 | 37.1 | OK |
| ssb | G | R200uA | S4pi | 1.436e+05 | 21.8 | 21.8 | 17.2 | UNSTABLE |
| ssb | G | R20uA | S4pi | 4.805e+05 | -3.5 | -3.5 | inf | UNSTABLE |
| ssb_hiR | P | R20mA | S0 |  |  |  |  | sim-fail |
| ssb_hiR | P | R20uA | S0 |  |  |  |  | sim-fail |
| ssb_hiR | P | R20mA | S1 | 2375 | 78.9 | 78.9 | 67.8 | OK |
| ssb_hiR | P | R20uA | S1 | 2376 | 78.9 | 78.9 | 51.7 | OK |
| ssb_hiR | P | R20mA | S2 | 289.2 | 76.0 | 76.0 | 119.3 | OK |
| ssb_hiR | P | R20uA | S2 | 289.2 | 76.0 | 76.0 | 95.6 | OK |
| ssb_hiR | P | R20mA | S3 | 45.03 | 79.0 | 79.0 | 120.8 | OK |
| ssb_hiR | P | R20uA | S3 | 45.03 | 79.0 | 79.0 | 103.6 | OK |
| ssb_hiR | P | R20mA | S4 | 4.823 | 88.7 | 88.7 | 120.8 | OK |
| ssb_hiR | P | R20uA | S4 | 4.823 | 88.7 | 88.7 | 103.9 | OK |
| ssb_hiR | P | R20mA | S1pi |  |  |  |  | sim-fail |
| ssb_hiR | P | R20uA | S1pi |  |  |  |  | sim-fail |
| ssb_hiR | P | R20mA | S2pi | 1.242e+04 | 82.4 | 82.4 | 55.2 | OK |
| ssb_hiR | P | R20uA | S2pi |  |  |  |  | sim-fail |
| ssb_hiR | P | R20mA | S3pi | 1.243e+04 | 82.6 | 82.6 | 55.2 | OK |
| ssb_hiR | P | R20uA | S3pi |  |  |  |  | sim-fail |
| ssb_hiR | P | R20mA | S4pi | 1.243e+04 | 82.7 | 82.7 | 55.2 | OK |
| ssb_hiR | P | R20uA | S4pi |  |  |  |  | sim-fail |
| ssb_hiR | G | R20mA | S0 |  |  |  |  | sim-fail |
| ssb_hiR | G | R2mA | S0 |  |  |  |  | sim-fail |
| ssb_hiR | G | R200uA | S0 | 4.665e+04 | 40.2 | 40.2 | 34.9 | marginal |
| ssb_hiR | G | R20uA | S0 | 1.81e+05 | 19.7 | 19.7 | 14.0 | UNSTABLE |
| ssb_hiR | G | R20mA | S1 | 17.83 | 127.7 | 127.7 | 91.9 | OK |
| ssb_hiR | G | R2mA | S1 | 717.3 | 94.9 | 94.9 | 71.9 | OK |
| ssb_hiR | G | R200uA | S1 | 7008 | 77.1 | 77.1 | 52.0 | OK |
| ssb_hiR | G | R20uA | S1 | 4.192e+04 | 35.9 | 35.9 | 32.0 | marginal |
| ssb_hiR | G | R20mA | S2 | 1.315 | 94.1 | 94.1 | 133.5 | OK |
| ssb_hiR | G | R2mA | S2 | 21.47 | 130.7 | 130.7 | 118.3 | OK |
| ssb_hiR | G | R200uA | S2 | 779.2 | 94.3 | 94.3 | 99.0 | OK |
| ssb_hiR | G | R20uA | S2 | 7563 | 76.5 | 76.5 | 78.6 | OK |
| ssb_hiR | G | R20mA | S3 | nan | nan | nan | nan | UNSTABLE |
| ssb_hiR | G | R2mA | S3 | 1.326 | 94.0 | 94.0 | 120.5 | OK |
| ssb_hiR | G | R200uA | S3 | 21.93 | 131.1 | 131.1 | 101.4 | OK |
| ssb_hiR | G | R20uA | S3 | 786.1 | 94.8 | 94.8 | 81.1 | OK |
| ssb_hiR | G | R20mA | S4 | nan | nan | nan | nan | UNSTABLE |
| ssb_hiR | G | R2mA | S4 | nan | nan | nan | nan | UNSTABLE |
| ssb_hiR | G | R200uA | S4 | 1.327 | 94.0 | 94.0 | 101.4 | OK |
| ssb_hiR | G | R20uA | S4 | 21.98 | 131.3 | 131.3 | 81.0 | OK |
| ssb_hiR | G | R20mA | S1pi |  |  |  |  | sim-fail |
| ssb_hiR | G | R2mA | S1pi |  |  |  |  | sim-fail |
| ssb_hiR | G | R200uA | S1pi | 3.654e+04 | 54.9 | 54.9 | 37.3 | OK |
| ssb_hiR | G | R20uA | S1pi | 1.421e+05 | 21.5 | 21.5 | 16.4 | UNSTABLE |
| ssb_hiR | G | R20mA | S2pi |  |  |  |  | sim-fail |
| ssb_hiR | G | R2mA | S2pi |  |  |  |  | sim-fail |
| ssb_hiR | G | R200uA | S2pi | 3.632e+04 | 55.9 | 55.9 | 37.4 | OK |
| ssb_hiR | G | R20uA | S2pi | 1.411e+05 | 21.7 | 21.7 | 16.5 | UNSTABLE |
| ssb_hiR | G | R20mA | S3pi |  |  |  |  | sim-fail |
| ssb_hiR | G | R2mA | S3pi |  |  |  |  | sim-fail |
| ssb_hiR | G | R200uA | S3pi | 3.63e+04 | 56.0 | 56.0 | 37.4 | OK |
| ssb_hiR | G | R20uA | S3pi | 1.41e+05 | 21.7 | 21.7 | 16.5 | UNSTABLE |
| ssb_hiR | G | R20mA | S4pi |  |  |  |  | sim-fail |
| ssb_hiR | G | R2mA | S4pi |  |  |  |  | sim-fail |
| ssb_hiR | G | R200uA | S4pi | 3.63e+04 | 56.0 | 56.0 | 37.4 | OK |
| ssb_hiR | G | R20uA | S4pi | 1.41e+05 | 21.7 | 21.7 | 16.5 | UNSTABLE |
| bigC | P | R20mA | S0 |  |  |  |  | sim-fail |
| bigC | P | R20uA | S0 |  |  |  |  | sim-fail |
| bigC | P | R20mA | S1 | 185.2 | 32.1 | 32.1 | 101.0 | marginal |
| bigC | P | R20uA | S1 | 3.916 | 1.1 | 1.1 | 96.9 | UNSTABLE |
| bigC | P | R20mA | S2 | 57.02 | 16.3 | 16.3 | 107.3 | UNSTABLE |
| bigC | P | R20uA | S2 | 1.29 | 0.5 | 0.5 | 103.1 | UNSTABLE |
| bigC | P | R20mA | S3 | 17.51 | 22.6 | 22.6 | 107.3 | UNSTABLE |
| bigC | P | R20uA | S3 | 17.52 | 22.4 | 22.4 | 103.0 | UNSTABLE |
| bigC | P | R20mA | S4 | 4.316 | 55.8 | 55.8 | 107.3 | OK |
| bigC | P | R20uA | S4 | 4.316 | 55.8 | 55.8 | 103.0 | OK |
| bigC | P | R20mA | S1pi |  |  |  |  | sim-fail |
| bigC | P | R20uA | S1pi |  |  |  |  | sim-fail |
| bigC | P | R20mA | S2pi |  |  |  |  | sim-fail |
| bigC | P | R20uA | S2pi |  |  |  |  | sim-fail |
| bigC | P | R20mA | S3pi |  |  |  |  | sim-fail |
| bigC | P | R20uA | S3pi |  |  |  |  | sim-fail |
| bigC | P | R20mA | S4pi |  |  |  |  | sim-fail |
| bigC | P | R20uA | S4pi |  |  |  |  | sim-fail |
| bigC | G | R20mA | S0 | 1.609e+05 | 21.9 | 21.9 | 16.5 | UNSTABLE |
| bigC | G | R2mA | S0 | 5.616e+05 | -3.8 | -3.8 | inf | UNSTABLE |
| bigC | G | R200uA | S0 |  |  |  |  | sim-fail |
| bigC | G | R20uA | S0 |  |  |  |  | sim-fail |
| bigC | G | R20mA | S1 | 3.678e+04 | 40.5 | 40.5 | 33.7 | marginal |
| bigC | G | R2mA | S1 | 1.293e+05 | 11.5 | 11.5 | 14.2 | UNSTABLE |
| bigC | G | R200uA | S1 | 3.374e+05 | -2.3 | -2.3 | inf | UNSTABLE |
| bigC | G | R20uA | S1 |  |  |  |  | sim-fail |
| bigC | G | R20mA | S2 | 5990 | 79.7 | 79.7 | 75.4 | OK |
| bigC | G | R2mA | S2 | 3.792e+04 | 40.6 | 40.6 | 60.6 | marginal |
| bigC | G | R200uA | S2 | 1.095e+05 | 16.7 | 16.7 | 45.5 | UNSTABLE |
| bigC | G | R20uA | S2 | 1.673e+05 | 11.6 | 11.6 | 40.6 | UNSTABLE |
| bigC | G | R20mA | S3 | 614.7 | 90.0 | 90.0 | 76.3 | OK |
| bigC | G | R2mA | S3 | 6052 | 83.7 | 83.7 | 62.8 | OK |
| bigC | G | R200uA | S3 | 3.442e+04 | 56.3 | 56.3 | 47.9 | OK |
| bigC | G | R20uA | S3 | 6.084e+04 | 45.2 | 45.2 | 42.4 | OK |
| bigC | G | R20mA | S4 | 61.23 | 96.2 | 96.2 | 76.3 | OK |
| bigC | G | R2mA | S4 | 617.9 | 94.7 | 94.7 | 62.8 | OK |
| bigC | G | R200uA | S4 | 9863 | 119.3 | 119.3 | 47.9 | OK |
| bigC | G | R20uA | S4 | 4.155e+04 | 86.0 | 86.0 | 42.3 | OK |
| bigC | G | R20mA | S1pi | 1.267e+05 | 24.0 | 24.0 | 18.9 | UNSTABLE |
| bigC | G | R2mA | S1pi | 4.326e+05 | -0.4 | -0.4 | inf | UNSTABLE |
| bigC | G | R200uA | S1pi |  |  |  |  | sim-fail |
| bigC | G | R20uA | S1pi |  |  |  |  | sim-fail |
| bigC | G | R20mA | S2pi | 1.259e+05 | 24.2 | 24.2 | 19.1 | UNSTABLE |
| bigC | G | R2mA | S2pi | 4.295e+05 | -0.2 | -0.2 | inf | UNSTABLE |
| bigC | G | R200uA | S2pi |  |  |  |  | sim-fail |
| bigC | G | R20uA | S2pi |  |  |  |  | sim-fail |
| bigC | G | R20mA | S3pi | 1.258e+05 | 24.2 | 24.2 | 19.1 | UNSTABLE |
| bigC | G | R2mA | S3pi | 4.291e+05 | -0.2 | -0.2 | inf | UNSTABLE |
| bigC | G | R200uA | S3pi |  |  |  |  | sim-fail |
| bigC | G | R20uA | S3pi |  |  |  |  | sim-fail |
| bigC | G | R20mA | S4pi | 1.258e+05 | 24.2 | 24.2 | 19.1 | UNSTABLE |
| bigC | G | R2mA | S4pi | 4.291e+05 | -0.2 | -0.2 | inf | UNSTABLE |
| bigC | G | R200uA | S4pi |  |  |  |  | sim-fail |
| bigC | G | R20uA | S4pi |  |  |  |  | sim-fail |
| leadlag | P | R20mA | S0 |  |  |  |  | sim-fail |
| leadlag | P | R20uA | S0 |  |  |  |  | sim-fail |
| leadlag | P | R20mA | S1 | 87.4 | 4.3 | 4.3 | 114.1 | UNSTABLE |
| leadlag | P | R20uA | S1 | 87.4 | 4.3 | 4.3 | 67.3 | UNSTABLE |
| leadlag | P | R20mA | S2 | 28.75 | 4.5 | 4.5 | 142.2 | UNSTABLE |
| leadlag | P | R20uA | S2 | 28.75 | 4.5 | 4.5 | 86.8 | UNSTABLE |
| leadlag | P | R20mA | S3 | 9.054 | 11.2 | 11.2 | 142.8 | UNSTABLE |
| leadlag | P | R20uA | S3 | 9.054 | 11.2 | 11.2 | 98.6 | UNSTABLE |
| leadlag | P | R20mA | S4 | 2.64 | 33.6 | 33.6 | 142.8 | marginal |
| leadlag | P | R20uA | S4 | 2.64 | 33.6 | 33.6 | 98.6 | marginal |
| leadlag | P | R20mA | S1pi |  |  |  |  | sim-fail |
| leadlag | P | R20uA | S1pi |  |  |  |  | sim-fail |
| leadlag | P | R20mA | S2pi |  |  |  |  | sim-fail |
| leadlag | P | R20uA | S2pi |  |  |  |  | sim-fail |
| leadlag | P | R20mA | S3pi |  |  |  |  | sim-fail |
| leadlag | P | R20uA | S3pi |  |  |  |  | sim-fail |
| leadlag | P | R20mA | S4pi |  |  |  |  | sim-fail |
| leadlag | P | R20uA | S4pi |  |  |  |  | sim-fail |
| leadlag | G | R20mA | S0 |  |  |  |  | sim-fail |
| leadlag | G | R2mA | S0 |  |  |  |  | sim-fail |
| leadlag | G | R200uA | S0 | 7.253e+04 | 32.7 | 32.7 | 28.5 | marginal |
| leadlag | G | R20uA | S0 | 2.741e+05 | 11.9 | 11.9 | 7.8 | UNSTABLE |
| leadlag | G | R20mA | S1 | 144.5 | 90.4 | 90.4 | 85.4 | OK |
| leadlag | G | R2mA | S1 | 1443 | 87.5 | 87.5 | 65.5 | OK |
| leadlag | G | R200uA | S1 | 1.333e+04 | 67.2 | 67.2 | 45.6 | OK |
| leadlag | G | R20uA | S1 | 6.405e+04 | 25.2 | 25.2 | 24.8 | UNSTABLE |
| leadlag | G | R20mA | S2 | 15.58 | 95.8 | 95.8 | 127.1 | OK |
| leadlag | G | R2mA | S2 | 156.7 | 90.3 | 90.3 | 111.9 | OK |
| leadlag | G | R200uA | S2 | 1565 | 87.3 | 87.3 | 92.6 | OK |
| leadlag | G | R20uA | S2 | 1.428e+04 | 66.4 | 66.4 | 72.3 | OK |
| leadlag | G | R20mA | S3 | nan | nan | nan | nan | UNSTABLE |
| leadlag | G | R2mA | S3 | 15.71 | 95.7 | 95.7 | 114.1 | OK |
| leadlag | G | R200uA | S3 | 158.1 | 90.4 | 90.4 | 95.0 | OK |
| leadlag | G | R20uA | S3 | 1579 | 88.5 | 88.5 | 74.8 | OK |
| leadlag | G | R20mA | S4 | nan | nan | nan | nan | UNSTABLE |
| leadlag | G | R2mA | S4 | nan | nan | nan | nan | UNSTABLE |
| leadlag | G | R200uA | S4 | 15.73 | 95.9 | 95.9 | 95.0 | OK |
| leadlag | G | R20uA | S4 | 158.2 | 91.6 | 91.6 | 74.8 | OK |
| leadlag | G | R20mA | S1pi |  |  |  |  | sim-fail |
| leadlag | G | R2mA | S1pi |  |  |  |  | sim-fail |
| leadlag | G | R200uA | S1pi | 5.795e+04 | 41.0 | 41.0 | 30.9 | marginal |
| leadlag | G | R20uA | S1pi | 2.129e+05 | 13.6 | 13.6 | 10.2 | UNSTABLE |
| leadlag | G | R20mA | S2pi |  |  |  |  | sim-fail |
| leadlag | G | R2mA | S2pi | 8030 | 120.0 | 120.0 | 51.0 | OK |
| leadlag | G | R200uA | S2pi | 5.759e+04 | 41.6 | 41.6 | 31.0 | marginal |
| leadlag | G | R20uA | S2pi | 2.113e+05 | 13.8 | 13.8 | 10.3 | UNSTABLE |
| leadlag | G | R20mA | S3pi |  |  |  |  | sim-fail |
| leadlag | G | R2mA | S3pi | 8053 | 120.3 | 120.3 | 51.0 | OK |
| leadlag | G | R200uA | S3pi | 5.755e+04 | 41.7 | 41.7 | 31.0 | marginal |
| leadlag | G | R20uA | S3pi | 2.112e+05 | 13.8 | 13.8 | 10.3 | UNSTABLE |
| leadlag | G | R20mA | S4pi |  |  |  |  | sim-fail |
| leadlag | G | R2mA | S4pi | 8055 | 120.4 | 120.4 | 51.0 | OK |
| leadlag | G | R200uA | S4pi | 5.755e+04 | 41.7 | 41.7 | 31.0 | marginal |
| leadlag | G | R20uA | S4pi | 2.112e+05 | 13.8 | 13.8 | 10.3 | UNSTABLE |

## Fastest stable setting per case (highest f_c with PM_min >= 45 deg, GM >= 6 dB)

| cell | mode | range | comp | f_c [Hz] | PM |
|---|---|---|---|---|---|
| bigC | G | R200uA | S3 | 3.442e+04 | 56.3 |
| bigC | G | R20mA | S2 | 5990 | 79.7 |
| bigC | G | R20uA | S3 | 6.084e+04 | 45.2 |
| bigC | G | R2mA | S3 | 6052 | 83.7 |
| bigC | P | R20mA | S4 | 4.316 | 55.8 |
| bigC | P | R20uA | S4 | 4.316 | 55.8 |
| dummy | G | R200uA | S1 | 1.227e+04 | 68.8 |
| dummy | G | R20mA | S1 | 131.5 | 89.8 |
| dummy | G | R20uA | S2 | 1.316e+04 | 67.9 |
| dummy | G | R2mA | S1 | 1314 | 87.6 |
| dummy | P | R20mA | S0 | 5.259e+04 | 97.3 |
| dummy | P | R20uA | S0 | 9771 | 109.2 |
| leadlag | G | R200uA | S1 | 1.333e+04 | 67.2 |
| leadlag | G | R20mA | S1 | 144.5 | 90.4 |
| leadlag | G | R20uA | S2 | 1.428e+04 | 66.4 |
| leadlag | G | R2mA | S4pi | 8055 | 120.4 |
| leadlag | P | R20mA | **none** | - | - |
| leadlag | P | R20uA | **none** | - | - |
| liquid | G | R200uA | S3 | 2.586e+04 | 63.5 |
| liquid | G | R20mA | S1 | 2.554e+04 | 51.9 |
| liquid | G | R20uA | S3 | 5.707e+04 | 46.3 |
| liquid | G | R2mA | S2 | 2.68e+04 | 51.3 |
| liquid | P | R20mA | S4pi | 4803 | 134.4 |
| liquid | P | R20uA | S3 | 50.51 | 84.2 |
| ssb | G | R200uA | S2 | 7550 | 77.5 |
| ssb | G | R20mA | S1 | 709.8 | 95.0 |
| ssb | G | R20uA | S3 | 7631 | 82.3 |
| ssb | G | R2mA | S1pi | 3.72e+04 | 55.2 |
| ssb | P | R20mA | S3pi | 1.251e+04 | 83.5 |
| ssb | P | R20uA | S2 | 286.8 | 75.8 |
| ssb_hiR | G | R200uA | S1pi | 3.654e+04 | 54.9 |
| ssb_hiR | G | R20mA | S1 | 17.83 | 127.7 |
| ssb_hiR | G | R20uA | S2 | 7563 | 76.5 |
| ssb_hiR | G | R2mA | S1 | 717.3 | 94.9 |
| ssb_hiR | P | R20mA | S3pi | 1.243e+04 | 82.6 |
| ssb_hiR | P | R20uA | S1 | 2376 | 78.9 |

Cells: dummy: Rce=1000, Ru=0.001, Rct=10000, Cdl=1e-15, Rre=0.001, Cre=2e-11 (on-board dummy cell 1k/10k); liquid: Rce=10, Ru=10, Rct=1000, Cdl=1e-05, Rre=1000, Cre=5e-11 (aqueous/organic lab cell); ssb: Rce=1000, Ru=1000, Rct=10000, Cdl=1e-06, Rre=100000, Cre=1e-10 (all-solid-state, pellet Li-In ref); ssb_hiR: Rce=10000, Ru=10000, Rct=100000, Cdl=1e-07, Rre=100000, Cre=1e-10 (solid electrolyte, cold / thin film); bigC: Rce=1, Ru=0.5, Rct=1e+06, Cdl=0.001, Rre=10, Cre=5e-11 (large capacitance (coin cell, EDLC)); leadlag: Rce=10000, Ru=10, Rct=100000, Cdl=1e-05, Rre=10000, Cre=1e-10 (high Rce / low Ru (worst cell pole))

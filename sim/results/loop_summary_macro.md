# Loop stability (self-made macromodels)

Comp settings: S0 = 4.7 pF only; S1..S4 = +100 pF / 1 nF / 10 nF / 100 nF (TMUX6112 switched); suffix pi = 1.5 MOhm PI zero resistor in series with the switched cap.
Criterion: minimum phase margin over all 0 dB crossings >= 45 deg and gain margin >= 6 dB.

| cell | mode | range | comp | f_c [Hz] | PM [deg] | PM_min [deg] | GM [dB] | verdict |
|---|---|---|---|---|---|---|---|---|
| dummy | P | R20mA | S0 | 5.259e+04 | 97.3 | 97.3 | 34.7 | OK |
| dummy | P | R2mA | S0 | 5.258e+04 | 97.3 | 97.3 | 34.7 | OK |
| dummy | P | R200uA | S0 | 5.253e+04 | 97.3 | 97.3 | 34.7 | OK |
| dummy | P | R20uA | S0 | 1.343e+04 | 128.8 | 128.8 | 35.5 | OK |
| dummy | P | R20mA | S1 | 4363 | 90.0 | 90.0 | 63.7 | OK |
| dummy | P | R2mA | S1 | 4363 | 90.0 | 90.0 | 63.7 | OK |
| dummy | P | R200uA | S1 | 4363 | 90.0 | 90.0 | 63.7 | OK |
| dummy | P | R20uA | S1 | 4362 | 89.9 | 89.9 | 63.7 | OK |
| dummy | P | R20mA | S2 | 473.3 | 90.0 | 90.0 | 72.2 | OK |
| dummy | P | R2mA | S2 | 473.3 | 90.0 | 90.0 | 72.2 | OK |
| dummy | P | R200uA | S2 | 473.3 | 90.0 | 90.0 | 72.2 | OK |
| dummy | P | R20uA | S2 | 473.3 | 90.0 | 90.0 | 72.2 | OK |
| dummy | P | R20mA | S3 | 47.74 | 90.0 | 90.0 | 73.0 | OK |
| dummy | P | R2mA | S3 | 47.74 | 90.0 | 90.0 | 73.0 | OK |
| dummy | P | R200uA | S3 | 47.74 | 90.0 | 90.0 | 73.0 | OK |
| dummy | P | R20uA | S3 | 47.74 | 90.0 | 90.0 | 73.1 | OK |
| dummy | P | R20mA | S4 | 4.778 | 90.0 | 90.0 | 73.0 | OK |
| dummy | P | R2mA | S4 | 4.778 | 90.0 | 90.0 | 73.0 | OK |
| dummy | P | R200uA | S4 | 4.778 | 90.0 | 90.0 | 73.0 | OK |
| dummy | P | R20uA | S4 | 4.778 | 90.0 | 90.0 | 73.1 | OK |
| dummy | P | R20mA | S1pi | 3.479e+04 | 105.2 | 105.2 | 39.4 | OK |
| dummy | P | R2mA | S1pi | 3.479e+04 | 105.2 | 105.2 | 39.4 | OK |
| dummy | P | R200uA | S1pi | 3.476e+04 | 105.1 | 105.1 | 39.4 | OK |
| dummy | P | R20uA | S1pi | 1229 | 136.7 | 136.7 | 39.4 | OK |
| dummy | P | R20mA | S2pi | 3.446e+04 | 106.0 | 106.0 | 39.5 | OK |
| dummy | P | R2mA | S2pi | 3.446e+04 | 106.0 | 106.0 | 39.5 | OK |
| dummy | P | R200uA | S2pi | 3.443e+04 | 106.0 | 106.0 | 39.5 | OK |
| dummy | P | R20uA | S2pi | 146.2 | 143.7 | 143.7 | 39.5 | OK |
| dummy | P | R20mA | S3pi | 3.443e+04 | 106.1 | 106.1 | 39.5 | OK |
| dummy | P | R2mA | S3pi | 3.443e+04 | 106.1 | 106.1 | 39.5 | OK |
| dummy | P | R200uA | S3pi | 3.44e+04 | 106.1 | 106.1 | 39.5 | OK |
| dummy | P | R20uA | S3pi | 14.89 | 144.5 | 144.5 | 39.5 | OK |
| dummy | P | R20mA | S4pi | 3.442e+04 | 106.1 | 106.1 | 39.5 | OK |
| dummy | P | R2mA | S4pi | 3.442e+04 | 106.1 | 106.1 | 39.5 | OK |
| dummy | P | R200uA | S4pi | 3.44e+04 | 106.1 | 106.1 | 39.5 | OK |
| dummy | P | R20uA | S4pi | 1.492 | 144.6 | 144.6 | 39.5 | OK |
| dummy | G | R20mA | S0 |  |  |  |  | sim-fail |
| dummy | G | R2mA | S0 |  |  |  |  | sim-fail |
| dummy | G | R200uA | S0 | 6.864e+04 | 33.0 | 33.0 | 26.5 | marginal |
| dummy | G | R20uA | S0 | 2.621e+05 | 9.1 | 9.1 | 4.7 | UNSTABLE |
| dummy | G | R20mA | S1 | 131.5 | 89.8 | 89.8 | 83.3 | OK |
| dummy | G | R2mA | S1 | 1314 | 87.6 | 87.6 | 63.4 | OK |
| dummy | G | R200uA | S1 | 1.227e+04 | 68.8 | 68.8 | 43.4 | OK |
| dummy | G | R20uA | S1 | 6.091e+04 | 25.9 | 25.9 | 21.5 | UNSTABLE |
| dummy | G | R20mA | S2 | 14.27 | 90.0 | 90.0 | 126.3 | OK |
| dummy | G | R2mA | S2 | 142.7 | 89.8 | 89.8 | 109.2 | OK |
| dummy | G | R200uA | S2 | 1425 | 87.5 | 87.5 | 89.6 | OK |
| dummy | G | R20uA | S2 | 1.317e+04 | 67.9 | 67.9 | 66.7 | OK |
| dummy | G | R20mA | S3 | 1.439 | 90.0 | 90.0 | 128.1 | OK |
| dummy | G | R2mA | S3 | 14.39 | 90.0 | 90.0 | 112.1 | OK |
| dummy | G | R200uA | S3 | 143.9 | 89.9 | 89.9 | 92.7 | OK |
| dummy | G | R20uA | S3 | 1438 | 88.6 | 88.6 | 70.9 | OK |
| dummy | G | R20mA | S4 | nan | nan | nan | nan | UNSTABLE |
| dummy | G | R2mA | S4 | 1.44 | 90.0 | 90.0 | 112.1 | OK |
| dummy | G | R200uA | S4 | 14.4 | 90.1 | 90.1 | 92.7 | OK |
| dummy | G | R20uA | S4 | 144 | 91.0 | 91.0 | 71.6 | OK |
| dummy | G | R20mA | S1pi |  |  |  |  | sim-fail |
| dummy | G | R2mA | S1pi |  |  |  |  | sim-fail |
| dummy | G | R200uA | S1pi | 5.478e+04 | 42.2 | 42.2 | 28.8 | marginal |
| dummy | G | R20uA | S1pi | 2.036e+05 | 11.8 | 11.8 | 7.1 | UNSTABLE |
| dummy | G | R20mA | S2pi |  |  |  |  | sim-fail |
| dummy | G | R2mA | S2pi |  |  |  |  | sim-fail |
| dummy | G | R200uA | S2pi | 5.444e+04 | 42.8 | 42.8 | 29.0 | marginal |
| dummy | G | R20uA | S2pi | 2.022e+05 | 12.0 | 12.0 | 7.2 | UNSTABLE |
| dummy | G | R20mA | S3pi |  |  |  |  | sim-fail |
| dummy | G | R2mA | S3pi |  |  |  |  | sim-fail |
| dummy | G | R200uA | S3pi | 5.44e+04 | 42.8 | 42.8 | 29.0 | marginal |
| dummy | G | R20uA | S3pi | 2.02e+05 | 12.0 | 12.0 | 7.2 | UNSTABLE |
| dummy | G | R20mA | S4pi |  |  |  |  | sim-fail |
| dummy | G | R2mA | S4pi |  |  |  |  | sim-fail |
| dummy | G | R200uA | S4pi | 5.44e+04 | 42.9 | 42.9 | 29.0 | marginal |
| dummy | G | R20uA | S4pi | 2.02e+05 | 12.0 | 12.0 | 7.2 | UNSTABLE |
| liquid | P | R20mA | S0 |  |  |  |  | sim-fail |
| liquid | P | R2mA | S0 |  |  |  |  | sim-fail |
| liquid | P | R200uA | S0 |  |  |  |  | sim-fail |
| liquid | P | R20uA | S0 |  |  |  |  | sim-fail |
| liquid | P | R20mA | S1 | 1530 | 57.3 | 57.3 | 73.0 | OK |
| liquid | P | R2mA | S1 | 380.5 | 20.7 | 20.7 | 77.3 | UNSTABLE |
| liquid | P | R200uA | S1 | 123.4 | 13.4 | 13.4 | 58.0 | UNSTABLE |
| liquid | P | R20uA | S1 | 37.74 | 24.8 | 24.8 | 56.3 | UNSTABLE |
| liquid | P | R20mA | S2 | 369.1 | 58.4 | 58.4 | 84.2 | OK |
| liquid | P | R2mA | S2 | 369.1 | 58.4 | 58.4 | 84.3 | OK |
| liquid | P | R200uA | S2 | 38.65 | 27.7 | 27.7 | 73.3 | UNSTABLE |
| liquid | P | R20uA | S2 | 9.038 | 61.3 | 61.3 | 68.9 | OK |
| liquid | P | R20mA | S3 | 50.47 | 84.2 | 84.2 | 84.9 | OK |
| liquid | P | R2mA | S3 | 50.47 | 84.2 | 84.2 | 84.3 | OK |
| liquid | P | R200uA | S3 | 50.47 | 84.2 | 84.2 | 77.9 | OK |
| liquid | P | R20uA | S3 | 50.51 | 84.2 | 84.2 | 69.7 | OK |
| liquid | P | R20mA | S4 | 5.094 | 89.4 | 89.4 | 84.9 | OK |
| liquid | P | R2mA | S4 | 5.094 | 89.4 | 89.4 | 85.0 | OK |
| liquid | P | R200uA | S4 | 5.094 | 89.4 | 89.4 | 78.0 | OK |
| liquid | P | R20uA | S4 | 5.094 | 89.4 | 89.4 | 69.7 | OK |
| liquid | P | R20mA | S1pi | 4652 | 124.1 | 124.1 | 48.8 | OK |
| liquid | P | R2mA | S1pi |  |  |  |  | sim-fail |
| liquid | P | R200uA | S1pi |  |  |  |  | sim-fail |
| liquid | P | R20uA | S1pi |  |  |  |  | sim-fail |
| liquid | P | R20mA | S2pi | 4761 | 133.4 | 133.4 | 49.0 | OK |
| liquid | P | R2mA | S2pi |  |  |  |  | sim-fail |
| liquid | P | R200uA | S2pi |  |  |  |  | sim-fail |
| liquid | P | R20uA | S2pi |  |  |  |  | sim-fail |
| liquid | P | R20mA | S3pi | 4799 | 134.3 | 134.3 | 49.0 | OK |
| liquid | P | R2mA | S3pi |  |  |  |  | sim-fail |
| liquid | P | R200uA | S3pi |  |  |  |  | sim-fail |
| liquid | P | R20uA | S3pi |  |  |  |  | sim-fail |
| liquid | P | R20mA | S4pi | 4803 | 134.4 | 134.4 | 49.0 | OK |
| liquid | P | R2mA | S4pi |  |  |  |  | sim-fail |
| liquid | P | R200uA | S4pi |  |  |  |  | sim-fail |
| liquid | P | R20uA | S4pi |  |  |  |  | sim-fail |
| liquid | G | R20mA | S0 | 1.171e+05 | 26.2 | 26.2 | 21.2 | UNSTABLE |
| liquid | G | R2mA | S0 | 4.277e+05 | 2.7 | 2.7 | 1.6 | UNSTABLE |
| liquid | G | R200uA | S0 |  |  |  |  | sim-fail |
| liquid | G | R20uA | S0 |  |  |  |  | sim-fail |
| liquid | G | R20mA | S1 | 2.554e+04 | 51.8 | 51.8 | 38.4 | OK |
| liquid | G | R2mA | S1 | 9.869e+04 | 16.4 | 16.4 | 18.7 | UNSTABLE |
| liquid | G | R200uA | S1 | 2.805e+05 | -0.2 | -0.2 | inf | UNSTABLE |
| liquid | G | R20uA | S1 | 4.834e+05 | -8.1 | -8.1 | inf | UNSTABLE |
| liquid | G | R20mA | S2 | 3509 | 89.7 | 89.7 | 79.8 | OK |
| liquid | G | R2mA | S2 | 2.68e+04 | 51.3 | 51.3 | 64.5 | OK |
| liquid | G | R200uA | S2 | 9.023e+04 | 19.9 | 19.9 | 48.1 | UNSTABLE |
| liquid | G | R20uA | S2 | 1.592e+05 | 11.6 | 11.6 | 39.4 | UNSTABLE |
| liquid | G | R20mA | S3 | 46.93 | 154.1 | 154.1 | 80.8 | OK |
| liquid | G | R2mA | S3 | 3544 | 92.2 | 92.2 | 66.6 | OK |
| liquid | G | R200uA | S3 | 2.586e+04 | 63.4 | 63.4 | 50.5 | OK |
| liquid | G | R20uA | S3 | 5.708e+04 | 46.1 | 46.1 | 41.9 | OK |
| liquid | G | R20mA | S4 | 1.527 | 95.3 | 95.3 | 80.8 | OK |
| liquid | G | R2mA | S4 | 47.27 | 154.5 | 154.5 | 67.3 | OK |
| liquid | G | R200uA | S4 | 4167 | 116.9 | 116.9 | 50.5 | OK |
| liquid | G | R20uA | S4 | 3.751e+04 | 89.5 | 89.5 | 41.9 | OK |
| liquid | G | R20mA | S1pi | 9.324e+04 | 30.0 | 30.0 | 22.7 | UNSTABLE |
| liquid | G | R2mA | S1pi | 3.298e+05 | 5.4 | 5.4 | 3.1 | UNSTABLE |
| liquid | G | R200uA | S1pi |  |  |  |  | sim-fail |
| liquid | G | R20uA | S1pi |  |  |  |  | sim-fail |
| liquid | G | R20mA | S2pi | 9.263e+04 | 30.3 | 30.3 | 22.8 | marginal |
| liquid | G | R2mA | S2pi | 3.274e+05 | 5.5 | 5.5 | 3.2 | UNSTABLE |
| liquid | G | R200uA | S2pi |  |  |  |  | sim-fail |
| liquid | G | R20uA | S2pi |  |  |  |  | sim-fail |
| liquid | G | R20mA | S3pi | 9.257e+04 | 30.3 | 30.3 | 22.8 | marginal |
| liquid | G | R2mA | S3pi | 3.272e+05 | 5.5 | 5.5 | 3.2 | UNSTABLE |
| liquid | G | R200uA | S3pi |  |  |  |  | sim-fail |
| liquid | G | R20uA | S3pi |  |  |  |  | sim-fail |
| liquid | G | R20mA | S4pi | 9.257e+04 | 30.3 | 30.3 | 22.8 | marginal |
| liquid | G | R2mA | S4pi | 3.272e+05 | 5.5 | 5.5 | 3.2 | UNSTABLE |
| liquid | G | R200uA | S4pi |  |  |  |  | sim-fail |
| liquid | G | R20uA | S4pi |  |  |  |  | sim-fail |
| ssb | P | R20mA | S0 |  |  |  |  | sim-fail |
| ssb | P | R2mA | S0 |  |  |  |  | sim-fail |
| ssb | P | R200uA | S0 |  |  |  |  | sim-fail |
| ssb | P | R20uA | S0 |  |  |  |  | sim-fail |
| ssb | P | R20mA | S1 | 2353 | 79.4 | 79.4 | 67.5 | OK |
| ssb | P | R2mA | S1 | 2353 | 79.3 | 79.3 | 64.5 | OK |
| ssb | P | R200uA | S1 | 2354 | 79.3 | 79.3 | 51.4 | OK |
| ssb | P | R20uA | S1 | 169.3 | 37.3 | 37.3 | 10.6 | marginal |
| ssb | P | R20mA | S2 | 286.8 | 75.8 | 75.8 | 117.0 | OK |
| ssb | P | R2mA | S2 | 286.8 | 75.8 | 75.8 | 114.3 | OK |
| ssb | P | R200uA | S2 | 286.8 | 75.8 | 75.8 | 95.2 | OK |
| ssb | P | R20uA | S2 | 286.8 | 75.8 | 75.8 | 54.7 | OK |
| ssb | P | R20mA | S3 | 44.9 | 78.9 | 78.9 | 117.7 | OK |
| ssb | P | R2mA | S3 | 44.9 | 78.9 | 78.9 | 116.2 | OK |
| ssb | P | R200uA | S3 | 44.9 | 78.9 | 78.9 | 103.3 | OK |
| ssb | P | R20uA | S3 | 44.9 | 78.8 | 78.8 | 84.4 | OK |
| ssb | P | R20mA | S4 | 4.814 | 88.7 | 88.7 | 118.3 | OK |
| ssb | P | R2mA | S4 | 4.814 | 88.7 | 88.7 | 116.2 | OK |
| ssb | P | R200uA | S4 | 4.814 | 88.7 | 88.7 | 103.3 | OK |
| ssb | P | R20uA | S4 | 4.814 | 88.7 | 88.7 | 84.8 | OK |
| ssb | P | R20mA | S1pi |  |  |  |  | sim-fail |
| ssb | P | R2mA | S1pi |  |  |  |  | sim-fail |
| ssb | P | R200uA | S1pi |  |  |  |  | sim-fail |
| ssb | P | R20uA | S1pi |  |  |  |  | sim-fail |
| ssb | P | R20mA | S2pi | 1.25e+04 | 83.3 | 83.3 | 54.9 | OK |
| ssb | P | R2mA | S2pi | 1.25e+04 | 83.2 | 83.2 | 52.0 | OK |
| ssb | P | R200uA | S2pi |  |  |  |  | sim-fail |
| ssb | P | R20uA | S2pi |  |  |  |  | sim-fail |
| ssb | P | R20mA | S3pi | 1.251e+04 | 83.5 | 83.5 | 54.9 | OK |
| ssb | P | R2mA | S3pi | 1.251e+04 | 83.5 | 83.5 | 52.0 | OK |
| ssb | P | R200uA | S3pi |  |  |  |  | sim-fail |
| ssb | P | R20uA | S3pi |  |  |  |  | sim-fail |
| ssb | P | R20mA | S4pi | 1.251e+04 | 83.6 | 83.6 | 54.9 | OK |
| ssb | P | R2mA | S4pi | 1.251e+04 | 83.5 | 83.5 | 52.0 | OK |
| ssb | P | R200uA | S4pi |  |  |  |  | sim-fail |
| ssb | P | R20uA | S4pi |  |  |  |  | sim-fail |
| ssb | G | R20mA | S0 |  |  |  |  | sim-fail |
| ssb | G | R2mA | S0 | 4.749e+04 | 40.5 | 40.5 | 34.6 | marginal |
| ssb | G | R200uA | S0 | 1.845e+05 | 19.6 | 19.6 | 13.7 | UNSTABLE |
| ssb | G | R20uA | S0 |  |  |  |  | sim-fail |
| ssb | G | R20mA | S1 | 709.8 | 95.0 | 95.0 | 71.6 | OK |
| ssb | G | R2mA | S1 | 6989 | 78.1 | 78.1 | 51.7 | OK |
| ssb | G | R200uA | S1 | 4.264e+04 | 36.3 | 36.3 | 31.7 | marginal |
| ssb | G | R20uA | S1 | 1.453e+05 | 8.3 | 8.3 | 9.3 | UNSTABLE |
| ssb | G | R20mA | S2 | 21.35 | 130.5 | 130.5 | 113.0 | OK |
| ssb | G | R2mA | S2 | 771.1 | 94.5 | 94.5 | 97.4 | OK |
| ssb | G | R200uA | S2 | 7550 | 77.5 | 77.5 | 78.1 | OK |
| ssb | G | R20uA | S2 | 4.362e+04 | 36.4 | 36.4 | 55.9 | marginal |
| ssb | G | R20mA | S3 | 1.324 | 94.0 | 94.0 | 113.9 | OK |
| ssb | G | R2mA | S3 | 21.81 | 130.9 | 130.9 | 99.5 | OK |
| ssb | G | R200uA | S3 | 777.8 | 95.0 | 95.0 | 80.5 | OK |
| ssb | G | R20uA | S3 | 7632 | 82.3 | 82.3 | 59.3 | OK |
| ssb | G | R20mA | S4 | nan | nan | nan | nan | UNSTABLE |
| ssb | G | R2mA | S4 | 1.325 | 94.0 | 94.0 | 100.2 | OK |
| ssb | G | R200uA | S4 | 21.86 | 131.1 | 131.1 | 80.5 | OK |
| ssb | G | R20uA | S4 | 784 | 100.9 | 100.9 | 60.0 | OK |
| ssb | G | R20mA | S1pi |  |  |  |  | sim-fail |
| ssb | G | R2mA | S1pi | 3.72e+04 | 55.1 | 55.1 | 37.0 | OK |
| ssb | G | R200uA | S1pi | 1.447e+05 | 21.4 | 21.4 | 16.1 | UNSTABLE |
| ssb | G | R20uA | S1pi | 4.84e+05 | -7.4 | -7.4 | inf | UNSTABLE |
| ssb | G | R20mA | S2pi |  |  |  |  | sim-fail |
| ssb | G | R2mA | S2pi | 3.697e+04 | 56.1 | 56.1 | 37.1 | OK |
| ssb | G | R200uA | S2pi | 1.437e+05 | 21.6 | 21.6 | 16.2 | UNSTABLE |
| ssb | G | R20uA | S2pi | 4.806e+05 | -7.2 | -7.2 | inf | UNSTABLE |
| ssb | G | R20mA | S3pi |  |  |  |  | sim-fail |
| ssb | G | R2mA | S3pi | 3.695e+04 | 56.2 | 56.2 | 37.1 | OK |
| ssb | G | R200uA | S3pi | 1.436e+05 | 21.6 | 21.6 | 16.2 | UNSTABLE |
| ssb | G | R20uA | S3pi | 4.802e+05 | -7.2 | -7.2 | inf | UNSTABLE |
| ssb | G | R20mA | S4pi |  |  |  |  | sim-fail |
| ssb | G | R2mA | S4pi | 3.695e+04 | 56.2 | 56.2 | 37.1 | OK |
| ssb | G | R200uA | S4pi | 1.436e+05 | 21.7 | 21.7 | 16.3 | UNSTABLE |
| ssb | G | R20uA | S4pi | 4.802e+05 | -7.1 | -7.1 | inf | UNSTABLE |
| ssb_hiR | P | R20mA | S0 |  |  |  |  | sim-fail |
| ssb_hiR | P | R2mA | S0 |  |  |  |  | sim-fail |
| ssb_hiR | P | R200uA | S0 |  |  |  |  | sim-fail |
| ssb_hiR | P | R20uA | S0 |  |  |  |  | sim-fail |
| ssb_hiR | P | R20mA | S1 | 2375 | 78.9 | 78.9 | 67.8 | OK |
| ssb_hiR | P | R2mA | S1 | 2375 | 78.9 | 78.9 | 67.8 | OK |
| ssb_hiR | P | R200uA | S1 | 2375 | 78.9 | 78.9 | 64.8 | OK |
| ssb_hiR | P | R20uA | S1 | 2376 | 78.9 | 78.9 | 51.7 | OK |
| ssb_hiR | P | R20mA | S2 | 289.2 | 76.0 | 76.0 | 119.3 | OK |
| ssb_hiR | P | R2mA | S2 | 289.2 | 76.0 | 76.0 | 119.4 | OK |
| ssb_hiR | P | R200uA | S2 | 289.2 | 76.0 | 76.0 | 116.3 | OK |
| ssb_hiR | P | R20uA | S2 | 289.2 | 76.0 | 76.0 | 94.4 | OK |
| ssb_hiR | P | R20mA | S3 | 45.03 | 79.0 | 79.0 | 120.8 | OK |
| ssb_hiR | P | R2mA | S3 | 45.03 | 79.0 | 79.0 | 121.0 | OK |
| ssb_hiR | P | R200uA | S3 | 45.03 | 79.0 | 79.0 | 117.8 | OK |
| ssb_hiR | P | R20uA | S3 | 45.03 | 79.0 | 79.0 | 104.4 | OK |
| ssb_hiR | P | R20mA | S4 | 4.823 | 88.7 | 88.7 | 120.8 | OK |
| ssb_hiR | P | R2mA | S4 | 4.823 | 88.7 | 88.7 | 121.0 | OK |
| ssb_hiR | P | R200uA | S4 | 4.823 | 88.7 | 88.7 | 117.8 | OK |
| ssb_hiR | P | R20uA | S4 | 4.823 | 88.7 | 88.7 | 104.7 | OK |
| ssb_hiR | P | R20mA | S1pi |  |  |  |  | sim-fail |
| ssb_hiR | P | R2mA | S1pi |  |  |  |  | sim-fail |
| ssb_hiR | P | R200uA | S1pi |  |  |  |  | sim-fail |
| ssb_hiR | P | R20uA | S1pi |  |  |  |  | sim-fail |
| ssb_hiR | P | R20mA | S2pi | 1.242e+04 | 82.4 | 82.4 | 55.2 | OK |
| ssb_hiR | P | R2mA | S2pi | 1.242e+04 | 82.4 | 82.4 | 55.2 | OK |
| ssb_hiR | P | R200uA | S2pi |  |  |  |  | sim-fail |
| ssb_hiR | P | R20uA | S2pi |  |  |  |  | sim-fail |
| ssb_hiR | P | R20mA | S3pi | 1.243e+04 | 82.6 | 82.6 | 55.2 | OK |
| ssb_hiR | P | R2mA | S3pi | 1.243e+04 | 82.6 | 82.6 | 55.2 | OK |
| ssb_hiR | P | R200uA | S3pi | 1.243e+04 | 82.6 | 82.6 | 52.3 | OK |
| ssb_hiR | P | R20uA | S3pi |  |  |  |  | sim-fail |
| ssb_hiR | P | R20mA | S4pi | 1.243e+04 | 82.7 | 82.7 | 55.2 | OK |
| ssb_hiR | P | R2mA | S4pi | 1.243e+04 | 82.7 | 82.7 | 55.2 | OK |
| ssb_hiR | P | R200uA | S4pi | 1.243e+04 | 82.6 | 82.6 | 52.3 | OK |
| ssb_hiR | P | R20uA | S4pi |  |  |  |  | sim-fail |
| ssb_hiR | G | R20mA | S0 |  |  |  |  | sim-fail |
| ssb_hiR | G | R2mA | S0 |  |  |  |  | sim-fail |
| ssb_hiR | G | R200uA | S0 | 4.666e+04 | 40.1 | 40.1 | 33.9 | marginal |
| ssb_hiR | G | R20uA | S0 | 1.814e+05 | 18.2 | 18.2 | 12.1 | UNSTABLE |
| ssb_hiR | G | R20mA | S1 | 17.83 | 127.7 | 127.7 | 91.9 | OK |
| ssb_hiR | G | R2mA | S1 | 717.3 | 94.9 | 94.9 | 71.9 | OK |
| ssb_hiR | G | R200uA | S1 | 7008 | 77.1 | 77.1 | 52.0 | OK |
| ssb_hiR | G | R20uA | S1 | 4.199e+04 | 35.7 | 35.7 | 29.0 | marginal |
| ssb_hiR | G | R20mA | S2 | 1.315 | 94.1 | 94.1 | 133.2 | OK |
| ssb_hiR | G | R2mA | S2 | 21.47 | 130.7 | 130.7 | 117.7 | OK |
| ssb_hiR | G | R200uA | S2 | 779.2 | 94.3 | 94.3 | 98.3 | OK |
| ssb_hiR | G | R20uA | S2 | 7565 | 76.5 | 76.5 | 75.7 | OK |
| ssb_hiR | G | R20mA | S3 | nan | nan | nan | nan | UNSTABLE |
| ssb_hiR | G | R2mA | S3 | 1.326 | 94.0 | 94.0 | 119.8 | OK |
| ssb_hiR | G | R200uA | S3 | 21.93 | 131.1 | 131.1 | 100.8 | OK |
| ssb_hiR | G | R20uA | S3 | 786.1 | 94.8 | 94.8 | 79.1 | OK |
| ssb_hiR | G | R20mA | S4 | nan | nan | nan | nan | UNSTABLE |
| ssb_hiR | G | R2mA | S4 | nan | nan | nan | nan | UNSTABLE |
| ssb_hiR | G | R200uA | S4 | 1.327 | 94.0 | 94.0 | 100.8 | OK |
| ssb_hiR | G | R20uA | S4 | 21.98 | 131.3 | 131.3 | 79.1 | OK |
| ssb_hiR | G | R20mA | S1pi |  |  |  |  | sim-fail |
| ssb_hiR | G | R2mA | S1pi |  |  |  |  | sim-fail |
| ssb_hiR | G | R200uA | S1pi | 3.654e+04 | 54.9 | 54.9 | 36.3 | OK |
| ssb_hiR | G | R20uA | S1pi | 1.424e+05 | 20.3 | 20.3 | 14.5 | UNSTABLE |
| ssb_hiR | G | R20mA | S2pi |  |  |  |  | sim-fail |
| ssb_hiR | G | R2mA | S2pi |  |  |  |  | sim-fail |
| ssb_hiR | G | R200uA | S2pi | 3.632e+04 | 55.8 | 55.8 | 36.5 | OK |
| ssb_hiR | G | R20uA | S2pi | 1.414e+05 | 20.5 | 20.5 | 14.6 | UNSTABLE |
| ssb_hiR | G | R20mA | S3pi |  |  |  |  | sim-fail |
| ssb_hiR | G | R2mA | S3pi |  |  |  |  | sim-fail |
| ssb_hiR | G | R200uA | S3pi | 3.63e+04 | 55.9 | 55.9 | 36.5 | OK |
| ssb_hiR | G | R20uA | S3pi | 1.413e+05 | 20.5 | 20.5 | 14.6 | UNSTABLE |
| ssb_hiR | G | R20mA | S4pi |  |  |  |  | sim-fail |
| ssb_hiR | G | R2mA | S4pi |  |  |  |  | sim-fail |
| ssb_hiR | G | R200uA | S4pi | 3.63e+04 | 55.9 | 55.9 | 36.5 | OK |
| ssb_hiR | G | R20uA | S4pi | 1.413e+05 | 20.5 | 20.5 | 14.6 | UNSTABLE |
| bigC | P | R20mA | S0 |  |  |  |  | sim-fail |
| bigC | P | R2mA | S0 |  |  |  |  | sim-fail |
| bigC | P | R200uA | S0 |  |  |  |  | sim-fail |
| bigC | P | R20uA | S0 |  |  |  |  | sim-fail |
| bigC | P | R20mA | S1 | 185.2 | 32.1 | 32.1 | 101.0 | marginal |
| bigC | P | R2mA | S1 | 38.26 | 7.4 | 7.4 | 103.6 | UNSTABLE |
| bigC | P | R200uA | S1 | 12.36 | 2.5 | 2.5 | 122.1 | UNSTABLE |
| bigC | P | R20uA | S1 | 3.916 | 1.1 | 1.1 | 98.2 | UNSTABLE |
| bigC | P | R20mA | S2 | 57.02 | 16.3 | 16.3 | 107.3 | UNSTABLE |
| bigC | P | R2mA | S2 | 57.02 | 16.3 | 16.3 | 108.0 | UNSTABLE |
| bigC | P | R200uA | S2 | 4.068 | 1.2 | 1.2 | 125.4 | UNSTABLE |
| bigC | P | R20uA | S2 | 1.29 | 0.5 | 0.5 | 104.8 | UNSTABLE |
| bigC | P | R20mA | S3 | 17.51 | 22.6 | 22.6 | 107.3 | UNSTABLE |
| bigC | P | R2mA | S3 | 17.51 | 22.6 | 22.6 | 108.0 | UNSTABLE |
| bigC | P | R200uA | S3 | 17.51 | 22.6 | 22.6 | 109.5 | UNSTABLE |
| bigC | P | R20uA | S3 | 17.52 | 22.4 | 22.4 | 104.6 | UNSTABLE |
| bigC | P | R20mA | S4 | 4.316 | 55.8 | 55.8 | 107.3 | OK |
| bigC | P | R2mA | S4 | 4.316 | 55.8 | 55.8 | 108.0 | OK |
| bigC | P | R200uA | S4 | 4.316 | 55.8 | 55.8 | 109.5 | OK |
| bigC | P | R20uA | S4 | 4.316 | 55.8 | 55.8 | 104.6 | OK |
| bigC | P | R20mA | S1pi |  |  |  |  | sim-fail |
| bigC | P | R2mA | S1pi |  |  |  |  | sim-fail |
| bigC | P | R200uA | S1pi |  |  |  |  | sim-fail |
| bigC | P | R20uA | S1pi |  |  |  |  | sim-fail |
| bigC | P | R20mA | S2pi |  |  |  |  | sim-fail |
| bigC | P | R2mA | S2pi |  |  |  |  | sim-fail |
| bigC | P | R200uA | S2pi |  |  |  |  | sim-fail |
| bigC | P | R20uA | S2pi |  |  |  |  | sim-fail |
| bigC | P | R20mA | S3pi |  |  |  |  | sim-fail |
| bigC | P | R2mA | S3pi |  |  |  |  | sim-fail |
| bigC | P | R200uA | S3pi |  |  |  |  | sim-fail |
| bigC | P | R20uA | S3pi |  |  |  |  | sim-fail |
| bigC | P | R20mA | S4pi |  |  |  |  | sim-fail |
| bigC | P | R2mA | S4pi |  |  |  |  | sim-fail |
| bigC | P | R200uA | S4pi |  |  |  |  | sim-fail |
| bigC | P | R20uA | S4pi |  |  |  |  | sim-fail |
| bigC | G | R20mA | S0 | 1.609e+05 | 21.8 | 21.8 | 16.5 | UNSTABLE |
| bigC | G | R2mA | S0 | 5.616e+05 | -4.2 | -4.2 | inf | UNSTABLE |
| bigC | G | R200uA | S0 |  |  |  |  | sim-fail |
| bigC | G | R20uA | S0 |  |  |  |  | sim-fail |
| bigC | G | R20mA | S1 | 3.678e+04 | 40.5 | 40.5 | 33.7 | marginal |
| bigC | G | R2mA | S1 | 1.293e+05 | 11.4 | 11.4 | 14.2 | UNSTABLE |
| bigC | G | R200uA | S1 | 3.374e+05 | -2.7 | -2.7 | inf | UNSTABLE |
| bigC | G | R20uA | S1 |  |  |  |  | sim-fail |
| bigC | G | R20mA | S2 | 5990 | 79.7 | 79.7 | 75.1 | OK |
| bigC | G | R2mA | S2 | 3.792e+04 | 40.6 | 40.6 | 60.6 | marginal |
| bigC | G | R200uA | S2 | 1.095e+05 | 16.5 | 16.5 | 44.8 | UNSTABLE |
| bigC | G | R20uA | S2 | 1.673e+05 | 11.3 | 11.3 | 39.2 | UNSTABLE |
| bigC | G | R20mA | S3 | 614.7 | 90.0 | 90.0 | 76.1 | OK |
| bigC | G | R2mA | S3 | 6052 | 83.7 | 83.7 | 62.1 | OK |
| bigC | G | R200uA | S3 | 3.442e+04 | 56.3 | 56.3 | 47.2 | OK |
| bigC | G | R20uA | S3 | 6.084e+04 | 45.1 | 45.1 | 41.6 | OK |
| bigC | G | R20mA | S4 | 61.23 | 96.2 | 96.2 | 76.1 | OK |
| bigC | G | R2mA | S4 | 617.9 | 94.7 | 94.7 | 62.8 | OK |
| bigC | G | R200uA | S4 | 9864 | 119.2 | 119.2 | 47.2 | OK |
| bigC | G | R20uA | S4 | 4.155e+04 | 85.9 | 85.9 | 41.6 | OK |
| bigC | G | R20mA | S1pi | 1.267e+05 | 23.9 | 23.9 | 18.0 | UNSTABLE |
| bigC | G | R2mA | S1pi | 4.326e+05 | -0.7 | -0.7 | inf | UNSTABLE |
| bigC | G | R200uA | S1pi |  |  |  |  | sim-fail |
| bigC | G | R20uA | S1pi |  |  |  |  | sim-fail |
| bigC | G | R20mA | S2pi | 1.259e+05 | 24.1 | 24.1 | 18.1 | UNSTABLE |
| bigC | G | R2mA | S2pi | 4.295e+05 | -0.5 | -0.5 | inf | UNSTABLE |
| bigC | G | R200uA | S2pi |  |  |  |  | sim-fail |
| bigC | G | R20uA | S2pi |  |  |  |  | sim-fail |
| bigC | G | R20mA | S3pi | 1.258e+05 | 24.2 | 24.2 | 18.1 | UNSTABLE |
| bigC | G | R2mA | S3pi | 4.291e+05 | -0.5 | -0.5 | inf | UNSTABLE |
| bigC | G | R200uA | S3pi |  |  |  |  | sim-fail |
| bigC | G | R20uA | S3pi |  |  |  |  | sim-fail |
| bigC | G | R20mA | S4pi | 1.258e+05 | 24.2 | 24.2 | 18.1 | UNSTABLE |
| bigC | G | R2mA | S4pi | 4.291e+05 | -0.5 | -0.5 | inf | UNSTABLE |
| bigC | G | R200uA | S4pi |  |  |  |  | sim-fail |
| bigC | G | R20uA | S4pi |  |  |  |  | sim-fail |
| leadlag | P | R20mA | S0 |  |  |  |  | sim-fail |
| leadlag | P | R2mA | S0 |  |  |  |  | sim-fail |
| leadlag | P | R200uA | S0 |  |  |  |  | sim-fail |
| leadlag | P | R20uA | S0 |  |  |  |  | sim-fail |
| leadlag | P | R20mA | S1 | 87.4 | 4.3 | 4.3 | 114.1 | UNSTABLE |
| leadlag | P | R2mA | S1 | 87.4 | 4.3 | 4.3 | 103.4 | UNSTABLE |
| leadlag | P | R200uA | S1 | 87.4 | 4.3 | 4.3 | 85.8 | UNSTABLE |
| leadlag | P | R20uA | S1 | 87.4 | 4.3 | 4.3 | 67.2 | UNSTABLE |
| leadlag | P | R20mA | S2 | 28.75 | 4.5 | 4.5 | 142.2 | UNSTABLE |
| leadlag | P | R2mA | S2 | 28.75 | 4.5 | 4.5 | 132.9 | UNSTABLE |
| leadlag | P | R200uA | S2 | 28.75 | 4.5 | 4.5 | 106.7 | UNSTABLE |
| leadlag | P | R20uA | S2 | 28.75 | 4.5 | 4.5 | 86.7 | UNSTABLE |
| leadlag | P | R20mA | S3 | 9.054 | 11.2 | 11.2 | 142.7 | UNSTABLE |
| leadlag | P | R2mA | S3 | 9.054 | 11.2 | 11.2 | 136.5 | UNSTABLE |
| leadlag | P | R200uA | S3 | 9.054 | 11.2 | 11.2 | 118.2 | UNSTABLE |
| leadlag | P | R20uA | S3 | 9.054 | 11.2 | 11.2 | 98.7 | UNSTABLE |
| leadlag | P | R20mA | S4 | 2.64 | 33.6 | 33.6 | 142.7 | marginal |
| leadlag | P | R2mA | S4 | 2.64 | 33.6 | 33.6 | 136.5 | marginal |
| leadlag | P | R200uA | S4 | 2.64 | 33.6 | 33.6 | 118.2 | marginal |
| leadlag | P | R20uA | S4 | 2.64 | 33.6 | 33.6 | 98.7 | marginal |
| leadlag | P | R20mA | S1pi |  |  |  |  | sim-fail |
| leadlag | P | R2mA | S1pi |  |  |  |  | sim-fail |
| leadlag | P | R200uA | S1pi |  |  |  |  | sim-fail |
| leadlag | P | R20uA | S1pi |  |  |  |  | sim-fail |
| leadlag | P | R20mA | S2pi |  |  |  |  | sim-fail |
| leadlag | P | R2mA | S2pi |  |  |  |  | sim-fail |
| leadlag | P | R200uA | S2pi |  |  |  |  | sim-fail |
| leadlag | P | R20uA | S2pi |  |  |  |  | sim-fail |
| leadlag | P | R20mA | S3pi |  |  |  |  | sim-fail |
| leadlag | P | R2mA | S3pi |  |  |  |  | sim-fail |
| leadlag | P | R200uA | S3pi |  |  |  |  | sim-fail |
| leadlag | P | R20uA | S3pi |  |  |  |  | sim-fail |
| leadlag | P | R20mA | S4pi |  |  |  |  | sim-fail |
| leadlag | P | R2mA | S4pi |  |  |  |  | sim-fail |
| leadlag | P | R200uA | S4pi |  |  |  |  | sim-fail |
| leadlag | P | R20uA | S4pi |  |  |  |  | sim-fail |
| leadlag | G | R20mA | S0 |  |  |  |  | sim-fail |
| leadlag | G | R2mA | S0 |  |  |  |  | sim-fail |
| leadlag | G | R200uA | S0 | 7.254e+04 | 32.6 | 32.6 | 27.6 | marginal |
| leadlag | G | R20uA | S0 | 2.744e+05 | 9.7 | 9.7 | 5.9 | UNSTABLE |
| leadlag | G | R20mA | S1 | 144.5 | 90.4 | 90.4 | 85.4 | OK |
| leadlag | G | R2mA | S1 | 1443 | 87.5 | 87.5 | 65.5 | OK |
| leadlag | G | R200uA | S1 | 1.333e+04 | 67.2 | 67.2 | 45.6 | OK |
| leadlag | G | R20uA | S1 | 6.417e+04 | 24.7 | 24.7 | 21.8 | UNSTABLE |
| leadlag | G | R20mA | S2 | 15.58 | 95.8 | 95.8 | 126.8 | OK |
| leadlag | G | R2mA | S2 | 156.7 | 90.3 | 90.3 | 111.3 | OK |
| leadlag | G | R200uA | S2 | 1565 | 87.3 | 87.3 | 91.9 | OK |
| leadlag | G | R20uA | S2 | 1.429e+04 | 66.3 | 66.3 | 69.4 | OK |
| leadlag | G | R20mA | S3 | nan | nan | nan | nan | UNSTABLE |
| leadlag | G | R2mA | S3 | 15.71 | 95.7 | 95.7 | 113.4 | OK |
| leadlag | G | R200uA | S3 | 158.1 | 90.4 | 90.4 | 94.4 | OK |
| leadlag | G | R20uA | S3 | 1579 | 88.5 | 88.5 | 72.8 | OK |
| leadlag | G | R20mA | S4 | nan | nan | nan | nan | UNSTABLE |
| leadlag | G | R2mA | S4 | nan | nan | nan | nan | UNSTABLE |
| leadlag | G | R200uA | S4 | 15.73 | 95.9 | 95.9 | 94.4 | OK |
| leadlag | G | R20uA | S4 | 158.2 | 91.6 | 91.6 | 72.8 | OK |
| leadlag | G | R20mA | S1pi |  |  |  |  | sim-fail |
| leadlag | G | R2mA | S1pi |  |  |  |  | sim-fail |
| leadlag | G | R200uA | S1pi | 5.796e+04 | 40.9 | 40.9 | 29.9 | marginal |
| leadlag | G | R20uA | S1pi | 2.132e+05 | 11.9 | 11.9 | 8.3 | UNSTABLE |
| leadlag | G | R20mA | S2pi |  |  |  |  | sim-fail |
| leadlag | G | R2mA | S2pi | 8030 | 120.0 | 120.0 | 51.0 | OK |
| leadlag | G | R200uA | S2pi | 5.76e+04 | 41.5 | 41.5 | 30.1 | marginal |
| leadlag | G | R20uA | S2pi | 2.117e+05 | 12.0 | 12.0 | 8.4 | UNSTABLE |
| leadlag | G | R20mA | S3pi |  |  |  |  | sim-fail |
| leadlag | G | R2mA | S3pi | 8053 | 120.3 | 120.3 | 51.0 | OK |
| leadlag | G | R200uA | S3pi | 5.756e+04 | 41.6 | 41.6 | 30.1 | marginal |
| leadlag | G | R20uA | S3pi | 2.115e+05 | 12.1 | 12.1 | 8.4 | UNSTABLE |
| leadlag | G | R20mA | S4pi |  |  |  |  | sim-fail |
| leadlag | G | R2mA | S4pi | 8055 | 120.4 | 120.4 | 51.0 | OK |
| leadlag | G | R200uA | S4pi | 5.756e+04 | 41.6 | 41.6 | 30.1 | marginal |
| leadlag | G | R20uA | S4pi | 2.115e+05 | 12.1 | 12.1 | 8.4 | UNSTABLE |

## Fastest stable setting per case (highest f_c with PM_min >= 45 deg, GM >= 6 dB)

| cell | mode | range | comp | f_c [Hz] | PM |
|---|---|---|---|---|---|
| bigC | G | R200uA | S3 | 3.442e+04 | 56.3 |
| bigC | G | R20mA | S2 | 5990 | 79.7 |
| bigC | G | R20uA | S3 | 6.084e+04 | 45.1 |
| bigC | G | R2mA | S3 | 6052 | 83.7 |
| bigC | P | R200uA | S4 | 4.316 | 55.8 |
| bigC | P | R20mA | S4 | 4.316 | 55.8 |
| bigC | P | R20uA | S4 | 4.316 | 55.8 |
| bigC | P | R2mA | S4 | 4.316 | 55.8 |
| dummy | G | R200uA | S1 | 1.227e+04 | 68.8 |
| dummy | G | R20mA | S1 | 131.5 | 89.8 |
| dummy | G | R20uA | S2 | 1.317e+04 | 67.9 |
| dummy | G | R2mA | S1 | 1314 | 87.6 |
| dummy | P | R200uA | S0 | 5.253e+04 | 97.3 |
| dummy | P | R20mA | S0 | 5.259e+04 | 97.3 |
| dummy | P | R20uA | S0 | 1.343e+04 | 128.8 |
| dummy | P | R2mA | S0 | 5.258e+04 | 97.3 |
| leadlag | G | R200uA | S1 | 1.333e+04 | 67.2 |
| leadlag | G | R20mA | S1 | 144.5 | 90.4 |
| leadlag | G | R20uA | S2 | 1.429e+04 | 66.3 |
| leadlag | G | R2mA | S4pi | 8055 | 120.4 |
| leadlag | P | R200uA | **none** | - | - |
| leadlag | P | R20mA | **none** | - | - |
| leadlag | P | R20uA | **none** | - | - |
| leadlag | P | R2mA | **none** | - | - |
| liquid | G | R200uA | S3 | 2.586e+04 | 63.4 |
| liquid | G | R20mA | S1 | 2.554e+04 | 51.8 |
| liquid | G | R20uA | S3 | 5.708e+04 | 46.1 |
| liquid | G | R2mA | S2 | 2.68e+04 | 51.3 |
| liquid | P | R200uA | S3 | 50.47 | 84.2 |
| liquid | P | R20mA | S4pi | 4803 | 134.4 |
| liquid | P | R20uA | S3 | 50.51 | 84.2 |
| liquid | P | R2mA | S2 | 369.1 | 58.4 |
| ssb | G | R200uA | S2 | 7550 | 77.5 |
| ssb | G | R20mA | S1 | 709.8 | 95.0 |
| ssb | G | R20uA | S3 | 7632 | 82.3 |
| ssb | G | R2mA | S1pi | 3.72e+04 | 55.1 |
| ssb | P | R200uA | S1 | 2354 | 79.3 |
| ssb | P | R20mA | S3pi | 1.251e+04 | 83.5 |
| ssb | P | R20uA | S2 | 286.8 | 75.8 |
| ssb | P | R2mA | S3pi | 1.251e+04 | 83.5 |
| ssb_hiR | G | R200uA | S1pi | 3.654e+04 | 54.9 |
| ssb_hiR | G | R20mA | S1 | 17.83 | 127.7 |
| ssb_hiR | G | R20uA | S2 | 7565 | 76.5 |
| ssb_hiR | G | R2mA | S1 | 717.3 | 94.9 |
| ssb_hiR | P | R200uA | S3pi | 1.243e+04 | 82.6 |
| ssb_hiR | P | R20mA | S3pi | 1.243e+04 | 82.6 |
| ssb_hiR | P | R20uA | S1 | 2376 | 78.9 |
| ssb_hiR | P | R2mA | S3pi | 1.243e+04 | 82.6 |

Cells: dummy: Rce=1000, Ru=0.001, Rct=10000, Cdl=1e-15, Rre=0.001, Cre=2e-11 (on-board dummy cell 1k/10k); liquid: Rce=10, Ru=10, Rct=1000, Cdl=1e-05, Rre=1000, Cre=5e-11 (aqueous/organic lab cell); ssb: Rce=1000, Ru=1000, Rct=10000, Cdl=1e-06, Rre=100000, Cre=1e-10 (all-solid-state, pellet Li-In ref); ssb_hiR: Rce=10000, Ru=10000, Rct=100000, Cdl=1e-07, Rre=100000, Cre=1e-10 (solid electrolyte, cold / thin film); bigC: Rce=1, Ru=0.5, Rct=1e+06, Cdl=0.001, Rre=10, Cre=5e-11 (large capacitance (coin cell, EDLC)); leadlag: Rce=10000, Ru=10, Rct=100000, Cdl=1e-05, Rre=10000, Cre=1e-10 (high Rce / low Ru (worst cell pole))

# Loop stability (TI PSpice models)

Comp settings: S0 = 4.7 pF only; S1..S4 = +100 pF / 1 nF / 10 nF / 100 nF (TMUX6112 switched); suffix pi = 1.5 MOhm PI zero resistor in series with the switched cap.
Criterion: minimum phase margin over all 0 dB crossings >= 45 deg and gain margin >= 6 dB.

| cell | mode | range | comp | f_c [Hz] | PM [deg] | PM_min [deg] | GM [dB] | verdict |
|---|---|---|---|---|---|---|---|---|
| dummy | P | R20mA | S0 | 5.265e+04 | 96.8 | 96.8 | 26.3 | OK |
| dummy | P | R2mA | S0 | 5.264e+04 | 96.8 | 96.8 | 26.3 | OK |
| dummy | P | R200uA | S0 | 5.259e+04 | 96.7 | 96.7 | 26.3 | OK |
| dummy | P | R20uA | S0 | 5.208e+04 | 96.3 | 96.3 | 26.4 | OK |
| dummy | P | R20mA | S1 | 4363 | 90.0 | 90.0 | 50.7 | OK |
| dummy | P | R2mA | S1 | 4363 | 90.0 | 90.0 | 50.7 | OK |
| dummy | P | R200uA | S1 | 4363 | 90.0 | 90.0 | 50.7 | OK |
| dummy | P | R20uA | S1 | 4362 | 89.9 | 89.9 | 50.8 | OK |
| dummy | P | R20mA | S2 | 473.3 | 90.0 | 90.0 | 56.5 | OK |
| dummy | P | R2mA | S2 | 473.3 | 90.0 | 90.0 | 56.5 | OK |
| dummy | P | R200uA | S2 | 473.3 | 90.0 | 90.0 | 56.5 | OK |
| dummy | P | R20uA | S2 | 473.3 | 90.0 | 90.0 | 56.5 | OK |
| dummy | P | R20mA | S3 | 47.74 | 90.0 | 90.0 | 56.8 | OK |
| dummy | P | R2mA | S3 | 47.74 | 90.0 | 90.0 | 56.8 | OK |
| dummy | P | R200uA | S3 | 47.74 | 90.0 | 90.0 | 56.9 | OK |
| dummy | P | R20uA | S3 | 47.74 | 90.0 | 90.0 | 56.9 | OK |
| dummy | P | R20mA | S4 | 4.778 | 90.0 | 90.0 | 56.9 | OK |
| dummy | P | R2mA | S4 | 4.778 | 90.0 | 90.0 | 56.9 | OK |
| dummy | P | R200uA | S4 | 4.778 | 90.0 | 90.0 | 56.9 | OK |
| dummy | P | R20uA | S4 | 4.778 | 90.0 | 90.0 | 56.1 | OK |
| dummy | P | R20mA | S1pi | 3.482e+04 | 104.8 | 104.8 | 30.7 | OK |
| dummy | P | R2mA | S1pi | 3.482e+04 | 104.8 | 104.8 | 30.7 | OK |
| dummy | P | R200uA | S1pi | 3.479e+04 | 104.8 | 104.8 | 30.7 | OK |
| dummy | P | R20uA | S1pi | 3.454e+04 | 104.5 | 104.5 | 30.9 | OK |
| dummy | P | R20mA | S2pi | 3.449e+04 | 105.7 | 105.7 | 30.8 | OK |
| dummy | P | R2mA | S2pi | 3.449e+04 | 105.7 | 105.7 | 30.8 | OK |
| dummy | P | R200uA | S2pi | 3.446e+04 | 105.7 | 105.7 | 30.9 | OK |
| dummy | P | R20uA | S2pi | 3.421e+04 | 105.4 | 105.4 | 31.0 | OK |
| dummy | P | R20mA | S3pi | 3.446e+04 | 105.8 | 105.8 | 30.9 | OK |
| dummy | P | R2mA | S3pi | 3.445e+04 | 105.8 | 105.8 | 30.9 | OK |
| dummy | P | R200uA | S3pi | 3.443e+04 | 105.7 | 105.7 | 30.9 | OK |
| dummy | P | R20uA | S3pi | 3.418e+04 | 105.5 | 105.5 | 31.0 | OK |
| dummy | P | R20mA | S4pi | 3.445e+04 | 105.8 | 105.8 | 30.9 | OK |
| dummy | P | R2mA | S4pi | 3.445e+04 | 105.8 | 105.8 | 30.9 | OK |
| dummy | P | R200uA | S4pi | 3.443e+04 | 105.8 | 105.8 | 30.9 | OK |
| dummy | P | R20uA | S4pi | 3.418e+04 | 105.5 | 105.5 | 31.0 | OK |
| dummy | G | R20mA | S0 | 1510 | 87.4 | 87.4 | 51.7 | OK |
| dummy | G | R2mA | S0 | 1.391e+04 | 68.3 | 68.3 | 41.0 | OK |
| dummy | G | R200uA | S0 | 6.877e+04 | 32.3 | 32.3 | 23.3 | marginal |
| dummy | G | R20uA | S0 | 2.663e+05 | 5.5 | 5.5 | 2.6 | UNSTABLE |
| dummy | G | R20mA | S1 | 131.5 | 89.8 | 89.8 | 71.7 | OK |
| dummy | G | R2mA | S1 | 1314 | 87.6 | 87.6 | 60.5 | OK |
| dummy | G | R200uA | S1 | 1.227e+04 | 68.7 | 68.7 | 42.2 | OK |
| dummy | G | R20uA | S1 | 6.097e+04 | 25.6 | 25.6 | 20.4 | UNSTABLE |
| dummy | G | R20mA | S2 | 14.27 | 90.0 | 90.0 | 96.6 | OK |
| dummy | G | R2mA | S2 | 142.7 | 89.8 | 89.8 | 91.4 | OK |
| dummy | G | R200uA | S2 | 1425 | 87.5 | 87.5 | 80.0 | OK |
| dummy | G | R20uA | S2 | 1.317e+04 | 67.9 | 67.9 | 58.7 | OK |
| dummy | G | R20mA | S3 | 1.439 | 90.0 | 90.0 | 97.0 | OK |
| dummy | G | R2mA | S3 | 14.39 | 90.0 | 90.0 | 94.0 | OK |
| dummy | G | R200uA | S3 | 143.9 | 89.9 | 89.9 | 83.7 | OK |
| dummy | G | R20uA | S3 | 1438 | 88.6 | 88.6 | 64.7 | OK |
| dummy | G | R20mA | S4 | nan | nan | nan | nan | UNSTABLE |
| dummy | G | R2mA | S4 | 1.44 | 90.0 | 90.0 | 94.1 | OK |
| dummy | G | R200uA | S4 | 14.4 | 90.1 | 90.1 | 84.1 | OK |
| dummy | G | R20uA | S4 | 144 | 91.0 | 91.0 | 65.4 | OK |
| dummy | G | R20mA | S1pi | 132.6 | 96.3 | 96.3 | 55.0 | OK |
| dummy | G | R2mA | S1pi | 6546 | 121.6 | 121.6 | 44.4 | OK |
| dummy | G | R200uA | S1pi | 5.485e+04 | 41.7 | 41.7 | 26.6 | marginal |
| dummy | G | R20uA | S1pi | 2.054e+05 | 9.8 | 9.8 | 4.9 | UNSTABLE |
| dummy | G | R20mA | S2pi | 14.4 | 97.6 | 97.6 | 55.1 | OK |
| dummy | G | R2mA | S2pi | 6711 | 126.9 | 126.9 | 44.5 | OK |
| dummy | G | R200uA | S2pi | 5.451e+04 | 42.4 | 42.4 | 26.7 | marginal |
| dummy | G | R20uA | S2pi | 2.039e+05 | 10.0 | 10.0 | 5.1 | UNSTABLE |
| dummy | G | R20mA | S3pi | 1.452 | 97.8 | 97.8 | 55.1 | OK |
| dummy | G | R2mA | S3pi | 6741 | 127.4 | 127.4 | 44.5 | OK |
| dummy | G | R200uA | S3pi | 5.447e+04 | 42.4 | 42.4 | 26.7 | marginal |
| dummy | G | R20uA | S3pi | 2.038e+05 | 10.0 | 10.0 | 5.1 | UNSTABLE |
| dummy | G | R20mA | S4pi | nan | nan | nan | nan | UNSTABLE |
| dummy | G | R2mA | S4pi | 6744 | 127.4 | 127.4 | 44.5 | OK |
| dummy | G | R200uA | S4pi | 5.447e+04 | 42.4 | 42.4 | 26.7 | marginal |
| dummy | G | R20uA | S4pi | 2.038e+05 | 10.0 | 10.0 | 5.1 | UNSTABLE |
| liquid | P | R20mA | S0 | 7613 | 79.9 | 79.9 | 38.0 | OK |
| liquid | P | R2mA | S0 | 7607 | 79.6 | 79.6 | 37.7 | OK |
| liquid | P | R200uA | S0 | 7540 | 77.2 | 77.2 | 36.4 | OK |
| liquid | P | R20uA | S0 | 6682 | 57.5 | 57.5 | 32.3 | OK |
| liquid | P | R20mA | S1 | 1475 | 56.0 | 56.0 | 59.3 | OK |
| liquid | P | R2mA | S1 | 1475 | 55.9 | 55.9 | 59.3 | OK |
| liquid | P | R200uA | S1 | 1478 | 55.2 | 55.2 | 58.3 | OK |
| liquid | P | R20uA | S1 | 1490 | 47.6 | 47.6 | 55.7 | OK |
| liquid | P | R20mA | S2 | 368.3 | 58.3 | 58.3 | 72.6 | OK |
| liquid | P | R2mA | S2 | 368.3 | 58.3 | 58.3 | 72.5 | OK |
| liquid | P | R200uA | S2 | 368.8 | 58.1 | 58.1 | 71.9 | OK |
| liquid | P | R20uA | S2 | 373.1 | 56.8 | 56.8 | 69.8 | OK |
| liquid | P | R20mA | S3 | 50.47 | 84.2 | 84.2 | 72.5 | OK |
| liquid | P | R2mA | S3 | 50.47 | 84.2 | 84.2 | 72.3 | OK |
| liquid | P | R200uA | S3 | 50.47 | 84.2 | 84.2 | 71.3 | OK |
| liquid | P | R20uA | S3 | 50.5 | 84.1 | 84.1 | 68.7 | OK |
| liquid | P | R20mA | S4 | 5.094 | 89.4 | 89.4 | 72.5 | OK |
| liquid | P | R2mA | S4 | 5.094 | 89.4 | 89.4 | 72.3 | OK |
| liquid | P | R200uA | S4 | 5.094 | 89.4 | 89.4 | 71.4 | OK |
| liquid | P | R20uA | S4 | 5.094 | 89.4 | 89.4 | 68.8 | OK |
| liquid | P | R20mA | S1pi | 3491 | 113.8 | 113.8 | 40.8 | OK |
| liquid | P | R2mA | S1pi | 3488 | 113.7 | 113.7 | 40.8 | OK |
| liquid | P | R200uA | S1pi | 3455 | 111.9 | 111.9 | 39.6 | OK |
| liquid | P | R20uA | S1pi | 3040 | 96.8 | 96.8 | 36.1 | OK |
| liquid | P | R20mA | S2pi | 3715 | 125.2 | 125.2 | 40.9 | OK |
| liquid | P | R2mA | S2pi | 3710 | 125.1 | 125.1 | 40.9 | OK |
| liquid | P | R200uA | S2pi | 3659 | 123.4 | 123.4 | 39.7 | OK |
| liquid | P | R20uA | S2pi | 3106 | 110.3 | 110.3 | 36.2 | OK |
| liquid | P | R20mA | S3pi | 3767 | 126.2 | 126.2 | 40.9 | OK |
| liquid | P | R2mA | S3pi | 3762 | 126.1 | 126.1 | 40.9 | OK |
| liquid | P | R200uA | S3pi | 3708 | 124.4 | 124.4 | 39.7 | OK |
| liquid | P | R20uA | S3pi | 3136 | 111.6 | 111.6 | 36.2 | OK |
| liquid | P | R20mA | S4pi | 3772 | 126.3 | 126.3 | 40.9 | OK |
| liquid | P | R2mA | S4pi | 3767 | 126.2 | 126.2 | 40.9 | OK |
| liquid | P | R200uA | S4pi | 3714 | 124.5 | 124.5 | 39.7 | OK |
| liquid | P | R20uA | S4pi | 3140 | 111.7 | 111.7 | 36.2 | OK |
| liquid | G | R20mA | S0 | 9.228e+04 | 14.9 | 14.9 | 6.3 | UNSTABLE |
| liquid | G | R2mA | S0 | 3.113e+05 | -13.7 | -13.7 | inf | UNSTABLE |
| liquid | G | R200uA | S0 | 8.301e+05 | -47.9 | -47.9 | inf | UNSTABLE |
| liquid | G | R20uA | S0 | 1.577e+06 | -82.9 | -82.9 | inf | UNSTABLE |
| liquid | G | R20mA | S1 | 2.472e+04 | 49.6 | 49.6 | 20.5 | OK |
| liquid | G | R2mA | S1 | 9.594e+04 | 8.5 | 8.5 | 4.5 | UNSTABLE |
| liquid | G | R200uA | S1 | 2.645e+05 | -17.0 | -17.0 | inf | UNSTABLE |
| liquid | G | R20uA | S1 | 4.608e+05 | -25.8 | -25.8 | inf | UNSTABLE |
| liquid | G | R20mA | S2 | 3490 | 89.3 | 89.3 | 43.6 | OK |
| liquid | G | R2mA | S2 | 2.67e+04 | 48.9 | 48.9 | 32.7 | OK |
| liquid | G | R200uA | S2 | 8.973e+04 | 13.3 | 13.3 | 19.6 | UNSTABLE |
| liquid | G | R20uA | S2 | 1.6e+05 | 4.3 | 4.3 | 25.2 | UNSTABLE |
| liquid | G | R20mA | S3 | 46.9 | 154.1 | 154.1 | 56.0 | OK |
| liquid | G | R2mA | S3 | 3544 | 91.8 | 91.8 | 52.6 | OK |
| liquid | G | R200uA | S3 | 2.59e+04 | 61.5 | 61.5 | 44.8 | OK |
| liquid | G | R20uA | S3 | 5.796e+04 | 43.6 | 43.6 | 37.2 | marginal |
| liquid | G | R20mA | S4 | 1.527 | 95.3 | 95.3 | 56.1 | OK |
| liquid | G | R2mA | S4 | 47.27 | 154.5 | 154.5 | 52.9 | OK |
| liquid | G | R200uA | S4 | 4171 | 116.6 | 116.6 | 45.4 | OK |
| liquid | G | R20uA | S4 | 3.833e+04 | 87.6 | 87.6 | 37.2 | OK |
| liquid | G | R20mA | S1pi | 7.894e+04 | 20.8 | 20.8 | 7.9 | UNSTABLE |
| liquid | G | R2mA | S1pi | 2.647e+05 | -10.6 | -10.6 | inf | UNSTABLE |
| liquid | G | R200uA | S1pi | 6.983e+05 | -42.5 | -42.5 | inf | UNSTABLE |
| liquid | G | R20uA | S1pi | 1.294e+06 | -67.4 | -67.4 | inf | UNSTABLE |
| liquid | G | R20mA | S2pi | 7.857e+04 | 21.1 | 21.1 | 8.0 | UNSTABLE |
| liquid | G | R2mA | S2pi | 2.634e+05 | -10.5 | -10.5 | inf | UNSTABLE |
| liquid | G | R200uA | S2pi | 6.947e+05 | -42.4 | -42.4 | inf | UNSTABLE |
| liquid | G | R20uA | S2pi | 1.286e+06 | -67.0 | -67.0 | inf | UNSTABLE |
| liquid | G | R20mA | S3pi | 7.853e+04 | 21.1 | 21.1 | 8.0 | UNSTABLE |
| liquid | G | R2mA | S3pi | 2.633e+05 | -10.5 | -10.5 | inf | UNSTABLE |
| liquid | G | R200uA | S3pi | 6.944e+05 | -42.3 | -42.3 | inf | UNSTABLE |
| liquid | G | R20uA | S3pi | 1.285e+06 | -67.0 | -67.0 | inf | UNSTABLE |
| liquid | G | R20mA | S4pi | 7.853e+04 | 21.1 | 21.1 | 8.0 | UNSTABLE |
| liquid | G | R2mA | S4pi | 2.633e+05 | -10.5 | -10.5 | inf | UNSTABLE |
| liquid | G | R200uA | S4pi | 6.943e+05 | -42.3 | -42.3 | inf | UNSTABLE |
| liquid | G | R20uA | S4pi | 1.285e+06 | -67.0 | -67.0 | inf | UNSTABLE |
| ssb | P | R20mA | S0 | 1.734e+04 | 42.0 | 42.0 | 43.4 | marginal |
| ssb | P | R2mA | S0 | 1.735e+04 | 42.0 | 42.0 | 43.4 | marginal |
| ssb | P | R200uA | S0 | 1.741e+04 | 41.5 | 41.5 | 37.0 | marginal |
| ssb | P | R20uA | S0 | 1.804e+04 | 36.8 | 36.8 | 15.9 | marginal |
| ssb | P | R20mA | S1 | 2347 | 78.8 | 78.8 | 61.2 | OK |
| ssb | P | R2mA | S1 | 2347 | 78.8 | 78.8 | 60.3 | OK |
| ssb | P | R200uA | S1 | 2347 | 78.7 | 78.7 | 50.7 | OK |
| ssb | P | R20uA | S1 | 2351 | 78.4 | 78.4 | 34.0 | OK |
| ssb | P | R20mA | S2 | 286.8 | 75.7 | 75.7 | 93.4 | OK |
| ssb | P | R2mA | S2 | 286.8 | 75.7 | 75.7 | 93.1 | OK |
| ssb | P | R200uA | S2 | 286.8 | 75.7 | 75.7 | 88.5 | OK |
| ssb | P | R20uA | S2 | 286.8 | 75.7 | 75.7 | 55.0 | OK |
| ssb | P | R20mA | S3 | 44.9 | 78.8 | 78.8 | 94.6 | OK |
| ssb | P | R2mA | S3 | 44.9 | 78.8 | 78.8 | 94.3 | OK |
| ssb | P | R200uA | S3 | 44.9 | 78.8 | 78.8 | 92.2 | OK |
| ssb | P | R20uA | S3 | 44.9 | 78.8 | 78.8 | 83.0 | OK |
| ssb | P | R20mA | S4 | 4.814 | 88.7 | 88.7 | 94.5 | OK |
| ssb | P | R2mA | S4 | 4.814 | 88.7 | 88.7 | 94.4 | OK |
| ssb | P | R200uA | S4 | 4.814 | 88.7 | 88.7 | 92.3 | OK |
| ssb | P | R20uA | S4 | 4.814 | 88.7 | 88.7 | 82.7 | OK |
| ssb | P | R20mA | S1pi | 1.212e+04 | 80.0 | 80.0 | 46.8 | OK |
| ssb | P | R2mA | S1pi | 1.212e+04 | 79.9 | 79.9 | 46.0 | OK |
| ssb | P | R200uA | S1pi | 1.215e+04 | 79.6 | 79.6 | 39.2 | OK |
| ssb | P | R20uA | S1pi | 1.25e+04 | 76.1 | 76.1 | 20.7 | OK |
| ssb | P | R20mA | S2pi | 1.215e+04 | 82.6 | 82.6 | 47.0 | OK |
| ssb | P | R2mA | S2pi | 1.215e+04 | 82.6 | 82.6 | 46.1 | OK |
| ssb | P | R200uA | S2pi | 1.218e+04 | 82.2 | 82.2 | 39.3 | OK |
| ssb | P | R20uA | S2pi | 1.252e+04 | 78.6 | 78.6 | 20.8 | OK |
| ssb | P | R20mA | S3pi | 1.215e+04 | 82.9 | 82.9 | 47.0 | OK |
| ssb | P | R2mA | S3pi | 1.216e+04 | 82.8 | 82.8 | 46.2 | OK |
| ssb | P | R200uA | S3pi | 1.219e+04 | 82.5 | 82.5 | 39.3 | OK |
| ssb | P | R20uA | S3pi | 1.253e+04 | 78.9 | 78.9 | 20.8 | OK |
| ssb | P | R20mA | S4pi | 1.215e+04 | 82.9 | 82.9 | 47.0 | OK |
| ssb | P | R2mA | S4pi | 1.216e+04 | 82.8 | 82.8 | 46.2 | OK |
| ssb | P | R200uA | S4pi | 1.219e+04 | 82.5 | 82.5 | 39.3 | OK |
| ssb | P | R20uA | S4pi | 1.253e+04 | 78.9 | 78.9 | 20.8 | OK |
| ssb | G | R20mA | S0 | 7905 | 77.3 | 77.3 | 37.5 | OK |
| ssb | G | R2mA | S0 | 4.729e+04 | 39.9 | 39.9 | 27.2 | marginal |
| ssb | G | R200uA | S0 | 1.848e+05 | 17.5 | 17.5 | 10.6 | UNSTABLE |
| ssb | G | R20uA | S0 | 6.478e+05 | -24.2 | -24.2 | inf | UNSTABLE |
| ssb | G | R20mA | S1 | 709.1 | 95.0 | 95.0 | 58.3 | OK |
| ssb | G | R2mA | S1 | 6982 | 78.1 | 78.1 | 47.6 | OK |
| ssb | G | R200uA | S1 | 4.263e+04 | 36.1 | 36.1 | 29.5 | marginal |
| ssb | G | R20uA | S1 | 1.459e+05 | 7.5 | 7.5 | 7.2 | UNSTABLE |
| ssb | G | R20mA | S2 | 21.35 | 130.5 | 130.5 | 81.7 | OK |
| ssb | G | R2mA | S2 | 771 | 94.4 | 94.4 | 77.3 | OK |
| ssb | G | R200uA | S2 | 7549 | 77.5 | 77.5 | 66.9 | OK |
| ssb | G | R20uA | S2 | 4.371e+04 | 36.2 | 36.2 | 47.4 | marginal |
| ssb | G | R20mA | S3 | 1.324 | 94.0 | 94.0 | 81.7 | OK |
| ssb | G | R2mA | S3 | 21.81 | 130.9 | 130.9 | 79.2 | OK |
| ssb | G | R200uA | S3 | 777.8 | 95.0 | 95.0 | 70.1 | OK |
| ssb | G | R20uA | S3 | 7634 | 82.3 | 82.3 | 52.6 | OK |
| ssb | G | R20mA | S4 | nan | nan | nan | nan | UNSTABLE |
| ssb | G | R2mA | S4 | 1.325 | 94.0 | 94.0 | 79.1 | OK |
| ssb | G | R200uA | S4 | 21.86 | 131.1 | 131.1 | 70.1 | OK |
| ssb | G | R20uA | S4 | 784.1 | 100.9 | 100.9 | 53.2 | OK |
| ssb | G | R20mA | S1pi | 980.4 | 129.9 | 129.9 | 41.1 | OK |
| ssb | G | R2mA | S1pi | 3.709e+04 | 54.8 | 54.8 | 30.6 | OK |
| ssb | G | R200uA | S1pi | 1.448e+05 | 20.2 | 20.2 | 13.9 | UNSTABLE |
| ssb | G | R20uA | S1pi | 4.95e+05 | -13.9 | -13.9 | inf | UNSTABLE |
| ssb | G | R20mA | S2pi | 22.58 | 143.2 | 143.2 | 41.2 | OK |
| ssb | G | R2mA | S2pi | 3.687e+04 | 55.7 | 55.7 | 30.7 | OK |
| ssb | G | R200uA | S2pi | 1.438e+05 | 20.5 | 20.5 | 14.0 | UNSTABLE |
| ssb | G | R20uA | S2pi | 4.913e+05 | -13.6 | -13.6 | inf | UNSTABLE |
| ssb | G | R20mA | S3pi | 1.334 | 101.1 | 101.1 | 41.2 | OK |
| ssb | G | R2mA | S3pi | 3.684e+04 | 55.8 | 55.8 | 30.7 | OK |
| ssb | G | R200uA | S3pi | 1.437e+05 | 20.5 | 20.5 | 14.0 | UNSTABLE |
| ssb | G | R20uA | S3pi | 4.909e+05 | -13.5 | -13.5 | inf | UNSTABLE |
| ssb | G | R20mA | S4pi | nan | nan | nan | nan | UNSTABLE |
| ssb | G | R2mA | S4pi | 3.684e+04 | 55.8 | 55.8 | 30.7 | OK |
| ssb | G | R200uA | S4pi | 1.437e+05 | 20.5 | 20.5 | 14.0 | UNSTABLE |
| ssb | G | R20uA | S4pi | 4.909e+05 | -13.5 | -13.5 | inf | UNSTABLE |
| ssb_hiR | P | R20mA | S0 | 1.731e+04 | 40.9 | 40.9 | 48.0 | marginal |
| ssb_hiR | P | R2mA | S0 | 1.731e+04 | 40.9 | 40.9 | 48.0 | marginal |
| ssb_hiR | P | R200uA | S0 | 1.732e+04 | 40.9 | 40.9 | 47.0 | marginal |
| ssb_hiR | P | R20uA | S0 | 1.738e+04 | 40.4 | 40.4 | 37.9 | marginal |
| ssb_hiR | P | R20mA | S1 | 2371 | 78.3 | 78.3 | 65.2 | OK |
| ssb_hiR | P | R2mA | S1 | 2371 | 78.3 | 78.3 | 65.2 | OK |
| ssb_hiR | P | R200uA | S1 | 2371 | 78.3 | 78.3 | 62.2 | OK |
| ssb_hiR | P | R20uA | S1 | 2372 | 78.3 | 78.3 | 51.2 | OK |
| ssb_hiR | P | R20mA | S2 | 289.2 | 75.9 | 75.9 | 105.5 | OK |
| ssb_hiR | P | R2mA | S2 | 289.2 | 75.9 | 75.9 | 105.1 | OK |
| ssb_hiR | P | R200uA | S2 | 289.2 | 75.9 | 75.9 | 103.8 | OK |
| ssb_hiR | P | R20uA | S2 | 289.2 | 75.9 | 75.9 | 88.9 | OK |
| ssb_hiR | P | R20mA | S3 | 45.03 | 79.0 | 79.0 | 107.2 | OK |
| ssb_hiR | P | R2mA | S3 | 45.03 | 79.0 | 79.0 | 107.1 | OK |
| ssb_hiR | P | R200uA | S3 | 45.03 | 79.0 | 79.0 | 106.0 | OK |
| ssb_hiR | P | R20uA | S3 | 45.03 | 79.0 | 79.0 | 99.0 | OK |
| ssb_hiR | P | R20mA | S4 | 4.823 | 88.7 | 88.7 | 107.4 | OK |
| ssb_hiR | P | R2mA | S4 | 4.823 | 88.7 | 88.7 | 107.2 | OK |
| ssb_hiR | P | R200uA | S4 | 4.823 | 88.7 | 88.7 | 106.0 | OK |
| ssb_hiR | P | R20uA | S4 | 4.823 | 88.7 | 88.7 | 99.1 | OK |
| ssb_hiR | P | R20mA | S1pi | 1.21e+04 | 79.0 | 79.0 | 51.4 | OK |
| ssb_hiR | P | R2mA | S1pi | 1.21e+04 | 79.0 | 79.0 | 51.3 | OK |
| ssb_hiR | P | R200uA | S1pi | 1.21e+04 | 79.0 | 79.0 | 49.5 | OK |
| ssb_hiR | P | R20uA | S1pi | 1.213e+04 | 78.7 | 78.7 | 40.0 | OK |
| ssb_hiR | P | R20mA | S2pi | 1.213e+04 | 81.7 | 81.7 | 51.5 | OK |
| ssb_hiR | P | R2mA | S2pi | 1.213e+04 | 81.7 | 81.7 | 51.5 | OK |
| ssb_hiR | P | R200uA | S2pi | 1.213e+04 | 81.7 | 81.7 | 49.6 | OK |
| ssb_hiR | P | R20uA | S2pi | 1.216e+04 | 81.3 | 81.3 | 40.1 | OK |
| ssb_hiR | P | R20mA | S3pi | 1.213e+04 | 82.0 | 82.0 | 51.5 | OK |
| ssb_hiR | P | R2mA | S3pi | 1.213e+04 | 82.0 | 82.0 | 51.5 | OK |
| ssb_hiR | P | R200uA | S3pi | 1.214e+04 | 81.9 | 81.9 | 49.6 | OK |
| ssb_hiR | P | R20uA | S3pi | 1.217e+04 | 81.6 | 81.6 | 40.2 | OK |
| ssb_hiR | P | R20mA | S4pi | 1.213e+04 | 82.0 | 82.0 | 51.5 | OK |
| ssb_hiR | P | R2mA | S4pi | 1.213e+04 | 82.0 | 82.0 | 51.5 | OK |
| ssb_hiR | P | R200uA | S4pi | 1.214e+04 | 82.0 | 82.0 | 49.6 | OK |
| ssb_hiR | P | R20uA | S4pi | 1.217e+04 | 81.6 | 81.6 | 40.2 | OK |
| ssb_hiR | G | R20mA | S0 | 827.3 | 93.9 | 93.9 | 57.6 | OK |
| ssb_hiR | G | R2mA | S0 | 7996 | 76.4 | 76.4 | 48.0 | OK |
| ssb_hiR | G | R200uA | S0 | 4.672e+04 | 39.8 | 39.8 | 30.6 | marginal |
| ssb_hiR | G | R20uA | S0 | 1.832e+05 | 16.6 | 16.6 | 9.9 | UNSTABLE |
| ssb_hiR | G | R20mA | S1 | 17.83 | 127.7 | 127.7 | 78.5 | OK |
| ssb_hiR | G | R2mA | S1 | 717.4 | 94.9 | 94.9 | 67.8 | OK |
| ssb_hiR | G | R200uA | S1 | 7002 | 77.1 | 77.1 | 50.7 | OK |
| ssb_hiR | G | R20uA | S1 | 4.2e+04 | 35.7 | 35.7 | 27.9 | marginal |
| ssb_hiR | G | R20mA | S2 | 1.315 | 94.0 | 94.0 | 101.9 | OK |
| ssb_hiR | G | R2mA | S2 | 21.47 | 130.7 | 130.7 | 97.6 | OK |
| ssb_hiR | G | R200uA | S2 | 779.2 | 94.3 | 94.3 | 87.4 | OK |
| ssb_hiR | G | R20uA | S2 | 7558 | 76.4 | 76.4 | 66.7 | OK |
| ssb_hiR | G | R20mA | S3 | nan | nan | nan | nan | UNSTABLE |
| ssb_hiR | G | R2mA | S3 | 1.326 | 94.0 | 94.0 | 99.2 | OK |
| ssb_hiR | G | R200uA | S3 | 21.93 | 131.0 | 131.0 | 90.0 | OK |
| ssb_hiR | G | R20uA | S3 | 786 | 94.8 | 94.8 | 71.8 | OK |
| ssb_hiR | G | R20mA | S4 | nan | nan | nan | nan | UNSTABLE |
| ssb_hiR | G | R2mA | S4 | nan | nan | nan | nan | UNSTABLE |
| ssb_hiR | G | R200uA | S4 | 1.327 | 94.0 | 94.0 | 90.3 | OK |
| ssb_hiR | G | R20uA | S4 | 21.98 | 131.3 | 131.3 | 71.8 | OK |
| ssb_hiR | G | R20mA | S1pi | 17.84 | 128.5 | 128.5 | 61.3 | OK |
| ssb_hiR | G | R2mA | S1pi | 1002 | 130.2 | 130.2 | 50.7 | OK |
| ssb_hiR | G | R200uA | S1pi | 3.657e+04 | 54.8 | 54.8 | 34.0 | OK |
| ssb_hiR | G | R20uA | S1pi | 1.432e+05 | 19.5 | 19.5 | 12.3 | UNSTABLE |
| ssb_hiR | G | R20mA | S2pi | 1.315 | 94.7 | 94.7 | 61.4 | OK |
| ssb_hiR | G | R2mA | S2pi | 22.74 | 143.5 | 143.5 | 50.8 | OK |
| ssb_hiR | G | R200uA | S2pi | 3.635e+04 | 55.7 | 55.7 | 34.1 | OK |
| ssb_hiR | G | R20uA | S2pi | 1.422e+05 | 19.7 | 19.7 | 12.4 | UNSTABLE |
| ssb_hiR | G | R20mA | S3pi | nan | nan | nan | nan | UNSTABLE |
| ssb_hiR | G | R2mA | S3pi | 1.337 | 101.2 | 101.2 | 50.9 | OK |
| ssb_hiR | G | R200uA | S3pi | 3.633e+04 | 55.8 | 55.8 | 34.1 | OK |
| ssb_hiR | G | R20uA | S3pi | 1.421e+05 | 19.7 | 19.7 | 12.4 | UNSTABLE |
| ssb_hiR | G | R20mA | S4pi | nan | nan | nan | nan | UNSTABLE |
| ssb_hiR | G | R2mA | S4pi | nan | nan | nan | nan | UNSTABLE |
| ssb_hiR | G | R200uA | S4pi | 3.633e+04 | 55.8 | 55.8 | 34.1 | OK |
| ssb_hiR | G | R20uA | S4pi | 1.421e+05 | 19.7 | 19.7 | 12.4 | UNSTABLE |
| bigC | P | R20mA | S0 | 567.7 | 62.0 | 62.0 | 72.8 | OK |
| bigC | P | R2mA | S0 | 567.7 | 62.0 | 62.0 | 72.8 | OK |
| bigC | P | R200uA | S0 | 567.7 | 61.8 | 61.8 | 73.1 | OK |
| bigC | P | R20uA | S0 | 567.2 | 59.2 | 59.2 | 74.3 | OK |
| bigC | P | R20mA | S1 | 175.3 | 31.2 | 31.2 | 94.0 | marginal |
| bigC | P | R2mA | S1 | 175.3 | 31.2 | 31.2 | 94.1 | marginal |
| bigC | P | R200uA | S1 | 175.3 | 31.1 | 31.1 | 94.8 | marginal |
| bigC | P | R20uA | S1 | 175.3 | 29.5 | 29.5 | 97.2 | UNSTABLE |
| bigC | P | R20mA | S2 | 56.69 | 16.4 | 16.4 | 100.2 | UNSTABLE |
| bigC | P | R2mA | S2 | 56.69 | 16.4 | 16.4 | 100.2 | UNSTABLE |
| bigC | P | R200uA | S2 | 56.7 | 16.4 | 16.4 | 100.5 | UNSTABLE |
| bigC | P | R20uA | S2 | 56.72 | 15.9 | 15.9 | 103.2 | UNSTABLE |
| bigC | P | R20mA | S3 | 17.5 | 22.6 | 22.6 | 99.6 | UNSTABLE |
| bigC | P | R2mA | S3 | 17.5 | 22.6 | 22.6 | 99.7 | UNSTABLE |
| bigC | P | R200uA | S3 | 17.5 | 22.6 | 22.6 | 100.9 | UNSTABLE |
| bigC | P | R20uA | S3 | 17.51 | 22.4 | 22.4 | 102.6 | UNSTABLE |
| bigC | P | R20mA | S4 | 4.315 | 55.8 | 55.8 | 99.6 | OK |
| bigC | P | R2mA | S4 | 4.315 | 55.8 | 55.8 | 99.7 | OK |
| bigC | P | R200uA | S4 | 4.315 | 55.8 | 55.8 | 100.9 | OK |
| bigC | P | R20uA | S4 | 4.316 | 55.8 | 55.8 | 102.6 | OK |
| bigC | P | R20mA | S1pi | 176.6 | 39.2 | 39.2 | 76.0 | marginal |
| bigC | P | R2mA | S1pi | 176.6 | 39.2 | 39.2 | 76.0 | marginal |
| bigC | P | R200uA | S1pi | 176.6 | 39.0 | 39.0 | 76.4 | marginal |
| bigC | P | R20uA | S1pi | 176.6 | 37.5 | 37.5 | 78.1 | marginal |
| bigC | P | R20mA | S2pi | 60.98 | 45.9 | 45.9 | 76.0 | OK |
| bigC | P | R2mA | S2pi | 60.98 | 45.9 | 45.9 | 76.1 | OK |
| bigC | P | R200uA | S2pi | 60.98 | 45.9 | 45.9 | 76.5 | OK |
| bigC | P | R20uA | S2pi | 61 | 45.3 | 45.3 | 78.2 | OK |
| bigC | P | R20mA | S3pi | 31.76 | 87.8 | 87.8 | 76.1 | OK |
| bigC | P | R2mA | S3pi | 31.76 | 87.8 | 87.8 | 76.1 | OK |
| bigC | P | R200uA | S3pi | 31.76 | 87.8 | 87.8 | 76.5 | OK |
| bigC | P | R20uA | S3pi | 31.78 | 87.5 | 87.5 | 78.2 | OK |
| bigC | P | R20mA | S4pi | 30.11 | 104.5 | 104.5 | 76.1 | OK |
| bigC | P | R2mA | S4pi | 30.11 | 104.5 | 104.5 | 76.1 | OK |
| bigC | P | R200uA | S4pi | 30.12 | 104.5 | 104.5 | 76.5 | OK |
| bigC | P | R20uA | S4pi | 30.14 | 104.2 | 104.2 | 78.2 | OK |
| bigC | G | R20mA | S0 | 1.096e+05 | 7.1 | 7.1 | 3.1 | UNSTABLE |
| bigC | G | R2mA | S0 | 3.468e+05 | -21.4 | -21.4 | inf | UNSTABLE |
| bigC | G | R200uA | S0 | 8.79e+05 | -52.8 | -52.8 | inf | UNSTABLE |
| bigC | G | R20uA | S0 | 1.626e+06 | -85.3 | -85.3 | inf | UNSTABLE |
| bigC | G | R20mA | S1 | 3.503e+04 | 35.6 | 35.6 | 14.0 | marginal |
| bigC | G | R2mA | S1 | 1.214e+05 | -3.8 | -3.8 | inf | UNSTABLE |
| bigC | G | R200uA | S1 | 3.007e+05 | -26.9 | -26.9 | inf | UNSTABLE |
| bigC | G | R20uA | S1 | 4.779e+05 | -27.7 | -27.7 | inf | UNSTABLE |
| bigC | G | R20mA | S2 | 5930 | 78.7 | 78.7 | 35.0 | OK |
| bigC | G | R2mA | S2 | 3.756e+04 | 35.2 | 35.2 | 21.2 | marginal |
| bigC | G | R200uA | S2 | 1.075e+05 | 5.4 | 5.4 | 6.8 | UNSTABLE |
| bigC | G | R20uA | S2 | 1.677e+05 | 2.8 | 2.8 | 22.8 | UNSTABLE |
| bigC | G | R20mA | S3 | 614 | 89.9 | 89.9 | 54.2 | OK |
| bigC | G | R2mA | S3 | 6045 | 82.8 | 82.8 | 50.1 | OK |
| bigC | G | R200uA | S3 | 3.434e+04 | 52.4 | 52.4 | 43.0 | OK |
| bigC | G | R20uA | S3 | 6.178e+04 | 42.1 | 42.1 | 36.5 | marginal |
| bigC | G | R20mA | S4 | 61.22 | 96.2 | 96.2 | 54.3 | OK |
| bigC | G | R2mA | S4 | 617.8 | 94.6 | 94.6 | 50.8 | OK |
| bigC | G | R200uA | S4 | 9859 | 118.1 | 118.1 | 43.6 | OK |
| bigC | G | R20uA | S4 | 4.245e+04 | 83.6 | 83.6 | 37.2 | OK |
| bigC | G | R20mA | S1pi | 9.638e+04 | 10.9 | 10.9 | 4.1 | UNSTABLE |
| bigC | G | R2mA | S1pi | 3.023e+05 | -20.3 | -20.3 | inf | UNSTABLE |
| bigC | G | R200uA | S1pi | 7.464e+05 | -48.7 | -48.7 | inf | UNSTABLE |
| bigC | G | R20uA | S1pi | 1.333e+06 | -69.1 | -69.1 | inf | UNSTABLE |
| bigC | G | R20mA | S2pi | 9.599e+04 | 11.1 | 11.1 | 4.2 | UNSTABLE |
| bigC | G | R2mA | S2pi | 3.011e+05 | -20.2 | -20.2 | inf | UNSTABLE |
| bigC | G | R200uA | S2pi | 7.428e+05 | -48.6 | -48.6 | inf | UNSTABLE |
| bigC | G | R20uA | S2pi | 1.325e+06 | -68.7 | -68.7 | inf | UNSTABLE |
| bigC | G | R20mA | S3pi | 9.595e+04 | 11.1 | 11.1 | 4.2 | UNSTABLE |
| bigC | G | R2mA | S3pi | 3.009e+05 | -20.2 | -20.2 | inf | UNSTABLE |
| bigC | G | R200uA | S3pi | 7.424e+05 | -48.6 | -48.6 | inf | UNSTABLE |
| bigC | G | R20uA | S3pi | 1.324e+06 | -68.7 | -68.7 | inf | UNSTABLE |
| bigC | G | R20mA | S4pi | 9.595e+04 | 11.1 | 11.1 | 4.2 | UNSTABLE |
| bigC | G | R2mA | S4pi | 3.009e+05 | -20.2 | -20.2 | inf | UNSTABLE |
| bigC | G | R200uA | S4pi | 7.424e+05 | -48.6 | -48.6 | inf | UNSTABLE |
| bigC | G | R20uA | S4pi | 1.324e+06 | -68.7 | -68.7 | inf | UNSTABLE |
| leadlag | P | R20mA | S0 | 298.7 | 10.9 | 10.9 | 69.0 | UNSTABLE |
| leadlag | P | R2mA | S0 | 298.7 | 10.9 | 10.9 | 68.5 | UNSTABLE |
| leadlag | P | R200uA | S0 | 298.7 | 10.9 | 10.9 | 62.8 | UNSTABLE |
| leadlag | P | R20uA | S0 | 298.7 | 10.9 | 10.9 | 45.2 | UNSTABLE |
| leadlag | P | R20mA | S1 | 87.4 | 4.3 | 4.3 | 93.8 | UNSTABLE |
| leadlag | P | R2mA | S1 | 87.4 | 4.3 | 4.3 | 93.1 | UNSTABLE |
| leadlag | P | R200uA | S1 | 87.4 | 4.3 | 4.3 | 85.1 | UNSTABLE |
| leadlag | P | R20uA | S1 | 87.4 | 4.3 | 4.3 | 67.0 | UNSTABLE |
| leadlag | P | R20mA | S2 | 28.75 | 4.5 | 4.5 | 110.0 | UNSTABLE |
| leadlag | P | R2mA | S2 | 28.75 | 4.5 | 4.5 | 109.8 | UNSTABLE |
| leadlag | P | R200uA | S2 | 28.75 | 4.5 | 4.5 | 106.5 | UNSTABLE |
| leadlag | P | R20uA | S2 | 28.75 | 4.5 | 4.5 | 86.5 | UNSTABLE |
| leadlag | P | R20mA | S3 | 9.054 | 11.2 | 11.2 | 109.6 | UNSTABLE |
| leadlag | P | R2mA | S3 | 9.054 | 11.2 | 11.2 | 109.6 | UNSTABLE |
| leadlag | P | R200uA | S3 | 9.054 | 11.2 | 11.2 | 107.2 | UNSTABLE |
| leadlag | P | R20uA | S3 | 9.054 | 11.2 | 11.2 | 96.3 | UNSTABLE |
| leadlag | P | R20mA | S4 | 2.64 | 33.6 | 33.6 | 109.7 | marginal |
| leadlag | P | R2mA | S4 | 2.64 | 33.6 | 33.6 | 109.3 | marginal |
| leadlag | P | R200uA | S4 | 2.64 | 33.6 | 33.6 | 106.9 | marginal |
| leadlag | P | R20uA | S4 | 2.64 | 33.6 | 33.6 | 95.9 | marginal |
| leadlag | P | R20mA | S1pi | 87.56 | 8.6 | 8.6 | 73.3 | UNSTABLE |
| leadlag | P | R2mA | S1pi | 87.56 | 8.6 | 8.6 | 72.7 | UNSTABLE |
| leadlag | P | R200uA | S1pi | 87.56 | 8.6 | 8.6 | 66.4 | UNSTABLE |
| leadlag | P | R20uA | S1pi | 87.56 | 8.6 | 8.6 | 48.6 | UNSTABLE |
| leadlag | P | R20mA | S2pi | 29.28 | 19.7 | 19.7 | 73.4 | UNSTABLE |
| leadlag | P | R2mA | S2pi | 29.28 | 19.7 | 19.7 | 72.8 | UNSTABLE |
| leadlag | P | R200uA | S2pi | 29.28 | 19.7 | 19.7 | 66.6 | UNSTABLE |
| leadlag | P | R20uA | S2pi | 29.28 | 19.7 | 19.7 | 48.7 | UNSTABLE |
| leadlag | P | R20mA | S3pi | 10.86 | 55.1 | 55.1 | 73.5 | OK |
| leadlag | P | R2mA | S3pi | 10.86 | 55.1 | 55.1 | 72.9 | OK |
| leadlag | P | R200uA | S3pi | 10.86 | 55.1 | 55.1 | 66.6 | OK |
| leadlag | P | R20uA | S3pi | 10.86 | 55.1 | 55.1 | 48.7 | OK |
| leadlag | P | R20mA | S4pi | 7.755 | 95.1 | 95.1 | 73.5 | OK |
| leadlag | P | R2mA | S4pi | 7.755 | 95.1 | 95.1 | 72.9 | OK |
| leadlag | P | R200uA | S4pi | 7.755 | 95.1 | 95.1 | 66.6 | OK |
| leadlag | P | R20uA | S4pi | 7.755 | 95.1 | 95.1 | 48.7 | OK |
| leadlag | G | R20mA | S0 | 1658 | 87.3 | 87.3 | 51.2 | OK |
| leadlag | G | R2mA | S0 | 1.508e+04 | 66.8 | 66.8 | 41.6 | OK |
| leadlag | G | R200uA | S0 | 7.268e+04 | 32.1 | 32.1 | 24.2 | marginal |
| leadlag | G | R20uA | S0 | 2.79e+05 | 6.4 | 6.4 | 2.8 | UNSTABLE |
| leadlag | G | R20mA | S1 | 144.4 | 90.4 | 90.4 | 72.1 | OK |
| leadlag | G | R2mA | S1 | 1443 | 87.5 | 87.5 | 61.4 | OK |
| leadlag | G | R200uA | S1 | 1.333e+04 | 67.2 | 67.2 | 44.3 | OK |
| leadlag | G | R20uA | S1 | 6.425e+04 | 24.6 | 24.6 | 21.6 | UNSTABLE |
| leadlag | G | R20mA | S2 | 15.58 | 95.8 | 95.8 | 95.5 | OK |
| leadlag | G | R2mA | S2 | 156.7 | 90.3 | 90.3 | 91.2 | OK |
| leadlag | G | R200uA | S2 | 1565 | 87.3 | 87.3 | 81.0 | OK |
| leadlag | G | R20uA | S2 | 1.429e+04 | 66.3 | 66.3 | 60.6 | OK |
| leadlag | G | R20mA | S3 | nan | nan | nan | nan | UNSTABLE |
| leadlag | G | R2mA | S3 | 15.71 | 95.7 | 95.7 | 92.9 | OK |
| leadlag | G | R200uA | S3 | 158.1 | 90.4 | 90.4 | 83.7 | OK |
| leadlag | G | R20uA | S3 | 1579 | 88.5 | 88.5 | 65.7 | OK |
| leadlag | G | R20mA | S4 | nan | nan | nan | nan | UNSTABLE |
| leadlag | G | R2mA | S4 | nan | nan | nan | nan | UNSTABLE |
| leadlag | G | R200uA | S4 | 15.73 | 95.9 | 95.9 | 84.0 | OK |
| leadlag | G | R20uA | S4 | 158.2 | 91.6 | 91.6 | 65.8 | OK |
| leadlag | G | R20mA | S1pi | 145.9 | 97.5 | 97.5 | 54.9 | OK |
| leadlag | G | R2mA | S1pi | 7899 | 115.6 | 115.6 | 44.3 | OK |
| leadlag | G | R200uA | S1pi | 5.804e+04 | 40.6 | 40.6 | 27.6 | marginal |
| leadlag | G | R20uA | S1pi | 2.152e+05 | 10.2 | 10.2 | 6.1 | UNSTABLE |
| leadlag | G | R20mA | S2pi | 15.75 | 104.1 | 104.1 | 55.0 | OK |
| leadlag | G | R2mA | S2pi | 8034 | 119.9 | 119.9 | 44.4 | OK |
| leadlag | G | R200uA | S2pi | 5.767e+04 | 41.2 | 41.2 | 27.7 | marginal |
| leadlag | G | R20uA | S2pi | 2.137e+05 | 10.4 | 10.4 | 6.2 | UNSTABLE |
| leadlag | G | R20mA | S3pi | nan | nan | nan | nan | UNSTABLE |
| leadlag | G | R2mA | S3pi | 8058 | 120.3 | 120.3 | 44.5 | OK |
| leadlag | G | R200uA | S3pi | 5.764e+04 | 41.3 | 41.3 | 27.7 | marginal |
| leadlag | G | R20uA | S3pi | 2.135e+05 | 10.4 | 10.4 | 6.2 | UNSTABLE |
| leadlag | G | R20mA | S4pi | nan | nan | nan | nan | UNSTABLE |
| leadlag | G | R2mA | S4pi | 8060 | 120.3 | 120.3 | 44.5 | OK |
| leadlag | G | R200uA | S4pi | 5.763e+04 | 41.3 | 41.3 | 27.7 | marginal |
| leadlag | G | R20uA | S4pi | 2.135e+05 | 10.4 | 10.4 | 6.2 | UNSTABLE |

## Fastest stable setting per case (highest f_c with PM_min >= 45 deg, GM >= 6 dB)

| cell | mode | range | comp | f_c [Hz] | PM |
|---|---|---|---|---|---|
| bigC | G | R200uA | S3 | 3.434e+04 | 52.4 |
| bigC | G | R20mA | S2 | 5930 | 78.7 |
| bigC | G | R20uA | S4 | 4.245e+04 | 83.6 |
| bigC | G | R2mA | S3 | 6045 | 82.8 |
| bigC | P | R200uA | S0 | 567.7 | 61.8 |
| bigC | P | R20mA | S0 | 567.7 | 62.0 |
| bigC | P | R20uA | S0 | 567.2 | 59.2 |
| bigC | P | R2mA | S0 | 567.7 | 62.0 |
| dummy | G | R200uA | S1 | 1.227e+04 | 68.7 |
| dummy | G | R20mA | S0 | 1510 | 87.4 |
| dummy | G | R20uA | S2 | 1.317e+04 | 67.9 |
| dummy | G | R2mA | S0 | 1.391e+04 | 68.3 |
| dummy | P | R200uA | S0 | 5.259e+04 | 96.7 |
| dummy | P | R20mA | S0 | 5.265e+04 | 96.8 |
| dummy | P | R20uA | S0 | 5.208e+04 | 96.3 |
| dummy | P | R2mA | S0 | 5.264e+04 | 96.8 |
| leadlag | G | R200uA | S1 | 1.333e+04 | 67.2 |
| leadlag | G | R20mA | S0 | 1658 | 87.3 |
| leadlag | G | R20uA | S2 | 1.429e+04 | 66.3 |
| leadlag | G | R2mA | S0 | 1.508e+04 | 66.8 |
| leadlag | P | R200uA | S3pi | 10.86 | 55.1 |
| leadlag | P | R20mA | S3pi | 10.86 | 55.1 |
| leadlag | P | R20uA | S3pi | 10.86 | 55.1 |
| leadlag | P | R2mA | S3pi | 10.86 | 55.1 |
| liquid | G | R200uA | S3 | 2.59e+04 | 61.5 |
| liquid | G | R20mA | S1 | 2.472e+04 | 49.6 |
| liquid | G | R20uA | S4 | 3.833e+04 | 87.6 |
| liquid | G | R2mA | S2 | 2.67e+04 | 48.9 |
| liquid | P | R200uA | S0 | 7540 | 77.2 |
| liquid | P | R20mA | S0 | 7613 | 79.9 |
| liquid | P | R20uA | S0 | 6682 | 57.5 |
| liquid | P | R2mA | S0 | 7607 | 79.6 |
| ssb | G | R200uA | S2 | 7549 | 77.5 |
| ssb | G | R20mA | S0 | 7905 | 77.3 |
| ssb | G | R20uA | S3 | 7634 | 82.3 |
| ssb | G | R2mA | S1pi | 3.709e+04 | 54.8 |
| ssb | P | R200uA | S3pi | 1.219e+04 | 82.5 |
| ssb | P | R20mA | S2pi | 1.215e+04 | 82.6 |
| ssb | P | R20uA | S3pi | 1.253e+04 | 78.9 |
| ssb | P | R2mA | S3pi | 1.216e+04 | 82.8 |
| ssb_hiR | G | R200uA | S1pi | 3.657e+04 | 54.8 |
| ssb_hiR | G | R20mA | S0 | 827.3 | 93.9 |
| ssb_hiR | G | R20uA | S2 | 7558 | 76.4 |
| ssb_hiR | G | R2mA | S0 | 7996 | 76.4 |
| ssb_hiR | P | R200uA | S3pi | 1.214e+04 | 81.9 |
| ssb_hiR | P | R20mA | S2pi | 1.213e+04 | 81.7 |
| ssb_hiR | P | R20uA | S3pi | 1.217e+04 | 81.6 |
| ssb_hiR | P | R2mA | S2pi | 1.213e+04 | 81.7 |

Cells: dummy: Rce=1000, Ru=0.001, Rct=10000, Cdl=1e-15, Rre=0.001, Cre=2e-11 (on-board dummy cell 1k/10k); liquid: Rce=10, Ru=10, Rct=1000, Cdl=1e-05, Rre=1000, Cre=5e-11 (aqueous/organic lab cell); ssb: Rce=1000, Ru=1000, Rct=10000, Cdl=1e-06, Rre=100000, Cre=1e-10 (all-solid-state, pellet Li-In ref); ssb_hiR: Rce=10000, Ru=10000, Rct=100000, Cdl=1e-07, Rre=100000, Cre=1e-10 (solid electrolyte, cold / thin film); bigC: Rce=1, Ru=0.5, Rct=1e+06, Cdl=0.001, Rre=10, Cre=5e-11 (large capacitance (coin cell, EDLC)); leadlag: Rce=10000, Ru=10, Rct=100000, Cdl=1e-05, Rre=10000, Cre=1e-10 (high Rce / low Ru (worst cell pole))

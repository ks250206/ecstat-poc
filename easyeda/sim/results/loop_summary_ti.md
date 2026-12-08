# Loop stability (TI PSpice models)

Comp settings: S0 = 4.7 pF only; S1..S4 = +100 pF / 1 nF / 10 nF / 100 nF (TMUX6112 switched); suffix pi = 1.5 MOhm PI zero resistor in series with the switched cap.
Criterion: minimum phase margin over all 0 dB crossings >= 45 deg and gain margin >= 6 dB.

| cell | mode | range | comp | f_c [Hz] | PM [deg] | PM_min [deg] | GM [dB] | verdict |
|---|---|---|---|---|---|---|---|---|
| dummy | P | R20mA | S0 | 5.265e+04 | 96.8 | 96.8 | 26.3 | OK |
| dummy | P | R20uA | S0 | 5.207e+04 | 96.4 | 96.4 | 26.4 | OK |
| dummy | P | R20mA | S1 | 4363 | 90.0 | 90.0 | 50.7 | OK |
| dummy | P | R20uA | S1 | 4362 | 89.9 | 89.9 | 50.8 | OK |
| dummy | P | R20mA | S2 | 473.3 | 90.0 | 90.0 | 56.5 | OK |
| dummy | P | R20uA | S2 | 473.3 | 90.0 | 90.0 | 56.6 | OK |
| dummy | P | R20mA | S3 | 47.74 | 90.0 | 90.0 | 56.8 | OK |
| dummy | P | R20uA | S3 | 47.74 | 90.0 | 90.0 | 57.0 | OK |
| dummy | P | R20mA | S4 | 4.778 | 90.0 | 90.0 | 56.9 | OK |
| dummy | P | R20uA | S4 | 4.778 | 90.0 | 90.0 | 57.0 | OK |
| dummy | P | R20mA | S1pi | 3.482e+04 | 104.8 | 104.8 | 30.7 | OK |
| dummy | P | R20uA | S1pi | 3.453e+04 | 104.5 | 104.5 | 30.8 | OK |
| dummy | P | R20mA | S2pi | 3.449e+04 | 105.7 | 105.7 | 30.8 | OK |
| dummy | P | R20uA | S2pi | 3.421e+04 | 105.4 | 105.4 | 31.0 | OK |
| dummy | P | R20mA | S3pi | 3.446e+04 | 105.8 | 105.8 | 30.9 | OK |
| dummy | P | R20uA | S3pi | 3.418e+04 | 105.5 | 105.5 | 31.0 | OK |
| dummy | P | R20mA | S4pi | 3.445e+04 | 105.8 | 105.8 | 30.9 | OK |
| dummy | P | R20uA | S4pi | 3.418e+04 | 105.5 | 105.5 | 31.0 | OK |
| dummy | G | R20mA | S0 | 1510 | 87.4 | 87.4 | 51.7 | OK |
| dummy | G | R2mA | S0 | 1.391e+04 | 68.3 | 68.3 | 41.0 | OK |
| dummy | G | R200uA | S0 | 6.874e+04 | 32.4 | 32.4 | 24.3 | marginal |
| dummy | G | R20uA | S0 | 2.641e+05 | 8.0 | 8.0 | 3.7 | UNSTABLE |
| dummy | G | R20mA | S1 | 131.5 | 89.8 | 89.8 | 72.4 | OK |
| dummy | G | R2mA | S1 | 1314 | 87.6 | 87.6 | 60.5 | OK |
| dummy | G | R200uA | S1 | 1.227e+04 | 68.7 | 68.7 | 42.3 | OK |
| dummy | G | R20uA | S1 | 6.084e+04 | 26.1 | 26.1 | 22.4 | UNSTABLE |
| dummy | G | R20mA | S2 | 14.27 | 90.0 | 90.0 | 96.8 | OK |
| dummy | G | R2mA | S2 | 142.7 | 89.8 | 89.8 | 91.9 | OK |
| dummy | G | R200uA | S2 | 1425 | 87.5 | 87.5 | 81.1 | OK |
| dummy | G | R20uA | S2 | 1.317e+04 | 67.9 | 67.9 | 63.8 | OK |
| dummy | G | R20mA | S3 | 1.439 | 90.0 | 90.0 | 97.2 | OK |
| dummy | G | R2mA | S3 | 14.39 | 90.0 | 90.0 | 94.5 | OK |
| dummy | G | R200uA | S3 | 143.9 | 89.9 | 89.9 | 85.1 | OK |
| dummy | G | R20uA | S3 | 1438 | 88.6 | 88.6 | 68.3 | OK |
| dummy | G | R20mA | S4 | nan | nan | nan | nan | UNSTABLE |
| dummy | G | R2mA | S4 | 1.44 | 90.0 | 90.0 | 94.6 | OK |
| dummy | G | R200uA | S4 | 14.4 | 90.1 | 90.1 | 85.5 | OK |
| dummy | G | R20uA | S4 | 144 | 91.0 | 91.0 | 68.4 | OK |
| dummy | G | R20mA | S1pi | 132.6 | 96.3 | 96.3 | 55.4 | OK |
| dummy | G | R2mA | S1pi | 6546 | 121.6 | 121.6 | 44.4 | OK |
| dummy | G | R200uA | S1pi | 5.483e+04 | 41.8 | 41.8 | 26.7 | marginal |
| dummy | G | R20uA | S1pi | 2.042e+05 | 11.6 | 11.6 | 6.9 | UNSTABLE |
| dummy | G | R20mA | S2pi | 14.4 | 97.6 | 97.6 | 55.5 | OK |
| dummy | G | R2mA | S2pi | 6711 | 126.9 | 126.9 | 44.6 | OK |
| dummy | G | R200uA | S2pi | 5.449e+04 | 42.4 | 42.4 | 26.8 | marginal |
| dummy | G | R20uA | S2pi | 2.028e+05 | 11.8 | 11.8 | 7.1 | UNSTABLE |
| dummy | G | R20mA | S3pi | 1.452 | 97.8 | 97.8 | 55.5 | OK |
| dummy | G | R2mA | S3pi | 6741 | 127.4 | 127.4 | 44.6 | OK |
| dummy | G | R200uA | S3pi | 5.446e+04 | 42.5 | 42.5 | 26.8 | marginal |
| dummy | G | R20uA | S3pi | 2.026e+05 | 11.9 | 11.9 | 7.1 | UNSTABLE |
| dummy | G | R20mA | S4pi | nan | nan | nan | nan | UNSTABLE |
| dummy | G | R2mA | S4pi | 6744 | 127.4 | 127.4 | 44.6 | OK |
| dummy | G | R200uA | S4pi | 5.445e+04 | 42.5 | 42.5 | 26.8 | marginal |
| dummy | G | R20uA | S4pi | 2.026e+05 | 11.9 | 11.9 | 7.1 | UNSTABLE |
| liquid | P | R20mA | S0 | 7613 | 79.9 | 79.9 | 38.1 | OK |
| liquid | P | R20uA | S0 | 6676 | 57.5 | 57.5 | 32.9 | OK |
| liquid | P | R20mA | S1 | 1475 | 56.0 | 56.0 | 59.6 | OK |
| liquid | P | R20uA | S1 | 1490 | 47.6 | 47.6 | 56.1 | OK |
| liquid | P | R20mA | S2 | 368.3 | 58.3 | 58.3 | 72.3 | OK |
| liquid | P | R20uA | S2 | 373.1 | 56.8 | 56.8 | 70.3 | OK |
| liquid | P | R20mA | S3 | 50.47 | 84.2 | 84.2 | 71.9 | OK |
| liquid | P | R20uA | S3 | 50.5 | 84.1 | 84.1 | 69.2 | OK |
| liquid | P | R20mA | S4 | 5.094 | 89.4 | 89.4 | 72.0 | OK |
| liquid | P | R20uA | S4 | 5.094 | 89.4 | 89.4 | 69.2 | OK |
| liquid | P | R20mA | S1pi | 3491 | 113.8 | 113.8 | 41.2 | OK |
| liquid | P | R20uA | S1pi | 3039 | 96.9 | 96.9 | 36.6 | OK |
| liquid | P | R20mA | S2pi | 3715 | 125.2 | 125.2 | 41.3 | OK |
| liquid | P | R20uA | S2pi | 3104 | 110.3 | 110.3 | 36.7 | OK |
| liquid | P | R20mA | S3pi | 3766 | 126.2 | 126.2 | 41.3 | OK |
| liquid | P | R20uA | S3pi | 3134 | 111.6 | 111.6 | 36.7 | OK |
| liquid | P | R20mA | S4pi | 3772 | 126.3 | 126.3 | 41.3 | OK |
| liquid | P | R20uA | S4pi | 3137 | 111.7 | 111.7 | 36.7 | OK |
| liquid | G | R20mA | S0 | 9.224e+04 | 15.0 | 15.0 | 6.4 | UNSTABLE |
| liquid | G | R2mA | S0 | 3.102e+05 | -13.1 | -13.1 | inf | UNSTABLE |
| liquid | G | R200uA | S0 | 8.297e+05 | -43.7 | -43.7 | inf | UNSTABLE |
| liquid | G | R20uA | S0 | 1.745e+06 | -71.3 | -71.3 | inf | UNSTABLE |
| liquid | G | R20mA | S1 | 2.472e+04 | 49.6 | 49.6 | 20.5 | OK |
| liquid | G | R2mA | S1 | 9.589e+04 | 8.7 | 8.7 | 5.5 | UNSTABLE |
| liquid | G | R200uA | S1 | 2.654e+05 | -15.0 | -15.0 | inf | UNSTABLE |
| liquid | G | R20uA | S1 | 4.776e+05 | -16.7 | -16.7 | inf | UNSTABLE |
| liquid | G | R20mA | S2 | 3490 | 89.3 | 89.3 | 43.6 | OK |
| liquid | G | R2mA | S2 | 2.669e+04 | 49.0 | 49.0 | 32.8 | OK |
| liquid | G | R200uA | S2 | 8.965e+04 | 14.1 | 14.1 | 25.3 | UNSTABLE |
| liquid | G | R20uA | S2 | 1.607e+05 | 8.4 | 8.4 | 32.7 | UNSTABLE |
| liquid | G | R20mA | S3 | 46.9 | 154.1 | 154.1 | 56.2 | OK |
| liquid | G | R2mA | S3 | 3543 | 91.8 | 91.8 | 52.8 | OK |
| liquid | G | R200uA | S3 | 2.586e+04 | 61.7 | 61.7 | 45.7 | OK |
| liquid | G | R20uA | S3 | 5.79e+04 | 45.2 | 45.2 | 37.1 | OK |
| liquid | G | R20mA | S4 | 1.527 | 95.3 | 95.3 | 56.2 | OK |
| liquid | G | R2mA | S4 | 47.27 | 154.5 | 154.5 | 53.2 | OK |
| liquid | G | R200uA | S4 | 4170 | 116.6 | 116.6 | 46.3 | OK |
| liquid | G | R20uA | S4 | 3.824e+04 | 88.6 | 88.6 | 37.1 | OK |
| liquid | G | R20mA | S1pi | 7.891e+04 | 20.8 | 20.8 | 7.9 | UNSTABLE |
| liquid | G | R2mA | S1pi | 2.641e+05 | -10.1 | -10.1 | inf | UNSTABLE |
| liquid | G | R200uA | S1pi | 7.011e+05 | -39.1 | -39.1 | inf | UNSTABLE |
| liquid | G | R20uA | S1pi | 1.417e+06 | -56.5 | -56.5 | inf | UNSTABLE |
| liquid | G | R20mA | S2pi | 7.855e+04 | 21.2 | 21.2 | 8.0 | UNSTABLE |
| liquid | G | R2mA | S2pi | 2.629e+05 | -10.0 | -10.0 | inf | UNSTABLE |
| liquid | G | R200uA | S2pi | 6.976e+05 | -39.0 | -39.0 | inf | UNSTABLE |
| liquid | G | R20uA | S2pi | 1.408e+06 | -56.2 | -56.2 | inf | UNSTABLE |
| liquid | G | R20mA | S3pi | 7.851e+04 | 21.2 | 21.2 | 8.0 | UNSTABLE |
| liquid | G | R2mA | S3pi | 2.627e+05 | -10.0 | -10.0 | inf | UNSTABLE |
| liquid | G | R200uA | S3pi | 6.972e+05 | -38.9 | -38.9 | inf | UNSTABLE |
| liquid | G | R20uA | S3pi | 1.407e+06 | -56.1 | -56.1 | inf | UNSTABLE |
| liquid | G | R20mA | S4pi | 7.85e+04 | 21.2 | 21.2 | 8.0 | UNSTABLE |
| liquid | G | R2mA | S4pi | 2.627e+05 | -10.0 | -10.0 | inf | UNSTABLE |
| liquid | G | R200uA | S4pi | 6.972e+05 | -38.9 | -38.9 | inf | UNSTABLE |
| liquid | G | R20uA | S4pi | 1.407e+06 | -56.1 | -56.1 | inf | UNSTABLE |
| ssb | P | R20mA | S0 | 1.734e+04 | 42.0 | 42.0 | 43.5 | marginal |
| ssb | P | R20uA | S0 | 1.803e+04 | 36.8 | 36.8 | 15.9 | marginal |
| ssb | P | R20mA | S1 | 2347 | 78.8 | 78.8 | 61.2 | OK |
| ssb | P | R20uA | S1 | 2351 | 78.4 | 78.4 | 34.1 | OK |
| ssb | P | R20mA | S2 | 286.8 | 75.7 | 75.7 | 93.7 | OK |
| ssb | P | R20uA | S2 | 286.8 | 75.7 | 75.7 | 55.1 | OK |
| ssb | P | R20mA | S3 | 44.9 | 78.8 | 78.8 | 94.9 | OK |
| ssb | P | R20uA | S3 | 44.9 | 78.8 | 78.8 | 84.2 | OK |
| ssb | P | R20mA | S4 | 4.814 | 88.7 | 88.7 | 94.7 | OK |
| ssb | P | R20uA | S4 | 4.814 | 88.7 | 88.7 | 84.4 | OK |
| ssb | P | R20mA | S1pi | 1.212e+04 | 80.0 | 80.0 | 46.9 | OK |
| ssb | P | R20uA | S1pi | 1.249e+04 | 76.1 | 76.1 | 20.8 | OK |
| ssb | P | R20mA | S2pi | 1.215e+04 | 82.6 | 82.6 | 47.0 | OK |
| ssb | P | R20uA | S2pi | 1.252e+04 | 78.6 | 78.6 | 20.9 | OK |
| ssb | P | R20mA | S3pi | 1.215e+04 | 82.9 | 82.9 | 47.0 | OK |
| ssb | P | R20uA | S3pi | 1.253e+04 | 78.9 | 78.9 | 20.9 | OK |
| ssb | P | R20mA | S4pi | 1.215e+04 | 82.9 | 82.9 | 47.0 | OK |
| ssb | P | R20uA | S4pi | 1.253e+04 | 78.9 | 78.9 | 20.9 | OK |
| ssb | G | R20mA | S0 | 7905 | 77.3 | 77.3 | 37.5 | OK |
| ssb | G | R2mA | S0 | 4.729e+04 | 40.0 | 40.0 | 27.3 | marginal |
| ssb | G | R200uA | S0 | 1.844e+05 | 17.9 | 17.9 | 10.7 | UNSTABLE |
| ssb | G | R20uA | S0 | 6.348e+05 | -15.5 | -15.5 | inf | UNSTABLE |
| ssb | G | R20mA | S1 | 709.1 | 95.0 | 95.0 | 58.3 | OK |
| ssb | G | R2mA | S1 | 6982 | 78.1 | 78.1 | 47.6 | OK |
| ssb | G | R200uA | S1 | 4.262e+04 | 36.2 | 36.2 | 30.6 | marginal |
| ssb | G | R20uA | S1 | 1.454e+05 | 8.9 | 8.9 | 10.3 | UNSTABLE |
| ssb | G | R20mA | S2 | 21.35 | 130.5 | 130.5 | 81.8 | OK |
| ssb | G | R2mA | S2 | 771 | 94.4 | 94.4 | 77.8 | OK |
| ssb | G | R200uA | S2 | 7548 | 77.5 | 77.5 | 68.9 | OK |
| ssb | G | R20uA | S2 | 4.362e+04 | 36.6 | 36.6 | 52.5 | marginal |
| ssb | G | R20mA | S3 | 1.324 | 94.0 | 94.0 | 81.7 | OK |
| ssb | G | R2mA | S3 | 21.81 | 130.9 | 130.9 | 79.6 | OK |
| ssb | G | R200uA | S3 | 777.8 | 95.0 | 95.0 | 71.3 | OK |
| ssb | G | R20uA | S3 | 7632 | 82.4 | 82.4 | 55.7 | OK |
| ssb | G | R20mA | S4 | nan | nan | nan | nan | UNSTABLE |
| ssb | G | R2mA | S4 | 1.325 | 94.0 | 94.0 | 79.7 | OK |
| ssb | G | R200uA | S4 | 21.86 | 131.1 | 131.1 | 71.6 | OK |
| ssb | G | R20uA | S4 | 784.1 | 100.9 | 100.9 | 55.7 | OK |
| ssb | G | R20mA | S1pi | 980.4 | 129.9 | 129.9 | 41.2 | OK |
| ssb | G | R2mA | S1pi | 3.708e+04 | 54.8 | 54.8 | 30.6 | OK |
| ssb | G | R200uA | S1pi | 1.446e+05 | 20.5 | 20.5 | 14.0 | UNSTABLE |
| ssb | G | R20uA | S1pi | 4.879e+05 | -7.9 | -7.9 | inf | UNSTABLE |
| ssb | G | R20mA | S2pi | 22.58 | 143.2 | 143.2 | 41.3 | OK |
| ssb | G | R2mA | S2pi | 3.686e+04 | 55.7 | 55.7 | 30.8 | OK |
| ssb | G | R200uA | S2pi | 1.436e+05 | 20.7 | 20.7 | 14.1 | UNSTABLE |
| ssb | G | R20uA | S2pi | 4.844e+05 | -7.6 | -7.6 | inf | UNSTABLE |
| ssb | G | R20mA | S3pi | 1.334 | 101.1 | 101.1 | 41.3 | OK |
| ssb | G | R2mA | S3pi | 3.684e+04 | 55.8 | 55.8 | 30.8 | OK |
| ssb | G | R200uA | S3pi | 1.435e+05 | 20.8 | 20.8 | 14.1 | UNSTABLE |
| ssb | G | R20uA | S3pi | 4.84e+05 | -7.6 | -7.6 | inf | UNSTABLE |
| ssb | G | R20mA | S4pi | nan | nan | nan | nan | UNSTABLE |
| ssb | G | R2mA | S4pi | 3.684e+04 | 55.8 | 55.8 | 30.8 | OK |
| ssb | G | R200uA | S4pi | 1.435e+05 | 20.8 | 20.8 | 14.1 | UNSTABLE |
| ssb | G | R20uA | S4pi | 4.839e+05 | -7.6 | -7.6 | inf | UNSTABLE |
| ssb_hiR | P | R20mA | S0 | 1.731e+04 | 40.9 | 40.9 | 48.0 | marginal |
| ssb_hiR | P | R20uA | S0 | 1.738e+04 | 40.4 | 40.4 | 38.0 | marginal |
| ssb_hiR | P | R20mA | S1 | 2371 | 78.3 | 78.3 | 65.2 | OK |
| ssb_hiR | P | R20uA | S1 | 2372 | 78.3 | 78.3 | 51.3 | OK |
| ssb_hiR | P | R20mA | S2 | 289.2 | 75.9 | 75.9 | 105.7 | OK |
| ssb_hiR | P | R20uA | S2 | 289.2 | 75.9 | 75.9 | 90.9 | OK |
| ssb_hiR | P | R20mA | S3 | 45.03 | 79.0 | 79.0 | 107.1 | OK |
| ssb_hiR | P | R20uA | S3 | 45.03 | 79.0 | 79.0 | 101.3 | OK |
| ssb_hiR | P | R20mA | S4 | 4.823 | 88.7 | 88.7 | 107.2 | OK |
| ssb_hiR | P | R20uA | S4 | 4.823 | 88.7 | 88.7 | 101.4 | OK |
| ssb_hiR | P | R20mA | S1pi | 1.21e+04 | 79.0 | 79.0 | 51.4 | OK |
| ssb_hiR | P | R20uA | S1pi | 1.213e+04 | 78.7 | 78.7 | 40.2 | OK |
| ssb_hiR | P | R20mA | S2pi | 1.213e+04 | 81.7 | 81.7 | 51.5 | OK |
| ssb_hiR | P | R20uA | S2pi | 1.216e+04 | 81.3 | 81.3 | 40.3 | OK |
| ssb_hiR | P | R20mA | S3pi | 1.213e+04 | 82.0 | 82.0 | 51.5 | OK |
| ssb_hiR | P | R20uA | S3pi | 1.217e+04 | 81.6 | 81.6 | 40.3 | OK |
| ssb_hiR | P | R20mA | S4pi | 1.213e+04 | 82.0 | 82.0 | 51.5 | OK |
| ssb_hiR | P | R20uA | S4pi | 1.217e+04 | 81.6 | 81.6 | 40.3 | OK |
| ssb_hiR | G | R20mA | S0 | 827.3 | 93.9 | 93.9 | 57.6 | OK |
| ssb_hiR | G | R2mA | S0 | 7996 | 76.4 | 76.4 | 48.1 | OK |
| ssb_hiR | G | R200uA | S0 | 4.671e+04 | 39.9 | 39.9 | 31.6 | marginal |
| ssb_hiR | G | R20uA | S0 | 1.822e+05 | 18.2 | 18.2 | 11.9 | UNSTABLE |
| ssb_hiR | G | R20mA | S1 | 17.83 | 127.7 | 127.7 | 78.6 | OK |
| ssb_hiR | G | R2mA | S1 | 717.4 | 94.9 | 94.9 | 67.9 | OK |
| ssb_hiR | G | R200uA | S1 | 7002 | 77.1 | 77.1 | 50.8 | OK |
| ssb_hiR | G | R20uA | S1 | 4.192e+04 | 35.9 | 35.9 | 30.9 | marginal |
| ssb_hiR | G | R20mA | S2 | 1.315 | 94.0 | 94.0 | 102.0 | OK |
| ssb_hiR | G | R2mA | S2 | 21.47 | 130.7 | 130.7 | 98.1 | OK |
| ssb_hiR | G | R200uA | S2 | 779.2 | 94.3 | 94.3 | 88.9 | OK |
| ssb_hiR | G | R20uA | S2 | 7556 | 76.5 | 76.5 | 72.0 | OK |
| ssb_hiR | G | R20mA | S3 | nan | nan | nan | nan | UNSTABLE |
| ssb_hiR | G | R2mA | S3 | 1.326 | 94.0 | 94.0 | 99.7 | OK |
| ssb_hiR | G | R200uA | S3 | 21.93 | 131.0 | 131.0 | 91.5 | OK |
| ssb_hiR | G | R20uA | S3 | 786 | 94.8 | 94.8 | 75.1 | OK |
| ssb_hiR | G | R20mA | S4 | nan | nan | nan | nan | UNSTABLE |
| ssb_hiR | G | R2mA | S4 | nan | nan | nan | nan | UNSTABLE |
| ssb_hiR | G | R200uA | S4 | 1.327 | 94.0 | 94.0 | 91.6 | OK |
| ssb_hiR | G | R20uA | S4 | 21.98 | 131.3 | 131.3 | 75.1 | OK |
| ssb_hiR | G | R20mA | S1pi | 17.84 | 128.5 | 128.5 | 61.3 | OK |
| ssb_hiR | G | R2mA | S1pi | 1002 | 130.2 | 130.2 | 51.6 | OK |
| ssb_hiR | G | R200uA | S1pi | 3.656e+04 | 54.8 | 54.8 | 35.0 | OK |
| ssb_hiR | G | R20uA | S1pi | 1.426e+05 | 20.7 | 20.7 | 14.3 | UNSTABLE |
| ssb_hiR | G | R20mA | S2pi | 1.315 | 94.7 | 94.7 | 61.4 | OK |
| ssb_hiR | G | R2mA | S2pi | 22.74 | 143.5 | 143.5 | 51.7 | OK |
| ssb_hiR | G | R200uA | S2pi | 3.635e+04 | 55.7 | 55.7 | 35.1 | OK |
| ssb_hiR | G | R20uA | S2pi | 1.416e+05 | 20.9 | 20.9 | 14.5 | UNSTABLE |
| ssb_hiR | G | R20mA | S3pi | nan | nan | nan | nan | UNSTABLE |
| ssb_hiR | G | R2mA | S3pi | 1.337 | 101.2 | 101.2 | 51.7 | OK |
| ssb_hiR | G | R200uA | S3pi | 3.632e+04 | 55.8 | 55.8 | 35.1 | OK |
| ssb_hiR | G | R20uA | S3pi | 1.415e+05 | 20.9 | 20.9 | 14.5 | UNSTABLE |
| ssb_hiR | G | R20mA | S4pi | nan | nan | nan | nan | UNSTABLE |
| ssb_hiR | G | R2mA | S4pi | nan | nan | nan | nan | UNSTABLE |
| ssb_hiR | G | R200uA | S4pi | 3.632e+04 | 55.9 | 55.9 | 35.1 | OK |
| ssb_hiR | G | R20uA | S4pi | 1.415e+05 | 20.9 | 20.9 | 14.5 | UNSTABLE |
| bigC | P | R20mA | S0 | 567.7 | 62.0 | 62.0 | 72.3 | OK |
| bigC | P | R20uA | S0 | 567.2 | 59.2 | 59.2 | 73.5 | OK |
| bigC | P | R20mA | S1 | 175.3 | 31.2 | 31.2 | 93.3 | marginal |
| bigC | P | R20uA | S1 | 175.3 | 29.5 | 29.5 | 95.9 | UNSTABLE |
| bigC | P | R20mA | S2 | 56.69 | 16.4 | 16.4 | 98.9 | UNSTABLE |
| bigC | P | R20uA | S2 | 56.72 | 15.9 | 15.9 | 101.1 | UNSTABLE |
| bigC | P | R20mA | S3 | 17.5 | 22.6 | 22.6 | 98.1 | UNSTABLE |
| bigC | P | R20uA | S3 | 17.51 | 22.4 | 22.4 | 100.2 | UNSTABLE |
| bigC | P | R20mA | S4 | 4.315 | 55.8 | 55.8 | 98.2 | OK |
| bigC | P | R20uA | S4 | 4.316 | 55.8 | 55.8 | 100.3 | OK |
| bigC | P | R20mA | S1pi | 176.6 | 39.2 | 39.2 | 75.4 | marginal |
| bigC | P | R20uA | S1pi | 176.6 | 37.5 | 37.5 | 77.2 | marginal |
| bigC | P | R20mA | S2pi | 60.98 | 45.9 | 45.9 | 75.5 | OK |
| bigC | P | R20uA | S2pi | 61 | 45.3 | 45.3 | 77.3 | OK |
| bigC | P | R20mA | S3pi | 31.76 | 87.8 | 87.8 | 75.5 | OK |
| bigC | P | R20uA | S3pi | 31.78 | 87.5 | 87.5 | 77.3 | OK |
| bigC | P | R20mA | S4pi | 30.11 | 104.5 | 104.5 | 75.6 | OK |
| bigC | P | R20uA | S4pi | 30.14 | 104.2 | 104.2 | 77.3 | OK |
| bigC | G | R20mA | S0 | 1.095e+05 | 7.2 | 7.2 | 3.1 | UNSTABLE |
| bigC | G | R2mA | S0 | 3.456e+05 | -20.7 | -20.7 | inf | UNSTABLE |
| bigC | G | R200uA | S0 | 8.81e+05 | -48.5 | -48.5 | inf | UNSTABLE |
| bigC | G | R20uA | S0 | 1.818e+06 | -74.8 | -74.8 | inf | UNSTABLE |
| bigC | G | R20mA | S1 | 3.502e+04 | 35.6 | 35.6 | 14.0 | marginal |
| bigC | G | R2mA | S1 | 1.213e+05 | -3.5 | -3.5 | inf | UNSTABLE |
| bigC | G | R200uA | S1 | 3.034e+05 | -24.5 | -24.5 | inf | UNSTABLE |
| bigC | G | R20uA | S1 | 4.99e+05 | -18.2 | -18.2 | inf | UNSTABLE |
| bigC | G | R20mA | S2 | 5930 | 78.7 | 78.7 | 35.8 | OK |
| bigC | G | R2mA | S2 | 3.755e+04 | 35.3 | 35.3 | 21.2 | marginal |
| bigC | G | R200uA | S2 | 1.076e+05 | 6.7 | 6.7 | 8.8 | UNSTABLE |
| bigC | G | R20uA | S2 | 1.689e+05 | 7.5 | 7.5 | 31.9 | UNSTABLE |
| bigC | G | R20mA | S3 | 614 | 89.9 | 89.9 | 54.3 | OK |
| bigC | G | R2mA | S3 | 6044 | 82.8 | 82.8 | 50.6 | OK |
| bigC | G | R200uA | S3 | 3.428e+04 | 52.8 | 52.8 | 43.8 | OK |
| bigC | G | R20uA | S3 | 6.178e+04 | 43.9 | 43.9 | 36.2 | marginal |
| bigC | G | R20mA | S4 | 61.22 | 96.2 | 96.2 | 54.5 | OK |
| bigC | G | R2mA | S4 | 617.8 | 94.6 | 94.6 | 51.0 | OK |
| bigC | G | R200uA | S4 | 9843 | 118.1 | 118.1 | 44.4 | OK |
| bigC | G | R20uA | S4 | 4.24e+04 | 84.8 | 84.8 | 36.3 | OK |
| bigC | G | R20mA | S1pi | 9.633e+04 | 11.0 | 11.0 | 4.1 | UNSTABLE |
| bigC | G | R2mA | S1pi | 3.017e+05 | -19.7 | -19.7 | inf | UNSTABLE |
| bigC | G | R200uA | S1pi | 7.523e+05 | -45.2 | -45.2 | inf | UNSTABLE |
| bigC | G | R20uA | S1pi | 1.474e+06 | -59.2 | -59.2 | inf | UNSTABLE |
| bigC | G | R20mA | S2pi | 9.594e+04 | 11.2 | 11.2 | 4.2 | UNSTABLE |
| bigC | G | R2mA | S2pi | 3.004e+05 | -19.6 | -19.6 | inf | UNSTABLE |
| bigC | G | R200uA | S2pi | 7.488e+05 | -45.1 | -45.1 | inf | UNSTABLE |
| bigC | G | R20uA | S2pi | 1.465e+06 | -58.8 | -58.8 | inf | UNSTABLE |
| bigC | G | R20mA | S3pi | 9.59e+04 | 11.2 | 11.2 | 4.2 | UNSTABLE |
| bigC | G | R2mA | S3pi | 3.002e+05 | -19.6 | -19.6 | inf | UNSTABLE |
| bigC | G | R200uA | S3pi | 7.484e+05 | -45.1 | -45.1 | inf | UNSTABLE |
| bigC | G | R20uA | S3pi | 1.464e+06 | -58.7 | -58.7 | inf | UNSTABLE |
| bigC | G | R20mA | S4pi | 9.59e+04 | 11.2 | 11.2 | 4.2 | UNSTABLE |
| bigC | G | R2mA | S4pi | 3.002e+05 | -19.6 | -19.6 | inf | UNSTABLE |
| bigC | G | R200uA | S4pi | 7.484e+05 | -45.1 | -45.1 | inf | UNSTABLE |
| bigC | G | R20uA | S4pi | 1.464e+06 | -58.7 | -58.7 | inf | UNSTABLE |
| leadlag | P | R20mA | S0 | 298.7 | 10.9 | 10.9 | 69.1 | UNSTABLE |
| leadlag | P | R20uA | S0 | 298.7 | 10.9 | 10.9 | 45.2 | UNSTABLE |
| leadlag | P | R20mA | S1 | 87.4 | 4.3 | 4.3 | 93.9 | UNSTABLE |
| leadlag | P | R20uA | S1 | 87.4 | 4.3 | 4.3 | 67.0 | UNSTABLE |
| leadlag | P | R20mA | S2 | 28.75 | 4.5 | 4.5 | 110.2 | UNSTABLE |
| leadlag | P | R20uA | S2 | 28.75 | 4.5 | 4.5 | 86.5 | UNSTABLE |
| leadlag | P | R20mA | S3 | 9.054 | 11.2 | 11.2 | 109.9 | UNSTABLE |
| leadlag | P | R20uA | S3 | 9.054 | 11.2 | 11.2 | 98.4 | UNSTABLE |
| leadlag | P | R20mA | S4 | 2.64 | 33.6 | 33.6 | 110.0 | marginal |
| leadlag | P | R20uA | S4 | 2.64 | 33.6 | 33.6 | 98.3 | marginal |
| leadlag | P | R20mA | S1pi | 87.56 | 8.6 | 8.6 | 73.4 | UNSTABLE |
| leadlag | P | R20uA | S1pi | 87.56 | 8.6 | 8.6 | 48.6 | UNSTABLE |
| leadlag | P | R20mA | S2pi | 29.28 | 19.7 | 19.7 | 73.5 | UNSTABLE |
| leadlag | P | R20uA | S2pi | 29.28 | 19.7 | 19.7 | 48.7 | UNSTABLE |
| leadlag | P | R20mA | S3pi | 10.86 | 55.1 | 55.1 | 73.6 | OK |
| leadlag | P | R20uA | S3pi | 10.86 | 55.1 | 55.1 | 48.7 | OK |
| leadlag | P | R20mA | S4pi | 7.755 | 95.1 | 95.1 | 73.6 | OK |
| leadlag | P | R20uA | S4pi | 7.755 | 95.1 | 95.1 | 48.7 | OK |
| leadlag | G | R20mA | S0 | 1658 | 87.3 | 87.3 | 51.2 | OK |
| leadlag | G | R2mA | S0 | 1.508e+04 | 66.8 | 66.8 | 41.7 | OK |
| leadlag | G | R200uA | S0 | 7.265e+04 | 32.2 | 32.2 | 25.2 | marginal |
| leadlag | G | R20uA | S0 | 2.766e+05 | 9.2 | 9.2 | 4.8 | UNSTABLE |
| leadlag | G | R20mA | S1 | 144.4 | 90.4 | 90.4 | 72.1 | OK |
| leadlag | G | R2mA | S1 | 1443 | 87.5 | 87.5 | 61.4 | OK |
| leadlag | G | R200uA | S1 | 1.333e+04 | 67.2 | 67.2 | 44.4 | OK |
| leadlag | G | R20uA | S1 | 6.41e+04 | 25.1 | 25.1 | 23.7 | UNSTABLE |
| leadlag | G | R20mA | S2 | 15.58 | 95.8 | 95.8 | 95.6 | OK |
| leadlag | G | R2mA | S2 | 156.7 | 90.3 | 90.3 | 91.7 | OK |
| leadlag | G | R200uA | S2 | 1565 | 87.3 | 87.3 | 82.6 | OK |
| leadlag | G | R20uA | S2 | 1.428e+04 | 66.4 | 66.4 | 65.8 | OK |
| leadlag | G | R20mA | S3 | nan | nan | nan | nan | UNSTABLE |
| leadlag | G | R2mA | S3 | 15.71 | 95.7 | 95.7 | 93.3 | OK |
| leadlag | G | R200uA | S3 | 158.1 | 90.4 | 90.4 | 85.2 | OK |
| leadlag | G | R20uA | S3 | 1579 | 88.5 | 88.5 | 69.0 | OK |
| leadlag | G | R20mA | S4 | nan | nan | nan | nan | UNSTABLE |
| leadlag | G | R2mA | S4 | nan | nan | nan | nan | UNSTABLE |
| leadlag | G | R200uA | S4 | 15.73 | 95.9 | 95.9 | 85.2 | OK |
| leadlag | G | R20uA | S4 | 158.2 | 91.6 | 91.6 | 69.0 | OK |
| leadlag | G | R20mA | S1pi | 145.9 | 97.5 | 97.5 | 54.9 | OK |
| leadlag | G | R2mA | S1pi | 7899 | 115.6 | 115.6 | 45.1 | OK |
| leadlag | G | R200uA | S1pi | 5.802e+04 | 40.7 | 40.7 | 28.6 | marginal |
| leadlag | G | R20uA | S1pi | 2.139e+05 | 12.2 | 12.2 | 8.1 | UNSTABLE |
| leadlag | G | R20mA | S2pi | 15.75 | 104.1 | 104.1 | 55.0 | OK |
| leadlag | G | R2mA | S2pi | 8034 | 119.9 | 119.9 | 45.3 | OK |
| leadlag | G | R200uA | S2pi | 5.765e+04 | 41.3 | 41.3 | 28.7 | marginal |
| leadlag | G | R20uA | S2pi | 2.124e+05 | 12.4 | 12.4 | 8.2 | UNSTABLE |
| leadlag | G | R20mA | S3pi | nan | nan | nan | nan | UNSTABLE |
| leadlag | G | R2mA | S3pi | 8057 | 120.3 | 120.3 | 45.3 | OK |
| leadlag | G | R200uA | S3pi | 5.762e+04 | 41.4 | 41.4 | 28.7 | marginal |
| leadlag | G | R20uA | S3pi | 2.122e+05 | 12.5 | 12.5 | 8.2 | UNSTABLE |
| leadlag | G | R20mA | S4pi | nan | nan | nan | nan | UNSTABLE |
| leadlag | G | R2mA | S4pi | 8060 | 120.3 | 120.3 | 45.3 | OK |
| leadlag | G | R200uA | S4pi | 5.761e+04 | 41.4 | 41.4 | 28.7 | marginal |
| leadlag | G | R20uA | S4pi | 2.122e+05 | 12.5 | 12.5 | 8.2 | UNSTABLE |

## Fastest stable setting per case (highest f_c with PM_min >= 45 deg, GM >= 6 dB)

| cell | mode | range | comp | f_c [Hz] | PM |
|---|---|---|---|---|---|
| bigC | G | R200uA | S3 | 3.428e+04 | 52.8 |
| bigC | G | R20mA | S2 | 5930 | 78.7 |
| bigC | G | R20uA | S4 | 4.24e+04 | 84.8 |
| bigC | G | R2mA | S3 | 6044 | 82.8 |
| bigC | P | R20mA | S0 | 567.7 | 62.0 |
| bigC | P | R20uA | S0 | 567.2 | 59.2 |
| dummy | G | R200uA | S1 | 1.227e+04 | 68.7 |
| dummy | G | R20mA | S0 | 1510 | 87.4 |
| dummy | G | R20uA | S2 | 1.317e+04 | 67.9 |
| dummy | G | R2mA | S0 | 1.391e+04 | 68.3 |
| dummy | P | R20mA | S0 | 5.265e+04 | 96.8 |
| dummy | P | R20uA | S0 | 5.207e+04 | 96.4 |
| leadlag | G | R200uA | S1 | 1.333e+04 | 67.2 |
| leadlag | G | R20mA | S0 | 1658 | 87.3 |
| leadlag | G | R20uA | S2 | 1.428e+04 | 66.4 |
| leadlag | G | R2mA | S0 | 1.508e+04 | 66.8 |
| leadlag | P | R20mA | S3pi | 10.86 | 55.1 |
| leadlag | P | R20uA | S3pi | 10.86 | 55.1 |
| liquid | G | R200uA | S3 | 2.586e+04 | 61.7 |
| liquid | G | R20mA | S1 | 2.472e+04 | 49.6 |
| liquid | G | R20uA | S3 | 5.79e+04 | 45.2 |
| liquid | G | R2mA | S2 | 2.669e+04 | 49.0 |
| liquid | P | R20mA | S0 | 7613 | 79.9 |
| liquid | P | R20uA | S0 | 6676 | 57.5 |
| ssb | G | R200uA | S2 | 7548 | 77.5 |
| ssb | G | R20mA | S0 | 7905 | 77.3 |
| ssb | G | R20uA | S3 | 7632 | 82.4 |
| ssb | G | R2mA | S1pi | 3.708e+04 | 54.8 |
| ssb | P | R20mA | S2pi | 1.215e+04 | 82.6 |
| ssb | P | R20uA | S3pi | 1.253e+04 | 78.9 |
| ssb_hiR | G | R200uA | S1pi | 3.656e+04 | 54.8 |
| ssb_hiR | G | R20mA | S0 | 827.3 | 93.9 |
| ssb_hiR | G | R20uA | S2 | 7556 | 76.5 |
| ssb_hiR | G | R2mA | S0 | 7996 | 76.4 |
| ssb_hiR | P | R20mA | S2pi | 1.213e+04 | 81.7 |
| ssb_hiR | P | R20uA | S3pi | 1.217e+04 | 81.6 |

Cells: dummy: Rce=1000, Ru=0.001, Rct=10000, Cdl=1e-15, Rre=0.001, Cre=2e-11 (on-board dummy cell 1k/10k); liquid: Rce=10, Ru=10, Rct=1000, Cdl=1e-05, Rre=1000, Cre=5e-11 (aqueous/organic lab cell); ssb: Rce=1000, Ru=1000, Rct=10000, Cdl=1e-06, Rre=100000, Cre=1e-10 (all-solid-state, pellet Li-In ref); ssb_hiR: Rce=10000, Ru=10000, Rct=100000, Cdl=1e-07, Rre=100000, Cre=1e-10 (solid electrolyte, cold / thin film); bigC: Rce=1, Ru=0.5, Rct=1e+06, Cdl=0.001, Rre=10, Cre=5e-11 (large capacitance (coin cell, EDLC)); leadlag: Rce=10000, Ru=10, Rct=100000, Cdl=1e-05, Rre=10000, Cre=1e-10 (high Rce / low Ru (worst cell pole))

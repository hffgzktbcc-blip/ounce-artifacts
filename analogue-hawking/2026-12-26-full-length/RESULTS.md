# Analogue Hawking, full length (t = 150)

ounce-core commit: 02e354ea166bc04f241e6e301b1a97954f6268c9. Python packages: python3-numpy 1:1.26.4+ds-6ubuntu1; python3-scipy 1.11.4-6build1; 

480 trajectories of seed 2026 (20 from each batch of each case) run under ounce-core: all
identical to the same trajectories run natively on this runner's chip.

## Seed 2026, 2000 trajectories per case (native)

    horizon: 2000 trajectories; window statistic R = -2.402e-06 +- 7.74e-07 (-3.10 sigma); deepest A(rho) for 1.0..1.6 = -3.58e-05 +- 1.86e-06 at rho 1.25
    control_step: 2000 trajectories; window statistic R = -8.770e-08 +- 2.73e-07 (-0.32 sigma); deepest A(rho) for 1.0..1.6 = -2.25e-06 +- 1.32e-06 at rho 1.55
    control_uniform: 2000 trajectories; window statistic R = -5.238e-07 +- 2.74e-07 (-1.91 sigma); deepest A(rho) for 1.0..1.6 = -9.62e-07 +- 1.38e-06 at rho 1.05
    pass mark (horizon R at least 3 sigma below zero, both controls within 2 sigma): PASS

## Seed 2028, 8000 trajectories per case (native, not run under ounce-core)

    horizon: 8000 trajectories; window statistic R = -2.132e-06 +- 4.25e-07 (-5.01 sigma); deepest A(rho) for 1.0..1.6 = -3.49e-05 +- 9.04e-07 at rho 1.25
    control_step: 8000 trajectories; window statistic R = 7.991e-08 +- 1.49e-07 (+0.54 sigma); deepest A(rho) for 1.0..1.6 = -4.83e-07 +- 6.11e-07 at rho 1.35
    control_uniform: 8000 trajectories; window statistic R = -3.706e-08 +- 1.32e-07 (-0.28 sigma); deepest A(rho) for 1.0..1.6 = -1.59e-06 +- 5.44e-07 at rho 1.15
    pass mark (horizon R at least 3 sigma below zero, both controls within 2 sigma): PASS

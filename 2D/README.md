# 2D Cases

* [00_reference/](./00_reference/) is the copied tutorial case from `$FOAM_TUTORIALS/incompressible/simpleFoam/airFoil2D/`.
* [01_update/](./01_update/) contains global updates to the reference model applied to both steady and transient cases.
* [10_steady_t0/](./10_steady_t0/) is the steady-state simpleFoam case for initial fields (`t0`).
* [20_transient/](./20_transient/) is the updated reference case for the pimpleFoam solver as a transient case.

## Scripts

* [apply_t0_to_transient.sh](./apply_t0_to_transient.sh) maps the latest converged steady-state result from `10_steady_t0/` into `0/` for all `20_*` transient cases via `mapFields`.

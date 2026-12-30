# Global reference model updates

This directory contains global updates to the [reference](../00_reference/README.md) model that apply to both
steady (`1*_*`) and transient (`2*_*`) cases.
Changes documented here are applied directly to the derived cases and are not documented again in the individual
case READMEs.

In the reference tutorial, `nut` and `nuTilda` are set to `0.14`
  
$$\tilde{\nu}/\nu = 14\,000 \text{ at } \nu = 10^{-5}\ \text{m}^2/\text{s},$$

which introduces strong artificial damping in the freestream. Using standard Spalart-Allmaras freestream values

$$
\tilde{\nu} = 3\nu = 3\times 10^{-5}\ \text{m}^2/\text{s} \text{, }
\nu_t \approx 2.1\times 10^{-6}\ \text{m}^2/\text{s}
$$

leads to artificial stall and vortex shedding on this coarse tutorial mesh (chord $\approx 35\ \text{m}$, first cell
center distance $y_1 \approx 0.088\ \text{m}$, $y^+ \approx 8\,000$) because near-wall turbulence production develops
too slowly. Setting both `nut` and `nuTilda` to `1e-2` ($\chi = \tilde{\nu}/\nu = 1\,000$, where $f_{v1} \approx 1$ and
thus $\nu_t \approx \tilde{\nu}$) is a compromise for retaining the original mesh: it reduces the artificial freestream
viscosity by a factor of 14 while keeping the boundary layer stably turbulent.

The following settings were changed:

* [0.orig/nut](./0.orig/nut)

  ```diff
    ...
    dimensions      [0 2 -1 0 0 0 0];

  - internalField   uniform 0.14;
  + internalField   uniform 1e-2;

    boundaryField
    ...
  ```

* [0.orig/nuTilda](./0.orig/nuTilda)

  ```diff
    ...
    dimensions      [0 2 -1 0 0 0 0];

  - internalField   uniform 0.14;
  + internalField   uniform 1e-2;

    boundaryField
    ...
  ```

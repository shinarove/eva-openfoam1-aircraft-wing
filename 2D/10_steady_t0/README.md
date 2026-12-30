# SimpleFoam 2D steady-state case for t0

This case is copied from the [reference](../00_reference/README.md) case and computes the steady-state initial flow (`t0`) used to initialize [20_transient](../20_transient/README.md).

Note that this case does not strictly converge below the `residualControl` threshold of `1e-5` (the pressure residual
plateaus around `~6e-4`, while velocity residuals reach `~1e-5` and continuity errors drop to `~3e-8`). This is
accepted for its use as initial fields (`t0`) in the transient case, since the flow field stabilizes after roughly 500
iterations and stops at `endTime = 1000`. The residual plateau is caused by reducing the artificial freestream turbulent
viscosity from `0.14` to `1e-2` on the coarse tutorial mesh ($y^+ \approx 8\,000$), which leaves minor localized
trailing-edge/wake micro-oscillations that the steady-state `simpleFoam` solver cannot fully damp out.

The following settings were changed:

* [system/controlDict](./system/controlDict)

  ```diff
    ...
    stopAt          endTime;
  - endTime         500;
  + endTime         1000;

    deltaT          1;
    
    writeControl    timeStep;
  - writeInterval   50;
  + writeInterval   100;
    purgeWrite      0;
    ...
  ```

* [system/fvSchemes](./system/fvSchemes)

  ```diff
    ...
    gradSchemes
    {
  -     default         Gauss linear;
  +     default         cellLimited Gauss linear 1;
    }

    divSchemes
    {
        default         none;

        div(phi,U)      bounded Gauss linearUpwind grad(U);

  -     div(phi,nuTilda) bounded Gauss linearUpwind grad(nuTilda);
  +     div(phi,nuTilda) bounded Gauss upwind;

        div((nuEff*dev2(T(grad(U))))) Gauss linear;
    }
    ...
  ```

* [system/fvSolution](./system/fvSolution)

  ```diff
    ...
    SIMPLE
    {
  -     nNonOrthogonalCorrectors 0;
  +     nNonOrthogonalCorrectors 1;

        residualControl
        ...
    }

    relaxationFactors
    {
        fields
        {
  -         p               0.3;
  +         p               0.2;
        }
        equations
        {
  -         U               0.7;
  +         U               0.5;
  -         nuTilda         0.7;
  +         nuTilda         0.5;
        }
    }
  ```

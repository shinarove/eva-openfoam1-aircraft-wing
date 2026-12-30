# SimpleFoam 2D steady-state case for t0

This case is copied from the [reference](../00_reference/README.md) case and computes the converged steady-state flow (`t0`) used to initialize [20_transient](../20_transient/README.md).
The following settings were changed:

* [system/controlDict](./system/controlDict)

  ```diff
    ...
    stopAt          endTime;

  - endTime         500;
  + endTime         1000;

    deltaT          1;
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

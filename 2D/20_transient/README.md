# PimpleFoam 2D transient case

This case is copied from the [reference](../00_reference/README.md) case, updated for the pimpleFoam solver.
The following settings where changed:

* [system/controlDict](./system/controlDict)

  ```diff
    ...
  - application     simpleFoam;
  + application     pimpleFoam;

    startFrom       startTime;
    startTime       0;
    stopAt          endTime;
  - endTime         500;
  + endTime         2.0;

  - deltaT          1;
  + deltaT          1e-4;
  + adjustTimeStep  yes;
  + maxCo           0.75;
  + maxDeltaT       5e-3;

  - writeControl    timeStep;
  + writeControl    adjustableRunTime;
  - writeInterval   50;
  + writeInterval   0.05;
    purgeWrite      0;

    writeFormat     ascii;
    ...

    functions
    {
  -     momErr
  -     {
  -         type            momentumError;
  -         libs            (fieldFunctionObjects);
  -         executeControl  writeTime;
  -         writeControl    writeTime;
  -     }
  -
        contErr
        ...
  ```

* [system/fvSchemes](./system/fvSchemes)

  ```diff
    ...
    ddtSchemes
    {
  -     default         steadyState;
  +     default         Euler;
    }

    gradSchemes
    {
        default         Gauss linear;
    }

    divSchemes
    {
        default         none;

  -     div(phi,U)      bounded Gauss linearUpwind grad(U);
  +     div(phi,U)      Gauss linearUpwind grad(U);

  -     div(phi,nuTilda) bounded Gauss linearUpwind grad(nuTilda);
  +     div(phi,nuTilda) Gauss linearUpwind grad(nuTilda);

        div((nuEff*dev2(T(grad(U))))) Gauss linear;
    }
    ...
  ```

* [system/fvSolution](./system/fvSolution)

  ```diff
    ...
    solvers
    {
        p
        {
            solver          GAMG;
            tolerance       1e-06;
            relTol          0.1;
            smoother        GaussSeidel;
        }

  +     pFinal
  +     {
  +         $p;
  +         relTol          0;
  +     }
  +
        U
        {
            solver          smoothSolver;
            smoother        GaussSeidel;
            nSweeps         2;
            tolerance       1e-08;
            relTol          0.1;
        }

  +     UFinal
  +     {
  +         $U;
  +         relTol          0;
  +     }
  +
        nuTilda
        {
            solver          smoothSolver;
            smoother        GaussSeidel;
            nSweeps         2;
            tolerance       1e-08;
            relTol          0.1;
        }
  +
  +     nuTildaFinal
  +     {
  +         $nuTilda;
  +         relTol          0;
  +     }
    }

  - SIMPLE
  + PIMPLE
    {
  +     momentumPredictor           yes;
  +     nOuterCorrectors            20;
  +     nCorrectors                 2;
        nNonOrthogonalCorrectors    0;

        residualControl
        {
  -         p               1e-5;
  -         U               1e-5;
  -         nuTilda         1e-5;
  +         p
  +         {
  +             tolerance       1e-5;
  +             relTol          0;
  +         }
  +         U
  +         {
  +             tolerance       1e-5;
  +             relTol          0;
  +         }
  +         nuTilda
  +         {
  +             tolerance       1e-5;
  +             relTol          0;
  +         }
        }
    }

    relaxationFactors
    {
        fields
        {
            p               0.3;
  +         pFinal          1.0;
        }
        equations
        {
            U               0.7;
  +         UFinal          1.0;
            nuTilda         0.7;
  +         nuTildaFinal    1.0;
        }
    }
  ```

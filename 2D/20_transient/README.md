# PimpleFoam 2D transient case

This case is copied from the [reference](../00_reference/README.md) case, updated for the pimpleFoam solver.
The following settings where changed:

* [0.orig/p](./0.orig/p)

  ```diff
    ...
    boundaryField
    {
        inlet
        {
  -         type            freestreamPressure;
  -         freestreamValue $internalField;
  +         type            zeroGradient;
        }

        outlet
        {
  -         type            freestreamPressure;
  -         freestreamValue $internalField;
  +         type            fixedValue;
  +         value           $internalField;
        }
    ...
  ```

* [0.orig/U](./0.orig/U)

  ```diff
    ...
    boundaryField
    {
        inlet
        {
  -         type            freestreamVelocity;
  -         freestreamValue $internalField;
  +         type            uniformFixedValue;
  +         uniformValue    table
  +         (
  +             (0.0 (25.75 3.620 0))
  +             (1.0 (25.75 3.620 0))
  +             (1.2 (25.75 3.797 0))
  +             (1.4 (25.75 4.259 0))
  +             (1.6 (25.75 4.831 0))
  +             (1.8 (25.75 5.293 0))
  +             (2.0 (25.75 5.470 0))
  +             (2.2 (25.75 5.293 0))
  +             (2.4 (25.75 4.831 0))
  +             (2.6 (25.75 4.259 0))
  +             (2.8 (25.75 3.797 0))
  +             (3.0 (25.75 3.620 0))
  +             (7.0 (25.75 3.620 0))
  +         );
        }

        outlet
        {
  -         type            freestreamVelocity;
  -         freestreamValue $internalField;
  +         type            inletOutlet;
  +         inletValue      uniform (0 0 0);
  +         value           $internalField;
        }
    ...
  ```

* [system/controlDict](./system/controlDict)

  ```diff
    ...
  - application     simpleFoam;
  + application     pimpleFoam;

    startFrom       startTime;
    startTime       0;
    stopAt          endTime;
  - endTime         500;
  + endTime         7.0;

  - deltaT          1;
  + deltaT          1e-3;
  + adjustTimeStep  yes;
  + maxCo           1.5;
  + maxDeltaT       0.05;

  - writeControl    timeStep;
  + writeControl    adjustableRunTime;
  - writeInterval   50;
  + writeInterval   0.1;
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
  +             tolerance       1e-4;
  +             relTol          0;
  +         }
  +         U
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
  -         p               0.3;
  +         p               0.7;
  +         pFinal          1.0;
        }
        equations
        {
  -         U               0.7;
  +         U               0.9;
  +         UFinal          1.0;
  -         nuTilda         0.7;
  +         nuTilda         0.9;
  +         nuTildaFinal    1.0;
        }
    }
  ```

* [system/mapFieldsDict](./system/mapFieldsDict) (added for mapping initial fields from [10_steady_t0](../10_steady_t0/README.md))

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
  ```

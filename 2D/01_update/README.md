# Global reference model updates

This directory contains global updates to the [reference](../00_reference/README.md) model that apply to both
steady (`1*_*`) and transient (`2*_*`) cases.
Changes documented here are applied directly to the derived cases and are not documented again in the individual
case READMEs.

The following settings were changed:

* [0.orig/nut](./0.orig/nut)

  ```diff
    ...
    dimensions      [0 2 -1 0 0 0 0];

  - internalField   uniform 0.14;
  + internalField   uniform 2.1e-6;

    boundaryField
    ...
  ```

* [0.orig/nuTilda](./0.orig/nuTilda)

  ```diff
    ...
    dimensions      [0 2 -1 0 0 0 0];

  - internalField   uniform 0.14;
  + internalField   uniform 3e-5;

    boundaryField
    ...
  ```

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

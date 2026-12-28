# SimpleFoam 2D reference case

This case contains the copied tutorial case from `$FOAM_TUTORIALS/incompressible/simpleFoam/airFoil2D/`,
it should not be changed. When this case should be used as a baseline or to make changes, first copy it:

```shell
cp -r 00_reference/ XX_target/
```

It is a simpleFoam case and thus a steady state simulation of a aircraft wing. With the following already provided geometry:

![2D aircraft wing geometry](./screenshots/geometry.png)

For the simulation the following 4 variables are defined:

| Variable | Name | Dimension | Initial value |
| --- | --- | --- | --- |
| [nut](./0.orig/nut) | Turbulent kinematic viscosity | $\text{m}^2 / \text{s}$ | $0.14$ |
| [nuTilda](./0.orig/nuTilda) | - (working variable) | $\text{m}^2 / \text{s}$ | $0.14$ |
| [p](0.orig/p) | Kinematic pressure ($p / \rho$) | $\frac{\text{kg}}{\text{m s}^2} / \frac{\text{kg}}{\text{m}^3} = \text{m}^2 / \text{s}^2$ | $0$ |
| [U](0.orig/U) | Velocity | $\text{m/s}$ | $(25.75, 3.62, 0) \rightarrow \sqrt{25.75^2 + 3.62^2} \approx 26 \text{m/s}$ with an attack angle of $\arctan{3.62/25.75} \approx 8^{\circ}$ |

Converged results:

![Discrete result of p](./screenshots/discrete_result_p.png)

![Discrete result of U](./screenshots/discrete_result_U.png)

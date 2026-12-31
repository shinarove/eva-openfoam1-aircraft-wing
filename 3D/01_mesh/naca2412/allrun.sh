#!/bin/sh
cd "${0%/*}" || exit                                # Run from this directory
. ${WM_PROJECT_DIR:?}/bin/tools/RunFunctions        # Tutorial run functions
#------------------------------------------------------------------------------

# settings

    # flag to enable parallel meshing
    parallel=true

    # source geometry (relative to this mesh directory)
    stlSource="../../00_geometry/naca2412/wing.stl"


#------------------------------------------------------------------------------

if [ ! -f "$stlSource" ]
then
    echo "ERROR: Geometry STL not found at $stlSource" >&2
    exit 1
fi

mkdir -p constant/triSurface
cp -f "$stlSource" constant/triSurface/wing.stl

runApplication blockMesh

runApplication surfaceFeatureExtract

if [ "$parallel" = true ]
then
    runApplication decomposePar

    runParallel snappyHexMesh -overwrite

    runApplication reconstructParMesh -constant

    # Reconstruct optional layer diagnostic fields (nSurfaceLayers, thickness, ...)
    if [ -d processor0/0 ]
    then
        runApplication reconstructPar -time 0
    fi

    rm -rf processor*
else
    runApplication snappyHexMesh -overwrite
fi

runApplication checkMesh -allGeometry -allTopology

#------------------------------------------------------------------------------

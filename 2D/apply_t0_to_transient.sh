#!/bin/sh
cd "${0%/*}" || exit                                # Run from this directory
. ${WM_PROJECT_DIR:?}/bin/tools/RunFunctions        # Tutorial run functions
#------------------------------------------------------------------------------

STEADY_DIR="10_steady_t0"

if [ ! -d "$STEADY_DIR" ]
then
    echo "ERROR: Steady-state case '$STEADY_DIR' not found." >&2
    exit 1
fi

# Find latest numeric time directory (> 0) containing steady-state fields
latest_time=$(
    for d in "$STEADY_DIR"/*
    do
        [ -d "$d" ] || continue
        name=$(basename "$d")
        if printf '%s\n' "$name" | grep -Eq '^[0-9]+(\.[0-9]+)?$' && [ "$name" != "0" ]
        then
            if [ -f "$d/U" ] && [ -f "$d/p" ] && [ -f "$d/nut" ] && [ -f "$d/nuTilda" ]
            then
                printf '%s\n' "$name"
            fi
        fi
    done | sort -n | tail -n 1
)

if [ -z "$latest_time" ]
then
    echo "ERROR: No steady-state result found in '$STEADY_DIR'." >&2
    echo "Please run '$STEADY_DIR/allrun.sh' first." >&2
    exit 1
fi

[ -d "$STEADY_DIR/constant/polyMesh" ] || cp -rf "$STEADY_DIR/constant/polyMesh.orig" "$STEADY_DIR/constant/polyMesh"

# Apply steady-state fields to all 20_* transient cases via mapFields
found_target=false
for target in 20_*
do
    [ -d "$target" ] || continue
    found_target=true

    echo "Applying '$STEADY_DIR/$latest_time' -> '$target/0'..."
    (
        cd "$target" || exit 1
        restore0Dir
        [ -d constant/polyMesh ] || cp -rf constant/polyMesh.orig constant/polyMesh
        rm -f log.mapFields
        runApplication mapFields "../$STEADY_DIR" -sourceTime "$latest_time"
    ) || exit 1
done

if [ "$found_target" = false ]
then
    echo "ERROR: No transient case directories matching '20_*' found." >&2
    exit 1
fi

#------------------------------------------------------------------------------

"""Shared Massan character heights in Blender units, on flat ground in Stand (frame 1).
Reference: the Traveller mesh of Nigel, shoulder02, sole to crown. Exclude props.
"""
NIGEL_HEIGHT = 31.72951105318498


def target_height(*, child=False):
    return NIGEL_HEIGHT * (2 / 3 if child else 1.0)   # user 2026-12-22, first 1 / 2: too small beside the father


def verify_standing_height(obj, *, child=False):
    """Check the evaluated skin, including pose and object transforms."""
    import bpy
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    world = evaluated.matrix_world
    z = [(world @ v.co).z for v in evaluated.data.vertices]
    low, high = min(z), max(z)
    expected = target_height(child=child)
    if abs(low) > 0.0001 or abs(high - low - expected) > 0.0001:
        raise ValueError(f"{obj.name}: floor {low}, height {high-low}, expected {expected}")
    print(f"{obj.name}: floor {low:.6f}, standing height {high-low:.6f}", flush=True)

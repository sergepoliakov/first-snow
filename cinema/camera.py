from pathlib import Path
import unreal as u, os, sys, json, time, traceback, math

out = Path(os.environ["FIR_OUTPUT"]).resolve()
out.mkdir(exist_ok=True, parents=True)
job = Path(__file__).resolve().parent
V = u.Vector
R = u.Rotator
C = u.LinearColor
O = V(0, 0, 0)
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
sub = u.get_editor_subsystem(u.EditorActorSubsystem)
ed = u.get_editor_subsystem(u.UnrealEditorSubsystem)
world = ed.get_editor_world()


def spawn(cl, p=O, r=R(0, 0, 0)):
    return sub.spawn_actor_from_class(cl, p, r)


def prop(o, **kw):
    for k, v in kw.items():
        o.set_editor_property(k, v)
    return o


def xyz(x, y, z):
    return V(100 * x, -100 * y, 100 * z)


def look(x, y):
    return u.MathLibrary.find_look_at_rotation(x, y)


def note(*args):
    with open(out / "render.log", "a") as fd:
        print(*args, file=fd)
    u.log(" ".join(str(x) for x in args))


if world.get_name() != "FirstSnowV2":
    assert level.load_level("/Game/FirstSnowV2")
    world = ed.get_editor_world()
actors = {
    x.get_actor_label(): x for x in sub.get_all_level_actors() if isinstance(x, u.StaticMeshActor)
}
ble = {
    x.get_actor_label(): x.get_component_by_class(u.LightComponent)
    for x in sub.get_all_level_actors()
    if isinstance(x, u.Light)
}
config = json.loads((job / "set.json").read_text())
hero = tuple(config["hero"])
hinges = config["hinges"]
B0 = config["baseline"]
animated = {k: actors[k].static_mesh_component for k in config["animated"]}
assert set(B0) <= set(ble)
assert actors["Crimson"].static_mesh_component.get_material(0).get_path_name() == config["mat"]
note(world.get_name(), len(actors), len(ble), len(animated))


def val(n, amount):
    ble[n].set_intensity(amount)


def put(k, q, r=R(0, 0, 0), s=1.0):
    ob = actors[k]
    ob.set_actor_location_and_rotation(xyz(*q), r, False, True)
    ob.set_actor_scale3d(V(s, s, s))


cameras = []


def cli(c):
    u.SystemLibrary.execute_console_command(world, c)


for cmd in (
    "r.Translucency.AutoBeforeDOF -1",
    "r.DepthOfFieldQuality 4",
    "r.SceneColorFringeQuality 0",
    "r.MotionBlurQuality 0",
    "r.Tonemapper.Sharpen 0.2",
    "r.Shadow.MaxResolution 2048",
    "r.Shadow.MinResolution 8",
    "r.Shadow.RadiusThreshold 0.001",
    "r.AmbientOcclusionLevels 3",
    "r.BloomQuality 5",
    "r.SSR.Quality 3",
    "r.TextureStreaming 0",
    "r.TemporalAA.Upsampling 0",
    "r.Nanite 0",
):
    cli(cmd)


def scamera(
    eye,
    at,
    vfov,
    stop,
    dist=0,
    width=630,
    bloom=0.34,
    bias=0,
    sensor=24,
    filename="frame",
    vign=0.4,
):
    h = int(round(width * 16 / 9))
    p = xyz(*eye)
    q = xyz(*at)
    fov = math.degrees(2 * math.atan(width / h * math.tan(math.radians(vfov / 2))))
    a = spawn(u.SceneCapture2D, p, look(p, q))
    cap = a.get_component_by_class(u.SceneCaptureComponent2D)
    rt = u.RenderingLibrary.create_render_target2d(
        world, width, h, u.TextureRenderTargetFormat.RTF_RGBA8_SRGB, C(0.004, 0.004, 0.004, 1)
    )
    prop(
        cap,
        projection_type=u.CameraProjectionMode.PERSPECTIVE,
        fov_angle=fov,
        capture_source=u.SceneCaptureSource.SCS_FINAL_COLOR_LDR,
        texture_target=rt,
        capture_every_frame=False,
        capture_on_movement=False,
        always_persist_rendering_state=True,
        post_process_blend_weight=1.0,
    )
    post = cap.get_editor_property("post_process_settings")
    props = {
        "auto_exposure_method": u.AutoExposureMethod.AEM_MANUAL,
        "auto_exposure_apply_physical_camera_exposure": False,
        "auto_exposure_bias": float(bias),
        "bloom_intensity": float(bloom),
        "bloom_threshold": 0.85,
        "vignette_intensity": vign,
        "ambient_occlusion_intensity": 0.91,
        "ambient_occlusion_radius": 32.0,
        "motion_blur_amount": 0.0,
        "depth_of_field_focal_distance": 100 * (dist or math.dist(eye, at)),
        "depth_of_field_fstop": float(stop),
        "depth_of_field_min_fstop": 0.9,
        "depth_of_field_sensor_width": float(sensor),
        "depth_of_field_blade_count": 9,
        "depth_of_field_scale": 1.0,
    }
    for k, v in props.items():
        try:
            prop(post, **{"override_" + k: True, k: v})
        except Exception as ex:
            note("post", k, str(ex)[:160])
    prop(cap, post_process_settings=post)
    cameras.append((a, cap, rt, filename))
    return cameras[-1]


def lens(
    eye,
    at,
    vfov,
    stop,
    dist=0,
    width=594,
    bloom=0.53,
    bias=0.1,
    sensor=36,
    filename="frame",
    vign=0.56,
    contrast=1.28,
    gamma=0.85,
    sat=0.93,
    gt=None,
):
    s = scamera(eye, at, vfov, stop, dist, width, bloom, bias, sensor, filename, vign)
    a, cap, rt, fn = s
    pp = cap.get_editor_property("post_process_settings")
    for k, val in [
        ("color_contrast", contrast),
        ("color_gamma", gamma),
        ("color_saturation", sat),
    ]:
        prop(pp, **{"override_" + k: True, k: u.Vector4(val, val, val, 1.0)})
    prop(pp, override_bloom_threshold=True, bloom_threshold=0.45)
    prop(cap, post_process_settings=pp)
    if gt:
        prop(rt, target_gamma=gt)
    return s


"""Window Fir | 16 s, right handed +Z up, metres. Closed cubic B-spline at one-second knots."""
import math

seconds = 16
fps = 30
count = seconds * fps
# XYZ, aim, portrait field, stop, focus (metres), film gate, EV, glow
rail = [
    (1.609, 7.299, 1.181, 1.232, 7.548, 1.134, 28.34, 3.05, 0.410, 24, 0.037, 0.47),
    (1.647, 7.196, 1.157, 1.221, 7.541, 1.122, 30.22, 3.1, 0.492, 24, 0.025, 0.45),
    (1.674, 7.058, 1.083, 1.239, 7.534, 1.026, 29.4, 3.65, 0.638, 24, 0.05, 0.48),
    (1.688, 6.906, 1.026, 1.250, 7.524, 1.022, 30.8, 3.72, 0.757, 25, 0.06, 0.52),
    (1.727, 6.601, 0.962, 1.16, 7.61, 1.085, 37.4, 2.58, 1.022, 29, 0.09, 0.61),
    (1.875, 5.772, 0.926, 1.027, 7.773, 1.122, 49.2, 2.09, 1.953, 44, 0.239, 0.79),
    (2.017, 5.033, 0.954, 0.931, 7.877, 1.12, 56.5, 1.72, 2.734, 58, 0.354, 0.995),
    (2.105, 4.861, 1.003, 0.918, 7.906, 1.088, 55.1, 1.52, 2.876, 65, 0.35, 1.05),
    (2.285, 4.889, 1.074, 0.917, 7.913, 1.107, 54.1, 1.5, 2.911, 63, 0.35, 1.06),
    (2.503, 4.997, 1.16, 0.938, 7.91, 1.139, 53.3, 1.49, 2.938, 64, 0.37, 1.07),
    (2.749, 5.166, 1.256, 0.948, 7.892, 1.165, 53.65, 1.48, 2.921, 63, 0.34, 1.08),
    (2.964, 5.438, 1.343, 0.946, 7.856, 1.191, 54.5, 1.59, 2.805, 59, 0.32, 1.01),
    (2.919, 5.898, 1.401, 0.983, 7.815, 1.224, 50, 1.83, 2.32, 46, 0.275, 0.88),
    (2.559, 6.579, 1.441, 1.114, 7.683, 1.217, 43, 2.13, 1.641, 35, 0.174, 0.79),
    (2.056, 7.094, 1.353, 1.193, 7.573, 1.188, 35.7, 2.56, 0.911, 29, 0.112, 0.6),
    (1.720, 7.282, 1.237, 1.238, 7.552, 1.148, 30.06, 3.16, 0.518, 24, 0.065, 0.49),
]


def pose(t):
    j = math.floor(t)
    s = t - j
    w = ((1 - s) ** 3, 4 - 6 * s * s + 3 * s**3, 1 + 3 * s + 3 * s * s - 3 * s**3, s**3)
    a = [rail[(j + k - 1) % seconds] for k in range(4)]
    m = [sum(b * c for b, c in zip(col, w)) / 6 for col in zip(*a)]
    return tuple(m[:3]), tuple(m[3:6]), *m[6:]


def phase(t):
    return 2 * math.pi * (t % seconds) / seconds


from math import exp, cos, sin, pi


def ramp(a, b, x):
    s = min(1.0, max(0.0, (x - a) / (b - a)))
    return s * s * (3.0 - 2 * s)


def mix(a, b, w):
    return a + (b - a) * w


def vector_mix(a, b, w):
    return tuple(mix(u, v, w) for u, v in zip(a, b))


def spline(nodes, start, t):
    j = math.floor(t - start)
    s = t - start - j
    w = ((1 - s) ** 3, 4 - 6 * s * s + 3 * s**3, 1 + 3 * s + 3 * s * s - 3 * s**3, s**3)
    a = [nodes[min(len(nodes) - 1, max(0, j + k - 1))] for k in range(4)]
    return tuple(sum(b * c for b, c in zip(col, w)) / 6 for col in zip(*a))


icepath = [
    (-1.165, 7.411, 1.44),
    (-0.846, 7.454, 1.327),
    (-0.422, 7.535, 1.232),
    (0.113, 7.466, 1.143),
    (0.427, 7.532, 0.958),
    (0.689, 7.796, 0.542),
    (0.84, 7.856, 0.182),
    (0.908, 7.911, -0.105),
    (0.95, 7.902, -0.25),
]
# Timing reference: t=-1 first frame, t=0 the threshold, t=4.76 the impact, t=12.57 the first bell.
script_rail = [
    (-0.953, 7.46, 1.44, -1.165, 7.411, 1.44, 17.8, 6.9, 0.22, 17, -0.276, 0.37),
    (-0.660, 7.475, 1.327, -0.846, 7.454, 1.327, 18.8, 7.2, 0.19, 17, -0.32, 0.43),
    (-0.228, 7.538, 1.232, -0.422, 7.535, 1.232, 20.4, 6.2, 0.193, 17, -0.29, 0.44),
    (0.365, 7.422, 1.142, 0.113, 7.466, 1.143, 25.8, 4.25, 0.256, 18, -0.26, 0.404),
    (1.245, 7.446, 0.964, 0.427, 7.532, 0.942, 48.7, 6.42, 0.822, 28, -0.354, 0.30),
    (2.063, 7.236, 0.825, 0.811, 7.779, 0.411, 51.0, 4.28, 1.463, 27, -0.50, 0.29),
    (1.974, 7.088, 0.483, 1.06, 7.753, 0.044, 38.4, 4.72, 1.111, 27, -0.286, 0.33),
    (1.93, 7.046, 0.519, 0.951, 7.885, 0.163, 43.2, 3.92, 1.358, 25, -0.37, 0.58),
    (1.894, 6.649, 0.578, 0.929, 7.867, 0.522, 49.7, 2.64, 1.357, 29, -0.264, 0.61),
    (2.052, 5.863, 0.716, 0.935, 7.89, 0.947, 57.4, 2.19, 2.164, 36, -0.132, 0.65),
    (2.490, 5.345, 0.986, 0.923, 7.871, 1.106, 57.0, 1.96, 2.72, 40, 0.046, 0.74),
    (2.891, 5.483, 1.278, 0.903, 7.912, 1.126, 55.0, 2.024, 2.852, 45, 0.061, 0.75),
    (2.867, 5.96, 1.402, 1.01, 7.81, 1.169, 48.0, 2.04, 2.352, 43, 0.097, 0.68),
    (2.162, 6.813, 1.231, 1.218, 7.559, 1.147, 32.0, 2.29, 1.171, 33, 0.12, 0.57),
    (1.788, 7.103, 1.219, 1.224, 7.544, 1.135, 31.8, 2.8, 0.679, 28, -0.099, 0.56),
    (1.912, 6.772, 1.065, 1.086, 7.674, 0.922, 43.0, 2.33, 1.189, 31, 0.021, 0.72),
    (1.802, 5.26, 0.933, 0.936, 7.84, 1.135, 58.5, 1.85, 2.489, 46, 0.24, 0.91),
    (1.899, 4.972, 0.946, 0.934, 7.856, 1.109, 56.85, 1.66, 2.713, 55, 0.29, 1.02),
    rail[6],
    rail[7],
    rail[8],
]


# The wide sweep continues on the original periodic dolly without a speed discontinuity.
def camera_path(t):
    if t >= 17:
        eye, aim, f, st, fd, sw, ev, bl = pose(min(15.97, t - 10))
        if t > 25.36:
            v = ramp(25.36, 26.89, t)
            q = (1.23292924, 7.55027276, 1.12477842)
            eye = vector_mix(eye, (1.512, 7.379, 1.153), v)
            aim = vector_mix(aim, q, v)
            f = mix(f, 20.22, v)
            fd = mix(fd, math.dist(eye, q) - 0.044, v)
            st += 0.9 * v
            bl += 0.66 * v
        return eye, aim, f, st, fd, sw, ev, bl
    k = spline(script_rail, -2, t)
    eye = k[:3]
    aim = k[3:6]
    f, st, fd, sw, ev, bl = k[6:]
    if t < 4.73:
        eye = eye[:2] + (eye[2] - 0.0238 * (1.0 - ramp(0.08, 1.57, t)),)
        iq = ice_pos(t)
        focus = ramp(1.13, 2.18, t) * (1 - ramp(2.48, 3.13, t))
        aim = vector_mix(aim, iq, (1 - ramp(1.52, 2.79, t)) * 0.983)
        fd = mix(math.dist(eye, iq), fd, ramp(1.27, 2.65, t)) + focus * 2.27
    # A brief reaction in the camera mount follows, rather than precedes, the first fracture.
    d = max(0.0, t - 4.771)
    imp = 0.018 * exp(-8.9 * d) * sin(53 * d)
    eye = (eye[0] + imp * 0.3, eye[1] - 0.53 * imp, eye[2] + imp)
    return eye, aim, f, st, fd, sw, ev, bl


def ice_pos(t):
    x, y, z = spline(icepath, -2, t)
    return (
        x + 0.005 * sin(t * 5.0),
        y + 0.012 * sin(3.21 * t),
        max(0.004, z + 0.005 * cos(t * 4.0)),
    )


def bauble(t):
    lift = ramp(8.92, 11.085, t)
    roll = ramp(4.48, 5.79, t)
    d = max(0, t - 4.791)
    b = (
        1.144 + 0.094 * roll,
        7.482 - 0.153 * roll,
        0.0558 + 0.031 * abs(sin(17.0 * d)) * exp(-4.5 * d),
    )
    x, y, z = vector_mix(b, (1.23292924, 7.55027276, 1.12477842), lift)
    sway = max(t - 11.02, 0)
    arc = sin(lift * pi)
    return (
        x + 0.090 * arc,
        y - 0.193 * arc + 0.012 * sin(sway * 12.2) * exp(-3.6 * sway),
        z + 0.315 * arc,
    ), lift


def newcapture(W):
    global a, cap, rt, pp
    a, cap, rt, name = lens(
        *pose(0)[:5],
        width=W,
        bias=0.02,
        bloom=0.5,
        sensor=25,
        gamma=0.86,
        contrast=1.254,
        sat=0.855,
    )
    pp = cap.get_editor_property("post_process_settings")


def stage_camera(t, real):
    pos, aim, vfov, stop, fd, sensor, ev, glow = camera_path(real)
    p, q = xyz(*pos), xyz(*aim)
    a.set_actor_location_and_rotation(p, look(p, q), False, True)
    fov = math.degrees(2 * math.atan(9 / 16 * math.tan(math.radians(vfov / 2))))
    far = min(1.0, max(0.0, (fd - 0.60) / 2.2))

    def grade(k, v):
        prop(pp, **{"override_" + k: True, k: u.Vector4(*v, 1.0)})

    def ppval(k, v):
        prop(pp, **{"override_" + k: True, k: v})

    # Warm rolled highlights, clear blue-black shadow detail, matching iris compensation.
    gamma = 0.855 - 0.034 * far
    contrast = 1.263 + 0.043 * far
    grade("color_gamma", [gamma + 0.004, gamma + 0.001, gamma - 0.008])
    grade("color_contrast", [contrast + 0.012, contrast, contrast - 0.026])
    grade("color_saturation", [0.879, 0.874, 0.842])
    grade("color_gain", [1.034, 1.006, 0.966])
    grade("color_gamma_shadows", [0.993, 1.013, 1.049])
    grade("color_gain_highlights", [1.035, 1.0, 0.936])
    ppval("auto_exposure_bias", ev)
    ppval("bloom_intensity", glow)
    ppval("bloom_threshold", 0.49)
    ppval("vignette_intensity", 0.485 + 0.103 * far)
    ppval("depth_of_field_fstop", stop)
    ppval("depth_of_field_sensor_width", sensor)
    ppval("depth_of_field_focal_distance", fd * 100)
    prop(cap, fov_angle=fov, post_process_settings=pp)
    phase0 = phase(t)
    for i in range(8):
        r = phase0 + 2.399 * i
        actors["Dust" + str(i)].set_actor_location(
            xyz(
                0.047 * math.cos(r) + 0.018 * math.sin(3 * r),
                0.044 * math.sin(2 * r),
                0.093 * math.sin(r) + 0.018 * math.cos(3 * r),
            ),
            False,
            True,
        )
    for i in range(3):
        r = phase0 + 2.399 * i
        actors["Ice" + str(i)].set_actor_location(
            xyz(
                0.103 * math.cos(r),
                0.196 * math.sin(2 * r),
                -(t % seconds) / seconds * (3.5 + 0.8 * i),
            ),
            False,
            True,
        )
    for i in range(7, 18):
        r = phase0 * (3 + i % 4) + i * 2.399
        ble["PointLight" + str(i)].set_intensity(
            (4.3 + 0.85 * (i % 3))
            * (1 + 0.092 * math.sin(r) + 0.072 * math.cos(phase0 * 2 + 1.72 * i))
        )
    ble["Halo"].set_intensity(
        2.45 + 0.35 * math.sin(2 * phase0 + 0.67) + 0.14 * math.cos(phase0 * 5)
    )


def rotate_about(k, center, dest, r, scale):
    ob = actors[k]
    ob.set_actor_scale3d(V(scale, scale, scale))
    ob.set_actor_location_and_rotation(
        xyz(*dest) - u.MathLibrary.greater_greater_vector_rotator(xyz(*center) * scale, r),
        r,
        False,
        True,
    )


def on(k, b):
    comp = actors[k].static_mesh_component
    if comp.is_visible() != b:
        comp.set_visibility(b, True)


def story(t):
    for k, c in animated.items():
        c.set_custom_primitive_data_float(0, t)
    for j, (piv, v) in hinges.items():
        i = int(j)
        dt = t - 4.756 - i * 0.022
        active = max(dt, 0)
        rise = (
            ramp(0, 0.145, dt)
            * (0.79 + 0.21 * exp(-5.8 * max(0, dt - 0.136)) * cos(21.4 * (dt - 0.135)))
        ) * (1 - ramp(0.39, 1.95, dt))
        stress = ramp(4.217, 4.681, t) * (1 - ramp(-0.07, 0.16, dt)) * sin(t * 71 + i * 0.63)
        for k in ["Body", "Tip"]:
            tip = k == "Tip"
            h = ([16.0, 17.0, 11.0, 9.0, 12.0, 8.0][i] + tip * 5.1) * rise + stress * 0.27
            spin = tip * 4.6 * rise
            # Local X projected into pitch, local Y into roll. The far end stays on the floor.
            ro = R(v[1] * h, v[0] * h, spin)
            loc = (
                piv[0] - v[0] * 0.031 * rise,
                piv[1] - v[1] * 0.031 * rise,
                abs(stress) * 0.0023,
            )
            put("Board" + j + k, loc, ro)
    fl = ice_pos(t)
    ice = ramp(4.743, 4.611, t)
    on("Crystal", t < 4.77)

    def orient(v):
        return R(
            -9.0 + v * 39.0 + 8.0 * sin(3.0 * v),
            5.0 + 14.0 * sin(3.0 * v) + 69 * ramp(3.24, 4.7, v),
            -8.0 + 16.0 * sin(2.58 * v),
        )

    def crystal_size(v):
        return 0.010 * (1.0 + 0.242 * (1.0 - ramp(-0.27, 1.15, v)) + 0.92 * ramp(1.2, 2.72, v))

    if t < 4.77:
        put("Crystal", fl, orient(t), crystal_size(t) * max(ice, 0.001))
    for k in ["Crimson", "CrownPin"]:
        on(k, True)
    b, lift = bauble(t)
    rot = R(
        -77.0 * (1 - lift), 14.0 * (1 - lift), -21.0 - 0.0 + 21 * lift + sin(lift * pi) * 119.0
    )
    for k in ["Crimson", "CrownPin"]:
        rotate_about(k, hero, b, rot, 1.0)
    glass = actors["Crimson"].static_mesh_component
    glass.set_custom_primitive_data_float(1, ramp(9.19, 10.81, t))
    glass.set_custom_primitive_data_float(2, ramp(12.565, 13.74, t))
    for i in range(4):
        r = 0.734 * t + i * 1.64
        put(
            "Down" + str(i),
            (
                0.051 * sin(r),
                0.097 * cos(r * 1.71),
                -((t + 3.0) / (6.86 + i * 0.41) % 1.0) * (4.5 + 0.79 * i),
            ),
        )
    for i in range(8):
        on("Dust" + str(i), t > 12.58)
    for k in ["Chips", "Embers"]:
        on(k, 4.47 < t < 10.16)
    on("Fissure", 4.602 < t < 6.25)
    on("Below", 4.660 < t < 6.35)
    pulse = exp(-max(0, t - 4.776) * 4.1) * ramp(4.61, 4.79, t)
    seed = ramp(4.575, 4.79, t) * (1 - ramp(5.2, 6.55, t))
    dim = 1 - 0.655 * ramp(10.96, 12.36, t) * (1 - ramp(12.54, 13.4, t))
    dawn = ramp(12.54, 14.98, t)
    star = exp(-max(t - 14.824, 0.0) * 5.1) * ramp(14.74, 14.838, t)
    ignition = ramp(12.541, 12.619, t) * (1 - ramp(12.679, 13.448, t))
    val("First chime", 6.45 * ignition)
    ble["First chime"].get_owner().set_actor_location(
        xyz(
            1.366 + 0.045 * sin(8.0 * t),
            7.514 - ignition * 0.036,
            1.06 + 0.136 * ramp(12.53, 13.45, t),
        ),
        False,
        True,
    )
    val("Seam", 0.014 * ramp(3.0, 4.38, t) + 5.43 * seed + 23.0 * pulse)
    shoot = ramp(4.92, 5.69, t) * (1 - ramp(7.88, 8.76, t))
    val("Bud light", 8.19 * shoot)
    ble["Bud light"].get_owner().set_actor_location(
        xyz(
            0.894 + 0.137 * cos(t * 3.6),
            7.771 + 0.141 * sin(t * 3.6),
            0.125 + 1.90 * ramp(5.09, 8.01, t),
        ),
        False,
        True,
    )
    val(
        "Firefly",
        2.34 * ramp(2.97, 4.39, t) * (1 - ramp(5.13, 5.68, t))
        + 0.74 * ramp(6.31, 8.47, t) * (1 - ramp(9.26, 10.43, t)),
    )
    val(
        "Tinsel",
        1.19 * ramp(7.26, 9.8, t) * (1 - ramp(11.41, 12.32, t))
        + 0.83 * ramp(12.53, 12.72, t) * (1 - ramp(13.49, 14.13, t)),
    )
    val("New growth", 4.48 * ramp(5.1, 5.7, t) * (1 - ramp(8.25, 9.39, t)))
    ble["New growth"].get_owner().set_actor_location(
        xyz(0.798, 7.533, 0.253 + 1.864 * ramp(5.36, 8.1, t)), False, True
    )
    val("Nova", 15.0 * star + 0.55 * ramp(6.2, 7.7, t) * (1 - ramp(10.4, 12.0, t)))
    val("Ground wash", (0.16 + 1.98 * seed + 6.84 * pulse) * (1 - ramp(5.72, 7.2, t)))
    val("Clouds", mix(1.03, 0.015, dawn) * dim)
    val("Rim ice", mix(1.22, 0.11, dawn) * dim)
    val("Blue garden", mix(1.29, 0.34, dawn) * dim)
    val("Blue distance", mix(1.56, 0.40, dawn) * dim)
    val("Ice sparkle", (0.837 + 0.76 * cos(3.5 * t)) * (1 - ramp(1.68, 3.81, t)))
    ble["Ice sparkle"].get_owner().set_actor_location(
        xyz(fl[0] + 0.175, fl[1] - 0.121 + 0.072 * sin(t * 4.0), fl[2] + 0.125), False, True
    )
    val("Crystal edge", (1 - ramp(4.46, 4.84, t)) * (0.34 + 0.34 * sin(t * 3.57 + 0.76)))
    ble["Crystal edge"].get_owner().set_actor_location(
        xyz(fl[0] - 0.097, fl[1] + 0.111, fl[2] + 0.11), False, True
    )
    grade_on = ramp(12.45, 14.71, t)
    for k0, b0 in B0.items():
        if k0.startswith("Blue"):
            continue
        l = ble[k0]
        idx = int(k0[10:] or 1) if k0.startswith("PointLight") else -1
        if 7 <= idx <= 17:
            z = l.get_owner().get_actor_location().z
            wave = 12.586 + 2.28 * min(1, max(0, (z - 25.0) / 215.0)) ** 0.83
            l.set_intensity(
                l.get_editor_property("intensity") * ramp(wave - 0.06, wave + 0.123, t)
            )
            continue
        if k0 == "Halo":
            l.set_intensity(
                (l.get_editor_property("intensity") + star * 22) * ramp(14.72, 14.91, t)
            )
            continue
        start = {
            "PointLight": 1.78,
            "PointLight2": 0.83,
            "PointLight3": 0.37,
            "PointLight28": 0.68,
            "Glacier": 2.75,
            "RectLight2": 0.5,
            "Long window": 0.67,
            "PointLight5": 0.184,
        }.get(k0, 0.0)
        f = grade_on
        if k0 in ["PointLight18", "PointLight26"]:
            f = ramp(14.61, 14.92, t)
        elif k0 in ["PointLight19", "Low garland", "Parcel", "PointLight23"]:
            f = ramp(12.565, 12.906, t)
        elif k0 in ["Silk bounce", "Loom", "Pin spot", "Hearth"]:
            f = ramp(13.19, 13.85, t)
        silk = (
            1.65 * ramp(7.22, 7.9, t) * (1.0 - ramp(10.42, 11.56, t))
            if k0 in ["Loom", "Silk bounce"]
            else 0.0
        )
        l.set_intensity(mix(start * dim, b0, f) + b0 * silk)

    def grade(k, v):
        prop(pp, **{"override_" + k: True, k: u.Vector4(*v, 1.0)})

    # A cool, overcast exterior. The first warm light reaches the foreground before the colour grade opens up.
    if dawn < 1.0:
        far = min(1.0, max(0.0, (camera_path(t)[4] - 0.60) / 2.2))
        c = 1.263 + 0.043 * far
        gm = 0.855 - 0.034 * far
        for name, trg, src in [
            ("color_gamma", [gm + 0.004, gm + 0.001, gm - 0.008], [0.869, 0.912, 0.945]),
            ("color_contrast", [c + 0.012, c, c - 0.026], [1.26, 1.215, 1.205]),
            ("color_saturation", [0.879, 0.874, 0.842], [0.602, 0.575, 0.62]),
            ("color_gain", [1.034, 1.006, 0.966], [0.844, 0.920, 1.042]),
            ("color_gain_highlights", [1.035, 1.0, 0.936], [0.82, 0.955, 1.063]),
        ]:
            # Brief ember-coloured spill lives inside the cold palette.
            cold = vector_mix(src, trg, grade_on)
            if name == "color_gain":
                cold = vector_mix(cold, [1.07, 0.918, 0.81], seed * 0.72 + shoot * 0.25)
            if name == "color_saturation":
                cold = vector_mix(cold, [1.0, 0.75, 0.76], 0.59 * seed + 0.27 * shoot)
            grade(name, cold)
    prop(
        pp,
        auto_exposure_bias=camera_path(t)[6]
        - 0.32 * seed
        - 0.19 * pulse
        - 0.53 * (1 - dim)
        + 0.275 * star,
        bloom_intensity=camera_path(t)[7] + 0.395 * seed + 0.56 * pulse + 1.32 * star,
    )
    if t >= 25.928:
        # The final bright point comes into focus as the very same crystal. Incoming camera takes over on its branches.
        u1 = ramp(25.928, 26.713, t)
        on("Crystal", True)
        cam, aim, vf, st, fd, sw, ev, bl = camera_path(t)
        T = t - 28.0
        right = look(xyz(*cam), xyz(*aim))
        dst = 0.176
        # Reproject the incoming macro shot into this lens. The two views share one crystal silhouette.
        ei, ai, fi, *_ = camera_path(T)
        source = xyz(*ice_pos(T)) - xyz(*ei)
        basis = right.quaternion() * look(xyz(*ei), xyz(*ai)).quaternion().inversed()
        di = math.dist(ice_pos(T), ei)
        dx, dy, dz = (xyz(*cam) + basis.rotate_vector(source) * (dst / di)).to_tuple()
        scale = dst / di * math.tan(math.radians(vf * 0.5)) / math.tan(math.radians(fi * 0.5))
        rot = (basis * orient(T).quaternion()).rotator()
        put(
            "Crystal",
            (dx / 100, -dy / 100, dz / 100),
            rot,
            crystal_size(T) * max(0.002, u1 * scale),
        )
        prop(
            pp,
            depth_of_field_focal_distance=100 * mix(fd, dst, ramp(25.95, 26.445, t)),
            depth_of_field_fstop=mix(st, 7.1, u1),
            bloom_intensity=bl + 1.15 * sin(pi * u1),
            auto_exposure_bias=ev - 0.55 * u1,
        )
        val("Crystal edge", 1.01 * u1)
        ble["Crystal edge"].get_owner().set_actor_location(
            xyz(dx / 100 + 0.134, -dy / 100 + 0.051, dz / 100 + 0.111), False, True
        )
    prop(cap, post_process_settings=pp)


def frame_pose(t):
    stage_camera(t - 11, t - 1)
    story(t - 1)


write_options = prop(
    u.ImageWriteOptions(),
    format=u.DesiredImageFormat.PNG,
    compression_quality=1,
    overwrite_file=True,
    async_=True,
)


def save_fast(p):
    u.ImageWriteBlueprintLibrary.export_to_disk(rt, str(p), write_options)


tickcb = None


def take(folder="take", width=1440, samples=4, first=0, last=count, angle=155):
    global tickcb
    target = out / folder
    target.mkdir(parents=True, exist_ok=True)
    newcapture(width)
    note("negative", folder, width, samples, first, last, angle)

    def roll(dt):
        global tickcb
        j = roll.j
        i = roll.f
        tau = (((max(j, 0) + 0.5) / samples) - 0.5) * angle / 360
        frame_pose((i + tau) / fps)
        cap.capture_scene()
        if j >= 0:
            save_fast(target / f"{i:04}_{j}.png")
        roll.j += 1
        if roll.j == samples:
            roll.j = 0
            if i % 10 == 0:
                note("exposed", folder, i)
            roll.f += 1
            if i == last:
                tickcb = None
                note("complete", folder)

    roll.f = first
    roll.j = -12
    tickcb = roll


ticker = getattr(u, "EditorPythonScripting", None) or u.EditorPythonScriptingLibrary


def run_one(dt):
    global tickcb
    try:
        if run_one.i < 105:
            run_one.i += 1
            if run_one.i == 105:
                if os.environ.get("FIR_PROOF"):
                    newcapture(540)

                    def proof(dt):
                        global tickcb
                        i = [0, 209, 254, 309, 344, 487, 510, 834][proof.n // 9]
                        frame_pose(i / 30.0)
                        cap.capture_scene()
                        proof.n += 1
                        if not proof.n % 9:
                            save_fast(out / f"proof_{i:04}.png")
                            note("proof", i)
                        if proof.n == 72:
                            tickcb = None

                    proof.n = 0
                    tickcb = proof
                else:
                    take("film", 1440, 4, -30, 840, 155)
            return
        if tickcb:
            tickcb(dt)
            return
        run_one.i += 1
        if run_one.i < 145:
            return
        (out / "done").write_text("ok")
    except Exception:
        note(traceback.format_exc())
    u.unregister_slate_post_tick_callback(handle)
    ticker.set_keep_python_script_alive(False)


run_one.i = 0
handle = u.register_slate_post_tick_callback(run_one)
ticker.set_keep_python_script_alive(True)

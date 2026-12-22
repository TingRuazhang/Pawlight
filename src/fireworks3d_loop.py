"""固定三脚架黄金机位 + 数学级首尾无缝周期循环 3D 建模庄园烟花盛典。

特点：
1. 摄影机固定在正面居中仰拍黄金机位（零晃动、零反复运镜），完整呈现欧式圣诞庄园四个尖塔、
   金色灯海与上方辽阔深蓝星幕；
2. 12 朵纤细高饱和 3D 光追礼花（金丝垂柳、玫瑰双环、极光冰蓝、丁香紫辉）及其同步色温的
   Cycles 3D 点光源全部按 PERIOD = 4.0s（96 帧 @24fps）数学取模周期运行，确保第 0 帧与第 96 帧
   在几何坐标、粒子亮度与庄园屋顶彩光反光上 100% 首尾无缝衔接，实现永不停歇的 3D 烟花背景！
"""
from pathlib import Path
import sys
import math
import time
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from craft import *
import craft as C
import forest as F

scene = setup("1A3562", 0.22, 0.04)
F.allmats()
from forest import *
import stone as S

S.palette()
import manor as M
import garden as G

TOTAL_FRAMES = 96
PERIOD = TOTAL_FRAMES / 24.0  # 4.0 秒精确无缝大周期

PALETTES = [
    ("FFF3C4", "FFB833", "E86A17", "FFBA49"),  # 皇家香槟金
    ("FFD6D6", "FF495C", "B81D42", "FF5968"),  # 玫瑰珊瑚红
    ("D4F5FF", "3BC4FF", "1E6BFF", "4BC2FF"),  # 极光冰川蓝
    ("F4D6FF", "C25BFF", "782BE8", "BE68FF"),  # 梦幻丁香紫
    ("FFF2C9", "FFD052", "49C6FF", "FFCC66"),  # 金蓝双环星芒
]


def enable_optical_glare() -> None:
    """启用 Blender 合成器光学 Fog Glow 柔辉光，使纤细 3D 烟花更具电影镜头光晕。"""
    try:
        scene.use_nodes = True
        tree = getattr(scene, "compositing_node_group", None) or getattr(scene, "node_tree", None)
        if tree is None:
            return
        nodes = tree.nodes
        links = tree.links
        rl = next((n for n in nodes if n.type == "R_LAYERS"), None)
        comp = next((n for n in nodes if n.type in ("COMPOSITE", "GROUP_OUTPUT")), None)
        if rl is None or comp is None:
            return
        glare = nodes.new("CompositorNodeGlare")
        glare.glare_type = "FOG_GLOW"
        if hasattr(glare, "quality"):
            glare.quality = "HIGH"
        if hasattr(glare, "threshold"):
            glare.threshold = 1.4
        if hasattr(glare, "size"):
            glare.size = 7
        links.new(rl.outputs[0], glare.inputs[0])
        links.new(glare.outputs[0], comp.inputs[0])
    except Exception:
        pass


class LoopingFireworkShow3D:
    """严格周期无缝衔接的三维物理烟花与动态庄园反光系统。"""

    def __init__(self) -> None:
        # 12 枚均匀错峰分布在 4.0 秒大周期内的 3D 礼花（每 0.33 秒都有新礼花绽放，永不断档）
        # (周期内爆炸时刻秒, 爆炸中心(x, y, z), 初速度, 色板, 形态)
        self.specs = [
            (0.15, (  0.2, 19.0, 29.8), 17.5, 0, "double"),
            (0.48, (-16.8, 22.5, 25.2), 14.4, 1, "willow"),
            (0.82, ( 17.2, 22.0, 26.0), 14.8, 2, "chrysanthemum"),
            (1.16, ( -8.6, 19.5, 30.2), 16.2, 4, "double"),
            (1.50, (  9.8, 19.5, 28.6), 15.6, 0, "willow"),
            (1.84, (-21.8, 24.5, 24.0), 13.6, 3, "chrysanthemum"),
            (2.18, (  0.0, 18.0, 31.4), 18.4, 1, "double"),
            (2.52, ( 21.6, 24.0, 24.5), 14.0, 0, "willow"),
            (2.86, (-11.6, 20.5, 28.0), 16.0, 2, "double"),
            (3.20, ( 10.8, 19.0, 30.0), 16.5, 3, "chrysanthemum"),
            (3.54, (-18.5, 22.0, 26.8), 14.8, 4, "willow"),
            (3.84, (  5.2, 18.5, 29.0), 17.2, 0, "double"),
        ]

        self.particles = []
        self.rockets = []
        self.lights = []

        self.mats = []
        for c_core, c_mid, c_tail, _ in PALETTES:
            self.mats.append(glow(c_core, 9.5))
            self.mats.append(glow(c_mid, 6.8))
            self.mats.append(glow(c_tail, 4.2))
        self.rocket_mat_idx = len(self.mats)
        self.mats.append(glow("FFE099", 8.5))

        self._init_physics()
        self._build_mesh()
        self._build_lights()

    def _init_physics(self) -> None:
        r = np.random.default_rng(20270101)
        for t_burst, center, speed, pal_idx, kind in self.specs:
            cx, cy, cz = center
            self.rockets.append({
                "t_burst": t_burst,
                "rise_dur": 0.62,
                "start": np.array([cx + r.uniform(-1.8, 1.8), cy + 1.5, 9.5], dtype=np.float32),
                "end": np.array([cx, cy, cz], dtype=np.float32),
            })

            n_sparks = 320 if kind == "double" else (280 if kind == "willow" else 260)
            for i in range(n_sparks):
                idx_f = (i + 0.5) / n_sparks
                u = max(-1.0, min(1.0, 1.0 - 2.0 * idx_f + r.uniform(-0.04, 0.04)))
                phi = i * 2.39996323 + r.uniform(-0.12, 0.12)
                sin_t = math.sqrt(max(0.0, 1.0 - u * u))
                dir_v = np.array([sin_t * math.cos(phi), sin_t * math.sin(phi), u], dtype=np.float32)

                is_inner = (kind == "double" and i % 3 == 0)
                if kind == "double":
                    spd = speed * (r.uniform(0.45, 0.56) if is_inner else r.uniform(0.88, 1.08))
                elif kind == "willow":
                    spd = speed * r.uniform(0.58, 1.05)
                else:
                    spd = speed * r.uniform(0.72, 1.08)

                drag = 1.42 if kind == "willow" else 1.74
                grav = 5.1 if kind == "willow" else 3.6
                # 确保粒子最大寿命严格小于 PERIOD，实现数学上 100% 完美的周期首尾衔接
                life = r.uniform(2.05, 2.65) if kind == "willow" else r.uniform(1.50, 2.05)
                sub = 0 if is_inner else (1 if i % 3 else 2)
                mat_i = pal_idx * 3 + sub
                thickness = r.uniform(0.042, 0.068) if kind == "willow" else r.uniform(0.048, 0.080)
                trail_dt = 0.42 if kind == "willow" else 0.27

                self.particles.append({
                    "t_burst": t_burst,
                    "origin": np.array([cx, cy, cz], dtype=np.float32),
                    "vel": dir_v * spd,
                    "drag": drag,
                    "grav": grav,
                    "life": life,
                    "mat": mat_i,
                    "thick": thickness,
                    "trail_dt": trail_dt,
                    "twinkle": (i % 5 == 0),
                    "phase": float(r.uniform(0.0, math.tau)),
                })

    def _build_mesh(self) -> None:
        total_items = len(self.particles) + len(self.rockets)
        verts = np.zeros((total_items * 6, 3), dtype=np.float32)
        faces = []
        mat_indices = []
        for idx in range(total_items):
            b = idx * 6
            faces.extend([
                (b + 0, b + 1, b + 2),
                (b + 0, b + 2, b + 3),
                (b + 0, b + 3, b + 4),
                (b + 0, b + 4, b + 1),
                (b + 5, b + 2, b + 1),
                (b + 5, b + 3, b + 2),
                (b + 5, b + 4, b + 3),
                (b + 5, b + 1, b + 4),
            ])
            m_idx = self.particles[idx]["mat"] if idx < len(self.particles) else self.rocket_mat_idx
            mat_indices.extend([m_idx] * 8)

        me = B.data.meshes.new("Fireworks3D_Loop")
        me.from_pydata(verts.tolist(), [], faces)
        for m in self.mats:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", np.asarray(mat_indices, dtype=np.int32))
        self.mesh_obj = mob(me, zero, name="Fireworks3D_Loop")
        self.mesh_obj.visible_shadow = False
        self.buf = np.zeros((total_items, 6, 3), dtype=np.float32)

    def _build_lights(self) -> None:
        for s_idx, (t_burst, center, _, pal_idx, _) in enumerate(self.specs):
            l_obj = lamp(center, 0.0, PALETTES[pal_idx][3], 4.5, name=f"FW_LoopLight_{s_idx}")
            self.lights.append((l_obj, t_burst))

    @staticmethod
    def _pos_at(origin: np.ndarray, vel: np.ndarray, drag: float, grav: float, dt: float) -> np.ndarray:
        if dt <= 0.0:
            return origin
        exp_term = (1.0 - math.exp(-drag * dt)) / drag
        pos = origin + vel * exp_term
        pos[2] -= 0.5 * grav * dt * dt
        return pos

    @staticmethod
    def _write_streak(dst: np.ndarray, head: np.ndarray, tail: np.ndarray, radius: float) -> None:
        vec = head - tail
        length = float(np.linalg.norm(vec))
        if length < 1e-4:
            dst[:] = -500.0
            return
        fwd = vec / length
        ref = np.array([0.0, 0.0, 1.0], dtype=np.float32) if abs(fwd[2]) < 0.9 else np.array([1.0, 0.0, 0.0], dtype=np.float32)
        side1 = np.cross(fwd, ref)
        side1 /= max(1e-6, float(np.linalg.norm(side1)))
        side2 = np.cross(fwd, side1)

        mid = tail + vec * 0.82
        dst[0] = head
        dst[1] = mid + side1 * radius
        dst[2] = mid + side2 * radius
        dst[3] = mid - side1 * radius
        dst[4] = mid - side2 * radius
        dst[5] = tail

    def update(self, frame_num: int) -> None:
        """按严格周期 t = (frame_num % TOTAL_FRAMES) / 24.0 更新全部 3D 礼花与点光源。"""
        t = (frame_num % TOTAL_FRAMES) / 24.0
        self.buf[:] = -500.0

        for idx, p in enumerate(self.particles):
            # 周期取模：在 t=0 与 t=PERIOD 处完全连续无跳变
            age = (t - p["t_burst"]) % PERIOD
            if age <= 0.0 or age >= p["life"]:
                continue
            life_frac = 1.0 - age / p["life"]
            if p["twinkle"] and life_frac < 0.45:
                # 使用周期整数倍频率，保证闪烁相位也在 PERIOD 处无缝衔接
                if math.sin((math.tau * 22.0 / PERIOD) * t + p["phase"]) < -0.1:
                    continue
            head = self._pos_at(p["origin"], p["vel"], p["drag"], p["grav"], age)
            tail_age = max(0.0, age - p["trail_dt"] * (0.45 + 0.55 * life_frac))
            tail = self._pos_at(p["origin"], p["vel"], p["drag"], p["grav"], tail_age)
            rad = p["thick"] * (0.28 + 0.72 * life_frac)
            self._write_streak(self.buf[idx], head, tail, rad)

        base_r = len(self.particles)
        for r_idx, rk in enumerate(self.rockets):
            # 火箭在 t_burst 之前 rise_dur 秒内升空（周期取模）
            time_to_burst = (rk["t_burst"] - t) % PERIOD
            if 0.0 < time_to_burst <= rk["rise_dur"]:
                u = 1.0 - time_to_burst / rk["rise_dur"]
                e = 1.0 - (1.0 - u) ** 2.1
                e_prev = 1.0 - (1.0 - max(0.0, u - 0.16)) ** 2.1
                head = rk["start"] + (rk["end"] - rk["start"]) * e
                tail = rk["start"] + (rk["end"] - rk["start"]) * e_prev
                self._write_streak(self.buf[base_r + r_idx], head, tail, 0.075)

        self.mesh_obj.data.vertices.foreach_set("co", self.buf.reshape(-1))
        self.mesh_obj.data.update()

        for l_obj, t_burst in self.lights:
            age = (t - t_burst) % PERIOD
            if 0.0 <= age <= 2.1:
                pulse = math.exp(-age * 2.2) * (1.0 - math.exp(-age * 36.0))
                l_obj.data.energy = 230000.0 * pulse
            else:
                l_obj.data.energy = 0.0


def build_scene() -> LoopingFireworkShow3D:
    t0 = time.time()
    M.building()
    G.build()
    sky_ext = gradient("1B3B66", "020614", 0.74, mid=(0.45, "0A1D42"))
    invisible(box((0, 74, 42), (320, 0.4, 130), sky_ext))
    enable_optical_glare()
    show = LoopingFireworkShow3D()
    # 固定正面居中仰拍黄金机位：庄园端庄对称、上方星幕辽阔、永不晃动不反复运镜
    camera((0.0, -61.8, 4.4), (0.0, 0.0, 12.6), 33.2, 0.0)
    M.turn(0, 0)
    print(f"Fireworks3D Loop Ready: {len(B.data.objects)} objects in {time.time()-t0:.1f}s", flush=True)
    return show


def main() -> None:
    a = args()
    job, frames, width, samples = a[:4]
    out_dir = P / (a[4] if len(a) > 4 else "raw")
    show = build_scene()
    for f in seq(frames):
        out = out_dir / f"{job}_{f:04d}.png"
        if "resume" in a and out.exists():
            continue
        show.update(f)
        render(out, int(width), int(samples))


if __name__ == "__main__":
    main()

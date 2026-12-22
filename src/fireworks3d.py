"""欧式圣诞庄园 3D 建模烟花盛典渲染脚本（Cycles 光追 + 光学 Fog Glow 真 3D 烟花）。

在既有的欧式圣诞庄园 3D 场景（manor + garden）正后上方三维空间内，
以纤细流光 3D 几何体构建多层次礼花弹（升空尾迹、三维球面菊花、双环礼花、
长垂柳金丝与闪烁星尘），结合 Blender 原生光学 Fog Glow 辉光合成与同步色温的
Cycles 三维点光源，使每一次烟花绽放都色彩浓郁、丝缕分明，并将真实光影映照在
庄园尖塔、屋顶积雪、石墙与庭院雪松上。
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


# 浓郁高饱和烟花色板（核心高光、主体流光、柔长尾焰、3D 环境照明点光源色）
PALETTES = [
    ("FFF3C4", "FFB833", "E86A17", "FFBA49"),  # 皇家香槟金
    ("FFD6D6", "FF495C", "B81D42", "FF5968"),  # 玫瑰珊瑚红
    ("D4F5FF", "3BC4FF", "1E6BFF", "4BC2FF"),  # 极光冰川蓝
    ("F4D6FF", "C25BFF", "782BE8", "BE68FF"),  # 梦幻丁香紫
    ("FFF2C9", "FFD052", "49C6FF", "FFCC66"),  # 金蓝双环星芒
]


def enable_optical_glare() -> None:
    """在 Blender 5.x 合成器中启用电影级光学 Fog Glow 柔光晕，让细丝 3D 烟花产生真实镜头辉光。"""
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
        if hasattr(glare, "mix"):
            glare.mix = 0.0
        links.new(rl.outputs[0], glare.inputs[0])
        links.new(glare.outputs[0], comp.inputs[0])
        print("Compositor FOG_GLOW enabled.", flush=True)
    except Exception as exc:
        print("Compositor glare skipped:", exc, flush=True)


class FireworkShow3D:
    """管理三维空间内全部礼花弹的物理运动、纤细 3D 流光网格更新与同步动态点光源。"""

    def __init__(self) -> None:
        # 14 枚错峰升空绽放的 3D 礼花弹，铺满庄园四个尖塔正上与左右辽阔星幕
        # (发射帧, 爆炸帧, 爆炸中心(x, y, z), 爆炸半径速度, 色板索引, 礼花形态)
        self.specs = [
            (-16,   2, ( -1.2, 20.0, 26.8), 16.5, 0, "willow"),
            ( -8,  12, (-17.5, 23.0, 24.5), 14.2, 1, "double"),
            ( -4,  18, ( 18.0, 22.5, 25.0), 14.8, 2, "chrysanthemum"),
            (  8,  30, ( -8.8, 19.0, 29.8), 16.0, 4, "double"),
            ( 15,  38, ( 10.5, 19.5, 28.4), 15.8, 0, "willow"),
            ( 24,  48, (-22.0, 25.0, 23.5), 13.8, 3, "chrysanthemum"),
            ( 30,  54, (  0.6, 18.0, 31.2), 18.5, 0, "double"),
            ( 38,  62, ( 22.2, 24.5, 24.0), 14.0, 1, "double"),
            ( 46,  70, (-12.0, 20.5, 28.2), 16.2, 2, "willow"),
            ( 54,  78, (  8.0, 18.5, 30.0), 17.0, 4, "double"),
            ( 62,  86, (-19.2, 22.5, 25.6), 14.6, 0, "willow"),
            ( 68,  92, ( 16.5, 21.5, 26.5), 15.0, 3, "chrysanthemum"),
            ( 74,  98, ( -4.2, 18.0, 29.2), 18.0, 1, "double"),
            ( 80, 104, (  4.5, 17.5, 30.8), 18.8, 0, "willow"),
        ]

        self.particles = []
        self.rockets = []
        self.lights = []

        # 克制精准的发光强度，让 AgX 色调映射保留饱和华丽的金/红/蓝/紫色泽而不过曝成死白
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
        """基于固定随机种子预生成所有 3D 礼花纤细流光粒子，确保帧间运动 100% 连续。"""
        r = np.random.default_rng(20271226)
        for f_launch, f_burst, center, speed, pal_idx, kind in self.specs:
            cx, cy, cz = center
            t_launch = f_launch / 24.0
            t_burst = f_burst / 24.0
            self.rockets.append({
                "t0": t_launch,
                "t1": t_burst,
                "start": np.array([cx + r.uniform(-2.0, 2.0), cy + 1.5, 9.5], dtype=np.float32),
                "end": np.array([cx, cy, cz], dtype=np.float32),
            })

            # 高密度纤细射线（280 ~ 340 根/朵），打造舒展绵密的电影级烟花伞面
            n_sparks = 340 if kind == "double" else (300 if kind == "willow" else 280)
            for i in range(n_sparks):
                # 黄金螺旋球面分布 + 轻微自然扰动，避免球心扎堆、外轮廓极圆润优雅
                idx_f = (i + 0.5) / n_sparks
                u = 1.0 - 2.0 * idx_f + r.uniform(-0.04, 0.04)
                u = max(-1.0, min(1.0, u))
                phi = i * 2.39996323 + r.uniform(-0.12, 0.12)
                sin_t = math.sqrt(max(0.0, 1.0 - u * u))
                dir_v = np.array([sin_t * math.cos(phi), sin_t * math.sin(phi), u], dtype=np.float32)

                is_inner = (kind == "double" and i % 3 == 0)
                if kind == "double":
                    spd = speed * (r.uniform(0.45, 0.56) if is_inner else r.uniform(0.88, 1.08))
                elif kind == "willow":
                    spd = speed * r.uniform(0.58, 1.06)
                else:
                    spd = speed * r.uniform(0.72, 1.08)

                drag = 1.38 if kind == "willow" else 1.72
                grav = 5.2 if kind == "willow" else 3.6
                life = r.uniform(2.25, 2.95) if kind == "willow" else r.uniform(1.55, 2.20)
                # 色彩层次：内芯亮白金，中段主体饱和色，尾段加深色渐变
                sub = 0 if is_inner else (1 if i % 3 else 2)
                mat_i = pal_idx * 3 + sub
                # 纤细优雅的光丝半径（绝不再变成粗白块）
                thickness = r.uniform(0.042, 0.068) if kind == "willow" else r.uniform(0.048, 0.082)
                trail_dt = 0.44 if kind == "willow" else 0.28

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
        """构建合并式 3D 烟花流光网格（每根流光为 6 顶点 8 三角面细长纺锤体）。"""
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

        me = B.data.meshes.new("Fireworks3D_Streaks")
        me.from_pydata(verts.tolist(), [], faces)
        for m in self.mats:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", np.asarray(mat_indices, dtype=np.int32))
        self.mesh_obj = mob(me, zero, name="Fireworks3D_Streaks")
        self.mesh_obj.visible_shadow = False
        self.buf = np.zeros((total_items, 6, 3), dtype=np.float32)

    def _build_lights(self) -> None:
        """为每朵烟花绑定同步色温的真实 Cycles 3D 点光源，照亮庄园尖塔雪顶与庭院松林。"""
        for s_idx, (_, f_burst, center, _, pal_idx, _) in enumerate(self.specs):
            light_col = PALETTES[pal_idx][3]
            l_obj = lamp(center, 0.0, light_col, 4.5, name=f"FW_Light_{s_idx}")
            self.lights.append((l_obj, f_burst / 24.0))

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
        """按帧号实时更新三维流光顶点与环境反光点光源能量。"""
        t = frame_num / 24.0
        self.buf[:] = -500.0

        for idx, p in enumerate(self.particles):
            age = t - p["t_burst"]
            if age <= 0.0 or age >= p["life"]:
                continue
            life_frac = 1.0 - age / p["life"]
            if p["twinkle"] and life_frac < 0.45:
                if math.sin(t * 34.0 + p["phase"]) < -0.1:
                    continue
            head = self._pos_at(p["origin"], p["vel"], p["drag"], p["grav"], age)
            tail_age = max(0.0, age - p["trail_dt"] * (0.45 + 0.55 * life_frac))
            tail = self._pos_at(p["origin"], p["vel"], p["drag"], p["grav"], tail_age)
            rad = p["thick"] * (0.28 + 0.72 * life_frac)
            self._write_streak(self.buf[idx], head, tail, rad)

        base_r = len(self.particles)
        for r_idx, rk in enumerate(self.rockets):
            if rk["t0"] <= t < rk["t1"]:
                u = (t - rk["t0"]) / max(0.01, rk["t1"] - rk["t0"])
                e = 1.0 - (1.0 - u) ** 2.1
                e_prev = 1.0 - (1.0 - max(0.0, u - 0.16)) ** 2.1
                head = rk["start"] + (rk["end"] - rk["start"]) * e
                tail = rk["start"] + (rk["end"] - rk["start"]) * e_prev
                self._write_streak(self.buf[base_r + r_idx], head, tail, 0.075)

        self.mesh_obj.data.vertices.foreach_set("co", self.buf.reshape(-1))
        self.mesh_obj.data.update()

        for l_obj, t_burst in self.lights:
            age = t - t_burst
            if 0.0 <= age <= 2.0:
                pulse = math.exp(-age * 2.2) * (1.0 - math.exp(-age * 36.0))
                l_obj.data.energy = 230000.0 * pulse
            else:
                l_obj.data.energy = 0.0


def build_scene() -> FireworkShow3D:
    """构建完整的 3D 欧式圣诞庄园雪夜庭院，扩大无缝星幕并植入 3D 烟花系统。"""
    t0 = time.time()
    M.building()
    G.build()
    # 延伸后方夜空渐变幕布，彻底消除广角仰拍时顶部边缘接缝
    sky_ext = gradient("1B3B66", "020614", 0.74, mid=(0.45, "0A1D42"))
    invisible(box((0, 74, 42), (320, 0.4, 130), sky_ext))
    enable_optical_glare()
    show = FireworkShow3D()
    print(f"Fireworks3D v2 Scene Ready: {len(B.data.objects)} objects in {time.time()-t0:.1f}s", flush=True)
    return show


def pose_camera(f: int, total: int = 120) -> None:
    """电影级广角仰拍缓慢摇移推镜，无顶部接缝，完整呈现庄园四个尖塔、金色灯海与漫天 3D 烟花。"""
    u = clamp(f / max(1, total - 1))
    s = sm(u)
    pos = (-3.4 + 6.2 * s, -64.0 + 6.8 * s, 4.0 + 1.2 * s)
    aim = (0.0, 0.0, 12.2 + 0.8 * s)
    lens = 32.8 + 1.8 * s
    camera(pos, aim, lens, 0.0)
    M.turn(0, 0)


def main() -> None:
    a = args()
    job, frames, width, samples = a[:4]
    out_dir = P / (a[4] if len(a) > 4 else "tests")
    show = build_scene()
    for f in seq(frames):
        out = out_dir / f"{job}_{f:04d}.png"
        if "resume" in a and out.exists():
            continue
        pose_camera(f, 120)
        show.update(f)
        render(out, int(width), int(samples))


if __name__ == "__main__":
    main()

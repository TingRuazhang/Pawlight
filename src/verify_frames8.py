"""八相框零重叠几何校验与预览渲染工具。

用于在正式批量渲染前，通过真实摄影机投影（world_to_camera_view）精确校验
圣诞树上八个用户相框的 2D 屏幕包围盒是否互不遮挡、不遮挡树顶星与礼盒列车，
并输出 render/board8.json 供网页端 3D 透视贴图和热区交互使用。
"""
from pathlib import Path
import sys
import json

sys.path.insert(0, str(Path(__file__).parent))
from entry import *
from bpy_extras.object_utils import world_to_camera_view


def px(v):
    """将 3D 世界坐标投影为 1920×1080 屏幕像素坐标。"""
    u = world_to_camera_view(C.scene, C.cam, V(v))
    return [round(1920 * u.x, 3), round(1080 * (1 - u.y), 3)]


def quad_box(ob, w, h):
    """计算画芯或外框四角（左上、右上、右下、左下）的 2D 屏幕像素坐标。"""
    return [
        px(ob.matrix_world @ V((x * w * 0.5, 0, z * h * 0.5)))
        for x, z in [(-1, 1), (1, 1), (1, -1), (-1, -1)]
    ]


def bbox(pts):
    """返回点集的轴对齐二维包围盒 (min_x, min_y, max_x, max_y)。"""
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return (min(xs), min(ys), max(xs), max(ys))


def check_layout():
    """在停稳帧（f=335）检测八相框投影间距并保存 board8.json。"""
    a = args()
    do_render = 'norender' not in a
    width = int(a[0]) if len(a) > 0 and a[0].isdigit() else 1280
    samples = int(a[1]) if len(a) > 1 and a[1].isdigit() else 16

    stage(show_bear=False)
    C.scene.render.resolution_x = 1920
    C.scene.render.resolution_y = 1080
    doorpose(335)
    B.context.view_layer.update()

    pics = []
    outers = []
    for idx, (piv, sw, ry, rz, surf) in enumerate(T.frames):
        w_img = float(surf.get('pw', T.pw))
        h_img = float(surf.get('ph', T.ph))
        fw = float(surf.get('fw', w_img + 0.14))
        fh = float(surf.get('fh', h_img + 0.165))
        pic_q = quad_box(surf, w_img, h_img)
        # 外框包含金属边框与少量挂绳留白
        out_q = quad_box(surf, fw, fh)
        pics.append(pic_q)
        outers.append(out_q)

    star_pos = px(T.toppers[-1].matrix_world.translation)
    gift_pts = [px(c.matrix_world @ V((0, -0.335, 0.28))) for c, *_ in G.boxes]
    gift_tops = [px(c.matrix_world @ V((0, -0.335, 0.72))) for c, *_ in G.boxes]

    print("=== 八相框 1920x1080 屏幕包围盒报告 ===", flush=True)
    bbs = []
    for i, oq in enumerate(outers):
        b = bbox(oq)
        bbs.append(b)
        print(f"Frame {i}: x=[{b[0]:.1f}, {b[2]:.1f}] (w={b[2]-b[0]:.1f}), y=[{b[1]:.1f}, {b[3]:.1f}] (h={b[3]-b[1]:.1f})", flush=True)

    overlaps = 0
    min_gap = 9999.0
    for i in range(len(bbs)):
        for j in range(i + 1, len(bbs)):
            ax0, ay0, ax1, ay1 = bbs[i]
            bx0, by0, bx1, by1 = bbs[j]
            dx = max(bx0 - ax1, ax0 - bx1)
            dy = max(by0 - ay1, ay0 - by1)
            if dx < 0 and dy < 0:
                overlaps += 1
                print(f"[OVERLAP!] Frame {i} & Frame {j}: overlap_x={-dx:.1f}px, overlap_y={-dy:.1f}px", flush=True)
            else:
                gap = max(dx, dy)
                min_gap = min(min_gap, gap)

    print(f"Tree star center: {star_pos}", flush=True)
    print(f"Gift box centers: {gift_pts}", flush=True)
    print(f"Gift box tops min_y: {min(p[1] for p in gift_tops):.1f}px", flush=True)
    print(f"Total overlaps: {overlaps}, min_gap={min_gap:.1f}px", flush=True)

    board_data = {
        "frame": 335,
        "width": 1920,
        "height": 1080,
        "pics": pics,
        "outers": outers,
        "gifts": gift_pts,
        "star": star_pos,
    }
    (P / "render" / "board8.json").write_text(
        json.dumps(board_data, ensure_ascii=False, indent=2), encoding="utf8"
    )
    print("Saved render/board8.json", flush=True)

    if do_render:
        render(P / "tests" / "photos8_v2_335.png", width, samples)


if __name__ == "__main__":
    check_layout()

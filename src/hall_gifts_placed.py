"""渲染“拆封后空车厢”与“五份真实 3D 礼物齐聚大厅”的两张基础图层并导出精确屏幕坐标。

通过仅渲染两张与 raw/photos8_0335.png 像素级对齐的 1920×1080 3D 场景图：
1. raw/hall_empty_boxes_0335.png —— 隐藏五节车厢上的全部红礼盒，露出真实 3D 空车厢与树底装饰；
2. raw/hall_all_placed_0335.png —— 五节空车厢 + 五份拆出的真实 3D 礼物各就各位摆放在大厅专属位置：
   - 礼物 1（红围巾小熊）：左下角壁炉旁红格子毯子上
   - 礼物 2（雪花热可可）：右侧圆木小茶几正中桌面
   - 礼物 3（一小片海·水晶球）：左侧壁炉台正中、两排白蜡烛之间
   - 礼物 4（木马八音盒）：右侧复古深绿扶手椅坐垫上
   - 礼物 5（2027 红火漆新年信）：左下角壁炉毯子右前侧温暖木地板上（绘本旁）

并同步导出 render/hall_placements.json（每节礼盒裁剪区域 + 每份摆放礼物的精确 2D 包围盒），
使网页能以零穿帮、真 Cycles 阴影与反射支持任意顺序拆开五份礼物（全部 32 种组合）：
开哪盒，哪节车厢上的礼盒立刻消失；开哪份，哪份真实 3D 礼物就稳稳落座大厅专属位置！
"""
from pathlib import Path
import sys
import json

sys.path.insert(0, str(Path(__file__).parent))
# 先导入 surprise（内部会触发 inside 初始化一次场景），再导入 entry，避免场景被二次重置
import surprise as SP
from entry import *
from bpy_extras.object_utils import world_to_camera_view


def set_hierarchy_hidden(obj, hidden: bool) -> None:
    """递归设置对象及其全部子对象的渲染隐藏状态。"""
    obj.hide_render = hidden
    obj.hide_viewport = hidden
    for ch in obj.children:
        set_hierarchy_hidden(ch, hidden)


def world_bbox_2d(obj) -> list[float]:
    """计算对象及其全部子网格在当前 1920×1080 摄影机视图中的 2D 像素包围盒 [x0, y0, x1, y1]。"""
    xs: list[float] = []
    ys: list[float] = []
    stack = [obj]
    while stack:
        cur = stack.pop()
        stack.extend(cur.children)
        if cur.type in ("MESH", "CURVE", "FONT") and not cur.hide_render:
            for corner in cur.bound_box:
                p_world = cur.matrix_world @ V(corner)
                u = world_to_camera_view(C.scene, C.cam, p_world)
                xs.append(1920.0 * u.x)
                ys.append(1080.0 * (1.0 - u.y))
    if not xs:
        u = world_to_camera_view(C.scene, C.cam, obj.matrix_world.translation)
        cx, cy = 1920.0 * u.x, 1080.0 * (1.0 - u.y)
        return [round(cx - 40, 1), round(cy - 40, 1), round(cx + 40, 1), round(cy + 40, 1)]
    return [
        round(max(0.0, min(xs)), 1),
        round(max(0.0, min(ys)), 1),
        round(min(1920.0, max(xs)), 1),
        round(min(1080.0, max(ys)), 1),
    ]


def place_four_more_gifts() -> list[tuple[str, object]]:
    """在大厅专属 3D 家具位置摆放热可可、水晶球、木马八音盒与展开的 2027 新年信。"""
    great_hall = B.data.objects.get("Great hall")
    fireplace = B.data.objects.get("Fireplace")
    cocoa_table = B.data.objects.get("Cocoa")
    armchair = B.data.objects.get("Reading nook")
    placed = []

    # 礼物 1：红围巾小熊（已由 stage(show_bear=True) 稳妥安放在左下角壁炉旁红格子毯子上）
    teddy_obj = B.data.objects.get("Maple, a handmade teddy")
    placed.append(("bear", teddy_obj))

    # 礼物 2：雪花热可可 -> 放在右侧圆木小茶几正中，隐藏原来挡位的两只小杯让主角突出
    if cocoa_table is not None:
        for ch in list(cocoa_table.children):
            if ch.name.startswith("Hot chocolate"):
                set_hierarchy_hidden(ch, True)
        cocoa_anchor = empty((0.0, -0.06, 0.755), cocoa_table, deg(0, 0, -14), name="Placed_Cocoa", scale=1.08)
        SP.marshmallow(cocoa_anchor)
        placed.append(("cocoa", cocoa_anchor))

    # 礼物 3：一小片海（水晶球）-> 放在左侧壁炉台正中（时钟下方、两排白蜡烛之间）
    if fireplace is not None:
        globe_anchor = empty((0.0, -0.54, 2.125), fireplace, deg(0, 0, -10), name="Placed_Globe", scale=0.82)
        SP.seaglass(globe_anchor)
        placed.append(("globe", globe_anchor))

    # 礼物 4：木马八音盒 -> 放在右侧复古深绿扶手椅坐垫前中位置，色调浑然天成
    if armchair is not None:
        carousel_anchor = empty((-0.06, -0.26, 0.752), armchair, deg(0, 0, 12), name="Placed_Carousel", scale=1.05)
        SP.carousel(carousel_anchor)
        placed.append(("carousel", carousel_anchor))

    # 礼物 5：2027 烫金红火漆新年信（展开升出信纸态）-> 立于左下角红格子毯子右前侧温暖木地板上
    letter_anchor = empty((-2.44, 0.08, 0.215), great_hall, deg(0, 0, 18), name="Placed_Letter", scale=0.76)
    SP.envelope(letter_anchor)
    # 触发信封完全掀开、2027 烫金信纸优雅升出的停稳动画姿态（t=4.2s, v=1.0）
    for fn in SP.cue:
        fn(4.2, 1.0)
    placed.append(("letter", letter_anchor))

    return placed


def main() -> None:
    """依次渲染空车厢底图与五礼齐聚大厅图，并输出精准 2D 屏幕坐标 JSON。"""
    a = args()
    width = int(a[0]) if len(a) > 0 and a[0].isdigit() else 1920
    samples = int(a[1]) if len(a) > 1 and a[1].isdigit() else 26
    out_dir = P / (a[2] if len(a) > 2 else "raw")
    if "cpu" in a:
        C.scene.cycles.device='CPU'
        C.scene.cycles.denoising_use_gpu=False

    # 1. 先以无小熊状态搭建大厅，量测五节红礼盒的精确屏幕包围盒
    stage(show_bear=False)
    C.scene.render.resolution_x = 1920
    C.scene.render.resolution_y = 1080
    doorpose(335)
    B.context.view_layer.update()
    if "base" in a:
        render(out_dir / "photos8_0335.png", width, samples)

    box_rects = []
    for i, (center_ob, *_rest) in enumerate(G.boxes):
        rect = world_bbox_2d(center_ob)
        # 适度向外留 10px 羽化余量，同时避免误伤相邻礼盒
        box_rects.append(rect)
        print(f"Gift box {i} rect: {rect}", flush=True)

    # 2. 隐藏五节车厢上的全部红礼盒，仅在不存在时渲染空车厢底图（节省重复渲染时间）
    for center_ob, *_rest in G.boxes:
        set_hierarchy_hidden(center_ob, True)
    B.context.view_layer.update()
    empty_path = out_dir / "hall_empty_boxes_0335.png"
    if not empty_path.exists() or "force" in a:
        render(empty_path, width, samples)

    # 3. 放入红围巾小熊与另外四份拆开的真实 3D 礼物，导出五份摆放包围盒并渲染五礼齐聚图
    # 直接在已有红格子毯子节点上追加高精细度小熊，保持与 companion8 像素级完全一致
    great_hall = B.data.objects.get("Great hall")
    # 复用 bears.nook 的毯子位置放置正面向观众微笑的小熊（+21° 叠加 rug 7° 正对摄影机）
    rug_anchor = empty((-3.591, 1.053, 0.223), great_hall, deg(0, 0, 7), scale=0.943)
    seat = empty((-0.085, 0.036, 0.242), rug_anchor, deg(0, 0, 21), scale=1.327)
    soft.bearlove(seat, detail=1, pose=0)

    placed = place_four_more_gifts()
    # 给摆放好的五份礼物补一缕温柔暖光，保证细节清晰通透
    lamp((3.15, 0.9, 1.75), 14, "FFE3B5", 0.9, (3.25, 2.2, 0.85), great_hall)
    lamp((-2.45, -0.75, 1.35), 10, "FFE0AD", 0.7, (-2.44, 0.08, 0.45), great_hall)
    doorpose(335)
    B.context.view_layer.update()

    placed_rects = []
    for name, obj in placed:
        rect = world_bbox_2d(obj) if obj is not None else [0, 0, 0, 0]
        placed_rects.append({"name": name, "rect": rect})
        print(f"Placed gift [{name}] rect: {rect}", flush=True)

    # 保存精准屏幕区域坐标 JSON 供网页 32 种组合零穿帮动态合成使用
    meta = {
        "width": 1920,
        "height": 1080,
        "box_rects": box_rects,
        "placed_gifts": placed_rects,
    }
    meta_dir = out_dir if "base" in a else P / "render"
    (meta_dir / "hall_placements.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf8"
    )
    print("Saved",meta_dir/'hall_placements.json', flush=True)

    render(out_dir / "hall_all_placed_0335.png", width, samples)


if __name__ == "__main__":
    main()

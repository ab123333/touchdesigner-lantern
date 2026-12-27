"""Typeset the Sump edition on the same 80-row grid as Lantern Unified."""
from pathlib import Path
from runpy import run_path


def render(destination, *, bike=False):
    atlas = run_path(str(Path(__file__).with_name("island_type.py")))
    rows, labels = atlas["rows"], atlas["labels"]
    assert len(rows) == 77 and len(labels) == 66
    rows[3] = rows[3][0], "一纸惊龙　·　扇起金纸，鸣钟过桥"
    labels[2] = labels[42] = "一纸惊龙"
    rows[19] = "五灯齐明", "归航钟响　纸船驶向码头"
    rows.extend([("E  /  □", "海湾车赛　·　追车蓄力，穿越蓝门"),
                 ("赛车", "请先放入配套的 Windows 运行包"),
                 ("赛车", "启动失败，请检查运行包")])
    labels.extend([""] * 11 + ["海湾车赛"])
    # Unified retired Night Watch. Reuse only its final task card on the left.
    # The title on the right shares a row with the missing race package hint.
    assert rows[49][0] == "巡夜结束" and len(labels) == 78
    rows[49] = "5 / E / □", "暮雨海岸　·　寻两印，入王庭，敲响归航钟"
    labels.append("暮雨海岸")
    if bike:
        labels[0] = labels[40] = "纽约骑行"
        labels[9] = "联网骑行"
        rows[1] = "1 / E / □", "纽约骑行　·　联网进入，M 回岛"
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    atlas["render"](destination)


if __name__ == "__main__":
    render(Path(__file__).resolve().parents[1] / "assets/sump/island.png")

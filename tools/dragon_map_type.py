"""Build the Dragon chapter's map atlas without changing the Hybrid atlas."""
from pathlib import Path
from runpy import run_path


def render(destination, *, racing=False):
    # A private namespace leaves the original island_type tables intact even
    # when the original Hybrid and the Dragon edition are built in one process.
    atlas = run_path(str(Path(__file__).with_name("island_type.py")))
    rows, labels = atlas["rows"], atlas["labels"]
    rows[3] = rows[3][0], "一纸惊龙　·　扇起金纸，鸣钟过桥"
    labels[2] = labels[42] = "一纸惊龙"  # Landmark banner, journal and route flag
    if racing:
        assert len(rows) == 77 and len(labels) == 66
        rows.extend([("E  /  □", "进入赛车　·　立交环道"),
                     ("赛车", "请先放入配套的 Windows 运行包"),
                     ("赛车", "启动失败，请检查运行包")])
        labels.extend([""] * 11 + ["海湾车赛"])
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    atlas["render"](destination)


if __name__ == "__main__":
    folder = Path(__file__).resolve().parents[1] / "assets/dragon_bell"
    render(folder / "map_type.png")
    render(folder / "unified_type.png", racing=True)

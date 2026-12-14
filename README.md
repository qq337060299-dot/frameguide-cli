# FrameGuide CLI

Make transparent SVG safe-area overlays for video design and irregular LED canvases. Set your actual pixel resolution, choose horizontal and vertical padding separately, and add optional thirds or a center mark. For example, on a 2280×1080 LED canvas, you can show your 19:9 guides without using an image editor or starting from a 16:9 template.

## Usage

Requires Python 3.8 or newer. No pip install, internet access, customer assets or external services.

```sh
python frameguide.py --size 2280x1080 --inset-x 5 --inset-y 8 --thirds --center --output led-guide.svg
python frameguide.py --size 1080x1920 --inset-x 6 --inset-y 12 --json
```

On Windows, use `py -3` if `python` is not on PATH. Open the SVG in a browser or import it into a vector-capable editor as a guide layer. If your video editor does not import SVG, rasterize it to a transparent PNG at the original resolution. Hide the guide layer before rendering your final video.

- Insets are percentages **per edge**, not a total. The default is 5% on each edge. Insets round inward to whole pixels; JSON reports the exact safe-area rectangle as `x, y, width, height` from the top-left canvas origin.
- Without an output filename, SVG is written to standard output. With `--output`, an existing SVG is never overwritten.
- Optional guide color: `--color "#E6B14C"`.
- These are custom guides, not platform-specific safe-zone certification. LED processors or social apps may crop differently; measure the actual display.

### 中文

为舞台大屏、竖屏或非标准比例画布生成透明 SVG 安全框。上面第一个命令输出 19:9 大屏参考线；第二个命令输出竖屏的精确像素坐标。左右、上下可分别设置比例，也可加三分线和中心十字。不会修改原素材。

## Tests

```sh
python -m unittest discover -s tests -v
```

Tests call the command-line entry point. To report a problem, include your command and expected canvas coordinates. No private artwork is needed. MIT licensed.

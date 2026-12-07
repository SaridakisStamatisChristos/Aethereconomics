"""Optional local FFmpeg animation from stored aggregate trajectories."""
import shutil
import subprocess
from pathlib import Path
import tempfile

from .contracts import ContractError, Status
from .exports import figure_bytes
from .visualization import charts
from .project import atomic_write, read_bounded


def animate(result, output, fps=12, max_frames=120):
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise ContractError("optional FFmpeg executable unavailable")
    if result.status != Status.OK or result.model_id not in {"solow", "linear_dynamics"}:
        raise ContractError("animation requires a successful supported trajectory")
    if not 1<=fps<=30 or not 2<=max_frames<=240:
        raise ContractError("animation bounds exceeded")
    output = Path(output)
    if output.suffix.lower() != ".mp4" or output.exists():
        raise ContractError("new .mp4 output required")
    chart = charts(result)[0]
    n = len(chart["series"][0]["x"])
    if n < 2:
        raise ContractError("at least two trajectory points required")
    count = min(n,max_frames)
    ends = sorted({1+round(i*(n-1)/(count-1)) for i in range(count)})
    xs = [x for s in chart["series"] for x in s["x"] if x is not None]
    ys = [y for s in chart["series"] for y in s["y"] if y is not None]
    def bounds(v):
        lo,hi=min(v),max(v)
        pad=max((hi-lo)*.05, 1e-8)
        return lo-pad,hi+pad
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        for i,end in enumerate(ends):
            spec={**chart,"series":[{**s,"x":s["x"][:end],"y":s["y"][:end]}
                                    for s in chart["series"]]}
            (root/f"{i:04}.png").write_bytes(figure_bytes(spec,limits=(bounds(xs),bounds(ys))))
        video=root/"trajectory.mp4"
        try:
            subprocess.run([ffmpeg,"-nostdin","-loglevel","error","-framerate",str(fps),
                            "-i",str(root/"%04d.png"),"-c:v","libx264","-pix_fmt","yuv420p",
                            "-movflags","+faststart",str(video)],check=True,timeout=240,capture_output=True)
        except (subprocess.CalledProcessError,subprocess.TimeoutExpired) as exc:
            raise ContractError("FFmpeg encoding failed or timed out") from exc
        atomic_write(output,read_bounded(video,128*1024*1024))
    return {"frames":len(ends),"fps":fps,"path":str(output),"input_sha256":result.input_sha256}

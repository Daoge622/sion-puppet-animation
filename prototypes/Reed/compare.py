from pathlib import Path
import subprocess,sys
ref=Path(sys.argv[1])
cmd=['ffmpeg','-v','error','-y','-i',str(ref),'-c:v','libvpx-vp9','-i','../Reed_watch.webm','-filter_complex','[0:v]crop=1088:680:512:294,setpts=PTS*10.1/10.125,fps=60,scale=896:560:flags=lanczos,format=yuva420p[l];[1:v]scale=896:560:flags=lanczos,format=yuva420p[r];[l][r]hstack=inputs=2','-an','-frames:v','606','-c:v','libvpx-vp9','-pix_fmt','yuva420p','-deadline','realtime','-cpu-used','5','-threads','4','-row-mt','1','-auto-alt-ref','0','-crf','18','-b:v','0','../Reed_compare.webm']
subprocess.run(cmd,check=True)

# Makes the whole of film 5, place by place. The same as shadow/make.py (it does the work), only for this film.
#   python troy/make.py out_folder width height samples fps [GPU: OPTIX or CUDA, - for none] [from_second to_second]
#   python troy/make.py out_folder width height samples fps film out.mp4 [end_second]
import os, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); e = dict(os.environ, MAKE_FILM="troy", FILM_PLACES="places5", PYTHONPATH=HERE + os.pathsep + os.path.join(HERE, "..", "pyramid") + os.pathsep + os.environ.get("PYTHONPATH", ""))
try: sys.exit(subprocess.call([sys.executable, os.path.join(HERE, "..", "shadow", "make.py"), *sys.argv[1:]], env=e))
except KeyboardInterrupt: pass

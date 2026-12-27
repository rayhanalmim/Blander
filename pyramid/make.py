# Makes the whole of film 4, place by place. The same as shadow/make.py (it does the work), only for this film.
#   python pyramid/make.py out_folder width height samples fps [GPU: OPTIX or CUDA, - for none] [from_second to_second]
#   python pyramid/make.py out_folder width height samples fps film out.mp4 [end_second]
import os, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); e = dict(os.environ, MAKE_FILM="pyramid", FILM_PLACES="places4", PYTHONPATH=HERE + os.pathsep + os.environ.get("PYTHONPATH", ""))
try: sys.exit(subprocess.call([sys.executable, os.path.join(HERE, "..", "shadow", "make.py"), *sys.argv[1:]], env=e))
except KeyboardInterrupt: pass

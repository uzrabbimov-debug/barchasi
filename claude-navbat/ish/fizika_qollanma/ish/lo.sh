export HOME=$PWD/ish XDG_RUNTIME_DIR=$PWD/ish TMPDIR=$PWD/ish SAL_USE_VCLPLUGIN=svp LD_LIBRARY_PATH=/usr/lib/libreoffice/program
./venv/bin/python ish/lo.py "$@"

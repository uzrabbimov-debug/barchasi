import os,sys,glob,ctypes as c
from pathlib import Path
prog=b'/usr/lib/libreoffice/program'
lib=c.CDLL(prog+b'/libmergedlo.so',mode=c.RTLD_GLOBAL)
P=c.c_void_p; S=c.c_char_p
hook=lib.libreofficekit_hook_2
hook.argtypes=[S,S];hook.restype=P
office=hook(prog,Path('ish/uno').resolve().as_uri().encode());print('office',office,flush=True)
def method(obj,idx,ret,*args):
 tbl=c.cast(obj,c.POINTER(c.POINTER(P)))[0]
 return c.CFUNCTYPE(ret,P,*args)(tbl[idx])
for file in sorted(glob.glob(sys.argv[1]+'/*.docx')):
 path=Path(file).resolve()
 doc=method(office,2,P,S)(office,path.as_uri().encode())
 print(file,doc,flush=True)
 if not doc:continue
 out=(Path(sys.argv[2]).resolve()/(path.stem+'.pdf')).as_uri().encode()
 print(method(doc,2,c.c_int,S,S,S)(doc,out,b'pdf',None),flush=True)
 method(doc,1,None)(doc)
os._exit(0)

import ctypes as ct,os
from pathlib import Path
class Blob(ct.Structure):_fields_=[('size',ct.c_uint32),('data',ct.c_void_p)]
def load():
 if os.getenv('CYBERWAVE_API_KEY') or os.name!='nt':return
 p=Path(os.environ['LOCALAPPDATA'])/'ZXR02'/'token.bin'
 if not p.exists():return
 data=p.read_bytes();buf=ct.create_string_buffer(data);src=Blob(len(data),ct.addressof(buf));dst=Blob()
 if not ct.windll.crypt32.CryptUnprotectData(ct.byref(src),None,None,None,None,1,ct.byref(dst)):raise OSError()
 os.environ['CYBERWAVE_API_KEY']=ct.string_at(dst.data,dst.size).decode()
 ct.windll.kernel32.LocalFree(ct.c_void_p(dst.data))

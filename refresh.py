from bridge import *
cw=client();d=json.loads(STORE.read_text())
for key,file in [('field','Field.glb'),('rover','ZXR02.glb'),('fall','Rock.glb')]:
 cw.api.src_app_api_assets_upload_glb(d[key+'Asset'],file=(file,(HERE/file).read_bytes()))
 print(key,flush=True)
cw.disconnect()

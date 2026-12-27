"""Build the cooked material inputs and the master physically based surface."""
from pathlib import Path
import hashlib
import unreal as u, json
source=Path(__file__).resolve().parents[2]/'Maps'
study=json.loads((source/'Salt.json').read_text(encoding='utf8'))['parameters']
def dye(name,factor):
    return 'float3('+','.join('%.5f'%(factor*(q/255.)**2.2) for q in study[name])+')'
folder='/Game/Crypt'
tools=u.AssetToolsHelpers.get_asset_tools()
L=u.MaterialEditingLibrary
A=u.EditorAssetLibrary
P=u.MaterialProperty
if not A.does_directory_exist(folder): A.make_directory(folder)
def texture(file):
 name=folder+'/'+file.stem
 # Cooked names survive upgrades. Pin the packed bytes rather than assuming
 # a cached 1K import or an earlier terrain lookup still matches the source.
 digest=hashlib.sha256(file.read_bytes()).hexdigest()
 asset=A.load_asset(name) if A.does_asset_exist(name) else None
 cached=asset and A.get_metadata_tag(asset,'CairnSource')==digest
 if not cached:
  t=u.AssetImportTask()
  for k,v in dict(filename=str(file),destination_path=folder,destination_name=file.stem,automated=True,save=False,replace_existing=True).items(): t.set_editor_property(k,v)
  tools.import_asset_tasks([t])
 asset=A.load_asset(name)
 if not asset: raise RuntimeError(name)
 if cached and asset.get_editor_property('never_stream'):return asset
 c=file.stem[-1]
 asset.set_editor_property('srgb',c=='A')
 asset.set_editor_property('compression_settings',getattr(u.TextureCompressionSettings,{'A':'TC_DEFAULT','N':'TC_NORMALMAP','R':'TC_MASKS'}[c]))
 asset.set_editor_property('never_stream',True)
 A.set_metadata_tag(asset,'CairnSource',digest)
 if not A.save_loaded_asset(asset,False): raise RuntimeError('Could not write '+name)
 if hasattr(asset,'blueprint_get_size_x'):
  w,h=asset.blueprint_get_size_x(),asset.blueprint_get_size_y()
  u.log('CAIRN_SOURCE %s %dx%d %s'%(name,w,h,digest))
  if name[-4:-2].isdigit() and w and h and (w,h)!=(2048,2048):
   raise RuntimeError('Imported dimensions do not match the locked surface '+name)
 else:
  u.log('CAIRN_SOURCE %s %s'%(name,digest))
 return asset
tex={}
for meta in json.loads((source/'sources.json').read_text(encoding='utf8')):
 i=meta['id']
 for s in ['A.jpg','N.png','R.png']:
  n='T_%02d_%s'%(i,s)
  tex[n[0:-4]]=texture(source/n)
 u.log('LOADED_CRYPT '+str(i))
name='M_Cairn'
mat=A.load_asset(folder+'/'+name) if A.does_asset_exist(folder+'/'+name) else tools.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
if not mat:raise RuntimeError(name)
L.delete_all_material_expressions(mat)
mat.set_editor_property('two_sided',True)
mat.set_editor_property('used_with_instanced_static_meshes',True)
def node(kind,x,y,**kv):
 h=L.create_material_expression(mat,getattr(u,'MaterialExpression'+kind),x,y)
 for k,v in kv.items():h.set_editor_property(k,v)
 return h
def attach(a,b,pin=''):
 if not L.connect_material_expressions(a,'',b,pin):raise RuntimeError(pin)
def surface(ex,output):
 if not L.connect_material_property(ex,'',getattr(P,'MP_'+output)):raise RuntimeError(output)
def code(label,x,y,src,dims=3,**kw):
 params=[]
 for n in kw:
  p=u.CustomInput();p.set_editor_property('input_name',n);params.append(p)
 h=node('Custom',x,y,description=label,code=src,inputs=params,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(dims)))
 for n,a in kw.items():attach(a,h,n)
 return h
def sample(name,s,tp,y):
 return node('TextureSampleParameter2D',-1900,y,parameter_name=name,texture=tex['T_00_'+s],sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+tp))
albedo=sample('Grain','A','COLOR',-1110)
normal=sample('Relief','N','NORMAL',-800)
def surface_number():
 return node('ScalarParameter',-2751,-1399,parameter_name='SurfaceNumber',default_value=0.)
def direction(src,space):
 return next(getattr(src,k) for k in dir(src) if k.upper()==space or k.upper().endswith('_'+space))
surface_id=surface_number()
volume=node('TextureObjectParameter',-3720,-1180,parameter_name='Cavity',
            texture=tex['T_00_R'],sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
view=node('CameraVectorWS',-3951,-803)
eye_local=node('Transform',-3500,-779,
               transform_source_type=direction(u.MaterialVectorCoordTransformSource,'WORLD'),
               transform_type=direction(u.MaterialVectorCoordTransform,'TANGENT'))
attach(view,eye_local)
range_cm=node('PixelDepth',-3297,-350)
plain_uv=node('TextureCoordinate',-3370,-1522,coordinate_index=0)
# The height channel is linear (white = proud). Resolve a shallow intersection
# in tangent space near the player. No extra reads on silhouettes, distant
# surfaces, atlas-based props, glowing inlays or materials without relief.
depth_hint=node('TextureCoordinate',-3740,-1713,coordinate_index=2)
relief_uv=code('Chiselled reveals',-2440,-1060,"""
float2 dx=ddx(UV),dy=ddy(UV);
float stone=1.-step(2.5,ID)+step(7.5,ID)*(1.-step(11.5,ID))+step(28.5,ID)*(1.-step(32.5,ID));
float worn=1.-step(.5,abs(ID-7.));
float strength=.023*stone+.007*worn+.013*(1.-step(.5,abs(ID-4.)));
float amp=strength*saturate(Weight.y)*(1.-smoothstep(.01,.14,Weight.x));
amp*=(1.-smoothstep(263.,1271.,Dist))*smoothstep(.083,.418,abs(Towards.z));
[branch] if(amp<.00019)return UV;
float2 ray=Towards.xy*(amp/max(.29,abs(Towards.z)));
float2 start=UV+ray*.46;
float prev=1.,t=0.;
[unroll] for(int i=0;i<8;i++){
    float u=float(i)/7.;
    float h=Texture2DSampleGrad(Volume,VolumeSampler,start-ray*u,dx,dy).b;
    float v=1.-u-saturate(.5+1.47*(h-.5));
    if(v<=0.){t=max(.0,u-(1./7.)*saturate(-v/max(.0001,prev-v)));break;}
    prev=v;t=u;
}
return start-t*ray;
""",2,UV=plain_uv,Volume=volume,Towards=eye_local,Dist=range_cm,ID=surface_id,Weight=depth_hint)
attach(relief_uv,albedo,'UVs')
attach(relief_uv,normal,'UVs')
mask=code('Cut depth and pore occlusion',-1890,-479,
          'return Texture2DSample(Volume,VolumeSampler,UV).rgb;',UV=relief_uv,Volume=volume)
pigment=node('VertexColor',-1900,-195)
props=node('TextureCoordinate',-1900,0,coordinate_index=1)
ember=node('TextureCoordinate',-1900,220,coordinate_index=2)
wind=node('TextureCoordinate',-1900,445,coordinate_index=3)
clock=node('Time',-1900,630)
world=node('WorldPosition',-1900,-1399)
veins=node('TextureSample',-1710,-1902,texture=tex['T_20_A'],sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
patina=code('Mineral scale',-2120,-2100,'return float2((Pos.x+Pos.y)*.00231,Pos.z*.00087+Pos.y*.00031);',2,Pos=world)
attach(patina,veins,'UVs')
wash=node('TextureSample',-1791,-2339,texture=tex['T_29_A'],sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
runoff=code('Pores in old mortar',-2149,-2528,'return float2((P.x-P.y)*.00139,P.z*.00114+P.y*.00031);',2,P=world)
attach(runoff,wash,'UVs')
ageR=node('TextureSample',-1791,-2761,texture=tex['T_32_R'],sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
attach(runoff,ageR,'UVs')
fall=node('PixelNormalWS',-1840,-2936)
# A separate, UV-locked micro relief survives a close look along old stone
# and iron even on long cornices. The coarser damp field remains world-space.
texcoord=node('TextureCoordinate',-2529,-3607,coordinate_index=0)
microUV=code('Worn surface grain',-2162,-3416,"""
return float2(UV.x*3.713+UV.y*1.102,UV.y*3.713-UV.x*1.102);
""",2,UV=texcoord)
microN=node('TextureSample',-1515,-3301,texture=tex['T_34_N'],sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
microR=node('TextureSample',-1508,-3614,texture=tex['T_28_R'],sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
attach(microUV,microN,'UVs')
attach(microUV,microR,'UVs')
distance=node('PixelDepth',-1718,-3881)
# Age and rain are metres across. The pores, wood grain and hammer marks
# belong to the moving part, so they never swim over a turning bridge.
stock="""
float metal=saturate(Kind.y);
float iron=max(1.-step(.5,abs(ID-3.)),metal);
float wood=1.-step(.5,abs(ID-7.));
float linen=1.-step(.5,abs(ID-5.));
float hide=1.-step(.5,abs(ID-6.));
float sculpture=step(11.5,ID)*(1.-step(16.5,ID));
float glow=smoothstep(.012,.283,Emb.x);
float stone=(1.-max(max(iron,sculpture),max(wood,max(linen,hide))))*(1.-glow);
float fine=(1.-smoothstep(171.,1246.,D))*(1.-glow);
float recess=saturate((.94-M.r)*1.31+(.482-M.b)*1.19);
float tip=smoothstep(.467,.816,M.b+.24*(M.r-.78));
float3 p=P0.xyz*.01;
float course=.52*Old.b+.47*Rind.r+.171*sin(.74*p.y+.437*p.x+.17*p.z)+.146*cos(.67*p.z+2.97*Rind.g);
float rain=saturate(.357+1.16*(course-.344)+.47*recess+.21*(1.-Old.r));
float scale=smoothstep(.45,.724,Film.g+.186*(1.-Film.r)+.163*(.5-Film.b));
float rust=saturate(iron*(.22+.76*scale+recess*.56-.46*tip)*(.18+Kind.x));
"""
stock_inputs=dict(Kind=props,ID=surface_id,Emb=ember,D=distance,M=mask,P0=world,Rind=veins,Old=ageR,Film=microR)
# Match the colour on the two sides of the grass/soil boundary. A blade
# carries the quantised terrain RGB interpolated on its actual support face.
upland="""
float2 heath=PatchUV*5.72;
float sootField=.46+.171*cos(.691*heath.x-.243*heath.y)+.2*sin(.242*heath.x+.163*heath.y);
float hollows=saturate((.914-Bank.r)*1.243+(.537-Bank.b)*1.197);
float dampGround=saturate(.557*sootField+.317*hollows+.461*(1.-Bank.g));
float3 herb=lerp(dot(Duff,float3(.237,.675,.088)).xxx,Duff,.724);
float3 groundLayer=Earth*Earth*(.047+1.931*herb)*(.533+.523*Bank.r);
groundLayer*=lerp(float3(.949,.937,.881),float3(.514,.629,.639),dampGround);
groundLayer*=clamp(.953+.532*(Bank.b-.457)-.42*hollows,.415,1.313);
"""
base=code('Lime, pitch and aged iron',-1170,-975,stock+upland+"""
if(abs(ID-17.)<.5)return saturate(groundLayer);
float3 a=max(.0012,BaseTex.rgb);
float y=dot(a,float3(.23,.68,.09));
float3 dye=Tint*Tint;
float3 c=dye*(.046+1.91*lerp(y.xxx,a,.769));
float3 limestone=c*float3(1.018,1.,.954);
float ledge=smoothstep(.28,.88,Normal.z);
float erosion=smoothstep(.312,.731,course+.313*(1.-Old.r)+.21*ledge+.194*recess);
float soot=saturate(.251+.643*recess+.443*(1.-Old.r)-.271*tip+.143*(1.-ledge));
float3 washed=limestone*lerp(float3(1.14,1.066,.997),float3(.57,.636,.647),rain);
washed*=lerp(1.12,.63,soot)*clamp(.88+.41*Old.r+.51*(Old.b-.643),.628,1.29);
float3 moss=washed*float3(.662,.847,.532)+Moss*float3(.277,.293,.197);
float3 patina=lerp(washed,moss,erosion*(.36+.477*ledge));
patina+=float3(.017,.015,.012)*tip*ledge*(1.-rain)*(.28+.72*Old.r);
c=lerp(c,patina,stone*smoothstep(.21,.882,Emb.y));
// End grain loses varnish on raised fibres. Keep red-brown tannins out
// of limestone, scanned props, warm wax faces and emissive glass.
float3 oak=dye*(.051+a*float3(2.28,2.,1.83))*(.692+.347*M.r+.206*tip);
oak=lerp(oak,oak*float3(1.16,1.22,1.34)+float3(.017,.013,.008),tip*.42);
c=lerp(c,oak*(1.-.337*recess),wood);
c=lerp(c,dye*(.221+1.632*y)*float3(1.069,.922,.834)*(.73+.267*M.r),hide);
c=lerp(c,dye*(.136+1.427*y)*(.712+.33*M.r),linen);
c=lerp(c,dye*(.026+1.954*a)*(.664+.413*M.r),sculpture*.619);
float3 alloy=dye*clamp(.28+1.431*sqrt(y)+.328*(M.b-.51),.32,1.33);
float copper=smoothstep(1.09,1.584,Tint.r/(.018+Tint.b));
float3 oxide=lerp(float3(.129,.049,.022),float3(.027,.102,.093),copper);
alloy=lerp(alloy*(.684+.36*M.r),oxide*(.43+.823*M.r)+alloy*.32,.711*rust);
c=lerp(c,alloy,iron*(1.-glow));
float grain=clamp(.972+.633*(Film.b-.49)+.273*(Film.r-.794),.618,1.32);
c*=lerp(1.,grain,fine*(1.-.49*linen));
return saturate(c*(1.-recess*(.441+.14*stone))*(.647+.392*M.r));
""",BaseTex=albedo,Tint=pigment,Moss=wash,Normal=fall,
       PatchUV=plain_uv,Bank=mask,Duff=albedo,Earth=pigment,**stock_inputs)
surface(base,'BASE_COLOR')
surface(code('Rain runs off lead and pools in stone',-1150,-650,stock+"""
float degloss=.131*saturate((1.-N.z)*1.742)*(1.-fine);
float worn=Kind.x+.432*(M.g-.562)+.127*(.49-M.b)+.26*fine*(Film.g-.536);
float water=rain*stone*(.571+.429*smoothstep(.31,.93,Axis.z));
worn=lerp(worn,clamp(.162+.21*M.g,.15,.377),water*.827);
worn+=.196*rust-.096*iron*tip+.141*linen-.08*hide*tip+.056*wood*recess;
return clamp(worn+degloss,.15,.958);
""",1,N=normal,Axis=fall,**stock_inputs),'ROUGHNESS')
surface(code('Exposed metal',-1150,-482,stock+'return metal*(1.-.637*rust);',1,**stock_inputs),'METALLIC')
surface(code('Pores',-1150,-311,stock+'return saturate(.16+M.r*.91-.283*recess);',1,**stock_inputs),'AMBIENT_OCCLUSION')
surface(code('Wax and wet schist',-1150,-228,stock+"""
return clamp(.369+.138*iron+.111*hide-.153*linen+.129*rain*stone-.096*rust,.148,.568);
""",1,**stock_inputs),'SPECULAR')
surface(code('Broken arrises and grain',-1150,-122,stock+"""
float depth=Emb.y*(1.+.278*stone+.19*wood+.09*hide)*(.846+.154*fine);
float3 t=normalize(float3(Rel.xy*depth,max(.179,Rel.z)))+float3(0.,0.,1.);
float detail=(.146+.457*stone+.135*hide+.195*wood+.142*iron)*fine*saturate(Emb.y*1.53);
float3 u=normalize(float3(-Pore.xy*detail,max(.647,Pore.z)));
return normalize(t*dot(t,u)/max(.001,t.z)-u);
""",Rel=normal,Pore=microN,**stock_inputs),'NORMAL')
surface(code('Gilt and fire',-1150,134,"""
float flicker=1.+step(.01,F.x)*.135*sin(T*17.+31.*F.y);
return Tint*Tint*(E.x*flicker+.0038);
""",Tint=pigment,E=ember,T=clock,F=wind),'EMISSIVE_COLOR')
surface(code('Wind catching the fray',-1150,405,"""
float a=F.x; float k=F.y;
float wave=sin(T*3.97+4.5*k+5.*a)+.49*sin(T*6.31+8.71*k-a*7.);
if(a<0.)return float3(1.4*wave,sin(12.*T+5.*k)*1.61,3.1*sin(19.*T+k*11.))*(-a);
return a*float3(3.4*wave,2.4*sin(T*3.22+k*5.3),1.13*cos(T*4.63+k*13.));
""",F=wind,T=clock),'WORLD_POSITION_OFFSET')
L.recompile_material(mat)
if not A.save_loaded_asset(mat,False):raise RuntimeError('save master material')
u.log('CAIRN_READY '+mat.get_path_name())
def begin(name,shaded=True):
 global mat
 mat=A.load_asset(folder+'/'+name) if A.does_asset_exist(folder+'/'+name) else tools.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
 L.delete_all_material_expressions(mat)
 mat.set_editor_property('two_sided',True)
 if not shaded:
  mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
  mat.set_editor_property('is_sky',True)
def end():
 L.recompile_material(mat)
 if not A.save_loaded_asset(mat,False):raise RuntimeError('Save '+mat.get_path_name())
begin('M_Heath')
mat.set_editor_property('tangent_space_normal',False)
root=node('TextureSample',-1410,-460,texture=tex['T_17_A'],sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
dirt=node('TextureSample',-1410,-690,texture=tex['T_17_R'],sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
leaf=node('VertexColor',-1410,-150)
axis=node('TextureCoordinate',-1410,0,coordinate_index=1)
wind=node('TextureCoordinate',-1410,220,coordinate_index=2)
basis=node('VertexNormalWS',-1410,450)
# Use the interpolated world normal even at a two-sided blade edge.
pix=node('PixelDepth',-1410,650)
clock=node('Time',-1410,790)
seedUV=node('TextureCoordinate',-2080,-435,coordinate_index=0)
tintGB=node('TextureCoordinate',-1400,950,coordinate_index=3)
soilRGB=code('Barycentric soil',-1200,-1030,'return float3(Red.y,GB.xy);',3,Red=wind,GB=tintGB)
surface(code('Root in soil',-840,-484,upland+"""
float blade=smoothstep(.015,.782,Weight.x);
float3 stem=Tint*Tint*float3(.966,.903,.736)*(1.-.174*dampGround+.091*Weight.x);
return saturate(lerp(groundLayer,stem,blade));
""",Duff=root,Tint=leaf,Weight=wind,Bank=dirt,PatchUV=seedUV,Earth=soilRGB),'BASE_COLOR')
bladeN=node('VertexInterpolator',-1400,1130)
attach(basis,bladeN)
surface(code('Soften individual blades in the distance',-840,-162,"""
float3 slope=normalize(float3(Terrain.xy,sqrt(max(.001,1.-dot(Terrain.xy,Terrain.xy)))));
float root=1.-smoothstep(.04,.773,Weight.x);
return normalize(lerp(normalize(Blade),slope,max(.945*root,smoothstep(510.,3600.,Depth))));
""",Terrain=axis,Blade=bladeN,Depth=pix,Weight=wind),'NORMAL')
surface(code('Backlit straw',-855,136,'return Tint*Tint*Weight.x*.034;',Tint=leaf,Weight=wind),'EMISSIVE_COLOR')
grassEye=node('CameraPositionWS',-1930,1332)
grassPoint=node('WorldPosition',-1930,1533)
nearField=node('Distance',-1632,1270)
attach(grassEye,nearField,'A')
attach(grassPoint,nearField,'B')
surface(code('Breeze',-855,386,"""
float phase=dot(UV*5.72,float2(.782,.494))+.179*sin(dot(UV,float2(387.,249.)));
float wave=sin(T*2.05+phase)+.4*sin(T*5.255+.72*phase);
float clear=1.-smoothstep(42.,119.,D);
return float3(wave*4.,wave*5.4,-abs(wave)*.85)*Weight.x*Weight.x-float3(0.,0.,83.*clear*Weight.x);
""",T=clock,Weight=wind,D=nearField,UV=seedUV),'WORLD_POSITION_OFFSET')
surface(code('Sedge wax',-760,590,'return clamp(.86+.239*(Depth.g-.63)-.11*H.x,.511,.938);',1,Depth=dirt,H=wind),'ROUGHNESS')
end()

begin('M_Sundown',False)
sky=texture(source/'T_Sky_R.png')
cloud=node('TextureSample',-1670,-470,texture=sky,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
st=node('TextureCoordinate',-1670,-120,coordinate_index=0)
bank=node('TextureSample',-1660,-865,texture=sky,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
high=code('High latitude',-2450,-390,'return float2(UV.x+.081,clamp(UV.y*1.041-.108,.014,.496));',2,UV=st)
if not L.connect_material_expressions(high,'',bank,'UVs'):
 attach(high,bank)
clock=node('Time',-2163,-1446)
low=node('TextureSample',-1670,-1250,texture=sky,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
flow=code('Windward cloud deck',-2413,-1252,"""
float a=6.283185*UV.x;
return float2(2.*UV.x+.329+TimeIn*.000439+.043*cos(2.*a),clamp(UV.y*.83-.038+.031*sin(3.*a),.014,.48));
""",2,UV=st,TimeIn=clock)
attach(flow,low,'UVs')
surface(code('The veiled sun',-1020,-334,"""
float lum=exp2(Weather.r*6.-2.);
float high=exp2(Upper.r*6.-2.);
float low=exp2(Lower.r*6.-2.);
float u=frac(UV.x-.1)-.5;
float altitude=max(0.,.5-UV.y);
float2 d=float2(u*6.2831853,(altitude-.044)*4.4);
float r=length(d);
float storm=smoothstep(.91,3.58,high);
float silver=smoothstep(.931,4.539,lum);
float scallop=smoothstep(.89,3.138,low);
float shadow=saturate(.562*storm+.426*silver+.327*scallop-.092);
float3 cloud=lerp("""+dye('charcoal',.877)+""","""+dye('cloud',1.23)+""",shadow);
float strata=saturate(.52*storm+.32*scallop+.41*silver);
cloud*=.521+.643*saturate(high-.713)+.267*saturate(lum-1.113);
cloud*=lerp(float3(.654,.713,.841),float3(1.132,1.034,.948),strata);
cloud=lerp(cloud,float3(.014,.022,.037),smoothstep(.079,.321,altitude)*.537);
float corona=exp(-r*4.69);
cloud+=float3(.893,.691,.47)*corona*(.047+1.07*storm)*(.158+.674*silver);
cloud+=float3(.731,.676,.541)*.119*(1.-smoothstep(.0,.065,altitude));
cloud+=float3(.896,.775,.611)*pow(saturate(lum/8.81),2.31)*(.21+.67*scallop);
float rays=atan2(d.y,d.x);
float rib=.644+.066*cos(27.*rays)+.079*sin(61.*rays)+.094*sin(23.*rays+sin(35.*rays));
cloud+=float3(.961,.746,.48)*pow(corona,3.39)*rib*(.79+.31*storm);
float cut=1.-smoothstep(.041,.043,r);
float wreath=exp(-abs(r-.042)*534.);
cloud=lerp(cloud,float3(.008,.009,.014),.998*cut);
cloud+=float3(1.,.793,.486)*wreath*5.18;
float shadowDeck=1.-smoothstep(1.263,2.77,low);
float glimmer=smoothstep(.013,.047,altitude)*shadowDeck;
cloud=lerp(cloud,float3(.057,.073,.097),glimmer*.316);
cloud=lerp(cloud,lerp(float3(.142,.164,.216),float3(.357,.309,.234),exp(-r*2.6)),1.-smoothstep(.0001,.028,altitude));
return max(0.,cloud);
""",Weather=cloud,UV=st,Upper=bank,Lower=low),'EMISSIVE_COLOR')
end()


# The two outdoor materials share the very same soil sampling and linear colour
# function. Grass vertices carry the root location, not the moving tip's UV.
catchment=texture(source/'T_Catchment_R.png')
def layer(i,channel,kind,position,coords=None):
 n=node('TextureSample',-1360,position,texture=tex['T_%02d_%s'%(i,channel)],sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+kind))
 if coords and not L.connect_material_expressions(coords,'',n,'UVs'):attach(coords,n)
 return n

def field_samples():
 global root,dirt,uv,phase,terrain,floorLeaves,wetMud,autumnUV,patches
 uv=node('TextureCoordinate',-2100,-760,coordinate_index=0)
 brokenUV=code('Warp the tile lattice',-1710,-950,"""
float2 w=float2(sin(UV.y*1.441)+.47*sin(UV.x*2.78),cos(dot(UV,float2(-.84,1.62)))+.54*sin(UV.x*2.39));
return UV+.109*w;
""",2,UV=uv)
 flat=code('Survey extent',-1891,1709,'return clamp((UV*5.72+float2(576.,896.))/1152.,.001,.999);',2,UV=uv)
 terrain=node('TextureSample',-1382,1902,texture=catchment,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
 attach(flat,terrain,'UVs')
 root=layer(17,'A','COLOR',-751,brokenUV)
 dirt=layer(17,'R','MASKS',-490,brokenUV)
 autumnUV=code('Leaf litter',-1890,2175,'return float2(UV.x*.69+UV.y*.731,UV.y*.69-UV.x*.731)*2.267;',2,UV=brokenUV)
 wetMud=layer(30,'R','MASKS',2401,autumnUV)
 floorLeaves=layer(30,'A','COLOR',2110,autumnUV)
 pattern=code('Large damp patches',-1920,2680,'return UV*.1231;',2,UV=brokenUV)
 patches=layer(20,'R','MASKS',2781,pattern)
 phase=node('TextureCoordinate',-1380,210,coordinate_index=2)
 return brokenUV

heather="""
float2 p=UV*5.72;
float rain=saturate(.36*Bed.b+.246+.133*sin(dot(p,float2(.079,.093)))+.141*cos(dot(p,float2(-.318,.132)))+.25*sin(p.x*.019-p.y*.024));
float3 pigment=lerp(float3(.432,.304,.168),float3(.133,.174,.109),saturate(rain*1.259));
float folds=sin(p.x*.045+.61*sin(p.y*.119)-p.y*.065)+.57*cos(p.y*.127+p.x*.024);
float shadow=lerp(.472,1.09,smoothstep(-.97,.77,folds+.28*cos(dot(p,float2(.164,.21)))));
pigment*=shadow;
float relief=sin(p.x*.71+p.y*.611)+.69*cos(p.y*.482-p.x*.17)+.39*sin(p.x*1.831-p.y*1.18);
pigment*=1.+.079*relief;
float3 base=lerp(dot(Tex.rgb,float3(.23,.68,.09)).xxx,Tex.rgb,.7);
float3 meadow=pigment*(.041+1.968*base)*pow(lerp(.544,1.,Dirt.r),1.72);
float deposit=smoothstep(.329,.967,.226*rain+.419*Lichen.b+.395*(1.-Lichen.r)+.34*Rot.b+.128*relief-.317*(Dirt.b-.5));
float3 litter=(Leaves*float3(.75,.787,.704)+float3(.007,.009,.004))*shadow*(.364+.916*Rot.r);
float pits=saturate(1.147*(.918-Dirt.r)+1.326*(.51-Dirt.b));
float retained=saturate(.521*Bed.b+.35*rain+.329*pits+.166*(1.-Rot.r));
float3 soil=lerp(meadow,litter*float3(.901,.832,.799),deposit*.879);
soil*=lerp(float3(1.163,1.08,.99),float3(.631,.687,.733),retained);
soil*=clamp(.963+.377*(Dirt.b-.42)+.213*(Rot.b-.51)-.307*pits,.46,1.271);
"""
def soils():
    return dict(UV=uv,Tex=root,Dirt=dirt,Bed=terrain,Leaves=floorLeaves,Rot=wetMud,Lichen=patches)
# Both the meadow and the base of each blade use the rendered triangle
# weights, including basalt, wheel ruts, cobble shoulders and the tide line.
def bed_samples(earthUV,phase):
 global pathUV,screeUV,trail,worn,grit,rock
 pathUV=code('Old paving',-1900,-1090,'return float2(UV.x*.832-UV.y*.53,UV.y*.832+UV.x*.53)*2.258;',2,UV=uv)
 screeUV=code('Bedding',-1900,400,'return float2(UV.x+.23*UV.y,UV.y-.52*Y.x)*.823;',2,UV=uv,Y=phase)
 trail=layer(31,'A','COLOR',-1090,pathUV)
 worn=layer(31,'R','MASKS',-2250,pathUV)
 grit=layer(34,'A','COLOR',-1750,earthUV)
 rock=layer(33,'A','COLOR',-1470,screeUV)
mask="""
float erosion=(Dirt.b-.46)*1.133+.948*(Lichen.b-.5)+.326*(Rot.b-.518)+.144*relief;
float track=1.-smoothstep(-.73,.69,Type.x+erosion);
float cliff=smoothstep(.313,.696,Type.y+erosion*.155);
float road=Bed.g*6.5;
float grooves=abs(road-.78-.081*sin(p.x*.741+p.y*.43)-.097*erosion);
float rut=1.-smoothstep(.107,.36,grooves);
float fracture=sin(p.x*.243+.32*sin(p.y*.644))*.169+.138*cos(.546*p.y+.37*p.x);
float cobble=track*smoothstep(.239,.881,.486*Lichen.r+erosion*.653+.742*(Worn.b-.518)+.311*sin(dot(p,float2(.071,.058)))+fracture)*(1.-.577*rut);
float scour=smoothstep(.413,.743,.223+Bed.b*.481+.277*(1.-Rot.b)+.129*relief+.161*rut);
"""

bed_color=heather+mask+"""
float3 flakes=dot(Scree,float3(.281,.544,.175)).xxx;
float3 gravel=float3(.326,.283,.207)*(.063+flakes*1.113);
gravel=lerp(gravel,litter,.24+deposit*.47);
gravel*=shadow*lerp(1.,.574,rut)*lerp(1.,.614,scour);
float joints=saturate((.87-Worn.r)*1.239+(.53-Worn.b)*1.73);
float3 slabs=Road*float3(.801,.784,.742)*(.39+.834*Worn.r)*shadow;
slabs*=lerp(1.132,.557,joints)*(.728+.49*Worn.b);
slabs+=float3(.023,.019,.013)*smoothstep(.612,.813,Worn.b)*(1.-scour);
float3 cart=lerp(gravel*(.946-.296*retained),slabs,cobble);
float3 basalt=lerp(dot(Ledge,float3(.272,.615,.113)).xxx,Ledge,.794)*float3(.476,.446,.381)*(.589+.463*Lichen.b);
float faraway=smoothstep(3510.,18500.,Span);
float3 undisturbed=lerp(soil,pigment*float3(.311,.337,.326),.581*faraway);
cart=lerp(cart,float3(.121,.11,.078)*shadow,.584*faraway);
float3 groundAlbedo=lerp(lerp(undisturbed,cart,track),basalt,cliff);
groundAlbedo*=lerp(1.,.947+.089*rain+.041*relief,max(track,cliff));
groundAlbedo*=lerp(float3(.437,.478,.447),float3(1.,1.,1.),smoothstep(14.89,16.92,Level));
"""
begin('M_Prairie')
earthUV=field_samples()
distanceM=node('PixelDepth',-1740,1610)
typeuv=node('TextureCoordinate',-1390,-210,coordinate_index=1)

bed_samples(earthUV,phase)
track=layer(31,'N','NORMAL',1040,pathUV)
sand=layer(34,'N','NORMAL',-1940,earthUV)
shale=layer(33,'N','NORMAL',805,screeUV)
dunes=layer(17,'N','NORMAL',540,earthUV)
fallen=layer(30,'N','NORMAL',1279,autumnUV)
undercoat=dict(Type=typeuv,Worn=worn,Ground=phase,Span=distanceM)
surface(code('Patches scour out of an ancient road',-566,-915,
             'float Level=Ground.x*5.72;\n'+bed_color+'return saturate(groundAlbedo);',
             **soils(),Road=trail,Scree=grit,Ledge=rock,**undercoat),'BASE_COLOR')
surface(code('Inlaid stone',-521,-580,heather+mask+"""
float3 leafN=normalize(float3(Fallen.x*.69-Fallen.y*.731,Fallen.y*.69+Fallen.x*.731,Fallen.z));
float3 pebbleN=normalize(float3(Paving.x*.832+Paving.y*.53,Paving.y*.832-Paving.x*.53,Paving.z));
float3 a=lerp(Meadow,leafN,.865*deposit);
float3 b=lerp(lerp(Grit,leafN,.34+.33*deposit),pebbleN,cobble);
float3 n=lerp(lerp(a,b,track),Rock,cliff);
float pool=smoothstep(.417,.93,retained+.106*scour+.21*rut)*track;
n.xy*=(1.578+.253*cobble-.49*scour)*(1.-.677*pool);
return normalize(lerp(n,float3(0.,0.,1.),.806*smoothstep(3100.,14100.,Span)));
""",**soils(),Meadow=dunes,Fallen=fallen,Paving=track,Rock=shale,Grit=sand,**undercoat),'NORMAL')
surface(code('Rainwater caught in wheel ruts',-458,-310,heather+mask+"""
float damp=saturate(.084+.66*Bed.b+.287*scour+track*(.296*rut-.141*cobble))*(1.-.439*smoothstep(3977.,19144.,Span));
float wet=lerp(.917,.312,smoothstep(.18,1.01,.78*damp+.432*retained))+.295*(Rot.g-.623);
wet+=track*cobble*(.497*(Worn.g-.619)-.113*(1.-Worn.b));
return clamp(lerp(.266,wet,smoothstep(15.,17.46,Ground.x*5.72))-.148*track*scour,.201,.936);
""",1,**soils(),**undercoat),'ROUGHNESS')
surface(code('Road film',-517,-127,heather+mask+"""
return clamp(.267+.193*track*scour+.138*retained+.04*cobble,.17,.512);
""",1,**soils(),**undercoat),'SPECULAR')
surface(code('Ground shadows',-524,23,heather+mask+"""
float a=.124+Dirt.r*.611+Rot.r*.286-.226*pits;
return saturate(lerp(a,.091+.872*Worn.r+.239*(Worn.b-.47),cobble));
""",1,**soils(),**undercoat),'AMBIENT_OCCLUSION')
end()
begin('M_Reed')
mat.set_editor_property('tangent_space_normal',False)
grassUV=field_samples()
# The root lies 1.21 cm below the visible terrain. Derive its height from
# the unbent mesh, which keeps the shoreline gradient stable as the reeds sway.
anchor=node('WorldPosition',-2610,-2225,
            world_position_shader_offset=u.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
bedPhase=code('Root level',-1938,-1921,'return float2((P.z+1.21)/572.,0.);',2,P=anchor)
bed_samples(grassUV,bedPhase)
leaf=node('VertexColor',-1420,-89)
axis=node('TextureCoordinate',-1420,0,coordinate_index=1)
profile=node('TextureCoordinate',-1420,450,coordinate_index=3)
blade=node('VertexInterpolator',-1774,404)
attach(node('VertexNormalWS',-2135,419),blade)
pix=node('PixelDepth',-1420,650)
clock=node('Time',-1420,790)
dist=node('Distance',-1680,1100)
eye=node('CameraPositionWS',-2220,1040)
world=node('WorldPosition',-2220,1260)
attach(eye,dist,'A')
attach(world,dist,'B')
surface(code('Root in surveyed topsoil',-627,-602,'float Level=Ground.x*5.72;\n'+bed_color+"""
float blade=smoothstep(.017,.74,Weight.x);
float radius=max(.108,(1.-Weight.x)*(.881+1.21*Weight.x));
float edge=saturate(abs(Weight.y)/radius);
float midrib=1.-smoothstep(.023,.123,edge);
float highlight=.175*midrib+.111*smoothstep(.77,.998,edge)-.051*smoothstep(.26,.573,edge);
float ribs=(1.-smoothstep(116.,485.,D))*(highlight+.041*sin(18.*edge+.534*Weight.x));
float3 straw=lerp(float3(1.047,.903,.66),float3(.811,.843,.719),retained);
float3 stem=Tint*Tint*shadow*straw*(.93+ribs+.171*Weight.x)*(1.-.207*retained);
return saturate(lerp(groundAlbedo,stem,blade*(1.-.82*smoothstep(2980.,5320.,D))));
""",**soils(),Tint=leaf,Weight=phase,D=dist,Type=profile,Ground=bedPhase,Span=pix,
      Worn=worn,Road=trail,Scree=grit,Ledge=rock),'BASE_COLOR')
surface(code('Continuous field lighting',-640,-165,"""
float3 flat=normalize(float3(Hill.xy,sqrt(max(.001,1.-dot(Hill.xy,Hill.xy)))));
float3 bent=normalize(Blade);
float radius=max(.108,(1.-HeightWeight.x)*(.881+1.21*HeightWeight.x));
float flute=clamp(HeightWeight.y/radius,-1.,1.);
float fold=.379*tanh(flute*5.3)*(1.-smoothstep(236.,974.,D));
bent=normalize(bent+float3(-bent.y,bent.x,0.)*fold);
float rootMix=1.-smoothstep(.1,.82,HeightWeight.x);
return normalize(lerp(bent,flat,max(.94*rootMix,smoothstep(510.,3600.,D))));
""",Hill=axis,Blade=blade,D=dist,HeightWeight=phase),'NORMAL')
surface(code('Rim of the seed head',-650,122,heather+"""
float3 sheen=Tint*Tint*.081*smoothstep(.018,.783,Weight.x);
return sheen*shadow*.67*(1.-.55*smoothstep(2180.,5100.,D));
""",**soils(),Tint=leaf,Weight=phase,D=dist),'EMISSIVE_COLOR')
surface(code('Wind spilling down the slope',-679,382,"""
float gust=dot(RootUV*5.72,float2(.418,.329));
float wave=sin(T*2.04+gust)+.44*sin(T*4.755+.49*gust);
float shrink=max(smoothstep(3800.,5250.,D),1.-smoothstep(39.,111.,D));
return float3(wave*4.6,wave*6.8,-abs(wave)*.81-116.*shrink)*Weight.x*Weight.x;
""",T=clock,Weight=phase,D=dist,RootUV=uv),'WORLD_POSITION_OFFSET')
surface(code('Dew on reeds',-670,670,'return clamp(.92-.284*Wet.b*H.x-.09*H.x,.47,.94);',1,Wet=terrain,H=phase),'ROUGHNESS')
surface(code('Blade cuticle',-650,821,'return .26+.157*H.x;',1,H=phase),'SPECULAR')
end()

begin('M_Mere')
mat.set_editor_property('tangent_space_normal',False)
uv=node('TextureCoordinate',-2200,-1100,coordinate_index=0)
bed=node('TextureCoordinate',-2200,-720,coordinate_index=1)
clock=node('Time',-2220,-470)
eye=node('CameraVectorWS',-1400,210)
w1=code('Ripple field',-1790,300,'return .76*UV+float2(.011*T,-.042*T);',2,UV=uv,T=clock)
w2=code('Counter current',-1720,612,'return .316*UV.yx+float2(-.021*T,.012*T);',2,UV=uv,T=clock)
a=layer(18,'N','NORMAL',-682,w1)
b=layer(21,'N','NORMAL',-316,w2)
wave="""
float2 ripples=.207*Swirl.yx+.195*Cross.xy;
float2 swell=float2(sin(T*1.9+UV.y*1.53+UV.x*.97),cos(T*1.34-UV.x*3.7-UV.y*2.82));
float chop=.014*sin(31.*UV.x+43.*UV.y+T*2.811)+.011*cos(53.*UV.y-T*4.227);
float3 w=normalize(float3(ripples+.046*swell+float2(.467,1.)*chop,1.));
"""
viewDepth=node('PixelDepth',-1860,910)
surface(code('Wind stripes',-819,-711,wave+'return normalize(lerp(w,float3(0.,0.,1.),.99*smoothstep(1200.,18800.,Span)));',UV=uv,Swirl=a,Cross=b,T=clock,Span=viewDepth),'NORMAL')
surface(code('Brackish water',-827,-515,wave+"""
float shoal=1.-smoothstep(0.,2.45,Floor.x);
float foamLine=1.-smoothstep(.05,.48,Floor.x+.096*swell.x+.35*ripples.x);
return lerp(float3(.007,.017,.024),float3(.076,.096,.067),shoal*.67)+float3(.132,.129,.116)*foamLine;
""",UV=uv,Swirl=a,Cross=b,T=clock,Floor=bed),'BASE_COLOR')
brokensky=node('TextureObject',-1370,970,texture=sky,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
surface(code('Sky reflection',-859,-228,wave+"""
float3 normal=normalize(lerp(w,float3(0.,0.,1.),.966*smoothstep(1630.,21300.,Span)));
float3 ref=reflect(-normalize(V),normal);
float fres=.021+.87*pow(1.-saturate(dot(normalize(V),normal)),4.5);
float light=pow(saturate(dot(ref,normalize(float3(.955,-.249,.206)))),271.);
float u=.64+atan2(ref.y,ref.x+.00001)*.15915494;
float v=clamp(.5-asin(saturate(ref.z))*.227364,.015,.496);
float cloud=Texture2DSampleLevel(Deck,DeckSampler,float2(u,v),2.4+2.*smoothstep(1500.,16700.,Span)).r;
float3 overcast=lerp(float3(.047,.057,.077),float3(.332,.341,.368),smoothstep(.263,.774,cloud));
float3 reflected=overcast*fres+float3(.937,.748,.52)*light*(.29+.57*cloud);
return lerp(reflected,float3(.163,.174,.21),smoothstep(19000.,86500.,Span));
""",UV=uv,Swirl=a,Cross=b,T=clock,V=eye,Span=viewDepth,Deck=brokensky),'EMISSIVE_COLOR')
surface(code('Silt and foam',-780,0,wave+"""
return clamp(.149+.24*(1.-smoothstep(.02,.73,Floor.x))+.491*length(ripples),.147,.676);
""",1,UV=uv,Swirl=a,Cross=b,T=clock,Floor=bed),'ROUGHNESS')
surface(node('Constant',-780,210,r=.0),'METALLIC')
surface(node('Constant',-780,351,r=.257),'SPECULAR')
end()


# Pruned boughs have individual leaves as well as 3D crown lobes with gaps.
# There is no camera projection or billboard geometry.
begin('M_Bough')
mat.set_editor_property('used_with_instanced_static_meshes',True)
mat.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
mat.set_editor_property('opacity_mask_clip_value',.398)
leaf=node('VertexColor',-1800,-650)
pattern=node('PerInstanceRandom',-1735,900)
uv=node('TextureCoordinate',-1680,-400,coordinate_index=0)
category=node('TextureCoordinate',-1660,-210,coordinate_index=1)
motion=node('TextureCoordinate',-1670,90,coordinate_index=3)
pix=node('PixelDepth',-1620,430)
clock=node('Time',-1610,630)
# A scanning atlas only fits its own prop. The elder trees instead use a
# seamless one-metre bark scan. Their stem UVs close after exactly two turns.
# The bend and phase are periodic at that seam and fixed per tree instance.
trunk_uv=code('Follow the cambium',-1967,-1197,"""
float a=UV.x*3.141592654+Variant*6.283185308;
float h=UV.y;
float2 bark=float2(UV.x*2.,h*1.875);
bark+=float2(.045*sin(4.*a+1.42*h)+.031*cos(5.94*h-a),.065*cos(3.*a+.79*h)+.13*sin(a));
return bark+Variant*float2(3.157,5.782);
""",2,UV=uv,Variant=pattern)
grain=layer(35,'A','COLOR',-1317,trunk_uv)
ridged=layer(35,'N','NORMAL',-1510,trunk_uv)
rills=layer(35,'R','MASKS',-1752,trunk_uv)
vein="""
// Layer two independent angled sprays on each undulating terminal volume.
float2 p=UV*6.71+float2(.42*sin(UV.y*3.75),.35*cos(UV.x*3.431));
float2 q=floor(p);
float2 st=frac(p)-.5;
float2 h=frac(float2(dot(q,float2(.5571,.753)),dot(q,float2(.2983,.9253))));
h=frac(h*h*float2(39.46,85.274));
float2 m=st-(h-.5)*.69;
float2 a=normalize(float2(.2+h.x,h.y*2.-1.));
float2 b=float2(a.y,-a.x);
float2 w=float2(dot(m,a)*.862,dot(m,b)*1.65);
float r=length(w);
float2 uv2=float2(p.x*.413-p.y*.557,p.x*.557+p.y*.413);
float2 fleck=frac(uv2)-.5;
float shade=frac(dot(floor(uv2),float2(.3727,.5934)));
float along=abs(fleck.y-.32*fleck.x+.21*sin(8.*shade));
float r2=abs(fleck.x)*.782+along*1.33;
"""
surface(code('Spaces between leaf sprays',-980,-911,vein+"""
float d=smoothstep(1600.,9250.,Depth);
float alpha=max(.716-r+.074*d,.701-r2-.26*shade);
// Break up the underside of the tuft near an elevated camera.
alpha-=.071*(1.-smoothstep(92.,780.,Depth))+.019*cos(17.*m.x-11.*m.y);
float close=Kind.y>.29?smoothstep(41.,135.,Depth):smoothstep(8.,33.,Depth);
return min(Kind.y<.9?1.:alpha,close);
""",1,UV=uv,Kind=category,Depth=pix),'OPACITY_MASK')
surface(code('Copper and lichen',-869,-538,vein+"""
float relief=smoothstep(.14,.81,Grooves.b);
float3 bark=Tint*Tint*(.085+Bark.rgb*float3(2.85,2.756,2.869));
float angle=UV.x*3.141592654;
float weather=.5+.23*sin(angle*4.+UV.y*7.716+Variant*3.)+.25*sin(UV.y*19.3-angle*2.);
float lichen=smoothstep(.664,.935,weather+.32*(relief-.57)+.187*(Bark.g-Bark.r));
float fissure=saturate(1.375*(.633-Grooves.b)+.677*(1.-Grooves.r));
bark*=lerp(.482,1.11,Grooves.r)*(.781+.331*relief)*(1.-.253*fissure);
bark=lerp(bark,bark*float3(.887,1.196,.681)+float3(.013,.021,.007),lichen*.687);
bark+=float3(.026,.023,.017)*smoothstep(.66,.961,Grooves.b)*weather;
float dry=.66+.46*h.y+.18*shade-.24*min(r,r2)+.21*abs(w.y);
float3 c=Tint*Tint*dry*float3(1.,.91+.14*h.x,.88+.19*shade);
float3 season=lerp(float3(.479,.566,.372),float3(.783,.463,.281),Variant);
season+=.067*float3(h.y,h.x,shade);
float u=abs(UV.x-.5);
float main=exp(-u*82.);
float vv=exp(-abs(frac(7.13*UV.y-u*2.7-.283*u*u)-.5)*28.);
float3 leaf=Tint*Tint*season*(.67+.25*UV.y+.296*main+.184*vv+.067*sin(81.*u+Variant));
return saturate(Kind.y>.9?season*c:Kind.y>.29?leaf:bark);
""",UV=uv,Tint=leaf,Kind=category,Bark=grain,Grooves=rills,Variant=pattern),'BASE_COLOR')
surface(code('Bark relief',-937,267,"""
float sharp=1.-smoothstep(360.,2310.,Depth);
float2 n=Bark.xy*(.157+1.147*sharp);
float rib=(UV.x-.5)*exp(-abs(UV.x-.5)*17.)*10.;
float bend=.09*cos(18.*UV.y+UV.x*4.61);
float2 leaflet=lerp(float2(rib,bend),float2(.09*sin(33.*UV.x),.117*sin(27.*UV.y)),step(.91,Kind.y));
return Kind.y>.29?normalize(float3(leaflet*sharp,1.)):normalize(float3(n,sqrt(max(.091,1.-dot(n,n)))));
""",Kind=category,Bark=ridged,Depth=pix,UV=uv),'NORMAL')
surface(code('Light behind leaves',-769,-212,'return Tint*Tint*(Kind.y>.29?.043:.004);',Tint=leaf,Kind=category),'EMISSIVE_COLOR')
surface(code('Passing gusts',-817,118,"""
float a=V.x;
return float3(3.64*sin(T*1.74+V.y),3.21*cos(T*2.61+V.y*1.3),1.12*sin(T*3.971+V.y*3.1))*a;
""",V=motion,T=clock),'WORLD_POSITION_OFFSET')
surface(code('Weathered bark',-701,426,'return Kind.y>.29?.612:clamp(.19+.718*Grooves.g+.17*(Grooves.b-.53),.372,.935);',1,Kind=category,Grooves=rills),'ROUGHNESS')
end()
begin('M_Shrub')
mat.set_editor_property('used_with_instanced_static_meshes',True)
mat.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
mat.set_editor_property('opacity_mask_clip_value',.42)
leafDepth=node('PixelDepth',-2101,1345)
surface(code('Preserve the near sightline',-836,517,'return smoothstep(32.,105.,D);',1,D=leafDepth),'OPACITY_MASK')
dyeLeaf=node('VertexColor',-1930,-680)
gain=node('TextureCoordinate',-1930,-360,coordinate_index=2)
motion=node('TextureCoordinate',-1930,-120,coordinate_index=3)
leaf_uv=node('TextureCoordinate',-1910,196,coordinate_index=0)
leafType=node('TextureCoordinate',-1910,307,coordinate_index=1)
pWorld=node('WorldPosition',-1920,488)
seedling=node('PerInstanceRandom',-1910,755)
clock=node('Time',-1910,976)
surface(code('Chlorophyll',-906,-777,"""
float3 p=P.xyz*.01;
float stain=.5+.22*sin(.779*p.x+.611*p.y)+.168*cos(p.x*1.941-p.y*.976)+.113*sin(dot(p.xy,float2(7.84,8.31)));
float3 vigour=lerp(float3(.54,.681,.454),float3(.893,.701,.479),saturate(.77*Salt+.423*stain));
float damp=smoothstep(.43,.936,stain+.168*Salt);
float3 pigment=Tint*Tint*vigour*(1.-.216*damp);
float u=abs(UV.x-.5);
float v=UV.y;
float nearEye=1.-smoothstep(185.,614.,D);
float primary=exp(-u*89.);
float secondary=exp(-abs(frac(v*7.91-u*(2.767+.533*sin(12.74*v)))-.5)*27.);
float rim=smoothstep(.343,.506,u);
float ripple=sin(v*62.7-17.*u+Salt)*.057;
float vein=.297*primary+.217*secondary+ripple+.063*rim;
float trichome=.096*sin(87.5*u+114.*v+Salt*137.);
float tip=.526+.233*v+.23*(1.-rim)+.197*Salt;
float3 field=lerp(pigment*(.693+.266*stain+.14*Salt),pigment*tip,Kind.y);
float3 glints=float3(1.14,1.,.571)*pigment*vein*Kind.y;
return saturate(field+nearEye*(glints+pigment*trichome));
""",Tint=dyeLeaf,UV=leaf_uv,P=pWorld,Salt=seedling,Kind=leafType,D=leafDepth),'BASE_COLOR')
surface(code('Midrib relief',-843,-1036,"""
float u=UV.x-.5;
float s=sign(u);
float minor=frac(UV.y*7.91-abs(u)*(2.767+.533*sin(12.74*UV.y)))-.5;
float aa=1.-smoothstep(.0,.109,abs(minor));
float detail=Kind.y*(1.-smoothstep(165.,511.,D));
return normalize(float3((.428*s*exp(-abs(u)*32.)-.056*s*aa)*detail,
                         .213*aa*sign(minor)*detail,1.));
""",Kind=leafType,UV=leaf_uv,D=leafDepth),'NORMAL')
surface(code('Cuticle',-837,-435,'return .791-.146*Kind.y-.094*Seed-.117*Kind.y*smoothstep(.41,.73,UV.y);',1,Kind=leafType,Seed=seedling,UV=leaf_uv),'ROUGHNESS')
surface(node('Constant',-837,-261,r=.231),'SPECULAR')
surface(code('Translucent margins',-846,-96,"""
return Tint*Tint*(.009+G.x*.392)*(.593+.41*Salt);
""",Tint=dyeLeaf,G=gain,Salt=seedling),'EMISSIVE_COLOR')
surface(code('Wind over a bank',-830,257,"""
float2 k=P.xy*.01;
float wind=2.37*T+dot(k,float2(.431,.249))+.41*Salt;
float w=sin(wind)+.269*cos(2.631*wind+V.y);
float shiver=sin(7.35*T+.961*V.y+Salt*13.31);
return float3(w*2.63+.51*shiver,w*4.13,-abs(w)*.871+.27*shiver)*V.x;
""",V=motion,T=clock,P=pWorld,Salt=seedling),'WORLD_POSITION_OFFSET')
end()
# Iron, embroidery and wool use independent material responses and texture scales.
def threads(label):
    begin(label)
    global uv0,properties,hot,wind,vertex,V,eye,wp
    uv0=node('TextureCoordinate',-2270,-630,coordinate_index=0)
    properties=node('TextureCoordinate',-2260,-420,coordinate_index=1)
    hot=node('TextureCoordinate',-2260,-210,coordinate_index=2)
    wind=node('TextureCoordinate',-2260,0,coordinate_index=3)
    vertex=node('VertexColor',-1580,-580)
    V=node('CameraVectorWS',-1580,130)
    wp=node('WorldPosition',-1620,390)
    eye=node('CameraPositionWS',-1630,588)
def pbr(tile):
    uv=code('Stitch pitch',-2710,-1251,'return UV*'+str(tile)+';',2,UV=uv0)
    a=sample('Grain','A','COLOR',-1596)
    n=sample('Relief','N','NORMAL',-1296)
    b=sample('Cavity','R','MASKS',-995)
    for c in (a,n,b):attach(uv,c,'UVs')
    return a,n,b
def textile(src,normal,dye,brush,eyeball,index=None):
    # 23 brocade, 24 velvet, 25 wool and 26 dyed hide. All flecks live in
    # rest UVs, including the cape simulation and the moving fort standards.
    v=node('PixelNormalWS',-1410,762)
    kind=index if index is not None else node('Constant',-1666,-813,r=23.)
    near=node('PixelDepth',-1673,851)
    fibreUV=code('Threads and leather pores',-2345,-1884,
                 'return UV*float2(4.61,5.73)+float2(.215,.247);',2,UV=uv0)
    fine=layer(25,'N','NORMAL',-1936,fibreUV)
    pores=layer(26,'R','MASKS',-2187,fibreUV)
    features="""
float leather=step(25.5,ID);
float velour=1.-step(.5,abs(ID-24.));
float brocade=1.-step(.5,abs(ID-23.));
float close=1.-smoothstep(103.,733.,D);
float nap=clamp((1.-leather)*(.96-.421*velour)+.263*leather,.14,1.);
float grain=clamp(1.313*(M.b-.471)+.913*(M.r-.84),-.7,.379);
float valley=saturate(.94-M.r+.843*(.57-M.b));
float wear=close*smoothstep(.57,.868,Pores.b+.32*(Pores.r-.657));
"""
    params=dict(M=brush,ID=kind,Pores=pores,D=near)
    surface(code('Velvet nap',-777,-184,features+src,UV=uv0,Thread=dye,Metal=properties,Tint=vertex,
                 Rough=brush,Glow=hot,**params),'BASE_COLOR')
    surface(code('Filament normals',-730,-401,features+"""
float2 n=Stitch.xy*clamp(Micro.y*1.841,.18,1.937)*(.797+.323*leather+.22*brocade);
n+=close*nap*Fibre.xy*float2(.823,.649);
return normalize(float3(n,1.));
""",Stitch=normal,Micro=hot,Fibre=fine,**params),'NORMAL')
    surface(code('Polished hide and cut pile',-708,-682,features+"""
float rough=Props.x+.384*(M.g-.52)+.103*valley+.057*velour-.06*brocade;
float hide=.617+.412*(M.g-.627)-.137*wear+.297*(Pores.g-.52)-.087*grain;
return clamp(lerp(rough+.063*nap*(Pores.g-.54),hide,leather),.237,.954);
""",1,Props=properties,**params),'ROUGHNESS')
    surface(code('Brass tacks',-680,140,'return saturate(Props.y);',1,Props=properties),'METALLIC')
    surface(code('Nap shadows',-690,275,features+'return saturate(.218+.796*M.r-.271*valley);',1,**params),'AMBIENT_OCCLUSION')
    surface(code('Lanolin and wax',-582,331,features+'return .238+.121*brocade+.202*leather+.063*wear;',1,**params),'SPECULAR')
    surface(code('Grazing light',-678,445,features+eyeball,View=V,Eye=eye,Tint=vertex,Glow=hot,N=v,Thread=dye,Props=properties,**params),'EMISSIVE_COLOR')

threads('M_Forged')
mat.set_editor_property('used_with_instanced_static_meshes',True)
grain,normal,rough=pbr(1.83)
metal_id=surface_number()
pixel=node('PixelDepth',-2090,-3432)
drawn=code('Draw file direction',-2300,-3631,"""
float2 d=float2(.773*UV.x+.632*UV.y,.773*UV.y-.632*UV.x);
return d*float2(.563,9.173)+float2(.054*sin(6.*UV.y),.33);
""",2,UV=uv0)
filed=layer(27,'N','NORMAL',-3561,drawn)
strokes=layer(28,'R','MASKS',-3809,drawn)
rubbed=code('Hammering',-2260,-1110,'return UV*3.27+float2(.263,.139);',2,UV=uv0)
pits=layer(28,'R','MASKS',-2073,rubbed)
rind=layer(28,'N','NORMAL',-2519,rubbed)
wear=layer(28,'A','COLOR',-2719,rubbed)
# The surface coordinates of the second, coarse patina field come from the
# rest pose. A stroke wraps off the blade without sliding as the hand moves.
oxide=layer(20,'R','MASKS',-3113,wind)
stress="""
float patina=dot(Rust,float3(.264,.517,.219));
float pool=smoothstep(.386,.841,Moss.b-.21*(1.-Moss.r)+.39*(.107-patina));
float rust=smoothstep(.169,.691,(H.g-.542)*1.57+.622*(R.g-.459)+.386*(1.-H.r)+.219*pool);
float band=smoothstep(.628,.795,H.g+.212*(pool-.5));
float scratch=1.-smoothstep(.514,.727,min(R.g,H.g));
float coat=saturate((Props.x-.23)*3.27+.133);
float grit=coat*saturate(.627*rust+band*.382+.224*pool-.351*scratch);
float raw=step(27.5,ID);
float detail=1.-smoothstep(111.,693.,D);
float nick=saturate(detail*(.68*(Striae.b-.51)+1.129*(.572-Striae.g)+.89*(1.-Striae.r)));
float burn=raw*.36+.64*smoothstep(.31,.79,Props.x);
float exposed=saturate(.57*scratch+.783*nick+.671*(R.b-.49));
grit=saturate(grit*(.83+.31*raw)+raw*.233*(1.-exposed)-.286*nick);
"""
surface(code('Oil and oxides',-779,-1080,stress+"""
float3 dye=Tint*Tint;
float lump=dot(A.rgb,float3(.274,.639,.087));
float v=.182+.951*sqrt(max(lump,.013))+.727*patina+.277*H.r+.611*(R.b-.471);
float3 steel=dye*clamp(v,.289,1.493);
float brass=smoothstep(1.09,1.513,Tint.r/(.018+Tint.b));
float blue=saturate(.65*(1.-brass)*burn+.23*(1.-raw));
steel*=lerp(float3(.99,.926,.843),float3(.72,.923,1.11),blue);
steel*=.823+.216*H.r+.193*exposed;
steel+=float3(.091,.108,.114)*nick*(1.-.711*raw);
float3 oxide=lerp(float3(.141,.071,.032),float3(.052,.096,.071),smoothstep(1.13,1.47,dye.r/(.01+dye.b)));
float3 dull=lerp(oxide,steel*(.511+.911*sqrt(patina)),.736);
float3 flake=lerp(float3(.168,.057,.026),float3(.025,.084,.072),brass);
dull=lerp(dull,flake*(.596+.634*H.r),.486*burn);
return saturate(lerp(steel,dull,saturate(1.323*grit))+.019*exposed*(1.-grit));
""",A=grain,R=rough,H=pits,Rust=wear,Moss=oxide,Props=properties,Tint=vertex,ID=metal_id,D=pixel,Striae=strokes),'BASE_COLOR')
surface(code('Dents',-783,-676,"""
float fade=1.-smoothstep(134.,633.,D);
float rough=step(27.5,ID);
float2 n=(N0.xy*1.43+N1.xy*(.912+.711*rough))*min(1.46,Fine.y);
n+=float2(.773*F.x-.632*F.y,.632*F.x+.773*F.y)*fade*1.171;
return normalize(float3(n,1.));
""",N0=normal,N1=rind,Fine=hot,F=filed,ID=metal_id,D=pixel),'NORMAL')
surface(code('Worn facets',-790,-423,stress+"""
return clamp(.072+Props.x+.443*(R.g-.647)+.446*(H.g-.676)+.297*grit-.132*exposed+.231*(Striae.g-.572)*detail,.192,.927);
""",1,R=rough,H=pits,Rust=wear,Moss=oxide,Props=properties,ID=metal_id,D=pixel,Striae=strokes),'ROUGHNESS')
surface(code('Bronze over steel',-776,-187,stress+'return saturate(Props.y*(.981-.721*grit+.084*exposed));',1,Props=properties,H=pits,R=rough,Rust=wear,Moss=oxide,ID=metal_id,D=pixel,Striae=strokes),'METALLIC')
surface(code('Acanthus grooves',-778,-29,'return .117+.883*R.r*H.r;',1,R=rough,H=pits),'AMBIENT_OCCLUSION')
N=node('PixelNormalWS',-1550,813)
surface(code('Cold horizon on metal',-675,207,stress+"""
float3 r=reflect(-normalize(View),normalize(N));
float3 sky=lerp(float3(.091,.064,.054),float3(.237,.281,.387),smoothstep(-.483,.56,r.z));
float3 mist=float3(.321,.361,.391)*pow(saturate(1.-abs(r.z)),8.);
float3 glow=float3(.81,.647,.339)*pow(saturate(dot(r,normalize(float3(.955,-.252,.191)))),9.);
float glint=pow(1.-saturate(abs(dot(View,N))),3.);
float outside=smoothstep(400.,1420.,Eye.z);
float3 refl=outside*(sky+mist+glow)*(.053+glint*.121)*(.41+.59*Props.y)*(.961-.741*grit+.261*exposed);
return Tint*Tint*(G.x+.002)+refl*(Tint*.921+.049);
""",View=V,N=N,Eye=eye,Tint=vertex,G=hot,Props=properties,H=pits,R=rough,Rust=wear,Moss=oxide,ID=metal_id,D=pixel,Striae=strokes),'EMISSIVE_COLOR')
end()

threads('M_Habit')
a,n,r=pbr(1.46)
silk="""
float grazing=pow(1.-abs(clamp(dot(N,View),-1.,1.)),2.);
float lit=smoothstep(440.,1469.,Eye.z);
float3 c=Tint*Tint;
float3 pile=Tint*(.012+(.073+.065*velour)*grazing)*float3(.966,.926,.854);
return c*(Glow.x+.001)+lit*(pile*(1.-.827*leather)+c*.008)*(.598+.416*M.r);
"""
textile("""
float l=dot(Thread.rgb,float3(.271,.611,.118));
float3 dyed=Tint*Tint*clamp(.548+.853*sqrt(l)+.917*grain,.246,1.568)*(.212+.788*Rough.r);
float spin=sin(248.*UV.x+34.7*UV.y)*sin(363.*UV.y-88.*UV.x);
float threads=spin*close*saturate(1.-96.*max(fwidth(UV.x),fwidth(UV.y)));
dyed*=1.+.111*threads*nap-.18*valley;
float3 boot=dyed*float3(1.017,.864,.757)*(.937+.417*(Pores.b-.53));
boot+=float3(.041,.022,.01)*wear*.645;
return saturate(lerp(dyed*(1.-.113*velour),boot,leather));
""",n,a,r,silk,surface_number())
clock=node('Time',-1890,514)
surface(code('Fibre flutter',-783,934,"""
float curl=sin(T*3.761+Motion.y*4.6)+.48*sin(T*6.345+Motion.y*8.41);
return Motion.x*float3(curl*2.34,1.831*cos(T*3.2+Motion.y*3.4),.673*curl);
""",T=clock,Motion=wind),'WORLD_POSITION_OFFSET')
end()
threads('M_Weave')
silk_uv=code('Jacquard pitch',-2400,-1617,'return UV*float2(1.91,2.83);',2,UV=uv0)
weft=layer(23,'A','COLOR',-1517,silk_uv)
nap=layer(23,'N','NORMAL',-1245,silk_uv)
masks=layer(23,'R','MASKS',-925,silk_uv)
textile("""
float jacquard=dot(Thread.rgb,float3(.32,.602,.078));
float thread=sin(118.*UV.x+.79*sin(39.*UV.y))*sin(UV.y*113.);
float worn=.622+.337*Rough.r+.974*(Rough.b-.479)-.134*valley;
float3 c=Tint*Tint*(.871+.791*sqrt(max(.002,jacquard))+.091*thread*close);
float clay=smoothstep(.817,1.029,UV.y+.027*thread+.048*sin(UV.x*39.));
float3 sombre=lerp(c,c*float3(.434,.578,.687)+float3(.016,.013,.011)*(1.+grain),clay);
sombre*=.936+.114*close*(Pores.r-.51)+.083*smoothstep(.56,.683,Rough.b);
return saturate(sombre*worn);
""",nap,weft,masks,silk)
end()
# Full-resolution light shafts. Integrate low fog along the camera ray to
# the actual depth of the terrain, never over a nearer occluder or menu text.
begin('M_Inversion')
mat.set_editor_property('material_domain',u.MaterialDomain.MD_POST_PROCESS)
def scene_id(token):
 for key in dir(u.SceneTextureId):
  if key.replace('_','').endswith(token):return getattr(u.SceneTextureId,key)
 raise RuntimeError(token+' '+str(dir(u.SceneTextureId)))
scene=node('SceneTexture',-1761,-1320,scene_texture_id=scene_id('POSTPROCESSINPUT0'))
depth=node('SceneTexture',-1761,-850,scene_texture_id=scene_id('SCENEDEPTH'))
ray=node('CameraVectorWS',-1761,-521)
eye=node('CameraPositionWS',-1761,-221)
t=node('Time',-1761,78)
terrainObject=node('TextureObject',-1981,221,texture=catchment,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
cloudObject=node('TextureObject',-1981,471,texture=tex['T_20_R'],sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
surface(code('Rain arriving from the east',-1133,-696,"""
float3 d=-normalize(TowardEye.xyz);
float3 eye=Eye.xyz*.01;
float3 colour=Source.rgb;
if(eye.z<.8) return colour;
float3 sunDir=normalize(float3(.955,-.252,.193));
float light=pow(saturate(dot(sunDir,d)),11.);
float advect=fmod(TimeInSeconds,4488.)*.34;
float reach=min(621.,max(0.,Depth.r*.01-5.3));
float offshore=saturate((-eye.y-97.)*.0056);
float basin=1.-smoothstep(27.,73.,eye.z);
float copper=smoothstep(95.,318.,eye.y);
float midday=smoothstep(-456.,-78.,eye.x);
float3 air=lerp(float3(.198,.233,.271),float3(.191,.243,.357),offshore);
air=lerp(air,float3(.318,.272,.253),copper*.678);
air+=light*float3(.226,.166,.104);
float3 col=0.;
float trans=1.;
float jitter=0.;
[unroll] for (int j=0;j<13;++j) {
 float u=(float(j)+.5+jitter)/13.;
 float a=.221*u+.779*u*u;
 float ds=reach*(.221+1.558*u)/13.;
 float3 q=eye+d*(a*reach);
 float2 xy=q.yx;
 float2 coord=clamp((xy+float2(576.,896.))/1152.,.001,.999);
 float4 sea=Texture2DSampleLevel(Terrain,TerrainSampler,coord,0.);
 float base=max(15.,sea.r*151.-5.);
 float2 p=xy+float2(.547,1.)*advect;
 float4 noise=Texture2DSampleLevel(Veil,VeilSampler,p*.00463+float2(.0051,.0039)*q.z,2.);
 float curl=sin(dot(p,float2(.066,.041)))+.861*sin(dot(p,float2(-.081,.049)))+.32*sin(.283*p.x+.147*p.y);
 float low=1.-smoothstep(-8.,13.1, q.z-base-1.71-1.88*curl-6.1*(noise.b-.46));
 float valley=1.-smoothstep(25.,86.,q.z-6.31*curl-2.34*p.y*.001);
 float deck=1.-smoothstep(104.,243.,q.z);
 float humid=saturate(.426+.592*sea.b+.213*curl+.691*(noise.r-.82));
 float density=.000771*deck+.00391*valley*humid+.0147*low*humid;
 float w=1.-exp(-ds*density);
 float2 axis=q.xy-q.z*float2(4.95,-1.308);
 float slit=sin(dot(axis,float2(.033,.122))+advect*.04)+.42*sin(dot(axis,float2(.063,.35))-.74)+.136*sin(axis.y*.971);
 float beam=smoothstep(.634,1.45,slit)*(.39+.61*low);
 float direct=(.121+.864*light)*beam;
 float3 fog=air*(.73+.479*noise.r)+float3(.091,.108,.127)*low*(.21+.47*humid);
 fog+=float3(.71,.537,.374)*direct;
 col+=trans*(w*fog+float3(.483,.382,.266)*direct*(1.-exp(-.015*ds))*.119*deck);
 trans*=1.-w;
}
// The plate is graded before TD composes text and control glyphs. Keep a
// narrow silver toe, warm the direct sun and cool only open-sky shadow.
// Dark inside the kiln remains torch-driven (early return above).
float l=dot(colour,float3(.23,.681,.089));
float blacks=1.-smoothstep(.029,.241,l);
float warm=smoothstep(.148,.812,l);
float3 c=colour*lerp(float3(.901,.969,1.077),float3(1.038,.998,.929),warm);
c+=float3(.008,.011,.016)*blacks;
float gray=dot(c,float3(.243,.672,.085));
c=lerp(c,gray.xxx,.123+.043*blacks);
c*=.938+.098*smoothstep(.033,.417,gray);
float3 x=c*trans+col;
x=lerp(c,x,.839-.178*smoothstep(.083,.21,d.z));
return lerp(colour,max(x,.0),smoothstep(1.4,15.,eye.z));
""",Source=scene,Depth=depth,TowardEye=ray,Eye=eye,TimeInSeconds=t,Terrain=terrainObject,Veil=cloudObject),'EMISSIVE_COLOR')
end()

# Rock faces use the same strata in a shared, metre-scale frame. A projected
# plant surface can never follow these undercuts or catch their side light.
threads('M_Strata')
mat.set_editor_property('used_with_instanced_static_meshes',True)
mat.set_editor_property('tangent_space_normal',False)
coarse=node('VertexNormalWS',-2209,953)
basis=node('VertexInterpolator',-1702,947)
attach(coarse,basis)
stone=code('Stone grain at human scale',-3441,-2304,'return P*(1.+1.843*Fine.y);',3,P=wp,Fine=properties)
x=code('Longitudinal fault',-2361,-1405,'return float2(P.y*.00116, P.z*.00101-.00016*P.y);',2,P=stone)
y=code('Cross fault',-2361,-1654,'return float2(P.x*.00116, P.z*.00101-.00016*P.x);',2,P=stone)
z=code('Bench roof',-2361,-1893,'return P.xy*.00156;',2,P=stone)
r=code('Fine splits',-2361,-2081,'return float2((P.x+.79*P.y)*.00379,P.z*.00367-.00035*P.y);',2,P=stone)
v=code('Water courses',-2361,-2341,'return float2(P.x-.53*P.y,P.y*.86+P.x*.273-P.z*.23)*.00051;',2,P=wp)
ax,ay,az=[layer(33,'A','COLOR',-1431-j*294,c) for j,c in enumerate((x,y,z))]
nx,ny,nz=[layer(33,'N','NORMAL',-2429-j*294,c) for j,c in enumerate((x,y,z))]
flakes=layer(19,'R','MASKS',-3374,r)
slate=layer(19,'N','NORMAL',-3667,r)
growth=layer(20,'A','COLOR',-3937,v)
veins=layer(20,'R','MASKS',-4197,v)
# At arm's length, provide a separate layer of small chips in the same
# geometric frame on ledges, upright cuts and overhangs. These reuse the
# dark-rock samplers already resident for the larger fissures.
detail_depth=node('PixelDepth',-2390,-3928)
cut_x=code('Grit on west faces',-2350,-4379,'return float2(P.y,P.z)*.01263;',2,P=wp)
cut_y=code('Grit on north faces',-2350,-4591,'return float2(P.x,P.z)*.01263;',2,P=wp)
cut_z=code('Grit on exposed shelves',-2350,-4833,'return P.xy*.01263;',2,P=wp)
stone_grain=(cut_x,cut_y,cut_z)
gx,gy,gz=[layer(19,'R','MASKS',-4529-j*294,c) for j,c in enumerate(stone_grain)]
dx,dy,dz=[layer(19,'N','NORMAL',-5533-j*294,c) for j,c in enumerate(stone_grain)]
weights="""
float3 N=normalize(Axis);
float3 w=pow(abs(N),4.);
w/=max(.001,w.x+w.y+w.z);
"""
surface(code('Sedimentary bands',-682,-1096,weights+"""
float3 c=X*w.x+Y*w.y+Z*w.z;
float3 p=P.xyz*.01;
float seam=p.z-.163*p.y+.663*sin(.16*p.x+.107*p.y)+.332*(R.b-.47)+.214*(c.r-c.b);
float bed=abs(frac(seam*.917+.183*Rock.b+.217*(R.b-.512))-.5);
float band=smoothstep(.063,.194,bed);
float runnels=smoothstep(.218,.677,R.b-.23*Rock.r+.467*(1.-R.r)+.05*sin(p.x*.347+p.y*.471));
float iron=.059+.093*sin(seam*1.713+.62*Rock.r)+.072*sin(.687*seam);
float scooped=lerp(.623,1.037,band)*(.231+.793*Rock.r+.431*(Rock.b-.416));
float3 cinder=Tint*Tint*(.067+2.318*lerp(c,dot(c,float3(.29,.63,.08)).xxx,.16));
float3 bedrock=cinder*(.93+float3(iron,.32*iron,-.14*iron))*scooped;
float rust=smoothstep(.547,.951,R.b+.197*(1.-Rock.r)-.076*p.z*.002);
float moss=saturate(.061+.737*rust+.711*smoothstep(.419,.968,N.z));
float quartz=.183*smoothstep(.67,.819,c.r+.12*Rock.b)*smoothstep(.213,.62,N.z);
float3 weathered=lerp(bedrock,bedrock*float3(.537,.675,.452)+Thatch*.214,moss)+float3(.286,.246,.22)*quartz;
weathered*=lerp(float3(1.06,1.018,.961),float3(.623,.681,.721),runnels);
weathered+=float3(.018,.015,.013)*(1.-runnels)*smoothstep(.617,.791,Rock.b)*(1.-band);
float wet=smoothstep(13.,18.7,p.z+.251*sin(p.x*4.143));
float3 grain=PitX*w.x+PitY*w.y+PitZ*w.z;
float sharp=1.-smoothstep(193.,1462.,D);
float pits=clamp(.977+1.167*(grain.b-.50)+.951*(grain.r-.88),.31,1.43);
float bloom=smoothstep(.625,.86,grain.g+.333*(grain.b-.5))*moss;
weathered*=lerp(1.,pits,sharp);
weathered+=sharp*bloom*float3(.022,.028,.011);
return saturate(lerp(.426,1.,wet)*weathered);
""",Axis=basis,X=ax,Y=ay,Z=az,P=wp,Tint=vertex,Thatch=growth,R=veins,Rock=flakes,
        PitX=gx,PitY=gy,PitZ=gz,D=detail_depth),'BASE_COLOR')
surface(code('Broken slate',-689,-616,weights+"""
float3 a=float3(0.,X.x,X.y)*w.x+float3(Y.x,0.,Y.y)*w.y+float3(Z.x,Z.y,0.)*w.z;
float3 b=float3(Split.x,.729*Split.x,Split.y);
float3 detail=float3(0.,GrainX.x,GrainX.y)*w.x+float3(GrainY.x,0.,GrainY.y)*w.y+float3(GrainZ.x,GrainZ.y,0.)*w.z;
float3 f=a*1.241+b*.582+detail*1.037*(1.-smoothstep(197.,1241.,D));
return normalize(N+f-N*dot(f,N));
""",Axis=basis,X=nx,Y=ny,Z=nz,Split=slate,GrainX=dx,GrainY=dy,GrainZ=dz,D=detail_depth),'NORMAL')
surface(code('Slick margin',-699,-344,weights+"""
float3 film=X*w.x+Y*w.y+Z*w.z;
float wet=smoothstep(.176,.549,L.b-.231*R.r+.321*(1.-L.r));
float rim=smoothstep(1488.,1831.,P.z+28.*sin(P.y*.014)+117.*(L.b-.5));
float fine=1.-smoothstep(191.,1124.,D);
float dry=.741+.271*(R.g-.487)+.271*(film.g-.584)*fine-.134*max(.0,N.z);
return clamp(lerp(.237,dry,rim)-.238*wet*rim,.174,.947);
""",1,Axis=basis,X=gx,Y=gy,Z=gz,P=wp,R=flakes,L=veins,D=detail_depth),'ROUGHNESS')
surface(code('Recess',-677,-131,weights+"""
float3 grain=X*w.x+Y*w.y+Z*w.z;
float cavity=.353*grain.r+.367*(grain.b-.532);
return saturate(.026+R.r*.682+lerp(cavity,.319,smoothstep(223.,1376.,D)));
""",1,Axis=basis,X=gx,Y=gy,Z=gz,R=flakes,D=detail_depth),'AMBIENT_OCCLUSION')
surface(code('Sky fill',-706,203,'return T*T*(.004+.009*max(.0,Axis.z));',T=vertex,Axis=basis),'EMISSIVE_COLOR')
end()


# Visible individual fibres near the nape, on the crest and at the tail dock.
threads('M_Pelt')
mat.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
mat.set_editor_property('opacity_mask_clip_value',.367)
pix=node('PixelDepth',-2191,823)
fibre="""
float v=UV.y;
float u=UV.x+.057*v*sin(3.17*F.y+12.*v+UV.x);
float edge=abs(UV.x-.5)*2.;
float streak=sin(41.71*u+.67*sin(u*27.41+.73*v)+F.y);
float split=sin(17.*u+F.y*13.2);
float strand=sin(179.*u+1.3*sin(17.41*v)+F.y)*saturate(1.-fwidth(u)*59.);
float near=1.-smoothstep(151.,539.,D);
"""
surface(code('Separate the guard hair',-610,-1012,fibre+"""
float hole=.121+.131*edge+.146*smoothstep(.46,.96,v);
float thickness=.541+.193*(1.-edge)-hole+.213*streak+.098*split;
return lerp(.773-.21*v,thickness,near);
""",1,UV=uv0,D=pix,F=wind),'OPACITY_MASK')
surface(code('Pigment along a fibre',-703,-673,fibre+"""
float sheen=.842+.198*near*streak+.124*split+.109*sin(9.1*u+F.y);
float root=.731+.289*smoothstep(.03,.75,UV.y);
return C*C*sheen*root*(.946-.231*edge+.163*strand*near)*float3(1.,.921,.868);
""",UV=uv0,F=wind,C=vertex,D=pix),'BASE_COLOR')
surface(code('Round a strand',-707,-403,fibre+"""
return normalize(float3(.439*near*(streak+.417*split+.281*strand),.119*cos(v*7.32+.061*u),1.));
""",UV=uv0,F=wind,D=pix),'NORMAL')
N=node('PixelNormalWS',-1528,838)
surface(code('Scattered backlight',-724,-48,"""
float graze=pow(1.-abs(clamp(dot(V,N),-1.,1.)),2.);
float f=smoothstep(241.,1240.,Eye.z);
return f*C*(.013+.084*graze)*(.614+.392*UV.y);
""",V=V,N=N,C=vertex,Eye=eye,UV=uv0),'EMISSIVE_COLOR')
surface(code('Guard hair tips',-759,184,fibre+"""
return clamp(.836-.213*v+.102*split+.086*near*strand,.476,.92);
""",1,UV=uv0,F=wind,D=pix),'ROUGHNESS')
surface(node('Constant',-739,349,r=.238),'SPECULAR')
t=node('Time',-1890,514)
surface(code('Turning tufts',-773,614,"""
float a=F.y;
float w=sin(T*3.74+.714*a)+.511*sin(T*5.632+a*.473);
return F.x*float3(1.421*w,2.461*cos(2.714*T+.61*a),.517*w);
""",T=t,F=wind),'WORLD_POSITION_OFFSET')
end()

# Ash in a crucible, veins in star iron and the half-quenching sun.
threads('M_Flux')
mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
t=node('Time',-1920,457)
a=code('Slow convection',-1930,-1271,'return UV*2.417+float2(T*.039,-T*.151);',2,UV=uv0,T=t)
b=code('Fast ripples',-1930,-1682,'return UV.yx*3.911+float2(-T*.104,T*.137);',2,UV=uv0,T=t)
coal=layer(19,'R','MASKS',-1297,a)
scale=layer(28,'R','MASKS',-1607,b)
surface(code('Molten pockets',-747,-731,"""
float curl=.58*Heat.b+.83*(.974-Soot.g)+.213*(1.-Heat.r);
float v=smoothstep(.177,.673,curl);
float beat=1.+.149*sin(7.714*T)+.091*sin(16.47*T);
float ash=1.-smoothstep(.19,.491,curl-.084*Soot.b);
float3 hot=C*C*(.052+v*1.034)+float3(.641,.279,.063)*smoothstep(.578,.776,curl);
hot=lerp(hot,float3(.035,.013,.008)*Heat.r,.798*ash);
return hot*beat*Glow.x;
""",Heat=coal,Soot=scale,T=t,C=vertex,Glow=hot),'EMISSIVE_COLOR')
end()

# Actual bent leaves on the woodland floor, separate from turf and living branches.
threads('M_Litter')
mat.set_editor_property('used_with_instanced_static_meshes',True)
variant=node('PerInstanceRandom',-1422,822)
litter=layer(30,'A','COLOR',-1352,uv0)
veins=layer(30,'N','NORMAL',-1814,uv0)
surface(code('Tannin and branchlets',-762,-754,"""
float main=exp(-abs(UV.x-.5)*76.);
float branch=exp(-abs(frac(UV.y*9.-abs(UV.x-.5)*3.)-.5)*27.);
float brittle=abs(UV.x-.5)*2.;
float spot=.5+.5*sin(37.*UV.x+19.*UV.y+4.3*sin(22.*UV.y-11.*UV.x));
float edge=smoothstep(.801,.97,brittle)*(.26+.53*spot);
float tone=.22+1.161*sqrt(dot(Rot,float3(.29,.59,.12)))+.394*main+.186*branch;
return Tint*Tint*lerp(float3(.579,.577,.342),float3(.967,.719,.567),Phenology)*tone*(1.-edge);
""",Rot=litter,UV=uv0,Tint=vertex,Phenology=variant),'BASE_COLOR')
surface(code('Marginal curl',-674,-369,'return normalize(float3(Leaf.xy*.671,1.));',Leaf=veins),'NORMAL')
surface(code('Wet leaf cuticle',-789,-183,'return .489+.213*V+.142*UV.y;',1,V=variant,UV=uv0),'ROUGHNESS')
surface(code('Delicate edges',-731,37,'return Tint*Tint*.018;',Tint=vertex),'EMISSIVE_COLOR')
end()

# Woven flags on the fortresses, wind weight is zero along the suspension.
threads('M_Standard')
mat.set_editor_property('used_with_instanced_static_meshes',True)
weft=layer(25,'A','COLOR',-1613,uv0)
nap=layer(25,'N','NORMAL',-1310,uv0)
salt=layer(20,'R','MASKS',-1873,uv0)
textile("""
float stain=.427+.445*Rough.r+.521*(Rough.b-.5)+.713*Thread.r;
float loose=(.5+.49*sin(dot(UV,float2(19.44,1.891))+.863*sin(UV.y*2.6)));
float salt=smoothstep(.47,.83,Rough.b-.32*(Rough.r-.736)+.04*loose);
float value=dot(Tint,float3(.299,.588,.113));
float3 col=Tint*Tint*stain*float3(1.071,.953,.922);
float fleck=.06*sin(934.*UV.x+sin(UV.y*43.))+.043*cos(879.*UV.y);
float quilt=saturate(1.-max(fwidth(UV.x),fwidth(UV.y))*164.);
col*=1.+quilt*fleck;
// The hem and the seal use the rest coordinates. Neither the crosswind nor
// switching tessellation changes the scale or angle of the embroidery.
float2 uv=float2(UV.x/.957,UV.y/4.461);
float2 p=float2(uv.x,(uv.y-.279)*4.87);
float radius=length(p);
float a=max(.0017,.76*fwidth(radius));
float crown=min(abs(radius-.538)-.017,abs(radius-.594)-.0067);
float theta=atan2(p.y,p.x+.00001);
float sun=min(abs(radius-.213)-.032,radius-.099);
float rays=.241+.244*pow(max(.0,cos(10.*theta)),1.231);
sun=min(sun,max(.213-radius,radius-rays));
float tide=max(radius-.379,.288-length(p-float2(.127,-.079)));
tide=min(tide,max(abs(p.y-.159-.037*sin(11.*p.x))-.018,abs(p.x)-.271));
float shape=min(crown,Glow.y>.579?tide:sun);
float chain=min(abs(uv.x)-.017,max(abs(uv.x)-.087,abs((uv.y-.479)*4.8)-.012));
chain=max(chain,max(.389-uv.y,uv.y-.55)*4.8);
shape=min(shape,min(chain,abs(abs(uv.x)+abs(uv.y-.561)*4.37-.103)-.021));
float edge=min(min(abs(abs(uv.x)-.915)-.023,abs(abs(uv.x)-.806)-.011),4.1*abs(uv.y-.071)-.024);
edge=min(edge,max(abs(abs(uv.x)-.863)-.018,.023-abs(frac(uv.y*47.)-.5)*.105));
float sigil=(1.-smoothstep(-a,a,min(shape,edge)))*(1.-smoothstep(.77,.8,Glow.y));
float3 thread=(Glow.y>.579?float3(.113,.078,.043):float3(.624,.393,.172))*stain;
float embroidery=1.+quilt*.17*sin(451.*(uv.x+.571*p.y)+.911*sin(71.*p.y));
col=lerp(col,thread*embroidery,sigil);
float3 fibre=lerp(col*.776,float3(.157,.123,.074),.23+.461*value);
float seam=smoothstep(.883,.997,abs(uv.x))*(.46+.48*salt);
return lerp(col,fibre,.674*salt)*(.949-.241*seam-.263*valley)+.034*loose*col;
""",nap,weft,salt,silk,node('Constant',-1395,-2420,r=25.))
clock=node('Time',-1966,723)
surface(code('Furled in a crosswind',-679,901,"""
float phase=K.y+6.283*Variant;
float w=sin(T*1.92+phase-UV.y*2.181+UV.x*.63)+.26*cos(T*3.41+phase-UV.y*4.77);
float sway=.813*cos(T*1.46+phase-UV.y*1.781);
return float3(w*9.4,sway*12.1,2.38*abs(w))*K.x;
""",K=wind,T=clock,UV=uv0,Variant=node('PerInstanceRandom',-1926,993)),'WORLD_POSITION_OFFSET')
end()


# Additive cinders. Wind X is the local rise in cm, Y the particle's seed.
for label in ('M_Ember','M_Vapour','M_Surf'):
 threads(label)
 mat.set_editor_property('used_with_instanced_static_meshes',True)
 mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
 mat.set_editor_property('blend_mode',u.BlendMode.BLEND_ADDITIVE if label=='M_Ember' else u.BlendMode.BLEND_TRANSLUCENT)
 t=node('Time',-1890,737)
 pix=node('PixelDepth',-1318,963)
 fetch=code('Advection',-2189,-1275,'return UV*.613+float2(.033*T+K.y,.13*T);',2,T=t,UV=uv0,K=wind)
 blur=layer(20,'R','MASKS',-1403,fetch)
 if label=='M_Ember':
    motion="""
float a=frac(TimeIn*(.217+.198*frac(K.y*7.431))+K.y);
float r=a*6.2831853;
"""
    surface(code('Sparks ascend',-741,-318,motion+"""
return float3(a*.194+sin(K.y*16.18+r)*.041,sin(r*1.45+K.y)*a*.193,a)*K.x;
""",TimeIn=t,K=wind),'WORLD_POSITION_OFFSET')
    surface(code('Amber',-764,-596,'return C*C*float3(1.037,.901,.783)*(.047+.943*E.x);',C=vertex,E=hot),'EMISSIVE_COLOR')
    surface(code('Burnout',-706,-937,motion+"""
return saturate(1.-length((UV-.5)*float2(2.29,1.83)))*sin(a*3.14159)*smoothstep(56.,136.,Span);
""",1,TimeIn=t,K=wind,UV=uv0,Span=pix),'OPACITY')
 elif label=='M_Vapour':
    surface(code('Smouldering material',-788,-815,'return C*C*float3(.856,.841,.888)*(.03+.917*G.x);',C=vertex,G=hot),'EMISSIVE_COLOR')
    motion="""
float a=frac(TimeIn*(.119+.161*frac(K.y*8.951))+K.y);
float r=a*6.2831853;
"""
    surface(code('Wind above a flue',-639,151,motion+"""
return K.x*float3(a*a*.191+sin(K.y*11.+r)*.043,cos(r*1.49+K.y)*a*.311,a);
""",TimeIn=t,K=wind),'WORLD_POSITION_OFFSET')
    surface(code('Dissipation',-735,-476,motion+"""
float falloff=1.-smoothstep(.131,.478,length(UV-.5));
return falloff*P.x*pow(saturate(sin(a*3.14159)),2.)*smoothstep(.263,.793,Smoke.b)*smoothstep(155.,588.,D);
""",1,TimeIn=t,K=wind,UV=uv0,Smoke=blur,P=properties,D=pix),'OPACITY')
 else:
    surface(code('Broken foam',-762,-898,'return C*C*float3(.883,.917,.969)*(.143+.367*F.b);',C=vertex,F=blur),'EMISSIVE_COLOR')
    surface(code('Undertow',-752,-429,"""
float d=abs(UV.y-.49+.145*cos(UV.x*8.4+T*2.113)+.046*sin(UV.x*24.87+T*3.27)+.39*(F.b-.5));
return saturate((.783-d*1.73)*F.r)*smoothstep(.31,.63,F.b)*(.67+.29*sin(K.y+T*1.424));
""",1,UV=uv0,T=t,F=blur,K=wind),'OPACITY')
 end()


# Small open fires occupy several intersecting, curved plumes. Each uv island
# has its own base and moving gas. The solid fire basket still casts a shadow.
threads('M_Flame')
mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
mat.set_editor_property('blend_mode',u.BlendMode.BLEND_ADDITIVE)
t=node('Time',-2142,327)
heatUV=code('Gas column',-2172,-1260,"""
float2 q=float2(.28*UV.x,.49*UV.y)+K.y*.318;
return q+float2(.043*sin(T*1.461+UV.y*4.5),-T*.781);
""",2,T=t,K=wind,UV=uv0)
eddyUV=code('Combustion',-2216,-1504,'return float2(.614*UV.x+K.y*.926,.821*UV.y-T*1.413);',2,UV=uv0,K=wind,T=t)
a=layer(20,'R','MASKS',-1307,heatUV)
b=layer(32,'R','MASKS',-1557,eddyUV)
flame="""
float s=sin(K.y*3.561+T*8.984-11.67*UV.y);
float phase=((Eddy.b-.5)*1.318+(Field.b-.5)*.672);
float x=abs(UV.x-.5+(phase*.271+s*.097)*(UV.y+.134));
float u=UV.y+.073*sin(12.95*T-8.44*UV.y+K.y)+.539*phase;
float energy=saturate(1.139-1.987*x-.692*u-.523*x*u-.326*UV.y);
"""
surface(code('White core to dull edge',-670,-839,flame+"""
float3 base=Pigment.rgb*Pigment.rgb;
float3 edge=base*base*float3(.781,.816,.837);
float3 gold=lerp(edge,base,smoothstep(.16,.633,energy));
float3 white=lerp(gold,lerp(base,float3(1.,.913,.769),.476),smoothstep(.677,.916,energy));
return white*E.x*(.24+energy*.83)*(.858+.176*sin(K.y+13.091*T));
""",T=t,K=wind,UV=uv0,Eddy=b,Field=a,Pigment=vertex,E=hot),'EMISSIVE_COLOR')
surface(code('Flickering silhouette',-718,-436,flame+"""
float taper=smoothstep(.0,.138,UV.y)*(1.-smoothstep(.716,.994,UV.y));
return taper*smoothstep(.026,.603,energy)*(1.-smoothstep(.32,.5,x))*saturate(1.91*Field.r);
""",1,T=t,K=wind,UV=uv0,Eddy=b,Field=a),'OPACITY')
surface(code('Flame tips peel upwards',-643,261,"""
float sway=sin(T*7.651-7.76*UV.y+K.y*2.46)+.391*cos(T*10.9-11.64*UV.y+K.y*3.91);
float tendril=.589*sin(T*4.37+K.y+UV.y)+.371*cos(T*8.993+K.y*2.96-6.41*UV.y);
return K.x*UV.y*UV.y*float3(5.31+4.137*sway,3.176*tendril,7.361*tendril+3.49*sway);
""",T=t,K=wind,UV=uv0),'WORLD_POSITION_OFFSET')
end()

# Impact clouds use a normalised event age, supplied by rigid joint transforms.
# Atmospheric layers stay below the knee line. Both soften at a terrain contact.
for label in ('M_Ash','M_Haze'):
    threads(label)
    mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
    t=node('Time',-1929,554)
    d=node('PixelDepth',-2279,751)
    if label=='M_Ash':
        curl=code('Dust eddies',-2096,-1006,'return float2(UV.x*.448+K.y*.911,UV.y*.523-.33*T);',2,UV=uv0,K=wind,T=t)
        noise=layer(18,'R','MASKS',-1376,curl)
        surface(code('Windblown grit',-729,-432,"""
float3 c=C*C*float3(.917,.912,.926)*(.097+G.x+.311*Noise.b);
return c*(.129+.871*smoothstep(128.,1350.,Eye.z));
""",C=vertex,G=hot,Noise=noise,Eye=eye),'EMISSIVE_COLOR')
        surface(code('Vanishing heelprint',-793,-111,"""
float a=smoothstep(.01,.457,.5-length(UV-.5));
return a*smoothstep(.17,.573,Noise.b)*smoothstep(88.,253.,D)*P.x;
""",1,UV=uv0,Noise=noise,D=d,P=properties),'OPACITY')
    else:
        curl=code('Mist advection',-2196,-1051,'return float2(UV.x*.818+K.y-.021*T,UV.y*.32+.034*sin(K.y+T*.37));',2,UV=uv0,K=wind,T=t)
        noise=layer(20,'R','MASKS',-1581,curl)
        surface(code('Veil colour',-671,-414,'return C*C*float3(.731,.793,.91)*(G.x+.143*Noise.b);',C=vertex,G=hot,Noise=noise),'EMISSIVE_COLOR')
        dim=code('Gaps of warm air',-799,-72,"""
float edge=1.-smoothstep(.161,.496,length(UV-.5));
return edge*(.688+.249*sin(T*.477+K.y))*smoothstep(.203,.72,Noise.b)*smoothstep(770.,2560.,D)*P.x;
""",1,UV=uv0,Noise=noise,K=wind,T=t,D=d,P=properties)
        fade=node('DepthFade',-394,-117)
        fade.set_editor_property('fade_distance_default',183.)
        attach(dim,fade)
        surface(fade,'OPACITY')
        surface(code('Sea breeze',-713,431,'return float3(35.*sin(K.y+T*.416),72.*cos(K.y+T*.328),7.88*sin(K.y+T*.6))*K.x;',T=t,K=wind),'WORLD_POSITION_OFFSET')
    end()

# Short directional guard hair. Both the mounted skin and the chamfron
# sample in rest coordinates so that dapple patches follow the moving limb.
threads('M_Coat')
distance=node('PixelDepth',-1978,488)
coat=code('Combed hair',-2381,-1412,"""
float2 p=UV;
float whorl=.0048*sin(37.6*p.y-11.53*p.x)+.0024*cos(59.*p.x+22.61*p.y);
return float2((p.x+whorl)*1.72,p.y*.193);
""",2,UV=uv0)
detail=code('Parting',-2167,-897,"""
return UV*float2(.711,2.197)+float2(.32,.316);
""",2,UV=coat)
nap=layer(24,'N','NORMAL',-1632,coat)
down=layer(24,'N','NORMAL',-1238,detail)
flecks=layer(26,'R','MASKS',-1783,detail)
surface(code('Dapple coat',-727,-1308,"""
float fade=1.-smoothstep(96.,548.,D);
float film=clamp(.851+.24*P.r+.306*(P.g-.569),.73,1.169);
float shaft=sin(UV.x*1621.+UV.y*2.51)*saturate(1.-fwidth(UV.x)*316.);
float hairs=clamp(1.+(.433*N.x+.37*B.x+.217*B.y+.069*shaft)*fade,.737,1.263);
float3 c=C*C*film*hairs;
return saturate(c*(.788+.207*smoothstep(.022,.561,C.r))*(.69+.354*P.r)*float3(1.016,.961,.923));
""",C=vertex,B=down,N=nap,P=flecks,D=distance,UV=coat),'BASE_COLOR')
surface(code('Standing fibres',-711,-836,"""
float fade=1.-smoothstep(51.,421.,D);
return normalize(float3((N.xy+.647*B.xy)*float2(1.916,.617)*(.252+.748*fade),1.));
""",N=nap,B=down,D=distance),'NORMAL')
surface(code('Muzzle and flank',-790,-441,"""
return clamp(Params.x+.482*(P.g-.641)-.11*smoothstep(.51,.84,P.b),.37,.916);
""",1,Params=properties,P=flecks),'ROUGHNESS')
surface(code('Cuticle gloss',-778,-321,"return .197+.216*P.g;",1,P=flecks),'SPECULAR')
world=node('PixelNormalWS',-1189,791)
surface(code('Nap along the contour',-712,67,"""
float rim=1.-saturate(abs(dot(normalize(N),normalize(View))));
float day=smoothstep(235.,1432.,Eye.z);
return day*(.006*C*C+(.008+.097*rim*rim*rim)*C*float3(.929,.933,.991));
""",N=world,View=V,C=vertex,Eye=eye),'EMISSIVE_COLOR')
end()

# Recessed hand-blown panes in the stone tracery. The main mullions,
# lobes and stone frame are full meshes. The smaller diamond cames are
# millimetre-scale surface detail, pinned to each pane in local metres.
threads('M_Leadlight')
glassUV=code('Poured glass',-2217,-1219,'return UV*float2(.721,.463)+.179;',2,UV=uv0)
rolled=layer(27,'N','NORMAL',-1231,glassUV)
stain=layer(20,'R','MASKS',-1636,glassUV)
flecks=layer(28,'R','MASKS',-1963,uv0)
cames="""
float2 lattice=float2(UV.x+.548*UV.y,UV.x-.548*UV.y)*3.73;
float2 halves=frac(lattice)-.5;
float2 edge=.5-abs(halves);
float k=min(edge.x,edge.y);
float antialias=clamp(.63*max(fwidth(lattice.x),fwidth(lattice.y)),.002,.417);
float strip=1.-smoothstep(.024-antialias,.024+antialias,k);
float cell=frac(dot(floor(lattice),float2(.7813,.2739)));
float smoke=saturate(.32*Rot.g+.363*(1.-Weather.r)+.59*Weather.b);
float glass=clamp((.671+.333*cell-.58*smoke+.493*Rot.r)*(.836+.359*Weather.b),.197,1.21);
"""
pane=dict(UV=uv0,Rot=flecks,Weather=stain)
surface(code('Cobalt and amber enamel',-837,-1112,cames+"""
float3 lead=float3(.081,.072,.06)*(.372+Rot.r-.312*Rot.g);
return lerp(C*C*(.21+.46*glass),lead,strip);
""",C=vertex,**pane),'BASE_COLOR')
surface(code('Rounded lead',-763,-756,cames+"""
float lip=exp(-abs(k-.018)*38.)*(1.-smoothstep(.031,.17,antialias));
float2 side=edge.x<edge.y?float2(1.,.548)*sign(halves.x):float2(1.,-.548)*sign(halves.y);
return normalize(float3(Grain.xy*2.173-side*lip*.79,1.));
""",Grain=rolled,**pane),'NORMAL')
surface(code('Leaded glass',-693,-581,cames+'return .77*strip;',1,**pane),'METALLIC')
surface(code('Rain on glass',-661,-271,cames+'return lerp(.155+.187*smoke,.524,strip);',1,**pane),'ROUGHNESS')
surface(code('Through the choir screen',-683,-66,cames+"""
float3 c=C*C*float3(1.,.927,.842);
float soot=1.-smoothstep(.77,1.,Weather.g+.417*(1.-Weather.r));
float transmitted=glass*(.589+.458*soot)*(1.-.973*strip);
return c*G.x*transmitted;
""",C=vertex,G=hot,**pane),'EMISSIVE_COLOR')
end()

u.log('COURT_MATERIALS_READY')

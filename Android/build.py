import os,pathlib,shutil,sys,subprocess,secrets
P=pathlib.Path
here=P(__file__).resolve().parent
bt,jar,out,keydir=map(lambda x:P(x).resolve(),sys.argv[1:])
out.mkdir(parents=True,exist_ok=True);keydir.mkdir(parents=True,exist_ok=True)
def run(*a):subprocess.run(list(map(str,a)),check=True)
os.chdir(out)
for d in ['classes','assets']:P(d).mkdir(exist_ok=True)
shutil.copy(here.parent/'index.html','assets/index.html')
run(bt/'aapt.exe','package','-f','-M',here/'AndroidManifest.xml','-S',here/'res','-A','assets','-I',jar,'-F','base.apk')
run('javac','-encoding','UTF-8','-source','8','-target','8','-classpath',jar,'-d','classes',here/'Studio.java')
run('java','-cp',bt/'lib/d8.jar','com.android.tools.r8.D8','--min-api','26','--lib',jar,'--output','.',*P('classes').rglob('*.class'))
run(bt/'aapt.exe','add','base.apk','classes.dex')
run(bt/'zipalign.exe','-f','4','base.apk','aligned.apk')
key=keydir/'mica.p12';pw=keydir/'release.pass'
if not key.exists():
 with pw.open('x') as f:f.write(secrets.token_urlsafe(32))
 run('keytool','-genkeypair','-keystore',key,'-alias','mica','-keyalg','RSA','-keysize','3072','-validity','10000','-storepass:file',pw,'-dname','CN=Mica Studio')
tool=['java','-jar',bt/'lib/apksigner.jar']
run(*tool,'sign','--ks',key,'--ks-pass','file:'+str(pw),'--out','Mica-Android.apk','aligned.apk')
run(*tool,'verify','--verbose','Mica-Android.apk')
run(bt/'aapt.exe','dump','badging','Mica-Android.apk')
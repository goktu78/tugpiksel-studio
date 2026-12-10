"""tight.py IN.mp3 OUT.mp3 keep tempo : susmaları 'keep' sn'ye indir + atempo"""
import sys,subprocess,re
i,o,keep,tp=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4])
r=subprocess.run(['ffmpeg','-v','info','-i',i,'-af','silencedetect=n=-38dB:d=0.12','-f','null','-'],capture_output=True,text=True).stderr
s=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',r)]; e=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',r)]
cuts=[(a+keep*.6,b-keep*.4) for a,b in zip(s,e) if b-a>keep+.02]
ex='+'.join(f'between(t,{a:.3f},{b:.3f})' for a,b in cuts)
subprocess.run(['ffmpeg','-y','-v','error','-i',i,'-af',f"aresample=44100,asetnsamples=64,aselect='not({ex})',asetpts=N/SR/TB,atempo={tp}",'-b:a','192k',o],check=True)
print(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',o],capture_output=True,text=True).stdout)

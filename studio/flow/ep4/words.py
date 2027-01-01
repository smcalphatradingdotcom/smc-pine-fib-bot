import sys,re,numpy as np,sherpa_onnx as so,soundfile as sf,subprocess as sp
from shots import *
sp.run(['ffmpeg','-v','error','-y','-i',sys.argv[1],'-ac','1','-ar','16000','/tmp/m16.wav'],check=True);x,sr=sf.read('/tmp/m16.wav',dtype='float32')
m='/home/claude/asr/sherpa-onnx-whisper-medium/medium-'
r=so.OfflineRecognizer.from_whisper(encoder=m+'encoder.int8.onnx',decoder=m+'decoder.int8.onnx',tokens=m+'tokens.txt',language='hi',num_threads=2)
L=[(6.5,7.84),(36.36,38.78),(39.74,40.38),(12.92,14.62),(15.24,18.12),(27.68,29.84),(51.14,53.24),(54.32,55.98),(76.58,78.38),(79.3,80.7),(95.34,96.74),(98.32,99.18),(103.64,104.44),(108.14,109.34),(110.48,111.34),(115.6,117.34),(118.36,119.0),(124.48,126.46)]
for a,b in L:
    i,j=M(a)-.2,M(b-.03)+.3;st=r.create_stream();st.set_option('max_tokens_per_second','25');st.accept_waveform(sr,np.concatenate([x[int(i*sr):int(j*sr)],np.zeros(sr//2,'f')]));r.decode_stream(st);print(round(i,1),st.result.text.strip()[:90],flush=True)

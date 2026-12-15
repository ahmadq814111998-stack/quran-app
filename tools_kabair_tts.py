#!/usr/bin/env python3
"""Reads the texts of tools_kabair.py with Supertonic 3 (sherpa-onnx), checks every piece with Whisper, writes audio/kab/<hash>.mp3.
usage: tools_kabair_tts.py <Thaqalayn data> <supertonic dir> <whisper-turbo dir> [test]"""
import sys,os,re,json,subprocess,tempfile,time
import numpy as np,sherpa_onnx as s
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import tools_kabair as T
D,d,w=sys.argv[1],sys.argv[2]+'/',sys.argv[3]+'/';SID=9
tts=s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(supertonic=s.OfflineTtsSupertonicModelConfig(duration_predictor=d+'duration_predictor.int8.onnx',text_encoder=d+'text_encoder.int8.onnx',vector_estimator=d+'vector_estimator.int8.onnx',vocoder=d+'vocoder.int8.onnx',tts_json=d+'tts.json',unicode_indexer=d+'unicode_indexer.bin',voice_style=d+'voice.bin'),num_threads=2)))
R=s.OfflineRecognizer.from_whisper(encoder=w+'turbo-encoder.int8.onnx',decoder=w+'turbo-decoder.int8.onnx',tokens=w+'turbo-tokens.txt',language='ar',num_threads=2)
def say(t,sid,sp=1.0):
    g=s.GenerationConfig();g.sid=sid;g.num_steps=12;g.speed=sp;g.extra={'lang':'ar'};a=tts.generate(t,g);return np.array(a.samples,dtype=np.float32),a.sample_rate
def hear(x,sr):
    st=R.create_stream();st.accept_waveform(sr,np.concatenate([x,np.zeros(sr//2,np.float32)]));R.decode_stream(st);return st.result.text
def norm(t):
    t=T.DI.sub('',t);t=re.sub('[اىي]+(?![\u0621-\u064a])','',t)   # spelling-only differences at word ends (اتقو / اتقوا)
    t=re.sub('[أإآٱا]','ا',t).replace('ى','ي').replace('ة','ه').replace('ؤ','و').replace('ئ','ي').replace('ء','')
    return re.sub('[^ء-ي]','',t)
def lev(a,b):
    p=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        c=[i]
        for j,y in enumerate(b,1): c.append(min(p[j]+1,c[-1]+1,p[j-1]+(x!=y)))
        p=c
    return p[-1]
def light(t):
    """drop marks that only repeat what the letters already say (sukun, vowel before its own long letter)"""
    t=t.replace('\u0652','');t=re.sub('\u064e(?=[اى])','',t);t=re.sub('\u064f(?=و(?![\u064b-\u0651]))','',t);return re.sub('\u0650(?=ي(?![\u064b-\u0651]))','',t)
def breath(x):
    """hadith text has no commas: pause before a «و» once a phrase is long enough"""
    o=[];cur=''
    for w in x.split(' '):
        if len(T.DI.sub('',cur))>42 and w.startswith('وَ') and len(T.DI.sub('',w))>3: o.append(cur);cur=''
        cur=(cur+' '+w).strip()
    if o and len(T.DI.sub('',cur))<18: o[-1]+=' '+cur
    else: o.append(cur)
    return o
def pieces(t):
    return [y for x in pieces0(t) for y in (breath(x) if len(T.DI.sub('',x))>75 else [x])]
def pieces0(t):
    o=[];cur=''
    for x in re.findall(r'[^.،:؟؛]+[.،:؟؛]*',t):
        if cur and (len(cur)+len(x)>170 or re.search(r'[.؟]\s*$',cur) and len(cur)>40): o.append(cur.strip());cur=''
        cur+=x
    if cur.strip(): o.append(cur.strip())
    return o
def trim(x,sr):
    a=np.abs(x)>0.01;i=np.flatnonzero(a)
    return x if not len(i) else x[max(0,i[0]-int(.06*sr)):i[-1]+int(.12*sr)]
def best(t,sid,tries=int(os.environ.get('TRIES','6'))):
    b=None;n=norm(t)
    for k in range(tries):
        x,sr=say(t if k in (0,3) else (light(t) if k!=5 else re.sub('(ال.)\u0651',r'\1',t)),sid,1.0 if k<4 else .92);h=hear(x,sr);e=lev(n,norm(h))
        if b is None or e<b[0]: b=(e,x,sr,h)
        if e==0: break
    return b
if __name__=='__main__':
    o=T.build(D)
    if len(sys.argv)>4:
        ts=[o[i]['r'] for i in (2,17)]+['قَالَ '+T.spoken(o[i]['h'][0][0])+': '+o[i]['h'][0][1] for i in (2,18,24)]+['قَالَ: '+o[0]['h'][1][1]]
        for sid in [int(z) for z in os.environ.get('SIDS','8,9').split(',')]:
            t0=time.time();e=0;L=0
            for t in ts:
                for p in pieces(t):
                    b=best(p,sid,int(os.environ.get('TRY','1')));e+=b[0];L+=len(b[1])/b[2]
                    print('   ',b[0],b[3]) if b[0] else 0
            print(sid,'errors',e,'sec',round(L),'took',round(time.time()-t0),flush=True)
        sys.exit()
    out=HERE+'/audio/kab/';os.makedirs(out,exist_ok=True);rep=open('/tmp/kab_report.tsv','a',encoding='utf-8')
    for it in o:
        for k,t in T.clips(it):
            f=out+T.hid(t)+'.mp3'
            if os.path.exists(f): continue
            xs=[];
            for p in pieces(t):
                e,x,sr,h=best(p,SID)
                if e: rep.write('%d\t%s\t%s\t%s\t%s\t%s\n'%(e,it['t'],k,T.hid(t),p,h));rep.flush()
                xs+=[trim(x,sr),np.zeros(int(.38*sr),np.float32)]
            x=np.concatenate(xs);
            p=subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar',str(sr),'-ac','1','-i','-','-af','loudnorm=I=-17:TP=-1.5:LRA=11','-ar','24000','-b:a','48k',f],input=x.tobytes());assert p.returncode==0
        print(it['t'],flush=True)

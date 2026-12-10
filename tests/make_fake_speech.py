# makes /tmp/fake_speech.wav (3 voiced bursts + silences) for tq.py's Chrome fake microphone
import wave,math,random,struct
def make(path='/tmp/fake_speech.wav'):
    sr=48000;fr=[]
    def sil(t): fr.extend([0]*int(sr*t))
    def voice(t):
        n=int(sr*t)
        for i in range(n):
            f0=140+20*math.sin(i/sr*3)
            v=sum(math.sin(2*math.pi*f0*k*i/sr)/k for k in range(1,8))
            env=min(1,i/2000,(n-i)/2000)*(0.6+0.4*math.sin(i/sr*2*math.pi*4))
            fr.append(int(9000*v*env/2.5+random.gauss(0,300)))
    sil(1.0)
    for _ in range(3): voice(1.4); sil(1.2)
    sil(3)
    w=wave.open(path,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr)
    w.writeframes(b''.join(struct.pack('<h',max(-32767,min(32767,x))) for x in fr));w.close()
if __name__=='__main__': make()

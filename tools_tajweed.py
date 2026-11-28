# Aligns cpfair/quran-tajweed annotations (CC BY 4.0, indices into Tanzil 2017 text incl. basmala in ayah 1)
# onto Zad's quran.js text by checking each rule's expected start character. Writes app/assets/tajweed.js
import json,sys
t=open('/home/claude/quran-app/app/assets/quran.js').read()
i=t.index('window.QURAN=')+len('window.QURAN=');Q,_=json.JSONDecoder().raw_decode(t[i:])
d=json.load(open(sys.argv[1]))
RULES=['hamzat_wasl','lam_shamsiyyah','silent','madd_2','madd_246','madd_6','madd_muttasil','madd_munfasil','ghunnah','idghaam_ghunnah','ikhfa','ikhfa_shafawi','idghaam_shafawi','iqlab','idghaam_no_ghunnah','idghaam_mutajanisayn','idghaam_mutaqaribayn','qalqalah']
TAN='ًٌٍ'
OK={'hamzat_wasl':'ٱ','lam_shamsiyyah':'ل','silent':'اويى','madd_2':'ٰۥۦ','madd_246':'ويا','madd_6':'اٰو',
 'madd_muttasil':'اٰوىي','madd_munfasil':'اىوٰۥۦ','ghunnah':'نم','idghaam_ghunnah':TAN+'نم','ikhfa':TAN+'ن','ikhfa_shafawi':'م',
 'idghaam_shafawi':'م','iqlab':'ۢ'+TAN,'idghaam_no_ghunnah':TAN+'ن','idghaam_mutajanisayn':'دتذثب','idghaam_mutaqaribayn':'لق','qalqalah':'بدجقط'}
BAS=len('بِسْمِ ٱللَّهِ ٱلرَّحْمَٰنِ ٱلرَّحِيمِ ')
out=[[[] for _ in x[2]] for x in Q];kept=drop=0
for x in d:
  s,a=x['surah'],x['ayah'];txt=Q[s-1][2][a-1];sh=-BAS if (a==1 and s not in(1,9)) else 0
  for an in x['annotations']:
    r=an['rule'];L=an['end']-an['start']
    cands=[sh]+[sh+k for k in (1,-1,2,-2,3,-3,4,-4,5,-5,6,-6)]
    if a==1 and s not in(1,9): cands+= [0]
    for c in cands:
      p=an['start']+c
      if 0<=p<len(txt) and p+L<=len(txt) and txt[p] in OK[r]:
        sh=c;out[s-1][a-1]+= [p,L,RULES.index(r)];kept+=1;break
    else: drop+=1
open('/home/claude/quran-app/app/assets/tajweed.js','w').write('window.TJR='+json.dumps(RULES)+';window.TJ='+json.dumps(out,separators=(',',':'))+';')
print('kept',kept,'dropped',drop)

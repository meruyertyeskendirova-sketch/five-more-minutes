# сверяет import/export между модулями игры и ищет повторные объявления в import
import re, os, glob, subprocess, sys
R='game/src'; ex={}
def names(b): return [x.strip() for x in b.replace('\n',' ').split(',') if x.strip()]
def split_decl(t):  # имена в const a = ..., b = ...
    out=[]; d=0; q=None; i=0; cur=''; parts=[]
    while i<len(t):
        c=t[i]
        if q:
            if c=='\\': i+=2; continue
            if c==q: q=None
        elif c in '\'"`': q=c
        elif c in '([{': d+=1
        elif c in ')]}': d-=1
        elif c==',' and d==0: parts.append(cur); cur=''; i+=1; continue
        elif c==';' and d==0: break
        cur+=c; i+=1
    parts.append(cur)
    for p in parts:
        m=re.match(r'\s*([\w$]+)\s*=?',p)
        if m: out.append(m.group(1))
    return out
files=glob.glob(R+'/*.js')+glob.glob(R+'/c2/*.js')
for f in files:
    s=open(f,encoding='utf8').read(); e=set()
    for m in re.finditer(r'export \{([^}]*)\}',s): e|={x.split(' as ')[-1].strip() for x in names(m.group(1))}
    for m in re.finditer(r'export (?:async )?(?:function\*?|class) ([\w$]+)',s): e.add(m.group(1))
    for m in re.finditer(r'export (?:const|let|var) ',s): e|=set(split_decl(s[m.end():m.end()+200000]))
    for m in re.finditer(r'export \* from',s): e.add('*')
    ex[os.path.normpath(f)]=e
bad=0; ALL=set().union(*[v for k,v in ex.items()])-{'*'}
for f in files:
    s=open(f,encoding='utf8').read(); seen={}
    for m in re.finditer(r"import \{([^}]*)\} from '(\.[^']*)'",s):
        t=os.path.normpath(os.path.join(os.path.dirname(f),m.group(2)))
        if t not in ex: print(f,'нет файла',t); bad+=1; continue
        for n in names(m.group(1)):
            a=n.split(' as ')[0].strip(); b=n.split(' as ')[-1].strip()
            if a not in ex[t] and '*' not in ex[t]: print(f,'нет',a,'в',t); bad+=1
            if b in seen: print(f,'повтор импорта',b); bad+=1
            seen[b]=1
    for m in re.finditer(r'^(?:export )?(?:async )?(?:function|class|const|let) ([\w$]+)',s,re.M):
        if m.group(1) in seen: print(f,'объявлено поверх импорта',m.group(1)); bad+=1
    # имена, которые экспортирует движок или stage.js, а здесь используются без импорта
    if '/c2/' in f and not f.endswith('stage.js'):
        t=re.sub(r"import \{[^}]*\} from '[^']*';?",'',s); t=re.sub(r"'(?:[^'\\\n]|\\.)*'|\"(?:[^\"\\\n]|\\.)*\"",'""',t); t=re.sub(r'(^|[;{}\s])//[^\n]*',r'\1',t)
        for n in sorted(ALL):
            if n in seen: continue
            u=[m for m in re.finditer(r'(?<![\w$.])'+re.escape(n)+r'(?=\()',t)]
            if not u: continue
            if re.search(r'(?:const|let|var|function\*?|class|,)\s*'+re.escape(n)+r'\s*(?:=|\(|\{|,|extends)|[(,{]\s*(?:async\s+)?'+re.escape(n)+r'\s*[,)=}]|^\s*(?:async )?'+re.escape(n)+r'\([^)]*\)\s*\{',t,re.M): continue
            print(f,'не импортировано:',n); bad+=1
    r=subprocess.run(['/System/Library/Frameworks/JavaScriptCore.framework/Versions/Current/Helpers/jsc','-m',f],capture_output=True,text=True)
    o=(r.stdout+r.stderr); 
    if 'SyntaxError' in o: print(f,o[:400]); bad+=1
print('проверено',len(files),'ошибок',bad)

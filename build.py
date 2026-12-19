"""Build the static Hebrew exercise site with Python's standard library."""
from pathlib import Path
import argparse,hashlib,html,json,re

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--questions',type=Path,default=Path(__file__).with_name('questions.json'))
parser.add_argument('--output',type=Path,default=Path(__file__).with_name('_site')/'index.html')
args=parser.parse_args()
data=json.loads(args.questions.read_text(encoding='utf-8-sig'))
seen=set();topic_ids=set();topics=[]
if not isinstance(data.get('topics'),list) or not data['topics']:raise ValueError('topics must be a non-empty list')
for t in data['topics']:
 slug=t['id']
 if not re.fullmatch(r'[a-z][a-z0-9-]*',slug) or slug in topic_ids:raise ValueError('Invalid or duplicate topic id: '+slug)
 topic_ids.add(slug)
 if not isinstance(t.get('title'),str) or not t['title'].strip():raise ValueError('Missing topic title: '+slug)
 if not re.fullmatch(r'#[0-9a-fA-F]{6}',t.get('color','')):raise ValueError('Invalid topic color: '+slug)
 if not isinstance(t.get('questions'),list) or not t['questions']:raise ValueError('Empty topic: '+slug)
 items=[]
 for q in t['questions']:
  ident=q['id']
  if not re.fullmatch(r'q-[a-z0-9-]+',ident) or ident in seen:raise ValueError('Invalid or duplicate question id: '+ident)
  seen.add(ident)
  if not isinstance(q.get('question'),str) or not q['question'].strip():raise ValueError('Missing question: '+ident)
  options=q.get('options')
  if not isinstance(options,list) or len(options)!=4 or not all(isinstance(v,str) and v.strip() for v in options) or len(set(options))!=4:raise ValueError('Four distinct non-empty options required: '+ident)
  if type(q.get('correct')) is not int or q['correct'] not in range(4):raise ValueError('correct must be an integer from 0 to 3: '+ident)
  if not isinstance(q.get('explanation'),str) or not q['explanation'].strip():raise ValueError('Missing explanation: '+ident)
  if 'data' in q and not isinstance(q['data'],str):raise ValueError('data must be text: '+ident)
  if 'difficulty' in q and (type(q['difficulty']) is not int or q['difficulty']<1):raise ValueError('difficulty must be a positive integer: '+ident)
  items.append((ident[2:],q))
 topics.append((slug,t['title'],t.get('subtitle',''),t['color'],items))
total=len(seen)
esc=html.escape
letters=['א','ב','ג','ד']
def direction(value):return 'rtl' if any('א'<=c<='ת' for c in value) else 'ltr'
def math_text(value):return esc(value).replace('x̄','<span class="mean-symbol">x</span>')

css = '\n:root{color-scheme:light;--ink:#17324d;--muted:#53677b;--line:#d5dfe8;--paper:#fff;--bg:#eef2f6}*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:88px}body{margin:0;background:var(--bg);color:var(--ink);font:18px/1.65 Arial,sans-serif;-webkit-text-size-adjust:100%}a{color:#174f85}button,input{font:inherit}button,input[type=reset]{cursor:pointer}header{background:#17324d;color:white;padding:30px max(18px,calc((100vw - 950px)/2))}h1{font-size:31px;line-height:1.35;margin:0 0 12px}header p{margin:6px 0}.intro{max-width:780px}nav{max-width:950px;margin:20px auto 0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}nav a{background:#fff;border-radius:9px;color:#17324d;text-decoration:none;padding:12px 14px;border-inline-start:5px solid var(--accent);font-weight:bold;line-height:1.5}nav span{display:block;color:#53677b;font-size:14px;font-weight:normal}.help{max-width:950px;margin:18px auto 0;background:#24435e;border-radius:8px;padding:10px 14px}.help summary{font-size:16px}.help p{font-size:15px}.progress{position:sticky;top:0;z-index:2;background:#fff;border-block-end:1px solid var(--line);box-shadow:0 2px 6px #17324d0a;padding:9px 16px;display:flex;align-items:center;justify-content:space-between;gap:12px;font-size:15px}.progress[hidden]{display:none}.progress button,.reset,.back{min-height:44px;padding:8px 13px;border:1px solid #b8c8d7;border-radius:7px;background:white;color:var(--ink);text-decoration:none}.progress button{font-size:14px}.storage-note{font-size:12px;color:var(--muted)}main{max-width:950px;margin:auto;padding:0 14px}.topic{margin:28px 0 40px;scroll-margin-top:90px}.topic-header{background:white;padding:20px 22px;border-inline-start:6px solid var(--accent);border-radius:10px}.topic-header h2{font-size:25px;line-height:1.4;margin:0 0 6px}.topic-header p{margin:4px 0;color:var(--muted)}.topic-meta{font-size:15px}.question{min-inline-size:0;border:1px solid var(--line);border-radius:10px;background:#fff;padding:18px 20px 20px;margin:20px 0;scroll-margin-top:90px}.question legend{max-width:100%;padding:0 7px;font-size:20px;line-height:1.55;font-weight:bold;overflow-wrap:anywhere}.difficulty{font-size:14px;font-weight:bold;color:#8b3659;margin:0 0 10px}.data{display:block;direction:ltr;unicode-bidi:isolate;text-align:right;font-weight:bold;background:#f2f6fa;padding:12px;border-radius:7px;overflow-wrap:anywhere;margin:6px 0 16px}.choices{display:grid;grid-template-columns:1fr 1fr;gap:10px}.choice{position:relative;min-width:0}.choice input{position:absolute;inset-inline-start:14px;top:17px;width:22px;height:22px;margin:0;accent-color:#17324d}.option{display:flex;align-items:flex-start;gap:9px;padding:13px 48px 13px 12px;border:1px solid #cdd9e4;border-radius:7px;background:#f4f7fa;min-height:58px;cursor:pointer;line-height:1.6;overflow-wrap:anywhere}.option bdi{min-width:0}.letter{font-weight:bold;flex-shrink:0}.feedback{display:none;padding:10px 12px;margin:8px 0 0;border-radius:7px;overflow-wrap:anywhere;font-size:16px}.feedback p{margin:3px 0}.choice input:checked~.feedback{display:block}.right input:checked+.option,.right .feedback{background:#e0f3e8;color:#116a36;border-color:#238849}.wrong input:checked+.option,.wrong .feedback{background:#fde9e9;color:#9d202a;border-color:#bd4450}.explanation{margin-top:14px;color:var(--muted);font-size:16px}summary{cursor:pointer;font-weight:bold;min-height:40px}.answer{padding:12px;border:1px solid #d7e3ed;background:#f3f7fb;border-radius:7px;color:var(--ink);overflow-wrap:anywhere}.answer p{margin:4px 0}.topic-footer{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:10px}.back{font-size:15px}.mean-symbol{display:inline-block;position:relative;line-height:1}.mean-symbol:before{content:"";position:absolute;left:5%;right:5%;top:.06em;border-top:.055em solid currentColor}.reset-area{text-align:center;padding:8px 0 30px}footer{text-align:center;font-size:14px;color:var(--muted);padding:20px}a:focus-visible,input:focus-visible,button:focus-visible,summary:focus-visible{outline:3px solid #d89325;outline-offset:3px}input:focus-visible+.option{outline:3px solid #d89325;outline-offset:2px}@media(max-width:650px){header{padding:24px 16px}h1{font-size:27px}nav{grid-template-columns:1fr 1fr;gap:8px}nav a{font-size:16px;padding:10px}main{padding:0 10px}.question{padding:16px 12px}.question legend{font-size:19px}.choices{grid-template-columns:1fr}.topic-header{padding:17px}.topic-header h2{font-size:23px}.progress{padding:7px 10px}.storage-note{max-width:230px}.option{font-size:18px}}@media(max-width:350px){nav{grid-template-columns:1fr}.progress{flex-wrap:wrap}}@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}@media print{body{background:white}header,.progress,.back,.reset-area,footer{display:none!important}.question{break-inside:avoid}.topic{break-before:page}.feedback{display:none!important}}\n'
script = "\n(function(){\n'use strict';\nvar form=document.getElementById('exercise-form');\nvar key='statistics-exercises-v2';\nvar stored={},storage=false;\ntry{localStorage.setItem(key+'-probe','1');localStorage.removeItem(key+'-probe');storage=true;var raw=JSON.parse(localStorage.getItem(key)||'{}');if(raw&&typeof raw==='object'&&!Array.isArray(raw))stored=raw;}catch(e){}\nObject.keys(stored).forEach(function(name){var item=stored[name];if(!item||typeof item!=='object')return;var card=document.getElementById(name);if(!card||card.getAttribute('data-version')!==item.version)return;var value=String(item.choice);if(!/^[0-3]$/.test(value))return;var candidates=document.getElementsByName(name);for(var i=0;i<candidates.length;i++){if(candidates[i].value===value)candidates[i].checked=true;}});\nfunction update(){var selected=form.querySelectorAll('input[type=radio]:checked');var correct=0;var state={};for(var i=0;i<selected.length;i++){state[selected[i].name]={choice:Number(selected[i].value),version:selected[i].closest('.question').getAttribute('data-version')};if(selected[i].getAttribute('data-correct')==='true')correct++;}document.getElementById('score').textContent='נכון: '+correct+' מתוך 117 · נענו: '+selected.length;var sections=document.querySelectorAll('.topic');for(var s=0;s<sections.length;s++){var checked=sections[s].querySelectorAll('input[type=radio]:checked');var right=sections[s].querySelectorAll('input[data-correct=true]:checked');sections[s].querySelector('.topic-score').textContent='נענו '+checked.length+' · נכונות '+right.length;}if(storage){try{localStorage.setItem(key,JSON.stringify(state));}catch(e){storage=false;}}document.getElementById('storage-note').textContent=storage?'הבחירות נשמרות בדפדפן הזה.':'הבחירות תקפות לפתיחה הנוכחית; שמירה בדפדפן אינה זמינה.';}\nform.addEventListener('change',update);\nform.addEventListener('reset',function(){try{localStorage.removeItem(key);}catch(e){}document.querySelectorAll('.explanation[open]').forEach(function(el){el.open=false;});setTimeout(update,0);});\ndocument.getElementById('progress').hidden=false;update();\n})();\n".replace("מתוך 117", "מתוך "+str(total))
parts = ['<!doctype html><html lang="he" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#17324d"><title>תרגילים בסטטיסטיקה</title><style>'+css+'</style></head><body>',
'''<header id="top"><h1>תרגילים בסטטיסטיקה</h1><div class="intro"><p>117 שאלות, מחולקות לפי נושאים. בחרו תשובה וקבלו משוב מיידי; אפשר לשנות בחירה ולנסות שוב.</p><p>בתרגול המדורג רמת הקושי עולה משאלה לשאלה.</p></div><nav aria-label="בחירת נושא">''']
for slug,title,subtitle,color,items in topics:
    parts.append(f'<a href="#{slug}" style="--accent:{color}">{esc(title)}<span>{len(items)} שאלות</span></a>')
parts.append('''</nav><details class="help"><summary>פתיחה בטלפון ושמירת תשובות</summary><p>באייפון ובאנדרואיד מומלץ לפתוח את כתובת האתר ב־Safari או ב־Chrome. פתיחה דרך תצוגה מקדימה של קובץ עשויה לאפשר קריאה בלבד.</p><p>התרגילים ובחירת התשובות אינם תלויים בסקריפטים. בדפדפן שתומך בשמירה מקומית, הבחירות נשמרות במכשיר הזה; הן אינן מסתנכרנות בין מכשירים.</p></details></header><div class="progress" id="progress" hidden><div><output id="score" aria-live="polite"></output><div class="storage-note" id="storage-note"></div></div><button type="reset" form="exercise-form">איפוס הכול</button></div><form id="exercise-form"><main>''')
catalog = []
number = 0
for slug,title,subtitle,color,items in topics:
    parts.append(f'<section class="topic" id="{slug}" style="--accent:{color}" aria-labelledby="title-{slug}"><div class="topic-header"><h2 id="title-{slug}">{esc(title)}</h2><p>{esc(subtitle)}</p><p class="topic-meta">{len(items)} שאלות <span class="topic-score"></span></p></div>')
    if slug == 'dispersion':
        parts.append('<p>הרבעונים מחושבים מחצאי הסדרה ללא החציון. ממוצע הסטיות המוחלטות מחושב מהחציון. השונות היא שונות תיאורית.</p>')
    if slug in ['linear','graded']:
        parts.append('<p>הפעולה חלה על כל הציונים. מקדם הכפל חיובי ואין הגבלה למאה, אלא אם נאמר אחרת.</p>')
    for source_id,q in items:
        number += 1
        assert len(q['options']) == 4 and q['correct'] in range(4)
        ident = 'q-'+source_id
        version = hashlib.sha256(json.dumps([q['question'],q.get('data',''),q['options'],q['correct']],ensure_ascii=False).encode()).hexdigest()[:16]
        catalog.append({'id':ident,'number':number,'topic':slug,**q})
        parts.append(f'<fieldset class="question" id="{ident}" data-version="{version}"><legend>{number}. {esc(q["question"])}</legend>')
        if q.get('difficulty'):
            parts.append(f'<p class="difficulty">דרגת קושי {q["difficulty"]} </p>')
        if q.get('data'):
            parts.append(f'<bdi class="data" dir="ltr">{math_text(q["data"])}</bdi>')
        parts.append('<div class="choices">')
        for n,option in enumerate(q['options']):
            correct = n == q['correct']
            parts.append(f'<div class="choice {"right" if correct else "wrong"}"><input type="radio" id="{ident}-{n}" name="{ident}" value="{n}" data-correct="{str(correct).lower()}"><label class="option" for="{ident}-{n}"><span class="letter">{letters[n]}.</span><bdi dir="{direction(option)}">{esc(option)}</bdi></label><div class="feedback" aria-live="polite">')
            if correct:
                parts.append(f'<strong>✓ נכון!</strong><p dir="{direction(q["explanation"])}">{math_text(q["explanation"])}</p>')
            else:
                parts.append('<strong>✗ התשובה אינה נכונה.</strong><p>אפשר לבחור תשובה אחרת.</p>')
            parts.append('</div></div>')
        parts.append(f'</div><details class="explanation"><summary>הצגת התשובה וההסבר</summary><div class="answer"><p>התשובה הנכונה: {letters[q["correct"]]}</p><p dir="{direction(q["explanation"])}">{math_text(q["explanation"])}</p></div></details></fieldset>')
    parts.append('<div class="topic-footer"><a class="back" href="#top">חזרה לבחירת נושא ↑</a></div></section>')
parts.append('</main><div class="reset-area"><button type="reset" class="reset">איפוס כל התשובות</button></div></form><footer>117 תרגילים · קובץ עצמאי לקריאה ולתרגול, ללא משאבים חיצוניים.</footer><script>'+script+'</script></body></html>')
assert number == total and len({q['id'] for q in catalog}) == total
result = '\n'.join(parts).replace('117 שאלות',str(total)+' שאלות').replace('117 תרגילים',str(total)+' תרגילים')

args.output.parent.mkdir(parents=True,exist_ok=True)
args.output.write_text(result,encoding='utf-8')
args.output.with_name('.nojekyll').write_text('',encoding='utf-8')
print(json.dumps({'questions':total,'topics':len(topics),'output':str(args.output)},ensure_ascii=True))

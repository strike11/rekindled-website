# Rebuilds the site from the app's card decks: python3 tools/build.py . <folder with current support/privacy/terms html>
import re, json, html, sys
APP='/Users/diyorbabadjanov/Spil-App/lib/data/decks.dart'
SITE=sys.argv[1]
OLD=sys.argv[2]
src=open(APP).read()
def block(name):
    i=src.index('static const '+name+' = ['); j=src.index('[',i); d=0
    for k in range(j,len(src)):
        if src[k]=='[': d+=1
        elif src[k]==']':
            d-=1
            if d==0: return src[j:k+1]
def strs(b): return [x.replace("\\'","'").replace('\\"','"') for x in re.findall(r'"((?:[^"\\]|\\.)*)"',b)]
def nested(name):
    b=block(name)[1:-1]; out=[]; d=0; cur=''
    for ch in b:
        if ch=='[': d+=1; cur='' if d==1 else cur+ch; continue
        if ch==']':
            d-=1
            if d==0: out.append(strs(cur)); continue
        if d>=1: cur+=ch
    return out
D={n:strs(block(n)) for n in ['_whoOfUs','_thisOrThat','_wordPrompts','_agree','_eyes','_never','_evening','dailyQuestions']}
GM=nested('_guessMe'); TR=nested('_truths'); DA=nested('_dares')
TOTAL=sum(len(D[n]) for n in ['_whoOfUs','_thisOrThat','_wordPrompts','_agree','_eyes','_never','_evening'])+sum(map(len,GM))+sum(map(len,TR))+sum(map(len,DA))+len(strs(block('_desires')))
def partner(t):
    t=re.sub(r"^\{name\}'s",'Your partner\'s',t); t=t.replace("{name}'s","your partner's")
    t=re.sub(r'^\{name\}','Your partner',t); return t.replace('{name}','your partner')
e=html.escape
STORE='https://apps.apple.com/app/id6753715604'
GAMES=[
 ('guess_me','Guess Me','sky','question','30 questions · 3 depths','How well do you really know each other?','One of you answers about yourself in secret, the other guesses. The deeper you go, the trickier it gets.',['closer','laugh'],True,False,False,partner(GM[1][0].split('|')[0])),
 ('who_of_us','Who of Us?','peach','hand-pointing','Quick duel','Who is more likely to end up in an awkward situation?','Both point in secret at who the card fits. Same answer is a match.',['laugh','friends'],True,False,False,D['_whoOfUs'][2]),
 ('this_or_that','This or That?','sage','arrows-left-right','Matches','Sea or mountains, kisses or hugs? Pick one!','Pick in secret, reveal together, count the matches.',['laugh','relax','friends'],True,False,False,(lambda a,b:a+' or '+b[0].lower()+b[1:]+'?')(*D['_thisOrThat'][16].split('|'))),
 ('word_for_two','Word for Two','lilac','text-aa','Two phones · 20 seconds','One word each — will they match?','A prompt appears and you both type the first word that comes to mind. Same word is telepathy.',['laugh'],False,False,False,D['_wordPrompts'][1]),
 ('agree_or_not','Agree or Not?','wine','scales','Views on love','How aligned are your views on relationships?','Agree or disagree in secret, then talk about the ones you split on.',['closer'],False,False,False,D['_agree'][1]),
 ('through_your_eyes','Through Your Eyes','blush','eye','Deep talk','See yourselves the way the other one does.','No points, no rush — just honest answers and follow-up questions.',['closer','relax'],False,False,False,D['_eyes'][0]),
 ('desires','Secret Desires Map','night','map-trifold','Spicy · matches only','Mark in secret — see only what you both want.','Yes, maybe or no in secret. Only mutual yeses and maybes are revealed.',['spicy'],False,True,False,'Only your matches are shown. Nobody sees a lonely “no”.'),
 ('truth_or_dare','Truth or Dare','flame','mask-happy','3 levels · first one free','From flirting to confessions and passion.','Flirty, Deep and Spicy levels. Do it — or chicken out.',['spicy','laugh'],True,False,False,TR[0][0]),
 ('never_have_i','Never Have I Ever','sand','hand-palm','Confessions','Own up, laugh, no judging.','Everyone answers “I have” or “Never” in secret. Stories are mandatory.',['laugh','friends'],False,False,False,D['_never'][2]),
 ('evening_plan','Evening Plan','gold','calendar-heart','Two phones · date night','Swipe ideas for tonight — keep only the matches.','“I’m in” or “Pass” in secret. Every mutual “I’m in” goes on tonight’s plan.',['relax','date'],False,False,False,D['_evening'][1]),
]
GBY={g[0]:g for g in GAMES}
QN0=len(list(dict.fromkeys(D["_eyes"]+D["dailyQuestions"])))+len(D["_whoOfUs"])+len(D["_thisOrThat"])+len(D["_never"])+len(TR[0])+len(D["_agree"])
# deck for the hero
deck=[]
def add(gid,text,opts=None,mood='laugh'):
    g=GBY[gid]; deck.append({'g':g[1],'p':g[2],'i':g[3],'t':text,'o':opts or [],'m':mood})
for c in GM[0][:6]+GM[1][:4]:
    p=c.split('|'); add('guess_me',partner(p[0]),p[1:],'deep' if c in GM[1] else 'laugh')
for t in D['_whoOfUs'][:10]: add('who_of_us',t,['Me','You'])
for t in D['_thisOrThat'][:10]: a,b=t.split('|'); add('this_or_that',a+' or '+b[0].lower()+b[1:]+'?',[a,b])
for t in D['_never'][:8]: add('never_have_i',t,['I have','Never'])
for t in D['_eyes'][:10]: add('through_your_eyes',t,[],'deep')
for t in D['_agree'][:8]: add('agree_or_not',t,['Agree','Disagree'],'deep')
for t in TR[0][:8]: add('truth_or_dare','Truth: '+t,[],'flirty')
for t in DA[0][:6]: add('truth_or_dare','Dare: '+t,[],'flirty')
for t in D['_evening'][:8]: add('evening_plan',t,["I'm in",'Pass'],'date')
for t in D['_wordPrompts'][:6]: add('word_for_two','One word: '+t.lower() if not t.startswith('A ') else 'One word: '+t[0].lower()+t[1:],[],'laugh')
FONTS='<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&family=Unbounded:wght@500;600;700&display=swap" rel="stylesheet"><link rel="stylesheet" href="https://unpkg.com/@phosphor-icons/web@2.1.1/src/fill/style.css"><link rel="stylesheet" href="https://unpkg.com/@phosphor-icons/web@2.1.1/src/bold/style.css">'
def head(title,desc,path,search,extra=''):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="claude:search" content="{e(search)}">
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="https://rekindledapp.com{path}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="https://rekindledapp.com{path}">
<meta name="twitter:card" content="summary">
<meta name="theme-color" content="#1E0912">
<meta name="apple-itunes-app" content="app-id=6753715604">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
{FONTS}
<link rel="stylesheet" href="speel.css">
{extra}</head>
'''
def nav(light=False):
    return f'''<header class="top{' light' if light else ''}"><div class="wrap nav">
  <a class="logo" href="index.html"><i class="ph-fill ph-heart"></i>Speel</a>
  <nav class="nav-links" aria-label="Main">
    <a href="index.html#games">Games</a><a href="index.html#how">How to play</a><a href="questions-for-couples.html">Questions</a><a href="index.html#plus">Speel+</a><a href="support.html">Support</a>
  </nav>
  <a class="btn {'btn-wine' if light else 'btn-cream'}" href="{STORE}">Get the app</a>
</div></header>
'''
STOREBTN=f'<a class="store" href="{STORE}"><i class="ph-fill ph-apple-logo"></i><span><small>Download on the</small><b>App Store</b></span></a>'
FOOT='''<footer><div class="wrap">
  <a class="logo" href="index.html" style="color:#FBEFEF"><i class="ph-fill ph-heart"></i>Speel</a>
  <nav aria-label="Footer"><a href="index.html#games">Games</a><a href="questions-for-couples.html">Questions for couples</a><a href="support.html">Support</a><a href="privacy-policy.html">Privacy</a><a href="terms-of-service.html">Terms</a></nav>
  <span>© 2026 UZSPOWER LLC · Speel was formerly Rekindled</span>
</div></footer>
'''
# ---------------- index
moods=[('all','All'),('closer','Get closer'),('laugh','Laugh'),('relax','Easy evening'),('spicy','Spicy'),('friends','With friends')]
def game_card(g):
    gid,title,pal,icon,eyebrow,tag,rules,ms,free,adult,_,ex=g
    b=''
    if free: b+='<span class="badge">Free</span>'
    if adult: b+='<span class="badge dark">18+</span>'
    return f'''<article class="game p-{pal}" data-m="{' '.join(ms)}">
  <div class="ic"><i class="ph-fill ph-{icon}"></i></div><div class="badges">{b}</div>
  <h3>{e(title)}</h3><p class="tl">{e(tag)}</p><p class="meta">{e(eyebrow)}</p>
  <p class="ex">{e(ex)}</p>
</article>'''
FAQ=[
 ('Is Speel only for couples?','Speel is made for couples first, but Who of Us?, This or That? and Never Have I Ever work great with friends. Open an online room and up to 8 people can join from their own phones.'),
 ('Can we play long distance?','Yes. Create an online room, share the code, and play together from anywhere. Two-phone games like Word for Two and Evening Plan work the same way.'),
 ('Do we both need the app?','No. Most games work on one phone you pass back and forth. For two-phone and online games, everyone needs Speel on their own phone.'),
 ('Is there adult content?','Only where you choose it. Spicy games such as Secret Desires Map and Truth or Dare’s Spicy level are clearly marked 18+, and the Secret Desires Map only ever shows what you both said yes or maybe to.'),
 ('Do you save our answers?','Never. Answers, scores and results are not stored on your phone or on our servers. Online rooms disappear when the game ends. The only thing that leaves the app is a result picture, if you decide to share it.'),
 ('What does Speel+ include?',f'All 10 games and every level, unlimited cards and games every day, and the whole of Our home. It costs $49.99 a year with a 7-day free trial, or $9.99 a month. Cancel any time in your App Store settings.'),
 ('What happened to Rekindled?','Rekindled became Speel. If you had Rekindled installed, just update it from the App Store. Old Rekindled accounts were closed, so create a new account in Speel.'),
 ('Is Speel on Android?','Speel is on iPhone now. The Android version is coming soon.'),
]
deck_json=json.dumps(deck,ensure_ascii=False).replace('</','<\\/')
ld={"@context":"https://schema.org","@graph":[
 {"@type":"MobileApplication","name":"Speel","operatingSystem":"iOS","applicationCategory":"GameApplication","description":"Card games for couples and friends: deep questions, silly duels and spicy dares.","url":"https://rekindledapp.com/","downloadUrl":STORE,"offers":{"@type":"Offer","price":"0","priceCurrency":"USD"},"publisher":{"@type":"Organization","name":"UZSPOWER LLC"}},
 {"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in FAQ]}]}
idx=head('Speel — card games for couples and friends','Ten card games for couples: deep questions, Who of Us, This or That, Truth or Dare and more. Play on one phone, two phones or in an online room. Nothing you say is ever saved.','/','Landing page of Speel, a card-games app for couples and friends. A dark candlelit hero with a deck you can tap to draw real question cards, the ten games filtered by mood, ways to play, how the secret-matches game works, privacy promise, Free vs Speel+ pricing and FAQ. Similar to date-night question apps and couples party games.',
 '<script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False)+'</script>\n')
idx+='<body>\n'+nav()+f'''<main>
<section class="hero"><div class="wrap">
  <div>
    <h1>Date night,<br><em>dealt.</em></h1>
    <p class="lead">Ten card games for couples — deep questions, silly duels and spicy dares. Play on one phone, on two, or in an online room with friends. Nothing you say is ever saved.</p>
    <div class="hero-cta">{STOREBTN}<a class="btn btn-ghost" href="#games">See the games</a></div>
    <div class="hero-note"><span><i class="ph-fill ph-check-circle"></i>Free to start</span><span><i class="ph-fill ph-check-circle"></i>iPhone · Android coming soon</span><span><i class="ph-fill ph-check-circle"></i>Formerly Rekindled</span></div>
  </div>
  <div class="deck" aria-label="Try a card">
    <div class="deck-ctl" role="group" aria-label="Card mood">
      <button class="chip" data-f="all" aria-pressed="true">Any</button><button class="chip" data-f="laugh" aria-pressed="false">Funny</button><button class="chip" data-f="deep" aria-pressed="false">Deep</button><button class="chip" data-f="flirty" aria-pressed="false">Flirty</button><button class="chip" data-f="date" aria-pressed="false">Date ideas</button>
    </div>
    <div class="stack" id="stack"><div class="ghost"></div><div class="ghost"></div></div>
    <button class="btn btn-cream" id="draw"><i class="ph-bold ph-shuffle"></i>Draw another card</button>
    <p class="deck-hint">Real cards from the app. Tap the card or press → for the next one.</p>
  </div>
</div></section>
<div class="facts"><div class="wrap">
  <div><b>10</b><span>games for two or more</span></div>
  <div><b>{TOTAL}</b><span>hand-written cards</span></div>
  <div><b>8</b><span>players in an online room</span></div>
  <div><b>0</b><span>answers ever saved</span></div>
</div></div>

<section id="games"><div class="wrap">
  <div class="sec-head"><h2>A game for every kind of evening</h2><p class="lead">Start light, go deep, end spicy — or the other way round. Pick the mood you’re in.</p></div>
  <div class="filters" role="group" aria-label="Filter games">{''.join(f'<button class="chip" data-g="{k}" aria-pressed="{str(k=="all").lower()}">{v}</button>' for k,v in moods)}</div>
  <div class="games" id="games-grid">
{chr(10).join(game_card(g) for g in GAMES)}
  </div>
</div></section>

<section id="how" style="background:var(--cream2)"><div class="wrap">
  <div class="sec-head"><h2>Same couch or different cities</h2><p class="lead">Speel fits how you’re together tonight.</p></div>
  <div class="modes">
    <div class="mode"><div class="art"><i class="ph-fill ph-device-mobile"></i><span class="bub" style="top:22px;left:22px">Your turn</span><span class="bub" style="bottom:22px;right:22px">Pass it over</span></div><h3>One phone</h3><p>Pass the phone back and forth. Answers stay hidden until you both have played.</p><p class="who">Couples · on the sofa, in bed, at dinner</p></div>
    <div class="mode"><div class="art"><i class="ph-fill ph-devices"></i><span class="bub" style="top:22px;right:22px">Both answered</span><span class="bub" style="bottom:22px;left:22px">Reveal!</span></div><h3>Two phones</h3><p>Answer in secret on your own phones, reveal at the same moment and count the matches.</p><p class="who">Couples · side by side or far apart</p></div>
    <div class="mode"><div class="art"><i class="ph-fill ph-users-three"></i><span class="bub" style="top:22px;left:22px">Code: LUNA</span><span class="bub" style="bottom:22px;right:22px">6 players</span></div><h3>Online room</h3><p>Share a code and up to 8 people join from anywhere. The room disappears when the game ends.</p><p class="who">Friends · parties · long distance</p></div>
  </div>
</div></section>

<section class="match"><div class="wrap">
  <div>
    <h2>Say what you want. See only what you both want.</h2>
    <p class="lead" style="margin-top:18px">In the Secret Desires Map you each answer yes, maybe or no in private. Speel reveals only the ideas you both said yes or maybe to — a “no” is never shown.</p>
    <div class="pts">
      <div><i class="ph-fill ph-lock-key"></i><span>Answers are hidden from each other while you play.</span></div>
      <div><i class="ph-fill ph-eye-slash"></i><span>Nobody sees a lonely no, so nothing gets awkward.</span></div>
      <div><i class="ph-fill ph-fire"></i><span>18+ and fully optional. The same idea powers Evening Plan for date-night ideas.</span></div>
    </div>
  </div>
  <div class="rows" aria-label="Example of how matches are revealed">
    <div class="row head"><span>Idea</span><span style="text-align:center">You</span><span style="text-align:center">Partner</span><span style="text-align:right">Shown</span></div>
    <div class="row hit"><span>{e(D['_evening'][6])}</span><span class="v">Yes</span><span class="v">Yes</span><span class="res">Match</span></div>
    <div class="row hit"><span>{e(D['_evening'][0])}</span><span class="v">Maybe</span><span class="v">Yes</span><span class="res">Match</span></div>
    <div class="row miss"><span>{e(D['_evening'][3])}</span><span class="v">Yes</span><span class="v">No</span><span class="res">Hidden</span></div>
    <div class="row hit"><span>{e(D['_evening'][5])}</span><span class="v">Yes</span><span class="v">Maybe</span><span class="res">Match</span></div>
    <div class="row miss"><span>{e(D['_evening'][4])}</span><span class="v">No</span><span class="v">No</span><span class="res">Hidden</span></div>
  </div>
</div></section>

<section><div class="wrap">
  <div class="sec-head"><h2>Little rituals between game nights</h2><p class="lead">Speel keeps you close on ordinary days too.</p></div>
  <div class="extras">
    <div class="ex-card big"><i class="ph-fill ph-house-line"></i><h3>Our home</h3><p>Every game you play together adds Warmth. Spend it to furnish a cozy home, room by room.</p><div class="home-path"><span>Living room</span><span class="lock">Kitchen</span><span class="lock">Bedroom</span><span class="lock">Garden</span></div></div>
    <div class="ex-card big"><i class="ph-fill ph-chat-circle-dots"></i><h3>Question of the day</h3><p>One question a day. Your answers stay sealed until you’ve both replied — like “{e(D['dailyQuestions'][3])}”</p></div>
    <div class="ex-card"><i class="ph-fill ph-envelope-simple"></i><h3>Secret notes</h3><p>Leave a note that stays sealed until your partner opens it.</p></div>
    <div class="ex-card"><i class="ph-fill ph-sparkle"></i><h3>Ritual of the day</h3><p>A small thing to do together today, picked by Speel.</p></div>
    <div class="ex-card"><i class="ph-fill ph-push-pin"></i><h3>Ideas board</h3><p>Pin wishes, plans and date ideas you both want to remember.</p></div>
  </div>
</div></section>

<section class="privacy"><div class="wrap">
  <div><h2>What happens in Speel stays between you</h2><p class="lead" style="margin-top:18px">Couples tell each other things they don’t tell anyone else. So we built Speel to forget.</p></div>
  <div class="plist">
    <div><i class="ph-fill ph-eye-slash"></i><p><b>No game history</b><span>Answers, scores and results are never stored — not on your phone, not on our servers.</span></p></div>
    <div><i class="ph-fill ph-cloud-slash"></i><p><b>Rooms vanish</b><span>Online rooms send only card numbers and disappear when the game ends.</span></p></div>
    <div><i class="ph-fill ph-user-circle"></i><p><b>A tiny account</b><span>Just your names, the date you got together and your Warmth.</span></p></div>
    <div><i class="ph-fill ph-trash"></i><p><b>Delete any time</b><span>Remove your account from Settings in one tap.</span></p></div>
  </div>
</div></section>

<section id="plus"><div class="wrap">
  <div class="sec-head"><h2>Free to start. Speel+ for every card.</h2><p class="lead">Play the free games as long as you like. Upgrade when you want the whole deck.</p></div>
  <div class="plans">
    <div class="plan"><h3>Free</h3><div class="price">$0</div><ul>
      <li><i class="ph-fill ph-check-circle"></i>Guess Me, Who of Us?, This or That? and Truth or Dare (Flirty level)</li>
      <li><i class="ph-fill ph-check-circle"></i>8 cards per game, 2 games a day</li>
      <li><i class="ph-fill ph-check-circle"></i>Question of the day, notes and rituals</li>
      <li><i class="ph-fill ph-check-circle"></i>The living room in Our home</li></ul>
      {STOREBTN}</div>
    <div class="plan plus"><h3>Speel+</h3><div><div class="price">$49.99<small> / year</small></div><p class="sub" style="margin-top:8px">7 days free, then about $4.17 a month · or $9.99 monthly</p></div><ul>
      <li><i class="ph-fill ph-check-circle"></i>All 10 games and every level, including the spicy ones</li>
      <li><i class="ph-fill ph-check-circle"></i>Unlimited cards and games, every day</li>
      <li><i class="ph-fill ph-check-circle"></i>The whole of Our home: kitchen, bedroom and garden</li>
      <li><i class="ph-fill ph-check-circle"></i>Cancel any time in your App Store settings</li></ul>
      <a class="btn btn-cream" href="{STORE}">Start free trial</a></div>
  </div>
</div></section>

<section style="background:var(--cream2)"><div class="wrap">
  <div class="sec-head"><h2>Questions couples ask us</h2></div>
  <div class="faq">{''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q,a in FAQ)}</div>
</div></section>

<section class="final"><div class="wrap">
  <div class="fan"><div class="p-sky"><i class="ph-fill ph-question"></i></div><div class="p-flame"><i class="ph-fill ph-mask-happy"></i></div><div class="p-wine"><i class="ph-fill ph-heart"></i></div><div class="p-sage"><i class="ph-fill ph-arrows-left-right"></i></div></div>
  <h2>Tonight, put the phones to better use</h2>
  <p class="lead">Download Speel, pick a game and find out something new about each other.</p>
  {STOREBTN}
  <a href="questions-for-couples.html" style="color:#FFB59A;font-weight:700">Or browse {QN0} free questions for couples →</a>
</div></section>
</main>
{FOOT}<script>
{{
const deck={deck_json};
const stack=document.getElementById('stack');
let filter='all',order=[],pos=0,cur=null;
const esc=s=>String(s).replace(/[&<>"']/g,c=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}})[c]);
function shuffle(){{order=deck.map((c,i)=>i).filter(i=>filter==='all'||deck[i].m===filter);for(let i=order.length-1;i>0;i--){{const j=Math.floor(Math.random()*(i+1));[order[i],order[j]]=[order[j],order[i]]}}pos=0}}
function make(c){{const d=document.createElement('div');d.className='card p-'+c.p+' in';d.tabIndex=0;d.setAttribute('role','button');d.setAttribute('aria-label','Next card');
d.innerHTML='<div class="tag"><i class="ph-fill ph-'+esc(c.i)+'"></i>'+esc(c.g)+'</div><p class="q">'+esc(c.t)+'</p>'+(c.o.length?'<div class="opts">'+c.o.map(o=>'<span>'+esc(o)+'</span>').join('')+'</div>':'')+'<div class="foot"><span>Speel</span><span>'+(pos+1)+' / '+order.length+'</span></div>';
d.addEventListener('click',next);d.addEventListener('keydown',ev=>{{if(ev.key==='Enter'||ev.key===' '){{ev.preventDefault();next()}}}});return d}}
function next(){{if(pos>=order.length)shuffle();const n=make(deck[order[pos]]);pos++;stack.appendChild(n);requestAnimationFrame(()=>requestAnimationFrame(()=>n.classList.remove('in')));
if(cur){{const o=cur;o.classList.add('out');setTimeout(()=>o.remove(),500)}}cur=n}}
document.getElementById('draw').addEventListener('click',next);
document.addEventListener('keydown',ev=>{{if(ev.key==='ArrowRight'&&!/INPUT|TEXTAREA/.test(document.activeElement.tagName))next()}});
document.querySelectorAll('.deck-ctl .chip').forEach(b=>b.addEventListener('click',()=>{{filter=b.dataset.f;document.querySelectorAll('.deck-ctl .chip').forEach(x=>x.setAttribute('aria-pressed',x===b));shuffle();next()}}));
shuffle();next();
document.querySelectorAll('.filters .chip').forEach(b=>b.addEventListener('click',()=>{{const g=b.dataset.g;document.querySelectorAll('.filters .chip').forEach(x=>x.setAttribute('aria-pressed',x===b));document.querySelectorAll('#games-grid .game').forEach(a=>{{a.hidden=!(g==='all'||a.dataset.m.split(' ').includes(g))}})}}));
}}
</script>
</body>
</html>
'''
open(SITE+'/index.html','w').write(idx)

# ---------------- questions page
secs=[
 ('deep','Deep questions to ask your partner','For slow evenings and long walks. Take turns, and ask a follow-up question each time.',list(dict.fromkeys(D['_eyes']+D['dailyQuestions'])),'Through Your Eyes'),
 ('likely','“Who is more likely to…” questions','Point at each other on three. Great for couples and for a group of friends.',D['_whoOfUs'],'Who of Us?'),
 ('this-or-that','This or that for couples','Answer fast, no overthinking. Count how many you match on.',[x.split('|')[0]+' or '+x.split('|')[1][0].lower()+x.split('|')[1][1:]+'?' for x in D['_thisOrThat']],'This or That?'),
 ('never','Never have I ever for couples','Own up, laugh, no judging. Stories are mandatory.',D['_never'],'Never Have I Ever'),
 ('flirty','Flirty truth questions','The first, playful level of Truth or Dare.',TR[0],'Truth or Dare'),
 ('debates','Relationship statements to debate','Agree or disagree — then talk about the ones you split on.',D['_agree'],'Agree or Not?'),
]
QN=sum(len(s[3]) for s in secs)
q=head(f'{QN} questions for couples — deep, funny and flirty | Speel',f'{QN} questions to ask your partner: deep questions, who is more likely to, this or that, never have I ever, flirty truths and relationship debates. Free, from the Speel card games.','/questions-for-couples',f'A long list of {QN} questions for couples to ask each other, grouped into deep questions, who-is-more-likely, this or that, never have I ever, flirty truths and relationship debates, each with a link to the matching game in the Speel app. Blush and wine design.')
q+='<body>\n'+nav(True)+f'''<main>
<div class="qhero"><div class="wrap">
  <h1>{QN} questions for couples</h1>
  <p class="lead">Deep ones, funny ones and a few flirty ones — straight from the cards in Speel. Read them out tonight, or play them as games in the app.</p>
  <nav class="toc" aria-label="Sections">{''.join(f'<a href="#{s[0]}">{e(s[1].replace("“","").replace("”",""))}</a>' for s in secs)}</nav>
</div></div>
'''
for sid,title,intro,items,game in secs:
    q+=f'''<section class="qsec" id="{sid}"><div class="wrap">
  <div class="sec-head"><h2>{e(title)}</h2><p class="lead">{e(intro)}</p></div>
  <ol class="qlist">{''.join(f'<li>{e(x)}</li>' for x in items)}</ol>
  <div class="inline-cta"><p>Play these as {e(game)} in Speel — answer in secret, reveal together.</p><a class="btn btn-cream" href="{STORE}">Get Speel</a></div>
</div></section>
'''
q+='</main>\n'+FOOT+'</body>\n</html>\n'
open(SITE+'/questions-for-couples.html','w').write(q)

# ---------------- docs: reuse existing content
def doc(name,title,desc,path,search):
    old=open(OLD+'/'+name).read()
    main=re.search(r'<main[^>]*>.*?</main>',old,re.S).group(0)
    scripts=''.join(re.findall(r'<script>.*?</script>',old,re.S))
    main=main.replace('<main class="wrap doc">','<main class="wrap doc">')
    out=head(title,desc,path,search)+'<body>\n'+nav(True)+main+'\n'+scripts+'\n'+FOOT+'</body>\n</html>\n'
    open(SITE+'/'+name,'w').write(out)
doc('support.html','Support — Speel','Help with your Speel account, Speel+ subscription and games.','/support','Support page for the Speel card-games app: common questions about accounts, Speel+ and privacy, plus a contact form.')
doc('privacy-policy.html','Privacy Policy — Speel','How Speel handles your data: no game history, a minimal account, and deletion any time.','/privacy-policy','Privacy policy of the Speel app: what is collected, what is never stored, and how to delete an account.')
doc('terms-of-service.html','Terms of Use — Speel','Terms of use for the Speel app and Speel+ subscription.','/terms-of-service','Terms of use for the Speel app and its Speel+ subscription.')
print('cards',TOTAL,'questions',QN,'deck',len(deck))

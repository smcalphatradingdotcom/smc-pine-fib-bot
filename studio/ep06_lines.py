import json
A="as a 14-year-old village boy with a light young voice, natural film acting, "
P="as a 16-year-old cool gamer girl, quick, playful, a bit husky, natural film acting, "
E_="as a tiny squeaky comic baby elephant cartoon character, "
Z="as a 7-year-old little girl, sweet tiny voice, natural film acting, "
L={
"a1":("Puck",A+"low, full of wonder, almost a whisper","రమ్మంటోంది."),
"p1":("Laomedeia",P+"dry scared joke out of the corner of her mouth","లేదా, మనమే టిఫిన్ అవుతామా?"),
"e1":("Leda",E_+"terrified squeak, hiding","నేను చాలా చిన్న ముక్కని! రుచి ఉండను!"),
"a2":("Puck",A+"quiet, brave, really asking, eyes wet","ఆమెని పిలిచింది, నువ్వు కాదంటే, మరి ఎవరు?"),
"a3":("Puck",A+"calling out loud with great hope into a big empty hall","నాన్నా!"),
"p3":("Laomedeia",P+"soft, full of respect","ఇదే, మా ఊరి వెలుగు."),
"a4":("Puck",A+"smiling and crying at once, breath catching","ఇది, నేను చిన్నప్పుడు వేసింది."),
"e4":("Leda",E_+"gentle and tender this time, wise little friend","ఒక్కో లోకంలో, కాలం ఒక్కోలా నడుస్తుంది. నాన్నకి, ఇది నిన్నే!"),
"e5":("Leda",E_+"very pleased with itself, giggling","ఇప్పుడు, నేనే పెద్ద ఏనుగుని!"),
"p5":("Laomedeia",P+"flat, calm, deadpan","ముట్టుకోకు."),
"a6":("Puck",A+"torn, quiet, heavy heart","ఇది తీసుకుంటే, వాళ్ళకి చీకటి."),
"p6":("Laomedeia",P+"small honest sad voice","తీసుకోకపోతే, నీ చెల్లి?"),
"a7":("Puck",A+"slowly, remembering his father, then growing bright with an idea","నాన్న చెప్పేవాడు. దీపంతో దీపం వెలిగిస్తే, మొదటిది ఆరదు!"),
"p7":("Laomedeia",P+"brave with wet eyes, giving away what she loves most","అయితే, ఇదే కొత్త గుండె."),
"a8":("Puck",A+"heroic battle cry at full power, long shout","వజ్రం!"),
"p8":("Laomedeia",P+"laughing with joy and tears","మా ఊరు వెలిగింది!"),
"p9":("Laomedeia",P+"puzzled, curious","మూడో ప్లేయర్?"),
"c1":("Zephyr",Z+"calling from far away over a broken radio, hopeful","అన్నయ్యా! వినిపిస్తోందా?"),
"a9":("Puck",A+"shocked, heart breaking with joy, voice cracks","చిన్నీ?!"),
"c2":("Zephyr",Z+"hushed frightened whisper, someone is near","నేను, ఒంటరిగా లేను."),
}
def job(n,m,plain,keys):
    json.dump({k:{"do":"voice",**({"model":m} if m else {}),**({"plain":1} if plain else {}),"voices":{"s":L[k][0]},"lines":[["s",L[k][2],("" if plain else "Telugu. ")+L[k][1]]],"wait":20} for k in keys},open(f'ai/lines/{n}.json','w'),ensure_ascii=False,indent=1)
job("s6a","gemini-3.1-flash-tts-preview",True,list(L)[:10]);job("s6b","gemini-3.8-flash-lite-tts",False,list(L)[10:])
import os;os.makedirs('part06e',exist_ok=True)
N={"n1":"చిన్ని పక్కన ఉన్నది, ఎవరు?","n2":"స్నేహితుడా? లేక, శత్రువా?","n3":"తెలుసుకోవాలంటే, తర్వాతి ఎపిసోడ్ చూడాల్సిందే!","n4":"మిస్ అవ్వకుండా, ఇప్పుడే ఫాలో అవ్వండి!"}
json.dump({k:["chiranjeevi_te_stories",t,1.0,0,1.3] for k,t in N.items()},open('part06e/takes.json','w'),ensure_ascii=False,indent=1)

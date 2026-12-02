"""An explicit listening promise for fresh piano/rain episode packaging."""
import re

POLICY='listening-first-v1'
AUDIO_LABEL='PIANO + RAIN'
DIRECTION=(
 'LISTENING-FIRST PACKAGING: attract people who want to LISTEN to piano music and gentle recorded rain, '
 'not a wildlife documentary, travel film or animal story. Keep the existing nature-relaxation idea and setting. '
 'Title: name piano music and rain within the first 60 title characters, before scenic detail; '
 'retain one uppercase mood power word. Choose at most ONE main listening use case, such as reading, quiet focus, '
 'unwinding or bedtime; do not pile sleep/study/meditation together. No guarantees or medical claims. '
 'Description: identify gentle piano and recorded rain in the opening two sentences, followed by this episode setting. '
 'Thumbnail: keep the beautiful original nature scene, but use a fresh 2-4 word LISTENING headline such as a '
 'piano/rain description or one relevant reading/focus/unwinding invitation. Choose original wording, '
 'not a fixed headline. A separate small PIANO + RAIN label is drawn by the renderer. '
 'Do not use scenic mystery hooks, animal close-up bait, discovery questions, secrets, safari or documentary promises. '
 'For example, QUIET READING or SOFT PIANO RAIN describe a listening session; BEYOND THE CANOPY does not. '
 'Select a calm wide nature background with clean text space; animals may remain natural background details. '
 'Music/rain search intent takes priority over visual curiosity. Avoid recently used headline wording. '
)

def validate(data):
 title=data['title'];headline=data['thumbnail']['headline'];description=data['description']
 for name,value in [('title opening',title[:60]),('description opening',description[:240])]:
  if not re.search(r'\bpiano\b',value,re.I) or not re.search(r'\brain(?:fall|sounds)?\b',value,re.I):
   raise ValueError('Listening-first '+name+' must clearly name piano and rain')
 if not 2<=len(headline.split())<=4:
  raise ValueError('Listening-first thumbnail needs 2-4 concise words')
 if not re.search(r'\b(piano|music|rain|reading|read|focus|study|studying|unwind|unwinding|relax|relaxing|relaxation|sleep|bedtime)\b',headline,re.I):
  raise ValueError('Thumbnail must describe audio or a listening use case, not scenery curiosity')
 for value in (title,headline):
  if re.search(r'\?|\b(documentary|safari|wildlife|secrets?|survive|survival|take over|what happens|travel guide)\b',value,re.I):
   raise ValueError('Listening packaging cannot promise documentary, animal drama or mystery content')
 return data


def normalize_format(data):
 """Repair layout/audio labels using supplied copy and known audio, never scenic bait."""
 title=data['title']
 if not re.search(r'\bpiano\b',title[:60],re.I) or not re.search(r'\brain(?:fall|sounds)?\b',title[:60],re.I):
  title='Piano & Rain — '+title
  data['title']=title if len(title)<=95 else title[:96].rsplit(' ',1)[0]
 headline=data['thumbnail']['headline']
 words=re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?",headline)
 if len(words)==1:
  # Retain the AI mood word; append only the actual audio sources, not new claims.
  words=list(dict.fromkeys([words[0].upper(),'PIANO','RAIN']))
 if len(words)>4:
  windows=[words[i:i+4] for i in range(len(words)-3)]
  words=next((w for w in windows if re.search(r'\b(piano|music|rain|reading|focus|unwind|relax|sleep|bedtime)\b',' '.join(w),re.I)),words[:4])
 while len(' '.join(words))>28 and len(words)>2:words.pop()
 if '?' not in headline:data['thumbnail']['headline']=' '.join(words)
 return data

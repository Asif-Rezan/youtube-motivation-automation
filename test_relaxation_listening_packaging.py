import copy,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from PIL import Image
from relaxation.listening_packaging import validate,AUDIO_LABEL,POLICY
from relaxation.planning import generate,INITIAL_HISTORY
from relaxation.preview import seed,thumbnail
from test_relaxation_preview import package

class ListeningPackagingTests(unittest.TestCase):
 def test_audio_title_and_listening_headlines_allow_ai_variation(self):
  for headline in ['QUIET READING','SOFT PIANO RAIN','GENTLE MUSIC','RAIN FOR FOCUS','UNWIND WITH PIANO']:
   data=package();data['thumbnail']['headline']=headline;self.assertIs(validate(data),data)
 def test_scenic_curiosity_and_animal_story_packaging_are_rejected(self):
  for headline in ['BEYOND THE CANOPY','FOLLOW THE RIVER','JUNGLE SECRETS','WHAT HAPPENS NEXT?','PIANO SAFARI']:
   data=package();data['thumbnail']['headline']=headline
   with self.subTest(headline=headline),self.assertRaises(ValueError):validate(data)
  data=package();data['title']='Wildlife Documentary with Piano and Rain'
  with self.assertRaises(ValueError):validate(data)
 def test_audio_must_be_clear_before_scenic_detail(self):
  for field,value in [('title','CALM Forest Journey'),('title','Beautiful Ancient Rainforest Canopy and Hidden Ferns Beyond the Valley — Piano and Rain'),('description','A beautiful scenic journey through a mysterious forest.')]:
   data=package();data[field]=value
   with self.subTest(field=field,value=value),self.assertRaises(ValueError):validate(data)
 def test_retry_corrects_packaging_without_changing_idea(self):
  original=package();bad=copy.deepcopy(original);bad['thumbnail']['headline']='BEYOND THE CANOPY'
  def reply(data):return {'choices':[{'message':{'content':json.dumps(data)}}]}
  with tempfile.TemporaryDirectory() as directory,patch('storage.Store') as store,patch('lyrics_cpu.request_story',side_effect=[reply(bad),reply(dict(title=original['title'],description=original['description'],headline=original['thumbnail']['headline']))]) as ai:
   store.return_value.load.side_effect=[INITIAL_HISTORY,None]
   result=generate(Path(directory),'listening',seed)
   self.assertEqual(ai.call_count,2)
   self.assertIn('Thumbnail must describe audio',ai.call_args.args[1]['messages'][0]['content'])
   self.assertEqual(result['idea'],original['idea']);self.assertEqual(result['environment'],original['environment'])
   self.assertEqual(result['packaging_policy'],POLICY);self.assertEqual(result['thumbnail']['audio_label'],AUDIO_LABEL)
   self.assertEqual(result['youtube']['snippet']['title'],result['title'])
 def test_saved_old_episode_is_not_repackaged_during_retry(self):
  saved=package();saved.update(run_id='old',publish=False,youtube={'snippet':{'title':saved['title']}})
  saved['thumbnail']['headline']='BEYOND THE CANOPY'
  with tempfile.TemporaryDirectory() as directory,patch('storage.Store') as store,patch('lyrics_cpu.request_story') as ai:
   store.return_value.load.side_effect=[INITIAL_HISTORY,saved]
   result=generate(Path(directory),'old',seed)
   self.assertEqual(result,saved);ai.assert_not_called()
 def test_thumbnail_renders_listening_label_and_keeps_ai_headline(self):
  with tempfile.TemporaryDirectory() as directory:
   root=Path(directory);data=package();data.update(packaging_version=3,run_id='listen')
   thumbnail(root,[Image.new('RGB',(1024,576),(25,75,60))]*6,data)
   audit=json.loads((root/'thumbnail-design.json').read_text())
   self.assertEqual(audit['audio_label'],AUDIO_LABEL);self.assertEqual(audit['headline'],'QUIET READING')
   with Image.open(root/'thumbnail.jpg') as rendered:
    self.assertEqual(rendered.size,(1920,1080));self.assertGreater(rendered.crop((90,955,700,1065)).convert('L').getextrema()[1],200)
   self.assertLess((root/'thumbnail.jpg').stat().st_size,2000000)
 def test_publication_guard_blocks_new_scenic_packaging_but_allows_legacy(self):
  from relaxation.publication import validate as validate_publication
  data=package();meta=dict(snippet=dict(title='CALM Piano and Rain for Reading',description=data['description']+'\nalex36917\n00:00 Forest',tags=['tag '+str(i) for i in range(8)],categoryId='10',defaultLanguage='en',defaultAudioLanguage='en'),status=dict(selfDeclaredMadeForKids=False,containsSyntheticMedia=True),paidProductPlacementDetails=dict(hasPaidProductPlacement=False))
  plan=dict(seconds=10800,scenes=[{}]*100,nature_backend='field_recording',chapters='00:00 Forest',packaging_version=3,thumbnail=data['thumbnail'],youtube=meta)
  validate_publication(plan,meta)
  plan['thumbnail']['headline']='BEYOND THE CANOPY'
  with self.assertRaises(ValueError):validate_publication(plan,meta)
  plan['packaging_version']=2;validate_publication(plan,meta)
 def test_in_progress_legacy_planning_checkpoint_keeps_old_packaging(self):
  data=package();data['thumbnail']['headline']='BEYOND THE CANOPY'
  saved=dict(planning_in_progress=True,run_id='partial',seconds=60,image_count=6,data=data)
  with tempfile.TemporaryDirectory() as directory,patch('storage.Store') as store,patch('lyrics_cpu.request_story') as ai:
   store.return_value.load.side_effect=[INITIAL_HISTORY,saved]
   result=generate(Path(directory),'partial',seed)
   self.assertEqual(result['packaging_version'],2);self.assertEqual(result['thumbnail']['headline'],'BEYOND THE CANOPY');ai.assert_not_called()

 def test_single_word_thumbnail_repairs_only_copy_and_keeps_scene_work(self):
  original=package();bad=copy.deepcopy(original);bad['thumbnail']['headline']='SOOTHING'
  fixed=dict(title=original['title'],description=original['description'],headline='QUIET PIANO RAIN')
  def reply(data):return {'choices':[{'message':{'content':json.dumps(data)}}]}
  with tempfile.TemporaryDirectory() as directory,patch('storage.Store') as store,patch('lyrics_cpu.request_story',side_effect=[reply(bad),reply(fixed)]) as ai:
   store.return_value.load.side_effect=[INITIAL_HISTORY,None]
   result=generate(Path(directory),'repair',seed)
  self.assertEqual(ai.call_count,2)
  self.assertEqual(result['thumbnail']['headline'],'QUIET PIANO RAIN')
  self.assertEqual([s['view'] for s in result['scenes']],[s['view'] for s in original['scenes']])
  self.assertEqual(set(ai.call_args.args[1]['response_format']['json_schema']['schema']['properties']),{'title','description','headline'})

 def test_model_schema_failure_is_caught_and_retried_with_saved_diagnostic(self):
  from lyrics_cpu import StoryGenerationError
  original=package()
  with tempfile.TemporaryDirectory() as directory,patch('storage.Store') as store,patch('lyrics_cpu.request_story',side_effect=[StoryGenerationError('Qwen returned incomplete or invalid JSON'),{'choices':[{'message':{'content':json.dumps(original)}}]}]) as ai:
   store.return_value.load.side_effect=[INITIAL_HISTORY,None]
   result=generate(Path(directory),'json-repair',seed)
   report=json.loads((Path(directory)/'planning-diagnostics.json').read_text())
   self.assertEqual(len(report),2);self.assertFalse(report[0]['accepted']);self.assertTrue(report[1]['accepted'])
   self.assertNotEqual(ai.call_args_list[0].args[1]['seed'],ai.call_args_list[1].args[1]['seed'])
   self.assertNotIn('pattern',ai.call_args_list[0].args[1]['response_format']['json_schema']['schema']['properties']['thumbnail']['properties']['headline'])
   self.assertEqual(result['idea'],original['idea'])
 def test_persistent_model_failure_is_bounded_and_records_every_attempt(self):
  from lyrics_cpu import StoryGenerationError
  with tempfile.TemporaryDirectory() as directory,patch('storage.Store') as store,patch('lyrics_cpu.request_story',side_effect=StoryGenerationError('Qwen returned incomplete or invalid JSON')) as ai:
   store.return_value.load.side_effect=[INITIAL_HISTORY,None]
   with self.assertRaisesRegex(ValueError,'AI relaxation package failed validation'):generate(Path(directory),'bad-json',seed)
   self.assertEqual(ai.call_count,3)
   self.assertEqual(len(json.loads((Path(directory)/'planning-diagnostics.json').read_text())),3)

 def test_repair_normalizes_ai_one_word_headline_and_late_audio_title(self):
  from relaxation.listening_packaging import normalize_format
  data=package();data['title']='A luminous jungle clearing with CALM piano music and soft rain'
  data['thumbnail']['headline']='SERENE'
  normalize_format(data);validate(data)
  self.assertTrue(data['title'].startswith('Piano & Rain'))
  self.assertEqual(data['thumbnail']['headline'],'SERENE PIANO RAIN')
 def test_common_niche_prose_does_not_make_distinct_visual_subjects_duplicates(self):
  from relaxation.planning import subject_similarity
  self.assertLess(subject_similarity('Gentle relaxing piano music with steady recorded rain beside giant mahogany roots','Gentle relaxing piano music with steady recorded rain beside a moonlit orchid glade'),.85)
  self.assertGreater(subject_similarity('Giant mahogany roots in rain','Giant mahogany roots with soft rain'),.85)

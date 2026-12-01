"""One rainforest setting with varied plants, water, paths and quiet animal views."""
FAMILIES=[
 ('river_bend','Broad rainforest river bend with a clear S-shaped water leading line',True),
 ('fern_clearing','Open fern clearing framed by giant tropical tree trunks',False),
 ('buttress_roots','Majestic buttress roots filling the foreground beneath a tall rainforest tree',False),
 ('canopy_layers','Elevated view across multiple layers of dense rainforest canopy',False),
 ('rain_leaf_detail','Intimate close-up of raindrops on a broad tropical leaf with soft forest beyond',False),
 ('rainforest_bird','One toucan perched peacefully on a rain-wet branch, natural rainforest foliage behind',False),
 ('still_lagoon','A sheltered still forest lagoon reflecting overhanging trees',True),
 ('forest_path','Inviting narrow forest path winding between lush ferns and tree roots',False),
 ('small_cascade','Small natural rock cascade surrounded by tropical foliage, visual scenery only',False),
 ('forest_butterfly','One butterfly resting on a rain-wet tropical flower, close view with soft jungle foliage behind',False),
 ('bamboo_grove','Rain-wet bamboo grove with repeating tall stems and an open forest view',False),
 ('tropical_flowers','Rain-wet tropical flowers as a vivid foreground subject against natural forest',False),
 ('reflecting_pool','Quiet reflecting pool beneath arching rainforest trees',True),
 ('vine_arch','Arching vines framing an open view into a peaceful green forest glade',False),
 ('tree_frog','One small tree frog resting naturally on a broad rain-wet leaf, intimate jungle detail',False),
 ('palm_fronds','Large layered palm fronds framing a bright forest opening',False),
 ('pebbled_bank','Natural pebbled riverbank leading toward the shaded rainforest beyond',False),
 ('aerial_river','High natural viewpoint over a winding river within dense rainforest',False),
 ('waterside_roots','Exposed tree roots at the edge of calm reflective water',True),
 ('waterside_animal','One capybara resting calmly on a lush rainforest riverbank, wide habitat view',False),
]
VIEWS=['wide establishing composition','medium composition with a strong foreground subject','low eye-level composition with layered depth','diagonal composition with an open middle distance','side-on composition with a distinct natural frame']

def apply_briefs(scenes):
 for i,scene in enumerate(scenes):
  family,subject,still_water=FAMILIES[i%len(FAMILIES)]
  scene['shot_family']=family
  scene['composition_brief']=subject+', '+VIEWS[(i//len(FAMILIES))%len(VIEWS)]
  if not still_water:scene['water_region']='none'
 return scenes

# Licences

| What | Licence | Used for |
|---|---|---|
| Heroes, meadow and rooftop | Our own, made in `src/heroes.py` and `src/stick.py` | all pictures |
| Blender 5.3.1 (`bpy`) | GPL program. What you make with it is yours: https://www.blender.org/support/faq/ | rendering |

No downloaded models, textures or sound effects. Fonts and music are listed below.

## Cartoon engine (`toon/`)
| Item | Where from | Licence |
|---|---|---|
| `toon/lib/three.module.js` | three.js | MIT, text in `toon/lib/three.LICENSE` |
| Everything else in `toon/` (heroes, world, shading, outlines) | Written for this project | Our own |

## Narrator voice (`voice/`)
Made with ElevenLabs on the owner's paid Starter plan. ElevenLabs says all paid plans include a commercial licence, except Beta Services: https://elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform

## Sound of the film (`sound/`)
| Item | Where from | Licence |
|---|---|---|
| 13 pieces of music | Kevin MacLeod, incompetech.com, list in `sound/MUSIC-CREDITS.md` | CC BY 4.0, credit needed in the description |
| Hammer, clock, bell, stamp, wind, boom | Made in code, `sound/mix.py` | Our own |

## Fonts (`toon/fonts/`)
| Item | Where from | Licence |
|---|---|---|
| Caveat (handwriting) | https://github.com/googlefonts/caveat | SIL Open Font License 1.1: free for commercial use |
| Fredoka (labels) | https://github.com/hafontia/Fredoka-One | SIL Open Font License 1.1: free for commercial use |

## Blender look (folder cine/)
- Blender 5.3 (bpy), GPL: a tool. Pictures made with it are ours.
- From polyhaven.com, all CC0 (free for any use, no credit needed). Fetched once into cine/assets by cine/bl.py:
  skies kloppenheim_06_puresky, kloofendal_48d_partly_cloudy_puresky, belfast_sunset_puresky (look test only);
  skies qwantani_night_puresky, qwantani_dusk_2_puresky, kloofendal_43d_clear_puresky;
  surfaces dark_rock_02, weathered_brown_planks, oak_wood_planks, white_rough_plaster, red_brick_03, clay_roof_tiles_03, cobblestone_floor_04, coast_sand_01, leafy_grass, clay_plaster.
- Hair, suit, leaves, grass, lava, fire, smoke, sea and all shapes: our own code.

## Film 2 (hiccup)
- Black hole, galaxy and stars: calculated by our own code (`hiccup/sky.py`, `hiccup/space.py`), no photos.
- Music: list and credit line in `script/hiccup.md` (Kevin MacLeod, CC BY 4.0).
- Voices and hiccups: made with our own ElevenLabs account.

## Film 2: the new world (people, cafe, city)
- **Clouds of gas in space** (`hiccup/art/nebula.jpg`) and the "old light" pictures (`hiccup/art/old-*.jpg`): made by our own code.
- **People**: built with MPFB / MakeHuman. Everything it makes may be used freely (CC0). The program itself is GPL; we only use it as a tool and do not put it in this repo. Only these packs, all marked CC0 on static.makehumancommunity.org: makehuman_system_assets, skins01, skins02, shirts01, pants01, hair01, shoes01, suits02, hats01, hats02, dress01. The CC-BY packs are NOT used, and nothing that looks like a brand or a film figure.
- **Scanned models** from polyhaven.com, all CC0: CashRegister_01, brass_pot_01, carrot_cake, ceramic_vase_01, croissant, dining_chair_02, food_apple_01, hanging_picture_frame_01, hanging_picture_frame_02, hanging_picture_frame_03, island_tree_01, jug_01, mantel_clock_01, outdoor_table_chair_set_01, pachira_aquatica_01, painted_wooden_chair_01, planter_pot_clay, pot_enamel_01, potted_plant_01, potted_plant_02, potted_plant_04, round_wooden_table_02, shrub_03, standing_chalkboard_01, strawberry_chocolate_cake, vintage_cabinet_01, vintage_telephone_wall_clock, wicker_basket_01, wine_barrel_01, wine_bottles_01, wooden_crate_01.
- **Face shape, espresso machine, houses, shutters, balconies, roofs, flowers, lamps, clock tower, menu board**: our own code (hiccup/people.py, hiccup/world.py).
- **Letters**: Fredoka and Caveat (hiccup/art/*.ttf), SIL Open Font License: free, also commercially.
- **YouTube picture of film 3**: the shadow monster, its claws, the triangle with the sea and the AREA 51 sign (shadow/king6.py, shadow/sign6.py, shadow/art/area51.jpg) are our own; the sign is not a copy of a real one. Letters on the sign: Inter (SIL Open Font License, free for commercial use). The small ship is dutch_ship_large_01 from Poly Haven (CC0).
- **YouTube picture of film 4** (pyramid/cover.js, pyramid/pic4.py): the things of film 4 (table above), all our own; the sky is kloofendal_48d_partly_cloudy_puresky and the flying stones are rock_07, boulder_01 and moon_rock_03 from Poly Haven (CC0).
- **YouTube picture of film 5** (troy/cover.js, troy/pic5.py): the things of film 5 (its table), nothing new from outside; the sky is citrus_orchard_road_puresky from Poly Haven (CC0). Eyes, brows and face plate of the horse, fire and sparks: made in our code.
- **Picture of Short 1** (film/short1.js, tools/words.py): the things of film 1, nothing new from outside; words in Fredoka (OFL, listed with the fonts).
- **Picture of the Short of film 3** (shadow/cover-short.js): the same things as on the cover of film 3, nothing new from outside.
- **Earth of the YouTube picture of film 2** (all from NASA, Visible Earth / Blue Marble; NASA pictures are free to use, credit "NASA Earth Observatory"; no NASA logo is used, and NASA does not support or recommend this channel): hiccup/art/globe-day.jpg (Blue Marble Next Generation, July 2004, land and sea floor), hiccup/art/globe-height.jpg (heights, GEBCO_08, from the same NASA page), hiccup/art/globe-lights.jpg (Black Marble 2012, city lights). Made smaller by us.
- **Clouds of that Earth** hiccup/art/globe-clouds.jpg: our own, calculated by hiccup/clouds.py.
- **Earth picture** hiccup/art/earth.jpg: NASA Blue Marble, public domain (copy from the npm package three-globe).
- **More scanned models** from polyhaven.com, all CC0: coast_rocks_05, dead_tree_trunk, dutch_ship_large_01, grass_medium_01, island_tree_02, moon_rock_02, moon_rock_03, boulder_01, wooden_bucket_01, fern_02. Ground and wall pictures, also CC0 from polyhaven.com: clay_plaster, clay_roof_tiles_03, coast_sand_01, leafy_grass, oak_wood_planks, red_brick_03, weathered_brown_planks, white_rough_plaster. Skies: kloofendal_48d_partly_cloudy_puresky, kloppenheim_06_puresky.
- **Dinosaur, pig, old space machine, barn, toast, spoon, paper dollars, young solar system, planets, light windows**: our own shapes and paints (hiccup/places.py, hiccup/far.py). The dollar notes only have a "1" and a smile: no real money is shown.
- **Pictures in the round light windows and on the cafe wall** (hiccup/art/old-*.jpg): frames of our own film.

## Film 3 (`shadow/`)
| Item | Where from | Licence |
|---|---|---|
| All voices | Our own ElevenLabs account, model Eleven v4 (paid plan, listed as a main model, no beta label, read 27 December 2026) | Commercial use included in the paid plan |
| All sound effects | Made in code, `shadow/sound.py` | Our own |
| Music: "Stay the Course", "Lost Frontier", "Rising Tide", "Magistar", "Night Vigil", "Ancient Mystery Waltz (Allegro)", "Oppressive Gloom", "Almost New", "SCP-x6x (Hopes)", "Crusade", "Final Battle of the Dark Wizards", "Heart of Nowhere", "Americana", "Evening" | Kevin MacLeod, incompetech.com | CC BY 4.0, credit needed in the video description |

**Pictures of film 3**
- **People**: the same MakeHuman packs as film 2 (all CC0). New in this film from those packs: kimono, viking tunic, trousers and boots, jupiter7 armour, closed helmet, more hair.
- **Scanned models, surfaces and skies** from polyhaven.com, all CC0: dutch_ship_large_01, wooden_crate_01, wine_barrel_01, wooden_barrels_01, wooden_stool_01, wooden_bucket_01, rock_07, boulder_01, shrub_02, shrub_03, shrub_04; cobblestone_floor_04, coast_sand_01, dark_rock_02, oak_wood_planks, weathered_brown_planks, white_rough_plaster; skies belfast_sunset_puresky, kloofendal_43d_clear_puresky, kloofendal_48d_partly_cloudy_puresky, qwantani_dusk_2_puresky, qwantani_night_puresky.
- **Earth picture**: hiccup/art/earth.jpg, NASA Blue Marble, public domain. The city lights on it are made in code and do not show real cities.
- **Halls, doors, sea on the ceiling, giant, old kingdom, city of lanterns, small sun, crowns, desert, city, triangle, clouds, the living shadow**: our own code (`shadow/*.py`).
- **shadow/art/mask.png and vega0-2.jpg**: pictures from our own film.

## Film 4 (`pyramid/`)
| Item | Where from | Licence |
|---|---|---|
| All voices (Callum, Will, Teddy Twinkle, Bob Velvet, Harry) | Our own ElevenLabs account, model Eleven v4 (paid plan, 27 December 2026) | Commercial use included in the paid plan |
| All sound effects, also the cat | Made in code, `pyramid/sound.py` | Our own |
| Music: "Ibn Al-Noor", "Tabuk", "March of the Spoons", "Zanzibar", "The Other Side of the Door", "The Chamber", "Curse of the Scarab", "Arcadia", "Frozen Star", "Second Coming - no percussion", "Promises to Keep", "Impending Boom", "Relent", "The Escalation", "Procession of the King", "Dreamy Flashback" | Kevin MacLeod, incompetech.com (licence read from the site's own list, 27 December 2026) | CC BY 4.0, credit needed in the video description, text in `pyramid/README.md` |
| The boy king: his head and skin | MakeHuman / MPFB (hm08 body, skin young_caucasian_male2) | CC0 |
| The boy king: his hair, plait, brows, eyes, colours and collar | Made in code, `pyramid/boy6.py`, `troy/real5.py`, `pyramid/king.py` | Our own |
| Biscuit the cat, the snake, the elephants, the giant statues, the wall paintings, the river, boats, bus, the mask, the collar, the pyramid, door, hut, palms, city, columns, coins, jar, sand clock, notes and drawings | Made in code: `pyramid/clay.py`, `cat.py`, `snake.py`, `king.py`, `giza.py`, `inside.py`, `around.py`, `mural.py`, `elephant.py` | Our own. The signs on the walls are our own drawings, no real old text |
| The face of the golden mask (`pyramid/face.npz`) | Cut from a MakeHuman / MPFB head, then made into gold in code (`pyramid/pharaoh.py`) | CC0. No real mask or king is copied |
| Bodies, clothes, hair, skins of the boy and the people | MakeHuman / MPFB asset packs, the same as in film 2 and 3 | CC0 |
| Surfaces sandstone_cracks, white_rough_plaster, clay_plaster, coast_sand_01, weathered_brown_planks, oak_wood_planks; stones rock_07, boulder_01, moon_rock_03; night sky qwantani_night_puresky | polyhaven.com | CC0 |

Hair elvs_unkempt_french_braid and rehmanpolanski_hair_bun_brown (films 2 and 3): the files still name an old licence (AGPL3), the official list of the pack hair01 says CC0 (static.makehumancommunity.org/assets/assetpacks/hair01.html, read 27 December 2026). Not used in film 4 because of the licence line in the file: wdg_mycenaean_tunic, grinsegold_corinthian_helmet.

Looked at and not used: the FreePD collection on archive.org. The FreePD site is closed and the copy names no licence.

## Film 5 (`troy/`), sound
| Item | Where from | Licence |
|---|---|---|
| All voices (Callum, Will, Emma, Timmy, Valf, Jayjay, Harry, Fiona, Charlie, Teddy Twinkle, Edward, Father Ambrose) | Our own ElevenLabs account, model Eleven v4 (paid plan, 27 December 2026) | Commercial use included in the paid plan |
| All sound effects, also the sneezes | Made in code, `troy/sound.py` | Our own |
| Music: "Temple of the Manes", "Umbrella Pants", "Royal Coupling", "Master of the Feast", "Adventures in Adventureland", "Morning", "Call to Adventure", "Hidden Wonders", "Teller of the Tales", "Heavy Heart", "Midnight Tale", "Mary Celeste", "Private Reflection", "Hidden Agenda", "Five Armies", "For the Fallen", "The Parting", "Long Road Ahead", "The Forest and the Trees", "Ranz des Vaches" | Kevin MacLeod, incompetech.com (licence of every piece read from the site's own list, 27 December 2026) | CC BY 4.0, credit needed in the video description, text in `troy/README.md` |

**Pictures of film 5**
| Item | Where from | Licence |
|---|---|---|
| Bodies, skins, some hair and eyes of the people (king, general, Medusa, Cassandra, captain, soldiers, people and children of Troy) | MakeHuman / MPFB asset packs, the same as in films 2 to 4. Faces, hair, clothes, armour and the snakes are made by our own code (`troy/cast6.py`, `troy/fig.py`) | CC0; the rest our own |
| Troy, gate, palace, square, windmills, the old tower, wooden horse, ships, the sea, the seven giants, cows, table, threads, sails, fire, dust | Our own code (`troy/*.py`) | Our own |
| Scanned models: antique_ceramic_vase_01, barrel_03, boulder_01, brass_vase_02, celandine_01, ceramic_vase_01, ceramic_vase_02, ceramic_vase_03, ceramic_vase_04, croissant, dandelion_01, dead_tree_trunk, flower_empodium, flower_ursinia, food_apple_01, food_lime_01, food_pears_asian_01, food_pomegranate_01, grass_medium_01, grass_medium_02, horse_head, island_tree_01, lemon, namaqualand_boulders_01, namaqualand_stones_01, periwinkle_plant, planter_pot_clay, potted_plant_01, potted_plant_02, potted_plant_04, rock_07, rock_moss_set_01, searsia_lucida, shrub_02, shrub_03, tree_small_02, weed_plant_02, wicker_basket_01, wicker_basket_02, wooden_barrels_01, wooden_crate_01, wooden_crate_02, wooden_ladder | polyhaven.com | CC0 |
| Surfaces: aerial_beach_01, aerial_grass_rock, bark_brown_02, castle_brick_02_white, cliff_side, coast_sand_01, cobblestone_floor_04, damp_beach_sand, leafy_grass, marble_01, marble_cliff_03, marble_mosaic_tiles, old_stone_wall, rock_face_03, rocky_trail, sparse_grass, weathered_brown_planks, white_rough_plaster, white_sandstone_blocks_02, white_sandstone_bricks_03, yellow_stone_wall | polyhaven.com | CC0 |
| Skies: kloofendal_48d_partly_cloudy_puresky, qwantani_late_afternoon_puresky, belfast_sunset_puresky, qwantani_dusk_2_puresky, qwantani_night_puresky, kloppenheim_06_puresky, sunflowers_puresky, evening_road_01_puresky, citrus_orchard_road_puresky | polyhaven.com | CC0 |

Not used in film 5 because the licence line in the file is not CC0 or not clear: grinsegold_corinthian_helmet, wdg_mycenaean_tunic, toigo_*, mindfront_aksel_skin.
